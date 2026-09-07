# Paper reproducibility map

The final resubmission is reconstructed from the committed files under
`paper/`. The map below separates manuscript claims from exploratory work.

| Question | Primary committed evidence |
| --- | --- |
| What was submitted? | `paper/03_second_revision_final/` |
| What did the reviewer request? | `paper/02_second_revision_request/` |
| What was submitted previously? | `paper/01_first_revision/` |
| What data underlie the revision figures and tables? | `paper/reproducibility/source_tables/` |
| How were the figures/documents built? | `paper/reproducibility/analysis/` |
| Which LAMMPS inputs/manifests were used? | `paper/reproducibility/simulation_inputs/` and `paper/reproducibility/manifests/` |

## Reproduce the workflow

From the repository root:

```bash
python -m pip install -e '.[yaml]'
pytest -q tests/test_master_curve_peak_censoring.py tests/test_tension_strain_writer.py
dmax2 run examples/pdms_11mon_100chain.yaml --workdir ./dmax_run --dry-run --synthetic
```

This runs the portable package's input-generation and analysis path. The
committed LAMMPS inputs, source tables, manifests, and analysis scripts under
`paper/reproducibility/` preserve the exact R2 provenance. Those archival
scripts were developed in the original NERSC project layout and may retain
project-path defaults; they are not presented as a standalone document-build
tool. Read `paper/reproducibility/README.md` before adapting them to another
environment. No raw molecular-dynamics trajectories are included because of
their size; the traceable reduced tables used for the submitted figures and
reported values are included.

## Final interpretation rules

- The fixed-lateral axial quantity is constrained longitudinal `M*`, not `E*`.
- A sampled loss maximum at a frequency-grid boundary is censored and is not a
  resolved alpha peak.
- WLF calculations anchored to experimental `Tg` are sensitivity calculations.
- The exploratory all-atom VFT campaign did not pass its prespecified
  acceptance criteria and is not used for a manuscript `Tg` result. Its
  response-only feasibility table is in the final reviewer response.
