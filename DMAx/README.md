# DMAx

DMAx is an atomistic molecular-dynamics workflow for high-frequency dynamic
mechanical response. It creates LAMMPS inputs, parses tensor-resolved
first-harmonic stress responses, evaluates convergence and replicate
uncertainty, and produces auditable CSV summaries and plots.

This branch, `paper-r2-reproducibility-2026-09`, is the reproducibility record
for the second revision of the DMAx PVDF manuscript. It retains the original
legacy package in `DMAx/` and adds a concise, portable implementation in
`src/dmax2/`. The latter is the recommended entry point for new work.

## Start here

1. Read [the workflow overview](docs/WORKFLOW_OVERVIEW.md).
2. Install the R2 workflow and run a synthetic smoke test:

   ```bash
   cd DMAx
   python -m pip install -e '.[yaml,test]'
   dmax2 run examples/pdms_11mon_100chain.yaml --workdir /tmp/dmax --dry-run --synthetic
   pytest -q tests/test_master_curve_peak_censoring.py tests/test_tension_strain_writer.py
   ```

3. For the paper and reviewer record, begin at [paper/README.md](paper/README.md).
4. For a language-model-readable review path, use
   [paper/LLM_READING_ORDER.md](paper/LLM_READING_ORDER.md).

## Workflow at a glance

1. Create or import an amorphous polymer LAMMPS data file.
2. Generate staged equilibration input with `dmax2 write-equilibration`.
3. Generate strain-convergence branches with `dmax2 write-strain-convergence`
   or `dmax2 write-tension-strain-convergence`.
4. Parse oscillatory traces and evaluate first-harmonic, drift, residual, and
   higher-harmonic diagnostics.
5. Select cycle count; generate velocity-seed replicate inputs and quantify
   uncertainty.
6. Generate temperature/frequency sweeps; classify loss maxima as interior,
   lower-edge, upper-edge, or failed QC before any fit.
7. Compare native-frequency constrained-longitudinal observables with matching
   longitudinal acoustic data. Treat experiment-anchored WLF calculations as
   sensitivity checks, not blind glass-transition predictions.

The fixed-lateral axial observable is the constrained longitudinal modulus
`M* = sigma_zz*/epsilon_zz`, not Young's modulus. The final R2 manuscript
excludes edge-censored maxima from alpha-peak fitting and does not report a
VFT-derived glass-transition temperature.

## Repository layout

| Path | Contents |
| --- | --- |
| `DMAx/` | Original legacy DMAx package retained for continuity. |
| `src/dmax2/` | Recommended Python package, analysis routines, and LAMMPS input writers. |
| `examples/` | Minimal runnable configuration and script. |
| `docs/` | Workflow and interpretation notes. |
| `tests/` | Synthetic workflow and peak-censoring tests. |
| `paper/` | ChatGPT-readable paper history, submission files, source data, manifests, and scripts. |

## Paper record and data scope

The branch contains the original-submission materials available in the project,
the first revision, the second-review request, and the final R2 clean/marked
manuscript, SI, response, and cover letter. DOCX and PDF materials have paired
Markdown text companions to make them directly searchable and interpretable by
ChatGPT and other language models.

Raw MD trajectories are intentionally not versioned because they are
multi-gigabyte assets. Committed LAMMPS inputs, reduced traceable CSV tables,
analysis scripts, checksums, software versions, and simulation manifests allow
the reported workflow and static analyses to be audited.

The final manuscript claims a reproducible native high-frequency,
tensor-resolved mechanical workflow. It does **not** claim superior conventional
`Tg` prediction accuracy. See
[paper/03_second_revision_final/README.md](paper/03_second_revision_final/README.md)
for the final response logic and the response-only M1(b) feasibility record.
