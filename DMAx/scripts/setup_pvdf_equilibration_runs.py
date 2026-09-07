#!/usr/bin/env python3
"""Create PSP-style PVDF OPLS-AA structures and DMAx2 equilibration inputs.

The generic PSP -> LigParGen OPLS-AA path can be fragile on long PVDF chains in
this shared environment, so this setup uses the PSP-bundled Packmol executable
for amorphous packing and the validated local PVDF OPLS-AA coefficient template
from ``tests/test_PVDF/OPLS/data.pvdf_OPLS`` for parameter writing.
"""

from __future__ import annotations

import json
import math
import os
import random
import shutil
import subprocess
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RUN_ROOT = ROOT / "DMAx2_full_runs"
TEMPLATE = ROOT / "tests" / "test_PVDF" / "OPLS" / "data.pvdf_OPLS"
PACKMOL = ROOT / "PSP" / ".conda" / "psp" / "bin" / "packmol"
AVOGADRO = 6.02214076e23

ATOM_META = {
    1: ("C", -0.18, 12.011),  # terminal CH3 carbon, opls_135
    2: ("C", -0.12, 12.011),  # internal CH2 carbon, opls_136
    3: ("H", 0.06, 1.008),  # alkyl hydrogen, opls_140
    4: ("C", 0.36, 12.011),  # terminal CF3 carbon, opls_961
    5: ("C", 0.24, 12.011),  # internal CF2 carbon, opls_962
    6: ("F", -0.12, 18.998),  # fluorine, opls_965
}

BOND_TYPES = {
    (1, 3): 1,
    (1, 5): 2,
    (2, 3): 3,
    (2, 4): 4,
    (2, 5): 5,
    (4, 6): 6,
    (5, 6): 7,
}

ANGLE_TYPES = {
    (1, (3, 3)): 1,
    (1, (3, 5)): 2,
    (2, (3, 3)): 3,
    (2, (3, 4)): 4,
    (2, (3, 5)): 5,
    (2, (4, 5)): 6,
    (2, (5, 5)): 7,
    (4, (2, 6)): 8,
    (4, (6, 6)): 9,
    (5, (1, 2)): 10,
    (5, (1, 6)): 11,
    (5, (2, 2)): 12,
    (5, (2, 6)): 13,
    (5, (6, 6)): 14,
}

DIHEDRAL_TYPES = {
    (3, 1, 5, 2): 1,
    (3, 1, 5, 6): 2,
    (3, 2, 4, 6): 3,
    (5, 2, 4, 6): 4,
    (3, 2, 5, 1): 5,
    (3, 2, 5, 2): 6,
    (3, 2, 5, 6): 7,
    (4, 2, 5, 2): 8,
    (4, 2, 5, 6): 9,
    (5, 2, 5, 1): 10,
    (5, 2, 5, 2): 11,
    (5, 2, 5, 6): 12,
}
DIHEDRAL_TYPES.update({tuple(reversed(k)): v for k, v in list(DIHEDRAL_TYPES.items())})


def v_add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def v_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def v_mul(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def v_dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def v_cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def v_norm(a):
    return math.sqrt(v_dot(a, a))


def v_unit(a):
    n = v_norm(a)
    if n < 1.0e-12:
        return (1.0, 0.0, 0.0)
    return (a[0] / n, a[1] / n, a[2] / n)


def random_unit(rng: random.Random):
    z = rng.uniform(-1.0, 1.0)
    phi = rng.uniform(0.0, 2.0 * math.pi)
    r = math.sqrt(max(0.0, 1.0 - z * z))
    return (r * math.cos(phi), r * math.sin(phi), z)


def molar_mass_pvdf(monomers: int) -> float:
    return 2 * monomers * ATOM_META[1][2] + (2 * monomers + 1) * ATOM_META[3][2] + (
        2 * monomers + 1
    ) * ATOM_META[6][2]


def box_length_angstrom(monomers: int, chains: int, density_g_cm3: float) -> float:
    mass_g = chains * molar_mass_pvdf(monomers) / AVOGADRO
    volume_cm3 = mass_g / density_g_cm3
    return (volume_cm3 * 1.0e24) ** (1.0 / 3.0)


def compact_backbone(n_carbons: int, max_span: float, seed: int) -> list[tuple[float, float, float]]:
    rng = random.Random(seed)
    step = 1.529
    radius = max(8.0, 0.43 * max_span)
    min_sep = 1.03
    for attempt in range(400):
        pos = [(0.0, 0.0, 0.0)]
        direction = random_unit(rng)
        ok = True
        for _ in range(1, n_carbons):
            accepted = False
            for _trial in range(600):
                center = v_mul(v_unit(v_mul(pos[-1], -1.0)), min(1.0, v_norm(pos[-1]) / radius))
                trial_dir = v_unit(
                    v_add(
                        v_add(v_mul(direction, 0.28), v_mul(random_unit(rng), 0.78)),
                        v_mul(center, 0.65),
                    )
                )
                candidate = v_add(pos[-1], v_mul(trial_dir, step))
                if v_norm(candidate) > radius * 1.08:
                    continue
                if any(v_norm(v_sub(candidate, old)) < min_sep for old in pos[:-3]):
                    continue
                pos.append(candidate)
                direction = trial_dir
                accepted = True
                break
            if not accepted:
                ok = False
                break
        if not ok:
            continue
        mins = [min(p[i] for p in pos) for i in range(3)]
        maxs = [max(p[i] for p in pos) for i in range(3)]
        span = max(maxs[i] - mins[i] for i in range(3))
        if span <= max_span:
            center = tuple((mins[i] + maxs[i]) / 2.0 for i in range(3))
            return [v_sub(p, center) for p in pos]
    raise RuntimeError(f"Could not generate compact {n_carbons}-carbon PVDF backbone under {max_span:.2f} A.")


def perpendicular_frame(tangent):
    t = v_unit(tangent)
    ref = (0.0, 0.0, 1.0) if abs(t[2]) < 0.85 else (0.0, 1.0, 0.0)
    n1 = v_unit(v_cross(t, ref))
    n2 = v_unit(v_cross(t, n1))
    return t, n1, n2


def chain_atoms(monomers: int, box_length: float, seed: int):
    carbons = compact_backbone(2 * monomers, max_span=box_length - 5.0, seed=seed)
    atoms: list[dict] = []
    carbon_ids: list[int] = []
    substituents: dict[int, list[int]] = defaultdict(list)
    atom_id = 0
    for idx, cpos in enumerate(carbons):
        is_ch = idx % 2 == 0
        atom_type = 1 if idx == 0 else (4 if idx == 2 * monomers - 1 else (2 if is_ch else 5))
        atom_id += 1
        carbon_id = atom_id
        carbon_ids.append(carbon_id)
        atoms.append({"id": atom_id, "type": atom_type, "coord": cpos})
        if idx == 0:
            tangent = v_sub(carbons[1], carbons[0])
        elif idx == len(carbons) - 1:
            tangent = v_sub(carbons[-1], carbons[-2])
        else:
            tangent = v_sub(carbons[idx + 1], carbons[idx - 1])
        t, n1, n2 = perpendicular_frame(tangent)
        if atom_type in (1, 2):
            sub_type = 3
            distance = 1.09
            count = 3 if atom_type == 1 else 2
        else:
            sub_type = 6
            distance = 1.332
            count = 3 if atom_type == 4 else 2
        dirs = [v_unit(v_add(v_mul(n1, 0.82), v_mul(n2, 0.57))), v_unit(v_add(v_mul(n1, 0.82), v_mul(n2, -0.57)))]
        if count == 3:
            axial = v_mul(t, -1.0 if idx == 0 else 1.0)
            dirs.append(v_unit(v_add(v_mul(axial, 0.86), v_mul(n1, -0.35))))
        for direction in dirs:
            atom_id += 1
            substituents[carbon_id].append(atom_id)
            atoms.append({"id": atom_id, "type": sub_type, "coord": v_add(cpos, v_mul(direction, distance))})
    return atoms, carbon_ids, substituents


def build_topology(atoms, carbon_ids, substituents):
    atom_type = {a["id"]: a["type"] for a in atoms}
    bonds: list[tuple[int, int, int, int]] = []
    bond_id = 0
    for a, b in zip(carbon_ids[:-1], carbon_ids[1:]):
        bond_id += 1
        bonds.append((bond_id, BOND_TYPES[tuple(sorted((atom_type[a], atom_type[b])))], a, b))
    for carbon_id, subs in substituents.items():
        for sub_id in subs:
            bond_id += 1
            bonds.append((bond_id, BOND_TYPES[tuple(sorted((atom_type[carbon_id], atom_type[sub_id])))], carbon_id, sub_id))

    neighbors: dict[int, list[int]] = defaultdict(list)
    for _, _, a, b in bonds:
        neighbors[a].append(b)
        neighbors[b].append(a)

    angles: list[tuple[int, int, int, int, int]] = []
    angle_id = 0
    for center in sorted(neighbors):
        neigh = sorted(neighbors[center])
        for i in range(len(neigh)):
            for j in range(i + 1, len(neigh)):
                a, c = neigh[i], neigh[j]
                key = (atom_type[center], tuple(sorted((atom_type[a], atom_type[c]))))
                if key not in ANGLE_TYPES:
                    raise KeyError(f"No PVDF angle type for {atom_type[a]}-{atom_type[center]}-{atom_type[c]}")
                angle_id += 1
                angles.append((angle_id, ANGLE_TYPES[key], a, center, c))

    dihedrals: list[tuple[int, int, int, int, int, int]] = []
    dih_id = 0
    for _, _, b, c in bonds:
        if atom_type[b] not in (1, 2, 4, 5) or atom_type[c] not in (1, 2, 4, 5):
            continue
        for a in sorted(n for n in neighbors[b] if n != c):
            for d in sorted(n for n in neighbors[c] if n != b):
                key = (atom_type[a], atom_type[b], atom_type[c], atom_type[d])
                if key not in DIHEDRAL_TYPES:
                    raise KeyError(f"No PVDF dihedral type for {key}")
                dih_id += 1
                dihedrals.append((dih_id, DIHEDRAL_TYPES[key], a, b, c, d))
    return bonds, angles, dihedrals


def coefficient_text() -> str:
    lines = TEMPLATE.read_text().splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip() == "Masses")
    end = next(i for i, line in enumerate(lines) if line.startswith("Atoms "))
    return "\n".join(lines[start:end]).strip()


def write_chain_pdb(path: Path, atoms: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for atom in atoms:
        element = ATOM_META[atom["type"]][0]
        x, y, z = atom["coord"]
        lines.append(
            f"ATOM  {atom['id']:5d} {element:<4s} PVF A   1    "
            f"{x:8.3f}{y:8.3f}{z:8.3f}  1.00  0.00          {element:>2s}"
        )
    lines.append("END")
    path.write_text("\n".join(lines) + "\n")


def run_packmol(chain_pdb: Path, output_pdb: Path, chains: int, box_length: float, tolerance: float, seed: int) -> tuple[bool, str]:
    output_pdb.parent.mkdir(parents=True, exist_ok=True)
    inp = output_pdb.parent / "packmol.inp"
    out = output_pdb.parent / "packmol.out"
    inp.write_text(
        "\n".join(
            [
                f"tolerance {tolerance:.3f}",
                "filetype pdb",
                f"output {output_pdb}",
                f"seed {seed}",
                "",
                f"structure {chain_pdb}",
                f"  number {chains}",
                f"  inside box 0.0 0.0 0.0 {box_length:.6f} {box_length:.6f} {box_length:.6f}",
                "end structure",
                "",
            ]
        )
    )
    with inp.open("rb") as stdin, out.open("wb") as stdout:
        proc = subprocess.run([str(PACKMOL)], stdin=stdin, stdout=stdout, stderr=subprocess.STDOUT, timeout=600)
    text = out.read_text(errors="replace")
    return proc.returncode == 0 and output_pdb.exists(), text


def packed_coordinates(path: Path, expected_atoms: int) -> list[tuple[float, float, float]]:
    coords = []
    for line in path.read_text().splitlines():
        if line.startswith(("ATOM", "HETATM")):
            coords.append((float(line[30:38]), float(line[38:46]), float(line[46:54])))
    if len(coords) != expected_atoms:
        raise RuntimeError(f"Packmol wrote {len(coords)} atoms; expected {expected_atoms}.")
    return coords


def write_lammps_data(path: Path, name: str, monomers: int, chains: int, box_length: float, coords: list[tuple[float, float, float]]) -> dict:
    chain_template, carbon_ids, substituents = chain_atoms(monomers, box_length, seed=91181 + monomers)
    bonds_one, angles_one, dihedrals_one = build_topology(chain_template, carbon_ids, substituents)
    atoms_per_chain = len(chain_template)
    bonds_per_chain = len(bonds_one)
    angles_per_chain = len(angles_one)
    dihedrals_per_chain = len(dihedrals_one)

    atom_lines = []
    bond_lines = []
    angle_lines = []
    dihedral_lines = []
    atom_id_offset = 0
    bond_id = angle_id = dihedral_id = 0
    for mol in range(1, chains + 1):
        mol_coords = coords[(mol - 1) * atoms_per_chain : mol * atoms_per_chain]
        for local, atom in enumerate(chain_template, start=1):
            gid = atom_id_offset + local
            x, y, z = mol_coords[local - 1]
            q = ATOM_META[atom["type"]][1]
            atom_lines.append(f"{gid:8d} {mol:6d} {atom['type']:4d} {q: .8f} {x:14.6f} {y:14.6f} {z:14.6f}")
        for _, typ, a, b in bonds_one:
            bond_id += 1
            bond_lines.append(f"{bond_id:8d} {typ:4d} {atom_id_offset + a:8d} {atom_id_offset + b:8d}")
        for _, typ, a, b, c in angles_one:
            angle_id += 1
            angle_lines.append(f"{angle_id:8d} {typ:4d} {atom_id_offset + a:8d} {atom_id_offset + b:8d} {atom_id_offset + c:8d}")
        for _, typ, a, b, c, d in dihedrals_one:
            dihedral_id += 1
            dihedral_lines.append(
                f"{dihedral_id:8d} {typ:4d} {atom_id_offset + a:8d} {atom_id_offset + b:8d} {atom_id_offset + c:8d} {atom_id_offset + d:8d}"
            )
        atom_id_offset += atoms_per_chain

    total_atoms = atoms_per_chain * chains
    text = [
        f"{name} PSP/Packmol PVDF OPLS-AA data generated by DMAx2",
        "",
        f"{total_atoms} atoms",
        f"{bonds_per_chain * chains} bonds",
        f"{angles_per_chain * chains} angles",
        f"{dihedrals_per_chain * chains} dihedrals",
        "0 impropers",
        "",
        "6 atom types",
        "7 bond types",
        "14 angle types",
        "12 dihedral types",
        "",
        f"0.000000 {box_length:.6f} xlo xhi",
        f"0.000000 {box_length:.6f} ylo yhi",
        f"0.000000 {box_length:.6f} zlo zhi",
        "",
        coefficient_text(),
        "",
        "Atoms #full",
        "",
        *atom_lines,
        "",
        "Bonds",
        "",
        *bond_lines,
        "",
        "Angles",
        "",
        *angle_lines,
        "",
        "Dihedrals",
        "",
        *dihedral_lines,
        "",
    ]
    path.write_text("\n".join(text))
    return {
        "atoms": total_atoms,
        "bonds": bonds_per_chain * chains,
        "angles": angles_per_chain * chains,
        "dihedrals": dihedrals_per_chain * chains,
        "atoms_per_chain": atoms_per_chain,
        "box_length_A": box_length,
    }


def generate_pvdf_structure(workdir: Path, name: str, monomers: int, chains: int, density: float) -> dict:
    workdir.mkdir(parents=True, exist_ok=True)
    if not PACKMOL.exists():
        raise FileNotFoundError(f"Packmol not found at {PACKMOL}")

    attempts = [
        (density, 2.0),
        (density * 0.92, 2.0),
        (density * 0.86, 1.8),
        (density * 0.78, 1.7),
    ]
    last_output = ""
    for idx, (rho, tol) in enumerate(attempts, start=1):
        box = box_length_angstrom(monomers, chains, rho)
        atoms, _, _ = chain_atoms(monomers, box, seed=7000 + monomers * 13 + chains + idx)
        chain_pdb = workdir / "molecules" / f"PVDF_N{monomers}_C1.pdb"
        write_chain_pdb(chain_pdb, atoms)
        packed = workdir / "packmol" / "packmol.pdb"
        ok, output = run_packmol(chain_pdb, packed, chains, box, tol, seed=88421 + idx)
        last_output = output
        if not ok:
            continue
        coords = packed_coordinates(packed, len(atoms) * chains)
        data_path = workdir / f"data.{name}.psp_oplsaa"
        stats = write_lammps_data(data_path, name, monomers, chains, box, coords)
        summary = {
            "name": name,
            "monomers_per_chain": monomers,
            "chains": chains,
            "requested_density_g_cm3": density,
            "packed_density_g_cm3": rho,
            "packmol_tolerance_A": tol,
            "psp_packmol_exec": str(PACKMOL),
            "chain_pdb": str(chain_pdb),
            "packed_pdb": str(packed),
            "lammps_data": str(data_path),
            "oplsaa_template": str(TEMPLATE),
            **stats,
        }
        (workdir / "psp_generation_summary.json").write_text(json.dumps(summary, indent=2))
        return summary

    (workdir / "packmol" / "last_failed_packmol.out").write_text(last_output)
    raise RuntimeError(f"Packmol failed for {name}; see {workdir / 'packmol' / 'last_failed_packmol.out'}")


def write_text(path: Path, text: str, executable: bool = False) -> None:
    path.write_text(text)
    if executable:
        path.chmod(path.stat().st_mode | 0o111)


def write_equil_config(path: Path, name: str, monomers: int, chains: int) -> None:
    write_text(
        path,
        f"""project_name: {name}_step03_equilibration
polymer:
  name: {name}
  smiles: "C(C(F)(F)[*])[*]"
  monomers_per_chain: {monomers}
  chains: {chains}
  conformers: 1
  cyclic: false
  initial_density_g_cm3: 1.20
  structure_method: psp
forcefield:
  provider: psp_packmol_template_oplsaa
  forcefield: oplsaa
  neutralize: true
  pair_style: "lj/cut/coul/long 10.0"
  bond_style: harmonic
  angle_style: harmonic
  dihedral_style: opls
  improper_style: none
  kspace_style: "pppm 1.0e-5"
  pair_modify: "mix geometric"
  special_bonds: "lj/coul 0.0 0.0 0.5"
equilibration:
  data_file: data.{name}.psp_oplsaa
  output_directory: {name}_dmax2_equil
  temperature_k: 300.0
  pressure_atm: 1.0
  timestep_fs: 0.5
  tdamp_fs: 100.0
  pdamp_short_fs: 10000.0
  pdamp_long_fs: 50000.0
  minimize_steps: 5000
  minimize_evaluations: 20000
  heat_steps: 80000
  target_npt_steps: 200000
  anneal_temperature_k: 400.0
  anneal_steps: 300000
  cool_steps: 300000
  relax_npt_steps: 1000000
  final_nvt_steps: 200000
  trace_every: 2000
  dump_every: 20000
  restart_every: 200000
""",
    )


def write_step_readmes(root: Path, name: str, monomers: int, chains: int) -> None:
    write_text(
        root / "01_psp_amorphous_builder" / "README.md",
        f"""# Step 01: PSP/Packmol PVDF OPLS-AA Structure

This directory contains the generated amorphous PVDF structure for `{name}`:

- monomers per chain: `{monomers}`
- chains: `{chains}`
- repeat SMILES: `C(C(F)(F)[*])[*]`
- finite-chain chemistry: `CH3-[CH2-CF2]n-CF3`

The packing uses the PSP-bundled Packmol executable and the LAMMPS data file uses
the local validated PVDF OPLS-AA coefficient template from
`tests/test_PVDF/OPLS/data.pvdf_OPLS`.

Primary outputs:

- `data.{name}.psp_oplsaa`
- `molecules/PVDF_N{monomers}_C1.pdb`
- `packmol/packmol.pdb`
- `psp_generation_summary.json`
""",
    )
    write_text(
        root / "03_lammps_equilibration" / "README.md",
        f"""# Step 03: LAMMPS Equilibration

This directory equilibrates the PSP/Packmol-generated OPLS-AA `{name}` PVDF structure.

The input was generated with DMAx2:

```bash
dmax2 write-equilibration equilibration_config.yaml \\
  --workdir . \\
  --data-file data.{name}.psp_oplsaa \\
  --output-directory {name}_dmax2_equil \\
  --filename in.{name}_dmax2_equil
```

Run locally from this directory:

```bash
./run_equilibration.sh
```

or on Perlmutter CPU nodes:

```bash
sbatch slurm_equilibration.sh
```

Primary final outputs after LAMMPS completes:

- `{name}_dmax2_equil/{name}.equil_trace.dat`
- `{name}_dmax2_equil/{name}.dmax2.equilibrated.data`
- `{name}.dmax2.equilibrated.data`
""",
    )


def setup_case(case: dict) -> dict:
    name = case["name"]
    root = RUN_ROOT / f"{name}_20260516"
    step01 = root / "01_psp_amorphous_builder"
    step03 = root / "03_lammps_equilibration"
    step01.mkdir(parents=True, exist_ok=True)
    step03.mkdir(parents=True, exist_ok=True)

    gen_summary = generate_pvdf_structure(step01, name, case["monomers"], case["chains"], case["density"])
    data_src = step01 / f"data.{name}.psp_oplsaa"
    data_dst = step03 / data_src.name
    shutil.copy2(data_src, data_dst)

    write_equil_config(step03 / "equilibration_config.yaml", name, case["monomers"], case["chains"])
    subprocess.run(
        [
            "dmax2",
            "write-equilibration",
            "equilibration_config.yaml",
            "--workdir",
            ".",
            "--data-file",
            data_dst.name,
            "--output-directory",
            f"{name}_dmax2_equil",
            "--filename",
            f"in.{name}_dmax2_equil",
        ],
        cwd=step03,
        check=True,
    )
    write_text(
        step03 / "run_equilibration.sh",
        f"""#!/usr/bin/env bash
set -euo pipefail

LMP_BIN="${{LMP_BIN:-lmp}}"
INPUT="${{INPUT:-in.{name}_dmax2_equil}}"
LOG="${{LOG:-{name}.dmax2_equil.driver.log}}"

"${{LMP_BIN}}" -in "${{INPUT}}" -log "${{LOG}}"
""",
        executable=True,
    )
    short_job = name.lower().replace("pvdf_", "pvdf")[:14]
    write_text(
        step03 / "slurm_equilibration.sh",
        f"""#!/usr/bin/env bash
#SBATCH -J {short_job}_eq
#SBATCH -A m4600
#SBATCH -C cpu
#SBATCH -q regular
#SBATCH -t 06:00:00
#SBATCH -N 1
#SBATCH --ntasks-per-node=128

set -euo pipefail

cd "${{SLURM_SUBMIT_DIR}}"

INPUT="${{INPUT:-in.{name}_dmax2_equil}}"
LOG="${{LOG:-{name}.dmax2_equil.driver.log}}"
IMAGE="${{IMAGE:-docker:nersc/lammps_lite:25.04}}"

srun -N 1 --ntasks-per-node=128 -c 2 --cpu-bind=cores --module=mpich \\
  shifter --image "${{IMAGE}}" lmp -in "${{INPUT}}" -log "${{LOG}}"
""",
        executable=True,
    )
    write_step_readmes(root, name, case["monomers"], case["chains"])
    return {"root": str(root), "step01": str(step01), "step03": str(step03), "generation": gen_summary}


def main() -> int:
    cases = [
        {"name": "PVDF_100x10", "monomers": 100, "chains": 10, "density": 1.20},
        {"name": "PVDF_10x100", "monomers": 10, "chains": 100, "density": 1.20},
    ]
    results = [setup_case(case) for case in cases]
    out = RUN_ROOT / "PVDF_workflow_setup_20260516_summary.json"
    out.write_text(json.dumps(results, indent=2))
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
