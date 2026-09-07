# Dynamic Mechanical Data: DMAx2 vs Original DMAx

This note summarizes the main computational and physics changes in how DMAx2
computes dynamic mechanical data relative to the original DMAx workflow. The
focus is the production NEMD calculation and the extraction of storage modulus,
loss modulus, and loss tangent.

## Short Summary

The original DMAx workflow primarily treated dynamic mechanical response as an
axial deformation problem and extracted moduli from sinusoidal fits to scalar
pressure-like signals. DMAx2 keeps that path as a legacy option, but its default
workflow now uses oscillatory shear deformation, SLLOD-compatible streaming
dynamics, virial shear stress, and a lock-in style first-harmonic estimator with
explicit diagnostics for drift, noise, and nonlinear harmonics.

In practical terms, DMAx2 treats the dynamic mechanical calculation more like a
controlled rheology measurement: impose a known small-amplitude shear strain,
measure the conjugate shear stress, and quantify the in-phase and out-of-phase
first-harmonic response.

## Original DMAx Dynamic Mechanical Calculation

The original DMAx strategy can be summarized as:

- Apply a periodic deformation to the simulation cell.
- Track pressure-derived response signals during the oscillatory production.
- Fit a sinusoid to the pressure response.
- Infer the elastic and dissipative response from the fitted amplitude and
  phase relative to the imposed deformation.
- Repeat over strain size, runtime/cycle count, temperature, and frequency as
  needed.

This is retained in DMAx2 through the `legacy_axial_pressure` mode and the
`legacy` parser. Keeping this path matters because it provides direct continuity
with previous DMAx datasets and the original paper figures.

## DMAx2 Default Dynamic Mechanical Calculation

DMAx2 changes the default production and parsing pathway:

- Default deformation: oscillatory `xy` shear.
- Default LAMMPS mode: `fix deform ... xy wiggle ... remap v`.
- Default thermostat: `fix nvt/sllod` with `compute temp/deform`.
- Default response signal: virial shear stress, `sxy_vir_MPa`.
- Default parser: lock-in first-harmonic estimator.
- Default modulus interpretation: shear storage modulus `G'`, shear loss
  modulus `G''`, and `tan(delta) = G'' / G'`.

The legacy axial pressure pathway is still available, but it is no longer the
preferred production signal for DMAx2.

## Physics Differences

### Conjugate Stress-Strain Pair

Original DMAx commonly used an axial or volumetric deformation and a
pressure-like scalar response. That can work, but scalar pressure mixes
hydrostatic, deviatoric, bonded, nonbonded, and thermal contributions. It is
also sensitive to barostat choices, finite-size pressure noise, and how the
deformation couples to the box.

DMAx2 defaults to shear strain and shear stress. This is a cleaner conjugate
pair:

- imposed quantity: shear strain, gamma(t);
- measured quantity: shear stress, sigma_xy(t);
- modulus: sigma_xy(t) / gamma(t).

This makes the extracted quantity closer to a direct shear DMA/rheology
measurement.

### SLLOD and Streaming Velocity

For shear deformation, DMAx2 uses SLLOD-compatible dynamics by default. The
thermostat acts on the thermal velocity after subtracting the streaming velocity
associated with the deformation. This is important because otherwise the
thermostat can partially remove or distort the imposed flow field.

The original pressure-fit workflow did not require the same shear-flow
temperature treatment because it was not framed as a SLLOD shear rheology
calculation.

### Virial Stress Instead of Total Pressure by Default

DMAx2 uses virial shear stress as the default signal. The total pressure tensor
includes kinetic contributions, which can add temperature-noise sensitivity to a
high-frequency DMA signal. The virial stress is closer to the configurational
mechanical response of the polymer network at the imposed oscillatory strain.

DMAx2 still writes both total and virial stress signals so this choice can be
audited.

### Shear Modulus vs Axial/Bulk-Like Response

The original scalar pressure route can behave more like a bulk or constrained
axial response depending on the deformation mode and lateral box handling.
DMAx2's default output is a shear modulus. This means DMAx2 values should not be
compared one-to-one with a legacy pressure-derived modulus unless the deformation
geometry and stress definition are made equivalent.

The legacy modes remain available precisely to make this comparison possible.

## Computational Differences

### Independent Production Branches

DMAx2 writes independent LAMMPS inputs for convergence, temperature sweeps,
frequency sweeps, and random-seed replicates. Each branch re-reads the same
equilibrated data file before production. This avoids hidden history effects
where one deformation branch could inherit residual deformation, velocities, or
cell state from a previous branch.

This also maps naturally to a future atomate2/jobflow implementation: every
strain, temperature, frequency, or seed can be an independent job.

### Lock-In Parser

The original parser fits a simple sinusoid to the response signal. DMAx2 keeps
that as the `legacy` parser, but the default parser is a lock-in-like harmonic
fit:

- constant offset;
- optional linear drift term;
- first harmonic at the imposed frequency;
- second harmonic diagnostic;
- third harmonic diagnostic.

The first-harmonic sine coefficient gives the in-phase response, and the cosine
coefficient gives the quadrature response. Dividing by strain amplitude gives
the storage and loss moduli.

### Diagnostics Are First-Class Outputs

DMAx2 writes fit diagnostics directly into `dma_summary.csv`:

- `r2`;
- first-harmonic signal-to-noise ratio;
- `2omega / 1omega`;
- `3omega / 1omega`;
- drift fraction per cycle;
- parser status flags.

The original workflow focused more directly on fitted modulus values and visual
fit quality. DMAx2 uses these diagnostics to distinguish true linear viscoelastic
response from noisy, drifting, or nonlinear traces.

### Strain Convergence

Original DMAx strain convergence mainly checked whether the modulus appeared
stable with strain and whether the sinusoidal fit behaved reasonably.

DMAx2 keeps modulus stability in mind, but it also explicitly penalizes:

- weak first-harmonic signal;
- large higher-harmonic content;
- drift over the trajectory;
- parser disagreement;
- strain values outside the preferred validated window.

This is why DMAx2 can choose a larger strain than the smallest tested strain:
the goal is the smallest signal that remains clean, not simply the smallest
deformation.

### Cycle-Count Convergence

DMAx2 now includes the paper-style cycle-count convergence stage. It does not
require a new simulation. Instead, it re-parses the full selected-strain
trajectory using increasing numbers of retained cycles and chooses the shortest
cycle count that reproduces the full retained-trajectory result within the
configured tolerance.

The recommended production length is then used in later stages to reduce
compute cost.

### Random-Seed Error Analysis

DMAx2 adds an explicit error-analysis stage between cycle convergence and
temperature/frequency sweeps. It runs replicate simulations from the same
equilibrated structure but with different velocity seeds, using the converged
strain and cycle count.

The output reports the mean, standard deviation, SEM, and coefficient of
variation for:

- storage modulus;
- loss modulus;
- loss tangent.

This preserves the original DMAx paper's random-initial-condition uncertainty
idea while keeping each replicate independent and scheduler-friendly.

### Raw Trace Metadata

DMAx2 raw filenames encode the relevant production metadata:

- mode;
- strain;
- frequency, when needed;
- temperature, when needed;
- replicate index, when needed;
- velocity seed, when needed.

The parser preserves this metadata in the output tables, which makes downstream
glass-transition and master-curve analyses easier to audit.

## Glass Transition Consequences

The original DMAx paper used changes in loss tangent over temperature as a fast
dynamic Tg estimator. DMAx2 implements that method, but also keeps slower
density/specific-volume inflection methods as a comparison.

The distinction matters:

- density Tg probes a structural/thermodynamic transition under a cooling or
  temperature-equilibration protocol;
- loss-tangent Tg probes a frequency-dependent dynamic mechanical feature;
- at 25 GHz, the dynamic feature may not coincide exactly with low-frequency or
  DSC experimental Tg.

DMAx2 therefore reports the loss-tangent estimate together with parser
diagnostics and, when available, density-based comparison data.

## Master-Curve Consequences

DMAx2 writes frequency and temperature as explicit independent production axes.
The master-curve analysis can then use:

- built-in WLF-style shifts;
- free horizontal TTS shifts;
- Arrhenius-style summaries of those shifts;
- the optional `mastercurves` package backend.

This is more modular than the original path and makes it easier to compare
mechanistic assumptions about the shift factors.

## What Is Preserved From Original DMAx

DMAx2 intentionally preserves:

- oscillatory deformation as the core NEMD idea;
- sinusoidal response fitting as a legacy parser;
- axial pressure-based production as a legacy mode;
- strain-size convergence;
- cycle-count convergence;
- random-initial-condition error analysis;
- loss-tangent Tg analysis;
- temperature/frequency sweeps for master curves.

The difference is that the default DMAx2 route is more diagnostic, more
parallelizable, and more directly tied to a conjugate shear stress-strain pair.

## Practical Interpretation

For new DMAx2 studies, the recommended default dynamic mechanical value is:

```text
G' and G'' from the lock-in fit of virial shear stress under oscillatory SLLOD shear.
```

For comparison to original DMAx data, report the legacy axial-pressure result
side-by-side. If the two methods disagree, the difference should be interpreted
as a difference in deformation geometry, stress definition, and parser
robustness rather than only as numerical noise.
