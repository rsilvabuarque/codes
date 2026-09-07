# DMAx2 Workflow Overview

1. Generate or import an amorphous polymer structure.
2. Parameterize with PSP OPLS-AA, MoSDeF/Foyer, LigParGen-derived data, or an
   existing LAMMPS data file.
3. Equilibrate with minimization, NVT heating, high-temperature NPT annealing,
   NPT cooling, target-temperature NPT relaxation, and final NVT.
4. Run DMA production branches:
   - recommended shear SLLOD,
   - shear NVT sensitivity,
   - axial NVT/SLLOD/lateral-NPT sensitivities,
   - legacy scalar-pressure axial mode.
5. Parse all raw traces with lock-in and legacy estimators.
6. Select strain/runtime settings using SNR, harmonic content, drift, and
   parser stability.
7. Refit the strain-selected 10-cycle trajectory using 1..10 cycle windows and
   keep the first plateau that preserves fit quality.
8. Repeat the converged DMA production with several random velocity seeds to
   estimate random-initial-condition uncertainty in storage modulus, loss
   modulus, and loss tangent.
9. Classify every sampled loss maximum as interior, lower-edge, upper-edge, or
   failed QC. Only an interior, temperature-dependent series may support a
   peak-based shift analysis. A boundary maximum is censored, not measured.
10. Use density/specific-volume breakpoints as a separate computational check.
    Treat WLF/master-curve paths anchored to experimental `Tg` as sensitivity
    calculations, not blind predictions. Compare high-frequency mechanical
    outputs with like native-frequency observables whenever possible.

The default output CSVs are designed to be committed with simulation results:

- `dma_summary.csv`
- `dma_strain_recommendations.csv`
- `dma_cycle_convergence.csv`
- `dma_cycle_recommendations.csv`
- `dma_error_statistics.csv`
- `dma_parser_stability.csv`
- `glass_transition_tandelta_fit.csv`
- `glass_transition_density_fit.csv`
- `glass_transition_fit.csv`
- `master_curve.csv`
