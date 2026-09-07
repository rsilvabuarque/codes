#!/usr/bin/env python3
"""Generate the two-system equilibrium relaxation/VFT simulation campaign."""

from __future__ import annotations

import csv
import hashlib
import json
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
IMPL = ROOT / "for_chat_gpt/revision_vF2/implementation"
CAMPAIGN = IMPL / "simulations/equilibrium_relaxation"
TEMPERATURES = (280, 300, 320, 340, 360, 380, 400, 420)
REPLICATES = (1, 2, 3)
SEEDS = {1: 921731, 2: 1124701, 3: 1327671}
PPPM_STABILITY_RETRY_BRANCHES = {
    ("large", 1, 300),
    ("large", 2, 280),
    ("large", 2, 360),
    ("large", 3, 380),
}

SYSTEMS = {
    "small": {
        "label": "PVDF, 100 chains x 10 monomers",
        "source": ROOT / "DMAx2_full_runs/PVDF_10x100_20260516/03_lammps_equilibration/PVDF_10x100_dmax2_equil/PVDF_10x100.dmax2.equilibrated.data",
        "source_name": "PVDF_100chains_10monomers.data",
        "atoms": 6200,
        "node_hours_per_ns": 0.46,
    },
    "large": {
        "label": "PVDF, 2 chains x 1600 monomers",
        "source": ROOT / "DMAx2_full_runs/PVDF_small_structure_large_structure_master_curve_high_temperature/12_tension_npt_high_temperature_master_curve_10GHz_500GHz_large_structure/equilibrated/data.PVDF_larger_1600x2.oplsaa",
        "source_name": "PVDF_2chains_1600monomers.data",
        "atoms": 19216,
        "node_hours_per_ns": 0.90,
    },
}

COMMON = """units real
atom_style full
boundary p p p
dielectric 1.0
pair_style lj/cut/coul/long 10.0
bond_style harmonic
angle_style harmonic
dihedral_style opls
improper_style none
kspace_style pppm 1.0e-5
pair_modify mix geometric
special_bonds lj/coul 0.0 0.0 0.5
neighbor 2.0 multi
neigh_modify every 1 delay 0 check yes
comm_modify vel yes
timestep 0.5
"""


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n")


def common_with_neighbor_skin(neighbor_skin: float) -> str:
    return COMMON.replace("neighbor 2.0 multi", f"neighbor {neighbor_skin:.1f} multi")


def parent_input(source: str, seed: int) -> str:
    return f"""# Independent 450 K NPT parent: 2 ns at 0.5 fs.
{COMMON}read_data {source}
variable target_temp equal 450.0
variable tdamp equal 100.0
variable pdamp equal 5000.0
variable parent_steps equal 4000000
variable trace_every equal 20000
variable temp_inst equal temp
variable press_inst equal press
variable density_inst equal density
variable pe_inst equal pe
variable etotal_inst equal etotal
thermo ${{trace_every}}
thermo_style custom step time temp press density vol pe etotal
thermo_modify flush yes
velocity all create ${{target_temp}} {seed} mom yes rot yes dist gaussian
fix PARENT all npt temp ${{target_temp}} ${{target_temp}} ${{tdamp}} iso 1.0 1.0 ${{pdamp}} drag 1.0
fix TRACE all ave/time ${{trace_every}} 1 ${{trace_every}} v_temp_inst v_press_inst v_density_inst v_pe_inst v_etotal_inst file thermodynamics.dat
run ${{parent_steps}}
unfix TRACE
unfix PARENT
write_restart parent.restart
write_data parent.final.data
"""


def prep_input(parent_restart: str, temperature: int, neighbor_skin: float = 2.0) -> str:
    common = common_with_neighbor_skin(neighbor_skin)
    return f"""# Branch preparation: 1 ns controlled cooling plus 1 ns target NPT.
{common}read_restart {parent_restart}
variable target_temp equal {temperature}.0
variable tdamp equal 100.0
variable pdamp equal 5000.0
variable cool_steps equal 2000000
variable equilibrate_steps equal 2000000
variable trace_every equal 20000
variable temp_inst equal temp
variable press_inst equal press
variable density_inst equal density
variable pe_inst equal pe
variable etotal_inst equal etotal
thermo ${{trace_every}}
thermo_style custom step time temp press density vol pe etotal
thermo_modify flush yes
fix TRACE all ave/time ${{trace_every}} 1 ${{trace_every}} v_temp_inst v_press_inst v_density_inst v_pe_inst v_etotal_inst file thermodynamics.dat
fix COOL all npt temp 450.0 ${{target_temp}} ${{tdamp}} iso 1.0 1.0 ${{pdamp}} drag 1.0
run ${{cool_steps}}
unfix COOL
fix TARGET all npt temp ${{target_temp}} ${{target_temp}} ${{tdamp}} iso 1.0 1.0 ${{pdamp}} drag 1.0
run ${{equilibrate_steps}}
unfix TARGET
unfix TRACE
write_restart branch.restart
write_data branch.final.data
"""


def production_input(previous_restart: str, temperature: int, steps: int, segment: str) -> str:
    common = common_with_neighbor_skin(4.0)
    return f"""# Adaptive NVT production segment {segment}; DCD every 1 ps.
{common}read_restart {previous_restart}
reset_timestep 0
variable target_temp equal {temperature}.0
variable tdamp equal 100.0
variable production_steps equal {steps}
variable trace_every equal 20000
variable checkpoint_every equal 1000000
variable temp_inst equal temp
variable press_inst equal press
variable density_inst equal density
variable pe_inst equal pe
variable etotal_inst equal etotal
thermo ${{trace_every}}
thermo_style custom step time temp press density vol pe etotal
thermo_modify flush yes
fix PROD all nvt temp ${{target_temp}} ${{target_temp}} ${{tdamp}}
fix TRACE all ave/time ${{trace_every}} 1 ${{trace_every}} v_temp_inst v_press_inst v_density_inst v_pe_inst v_etotal_inst file thermodynamics.dat
dump TRAJ all dcd 2000 trajectory.dcd
dump_modify TRAJ unwrap 1
restart ${{checkpoint_every}} checkpoint.1.restart checkpoint.2.restart
run ${{production_steps}}
restart 0
undump TRAJ
unfix TRACE
unfix PROD
write_restart production.restart
"""


def slurm_script(stage: str, walltime: str) -> str:
    mpi_tasks = 128
    cpus_per_task = 2
    # The lightweight image is sufficient for restart preparation, but it does
    # not include EXTRA-DUMP/DCD.  Production must use the matching full image
    # so the trajectory required for Fs(q,t) and orientational analysis exists.
    image = (
        "docker:nersc/lammps_all:25.04"
        if stage.startswith("prod_")
        else "docker:nersc/lammps_lite:25.04"
    )
    return f"""#!/usr/bin/env bash
#SBATCH -J dmax_{stage}
#SBATCH -A m5397
#SBATCH -C cpu
#SBATCH -q regular
#SBATCH -t {walltime}
#SBATCH -N 1
#SBATCH --ntasks-per-node={mpi_tasks}
#SBATCH --array=0-0%12
#SBATCH --image={image}
#SBATCH --module=mpich

set -euo pipefail
: "${{TASK_TABLE:?submit with --export=ALL,TASK_TABLE=/absolute/path/to/tasks.tsv}}"
LINE_NUMBER=$((SLURM_ARRAY_TASK_ID + 2))
IFS=$'\t' read -r RUN_DIR INPUT_FILE LOG_FILE < <(sed -n "${{LINE_NUMBER}}p" "${{TASK_TABLE}}")
test -n "${{RUN_DIR}}"
cd "${{RUN_DIR}}"
IMAGE="${{SHIFTER_IMAGE:-{image}}}"
if ! shifterimg lookup "${{IMAGE}}" >/dev/null 2>&1; then
  shifterimg pull "${{IMAGE}}"
fi
srun -N 1 --ntasks-per-node={mpi_tasks} -c {cpus_per_task} --cpu-bind=cores --image="${{IMAGE}}" --module=mpich shifter -- lmp -in "${{INPUT_FILE}}" -log "${{LOG_FILE}}"
"""


def write_tasks(path: Path, tasks: list[tuple[Path, str, str]]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["run_dir", "input_file", "log_file"])
        for run_dir, input_file, log_file in tasks:
            writer.writerow([str(run_dir.resolve()), input_file, log_file])


def main() -> None:
    if CAMPAIGN.exists():
        raise SystemExit(f"Refusing to overwrite existing campaign: {CAMPAIGN}")
    (CAMPAIGN / "source_data").mkdir(parents=True)
    for system in SYSTEMS.values():
        shutil.copy2(system["source"], CAMPAIGN / "source_data" / system["source_name"])

    task_sets: dict[str, list[tuple[Path, str, str]]] = {
        "parent": [], "prep": [], "prod_2ns": [], "prod_to5ns": [],
        "prod_to10ns": [], "prod_to20ns": [],
    }
    manifest: list[dict] = []
    segments = [
        ("prod_2ns", 4_000_000, 2.0, "../prep/branch.restart"),
        ("prod_to5ns", 6_000_000, 3.0, "../prod_2ns/production.restart"),
        ("prod_to10ns", 10_000_000, 5.0, "../prod_to5ns/production.restart"),
        ("prod_to20ns", 20_000_000, 10.0, "../prod_to10ns/production.restart"),
    ]

    for system_key, system in SYSTEMS.items():
        for replicate in REPLICATES:
            rep_root = CAMPAIGN / system_key / f"rep_{replicate:03d}"
            parent = rep_root / "parent"
            write(parent / "in.parent", parent_input(f"../../../source_data/{system['source_name']}", SEEDS[replicate]))
            task_sets["parent"].append((parent, "in.parent", "parent.log"))
            manifest.append(
                {"system": system_key, "replicate": replicate, "temperature_K": 450,
                 "stage": "parent", "segment_ns": 2.0, "cumulative_production_ns": 0.0,
                 "seed": SEEDS[replicate], "run_dir": str(parent.relative_to(CAMPAIGN)),
                 "neighbor_skin_A": 2.0, "mpi_tasks": 128}
            )
            for temperature in TEMPERATURES:
                branch = rep_root / "branches" / f"T_{temperature}K"
                prep = branch / "prep"
                stability_retry = (system_key, replicate, temperature) in PPPM_STABILITY_RETRY_BRANCHES
                prep_neighbor_skin = 4.0 if stability_retry else 2.0
                write(
                    prep / "in.prep",
                    prep_input("../../../parent/parent.restart", temperature, prep_neighbor_skin),
                )
                task_sets["prep"].append((prep, "in.prep", "prep.log"))
                manifest.append(
                    {"system": system_key, "replicate": replicate, "temperature_K": temperature,
                     "stage": "prep", "segment_ns": 2.0, "cumulative_production_ns": 0.0,
                     "seed": SEEDS[replicate], "run_dir": str(prep.relative_to(CAMPAIGN)),
                     "neighbor_skin_A": prep_neighbor_skin,
                     "mpi_tasks": 64 if stability_retry else 128}
                )
                cumulative = 0.0
                for stage, steps, duration_ns, restart in segments:
                    prod = branch / stage
                    write(prod / f"in.{stage}", production_input(restart, temperature, steps, stage))
                    task_sets[stage].append((prod, f"in.{stage}", f"{stage}.log"))
                    cumulative += duration_ns
                    manifest.append(
                        {"system": system_key, "replicate": replicate, "temperature_K": temperature,
                         "stage": stage, "segment_ns": duration_ns, "cumulative_production_ns": cumulative,
                         "seed": SEEDS[replicate], "run_dir": str(prod.relative_to(CAMPAIGN)),
                         "neighbor_skin_A": 4.0, "mpi_tasks": 128}
                    )

    def scheduling_key(task: tuple[Path, str, str]) -> tuple[int, int, int]:
        """Interleave cell sizes so slow large-cell tasks start in every wave."""
        parts = task[0].relative_to(CAMPAIGN).parts
        system_order = {"small": 0, "large": 1}[parts[0]]
        replicate = int(parts[1].split("_")[1])
        temperature = (
            int(parts[3].removeprefix("T_").removesuffix("K"))
            if len(parts) > 3 and parts[2] == "branches" else 450
        )
        return replicate, temperature, system_order

    for stage, tasks in task_sets.items():
        write_tasks(CAMPAIGN / f"{stage}_tasks.tsv", sorted(tasks, key=scheduling_key))
    # Limits include margin over the measured 0.46/0.90 node-hour per ns
    # rates while keeping the requested worst case meaningful for the 700 h cap.
    walltimes = {
        "parent": "02:30:00", "prep": "02:30:00", "prod_2ns": "02:30:00",
        "prod_to5ns": "03:45:00", "prod_to10ns": "06:00:00", "prod_to20ns": "12:00:00",
    }
    for stage, walltime in walltimes.items():
        write(CAMPAIGN / f"{stage}_array.slurm", slurm_script(stage, walltime))

    pd_rows = manifest
    with (CAMPAIGN / "simulation_manifest.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(pd_rows[0]))
        writer.writeheader()
        writer.writerows(pd_rows)

    estimated = {
        "temperatures_K": list(TEMPERATURES),
        "replicates": 3,
        "timestep_fs": 0.5,
        "parent_npt_ns": 2.0,
        "cooling_npt_ns": 1.0,
        "target_npt_equilibration_ns": 1.0,
        "production_cumulative_checkpoints_ns": [2.0, 5.0, 10.0, 20.0],
        "trajectory_stride_ps": 1.0,
        "default_neighbor_skin_A": 2.0,
        "production_neighbor_skin_A": 4.0,
        "default_mpi_tasks_per_node": 128,
        "pppm_stability_retry": {
            "branches": [list(item) for item in sorted(PPPM_STABILITY_RETRY_BRANCHES)],
            "neighbor_skin_A": 4.0,
            "mpi_tasks_per_node": 64,
            "unchanged": ["force field", "PPPM accuracy", "0.5 fs timestep", "temperature path", "trajectory length"],
        },
        "node_hour_stop_cap": 700.0,
        "estimated_node_hours_if_all_stop_at_5ns": 247.0,
        "estimated_node_hours_if_all_run_to_10ns": 410.0,
        "estimated_node_hours_if_all_run_to_20ns": 736.0,
        "policy": "Never submit a stage if completed plus requested worst-case node-hours would exceed 700.",
    }
    write(CAMPAIGN / "campaign_config.json", json.dumps(estimated, indent=2))

    checksums = []
    for path in sorted((CAMPAIGN / "source_data").glob("*")):
        checksums.append({"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    write(CAMPAIGN / "source_data_checksums.json", json.dumps(checksums, indent=2))

    submit = """#!/usr/bin/env bash
set -euo pipefail
if [ "$#" -ne 1 ]; then
  echo "usage: $0 STAGE" >&2
  echo "stages: parent prep prod_2ns prod_to5ns prod_to10ns prod_to20ns" >&2
  exit 2
fi
REPO="m5397"
STAGE="$1"
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
TASK_TABLE="${ROOT_DIR}/${STAGE}_tasks.tsv"
TASK_COUNT=$(( $(wc -l < "${TASK_TABLE}") - 1 ))
test "${TASK_COUNT}" -gt 0
sbatch -A "${REPO}" --array="0-$((TASK_COUNT - 1))%12" \
  --export="ALL,TASK_TABLE=${TASK_TABLE}" "${ROOT_DIR}/${STAGE}_array.slurm"
"""
    write(CAMPAIGN / "submit_stage.sh", submit)
    (CAMPAIGN / "submit_stage.sh").chmod(0o755)
    print(CAMPAIGN)
    print({stage: len(tasks) for stage, tasks in task_sets.items()})


if __name__ == "__main__":
    main()
