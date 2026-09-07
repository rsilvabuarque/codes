# Modifications From Original DMAx

This directory is a standalone DMAx2 package modeled after the original
`atlas-nano/atomate2_dmax` layout, but with the atomate2/jobflow dependency
removed from the core implementation.

## Architectural Changes

Original DMAx organized work as atomate2/jobflow makers and jobs. DMAx2 keeps
the same workflow stages but represents them as plain Python dataclasses and
`WorkflowStep` records:

- structure generation,
- force-field parameterization,
- equilibration input generation,
- DMA production input generation,
- DMA parsing,
- strain/runtime convergence,
- random-seed error analysis,
- glass-transition analysis,
- master-curve construction.

The `dmax2.atomate2_compat` module is the future adapter boundary. It exports a
jobflow-like plan today and can later be replaced with true Makers without
changing the parser or input-generation APIs.

## Scientific Defaults

The original DMAx manuscript and package used oscillatory deformation followed
by sinusoidal fitting of pressure-derived traces. DMAx2 keeps that as a legacy
option, but changes the default method after the PDMS validation runs:

- Default deformation: oscillatory `xy` shear.
- Default thermostat: `fix nvt/sllod` with `compute temp/deform`.
- Default deformation remap: `fix deform ... remap v`.
- Default stress signal: virial-only `sxy_vir_MPa`.
- Default estimator: first-harmonic lock-in fit with offset, linear drift,
  second harmonic, and third harmonic diagnostics.

The reason is practical and scientific. The larger amorphous PDMS system had
enough pressure resolution to show that scalar pressure can be fit, but it is
still a noisy and indirect estimator for DMA. Virial shear stress under SLLOD
gave the clearest first harmonic, smaller boundary-condition ambiguity, and a
more direct route to `G'`, `G''`, and `tan(delta)`.

## Legacy Compatibility

DMAx2 includes explicit legacy modes:

- `legacy_axial_pressure`: axial volume-conserving deformation parsed using
  scalar pressure.
- `axial_nvt_remapx_volcons`: affine axial deformation for solid-like response.
- `axial_sllod_remapv_volcons`: NEMD-style axial deformation.
- `axial_npt_lateral`: axial deformation with lateral barostat relaxation.
- `shear_nvt_remapx`: shear deformation without SLLOD.

The parser can run both `lockin` and `legacy` estimators on the same raw files,
which is the intended DMAx-to-DMAx2 comparison path.

## Force-Field and Structure Generation

The original DMAx stack relied on external structure and force-field tools
through atomate2 jobs. DMAx2 keeps this modular:

- PSP OPLS-AA is a first-class option for the 11-monomer/100-chain PDMS example.
- MoSDeF/Foyer scripts are generated as editable stubs.
- Existing LAMMPS data files can be used directly.
- OPLS 1-4 scaling is written explicitly as
  `special_bonds lj/coul 0.0 0.0 0.5`.

## Convergence Policy

DMAx2 does not assume the lowest strain is best. It recommends strain amplitudes
by balancing signal-to-noise against nonlinear response:

- sufficient first-harmonic SNR,
- acceptable `R^2`,
- small `2omega` and `3omega` content,
- small drift per cycle,
- preference for the validated 4-8 percent strain window when it passes.

After strain selection, DMAx2 now follows the paper's number-of-cycles
convergence step. The selected 10-cycle trajectory is refit using progressively
longer segments containing 1 through 10 cycles. The recommended cycle count is
the first plateau where consecutive `R^2`, storage modulus, and loss modulus
changes fall below the configured tolerances. This keeps the paper's compute
saving idea while using the DMAx2 lock-in estimator and virial shear signal.

The original DMAx paper also included an uncertainty estimate from repeated
dynamic runs with different initial conditions. DMAx2 keeps that stage as
`write-error-analysis`/`analyze-error`: after strain and cycle convergence, the
same equilibrated structure is re-read for each replicate, velocities are
created from independent seeds, and the resulting spread in `G'`, `G''`, and
`tan(delta)` is reported as standard deviation, SEM, and coefficient of
variation. This preserves the paper's random-initial-condition check while
making each replicate an independent job that maps cleanly to future atomate2
fireworks/jobs.

## Glass Transition and Master Curves

DMAx2 includes standalone utilities for:

- paper-style Tg fitting from loss tangent temperature sweeps,
- comparison Tg fitting from density or specific volume,
- WLF or Arrhenius-style frequency shifting,
- optional automated data superposition with the `mastercurves` package,
- master-curve table construction.

The default Tg estimator is now the loss-tangent transition/inflection used in
the DMAx paper. Density/specific-volume Tg is retained as a slower comparison
because it requires separate cooling/volume sampling and is sensitive to cooling
rate. The optional `mastercurves` backend is exposed through
`master_curve.shift_model: mastercurves`; the built-in WLF path remains the
default because it has no extra dependency.
