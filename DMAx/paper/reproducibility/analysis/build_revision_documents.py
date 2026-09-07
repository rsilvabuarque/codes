#!/usr/bin/env python3
"""Build clean/marked working manuscript, SI, response, and cover-letter DOCX files."""

from __future__ import annotations

import argparse
import csv
import shutil
from copy import deepcopy
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[4]
IMPL = ROOT / "for_chat_gpt/revision_vF2/implementation"
BASE = IMPL / "submission/baseline"
OUT = IMPL / "submission/revised"
TABLES = IMPL / "source_tables"
FIGURES = IMPL / "figures"


REVISIONS = {
    13: "The study of material behavior under dynamic conditions is important across scientific and engineering disciplines. Dynamic Mechanical Analysis (DMA) probes viscoelastic response by imposing a sinusoidal stress or strain and measuring the conjugate strain or stress under controlled temperature and frequency. In a stress-controlled convention, the strain is in phase for an ideal elastic solid and lags by 90° for an ideal viscous liquid; viscoelastic materials show an intermediate phase angle δ.2 The corresponding sign convention must be stated when reporting a complex modulus.",
    14: "DMA provides a storage component, loss component, and loss tangent for the specified loading mode. For a strain-controlled modulus with stress amplitude σmax, strain amplitude εmax, and stress–strain phase angle δ, the components are defined by Equation 1. The symbol for the complex modulus depends on the boundary condition: the fixed-lateral axial simulations in this work use M*, whereas an isotropic Young’s modulus E* is only a derived quantity where explicitly stated.",
    11: "Dynamic Mechanical Analysis (DMA) is a foundational technique for characterizing polymer viscoelasticity, but conventional instruments access a limited frequency window. Here we introduce DMAx, a high-throughput atomistic nonequilibrium molecular-dynamics workflow for tensor-resolved high-frequency mechanical observables. The workflow automates strain- and cycle-convergence tests, first-harmonic virial-stress parsing, replicate-seed uncertainty estimates, and temperature–frequency sweeps. We demonstrate DMAx for two amorphous poly(vinylidene fluoride) (PVDF) systems modeled with OPLS-AA. The fixed-lateral axial calculations yield a complex constrained longitudinal modulus M*, not Young’s modulus. An audit of the submitted 10–500 GHz loss surfaces finds 39 of 40 sampled maxima at the 500 GHz boundary and only one interior maximum; these data are therefore retained as censored high-frequency response rather than used as a resolved α-peak series. The previously reported experiment-anchored WLF extrapolation is retained only as a sensitivity check: shifting its input anchor by ±20 °C shifts the output by approximately ±18–19 °C. DMAx is consequently presented as a reproducible high-frequency observable workflow with explicitly separated experiment-anchored and computational glass-transition checks, rather than as evidence of superior Tg prediction accuracy.",
    16: "M′ = (σmax/εmax) cos δ                                                                    (1.1)",
    17: "M″ = (σmax/εmax) sin δ                                                                    (1.2)",
    18: "tan δ = M″/M′                                                                             (1.3)",
    21: "Time–temperature superposition (TTS) can extend a measured viscoelastic window when a material is thermorheologically simple: isothermal curves are shifted using a temperature-dependent factor described, for example, by WLF or Arrhenius behavior.8,9 A defensible master curve requires overlapping response features and shift factors that are not imposed by the value being predicted. Extrapolation over many decades, especially from GHz atomistic observables to conventional DMA frequencies, must therefore be tested rather than assumed.",
    22: "Computational dynamic-mechanical approaches provide direct access to high-frequency response regimes that are difficult for conventional DMA. Tens-of-megahertz to gigahertz oscillatory simulations are tractable, but extrapolation to 0.01–1,000 Hz is justified only when the simulated data resolve a temperature-dependent relaxation series and the shift model is independently constrained. The submitted 10–500 GHz DMAx grid does not meet that condition and is retained here as censored native-frequency response.",
    24: "DMAx builds on prior atomistic oscillatory NEMD and viscoelastic-simulation studies by adding an automated, reproducible workflow for selecting strain amplitude and cycle count, parsing tensor-resolved harmonic stress responses, estimating uncertainty from replicate velocity seeds, and applying a common protocol across frequency and temperature sweeps. The resulting MHz–GHz quantities are high-frequency atomistic observables, not direct substitutes for conventional low-frequency DMA measurements. In the fixed-lateral axial mode used here, the reported complex response is the constrained longitudinal modulus M*=σzz*/εzz. DMAx also records the simultaneous deviatoric response D*=2G*, allowing G*=D*/2 and K*=M*−4G*/3 to be calculated; E* is derived only when an isotropic constitutive interpretation is defensible. These distinctions permit like-for-like comparison with longitudinal acoustic experiments and prevent the fixed-lateral response from being mislabeled as Young’s modulus.",
    27: "To demonstrate DMAx, we equilibrated two amorphous PVDF systems—100 chains of 10 monomers (6,200 atoms) and 2 chains of 1,600 monomers (19,216 atoms)—and analyzed uncertainty, temperature–frequency response, and relaxation behavior. PVDF was selected because it is technologically important and has relevant atomistic NEMD, dielectric, ultrasonic, and Brillouin-scattering literature. Because experimental PVDF is generally semicrystalline, the present cells are morphology-limited amorphous models rather than replicas of a particular film.",
    28: "Figure 1 shows the total-energy and density histories during the submitted equilibration protocol; both observables stabilize during the final NPT and fixed-cell NVT stages. Supplementary Figure S1 separately reports an alternative PVDF architecture (10 chains of 100 monomers) and three PDMS force-field cases. Those supplementary systems are not relabeled or substituted for the two primary PVDF systems.",
    30: "After identifying a finite strain amplitude and cycle count that provide a resolvable first harmonic, we fit the sinusoidal stress response. For fixed lateral cell dimensions, the ratio σzz*/εzz is the complex constrained longitudinal modulus M*. Figure 2 therefore presents stress–strain loops and M′ over the sampled temperature–frequency grid. The 6% amplitude is a finite-amplitude operating point selected to balance signal and nonlinear diagnostics; the reported values are not claimed to be infinitesimal-strain elastic constants.",
    32: "Figure 3 shows M′, M″, and tan δ=M″/M′ at 25 GHz. These curves are high-frequency response data and are not assigned directly to the conventional low-frequency glass transition. At 297.124 K (23.974 °C), δ=arctan(M″/M′) is 18.58±0.37° for the 100-chain/10-monomer system and 20.04±0.63° for the 2-chain/1,600-monomer system (SEM over five velocity-seed replicates propagated from tan δ). The broad temperature features are comparable only qualitatively with other observables and morphologies; an experiment at conventional DMA frequency would probe a very different timescale.",
    33: "Independent relaxation and anchor-sensitivity analyses",
    34: "The submitted WLF result cannot be interpreted as an independent Tg prediction because its reference temperature was defined using the experimental Tg. Repeating that construction with the anchor displaced by −20, 0, and +20 °C gives input-versus-output slopes of 0.937 and 0.905 for the small and large PVDF systems, respectively, under the corrected Tg+50 K convention. Thus a ±20 °C change in the input moves the output by approximately ±18–19 °C. Figure 4 and Supplementary Figure S5 present this sensitivity explicitly. The existing small-system density sweep gives an independent breakpoint of 264.42 K (−8.73 °C), with a 95% moving-block-bootstrap interval of 259.29–266.44 K. The protocol-matched 2×1,600 sweep gives only a formal intersection at 354.55 K, above the sampled range, with a 248.57–358.34 K interval, and is rejected by the preregistered density criteria. No global maximum of a shifted curve is used as an alpha marker because the raw loss maxima are edge-censored.",
    37: "The OPLS-AA densities are below the 1.68 g cm−3 value reported for processed, high-beta-phase semicrystalline PVDF films. That experimental value is a crystallinity-analysis reference and is not an amorphous equilibrium density. The discrepancy is therefore discussed in terms of morphology, finite-cell relaxation, and possible force-field bias rather than as a like-for-like density error. The PDMS density comparison in the Supplementary Information is retained only as a separate force-field/system consistency observation. Mechanical agreement is not invoked to excuse the morphology mismatch.",
    38: "The strain-amplitude screen (Figure 5) identifies 6% as a practical finite-amplitude operating point: smaller amplitudes do not resolve the oscillatory signal reliably, whereas larger amplitudes show stronger changes in harmonic content, residual error, and fitted response. The first-harmonic quantities at 6% are therefore reported as finite-amplitude dynamic observables. They are not assumed a priori to be linear, and the higher-harmonic diagnostics remain part of the acceptance record.",
    40: "The cycle-count analysis (Figure 6) compares each trajectory prefix with the same 10-cycle reference; it is a convergence check for the fitted finite-amplitude first harmonic, not a claim of a general material relaxation time. For the 100-chain×10-monomer system, the selected 3-cycle prefix gives M′=1.79 GPa, M″=0.60 GPa, and tan δ=0.334, compared with 1.95 GPa, 0.62 GPa, and 0.317 at 10 cycles. For the 2-chain×1,600-monomer system, the selected 5-cycle prefix gives M′=1.74 GPa, M″=0.59 GPa, and tan δ=0.338, compared with 1.70 GPa, 0.55 GPa, and 0.326 at 10 cycles. These selected counts apply only to the submitted fixed configurations, 25 GHz drive, and 6% finite-amplitude operating point. At 25 GHz, three rather than ten cycles remove 280 ps (560,000 MD steps) from the small-system production segment, while five rather than ten remove 200 ps (400,000 steps) from the large-system segment.",
    41: "The axial virial-stress results are the complex constrained longitudinal response M*, because the lateral cell dimensions are fixed during εzz. Across the submitted temperature–frequency window, M′ spans approximately 0.93–3.27 GPa for the 100-chain/10-monomer system and 0.74–2.56 GPa for the 2-chain/1,600-monomer system. The simultaneous deviatoric response obeys D*=2G*; we therefore calculate G*=D*/2 and K*=M*−4G*/3. An isotropic E*=9K*G*/(3K*+G*) is provided only as a derived sensitivity quantity, with the isotropy assumption flagged. The previously used barostat-derived Poisson ratio is not used. This formulation supports direct comparison of M* with longitudinal acoustic data.",
    42: "At the fixed 25 GHz drive, the PVDF temperature sweep is best interpreted as a high-frequency viscoelastic spectrum rather than as a direct measurement of the conventional low-frequency glass transition. Both models show thermal softening in M′ and broad, comparatively noisy loss behavior. The 100-chain×10-monomer system remains stiffer on average, while the 2-chain×1,600-monomer system has a larger average tan δ in this dataset; the latter difference is not assigned to entanglement or a unique molecular mechanism because architecture, cell size, and morphology all change together. Features near approximately −20 °C and 25 °C are therefore not assigned directly to the alpha glass transition. Since 25 GHz is more than ten orders of magnitude above conventional DMA frequencies used to define experimental PVDF Tg near −35 °C, a low-frequency alpha process would be sampled at a different temperature on the nanosecond timescale. PVDF dielectric and mechanical studies also report multiple morphology- and frequency-dependent relaxation processes, supporting the operational description of these curves as high-frequency loss signatures rather than a direct Tg peak.",
    43: "The experiment-anchored WLF curves are retained solely to demonstrate sensitivity and consistency. Their apparent proximity to the experimental Tg is largely imposed by the reference-temperature choice and must not be compared as a predictive advantage over a blind density calculation. The original Williams–Landel–Ferry convention for C1=8.86 and C2=101.6 K is referenced at Tg+50 K, not Tg+43 K. The submitted Tg+43 K calculation is reproduced in the Supplementary Information for transparency and labeled as a legacy convention. No independent VFT-based Tg is reported here; the computational density result is presented only with its own breakpoint and uncertainty criteria.",
    44: "Native-frequency literature provides a more direct scale check than a ten-decade extrapolation. Brillouin studies show an isotropic longitudinal response in unstretched PVDF films and strong orientation effects after drawing, and temperature-dependent measurements likewise show morphology-dependent elastic constants.34,56 Sato et al. report GHz longitudinal velocities and densities that imply M≈11.7 GPa for semicrystalline α-PVDF at 20 °C and ≈2.2 GPa for molten PVDF at 180 °C; these bracket different morphologies and temperatures rather than define an exact amorphous target.57 A recent forced-Brillouin comparison likewise places highly crystalline PVDF in a high-C11 group at frequencies of order 10 GHz, but does not report an equivalent amorphous complex phase.69 Microwave dielectric studies span 4–13 GHz and show strong temperature, orientation, poling, and annealing effects, but dielectric loss is compared only with the CF2 orientational correlation—not numerically equated with M″.58–61 Wide-band dielectric studies of pure PVDF, hot-pressed films, and amorphous/crystallizing PVDF/PMMA blends further separate amorphous, interphase, crystalline, and charge-transport contributions rather than support a universal maximum.70–72 Sencadas et al. likewise show that relaxation names and assignments differ across mechanical and dielectric PVDF literature and depend on stretching and crystallinity.28 Kaszynska et al. combine mechanical, dielectric, and proton-NMR relaxation times over ten decades and find a common non-Arrhenius/VFT temperature dependence; this supports an orientational segmental check without making the observables numerically identical.68 MHz ultrasonic studies provide intermediate longitudinal velocity, loss, and attenuation rungs, while free-versus-clamped dielectric spectra help identify electromechanical contributions.62–66 THz spectroscopy extends the scale above DMAx but is dominated by morphology-dependent phonon and broad dielectric features.67 No directly equivalent neat, amorphous-PVDF measurement of the 25 GHz mechanical phase angle was identified; the comparison therefore establishes observable-specific scale and trends, not exact agreement.",
    45: "Overall, DMAx is supported here as an automated workflow for high-frequency, tensor-resolved dynamic response with explicit convergence and censoring diagnostics. The revised analysis does not claim superior Tg accuracy. Independent density and equilibrium-relaxation routes are separated from experiment-anchored WLF checks, and all cross-frequency comparisons are made by observable and morphology.",
    47: "Fully atomistic simulations were performed with LAMMPS.32,33 The primary amorphous PVDF cells comprised 100 chains of 10 monomers (6,200 atoms) and 2 chains of 1,600 monomers (19,216 atoms) under periodic boundary conditions. The 1.68 g cm−3 build target was taken from a processed semicrystalline PVDF reference and was used only to initialize packing; it is not described as an experimental amorphous density.25 OPLS-AA was used for the reported calculations, with the force-field and electrostatic settings specified below.36",
    48: "Given a parameterized structure and DMA settings, DMAx calculates complex high-frequency response at user-specified temperatures, pressures, and frequencies. The high-throughput workflow automates equilibration, finite-amplitude selection, cycle convergence, uncertainty estimation, temperature/frequency sweeps, peak-censor diagnostics, and optional relaxation analysis (Figure 8). Fixed-lateral axial output is labeled M*, while shear and isotropically derived quantities are labeled separately.",
    53: "Each workflow run begins with minimization and staged equilibration, after which restart files are reused for the submitted oscillatory sweeps. For both primary PVDF systems the actual 0.5 fs protocol was: 40 ps NVT heating from 1 K to 300 K, 100 ps anisotropic NPT relaxation at 300 K, 150 ps NPT annealing to 400 K, 150 ps NPT cooling to 300 K, 500 ps NPT density relaxation, and a final 100 ps fixed-cell NVT hold. Figure 1 has been corrected to these durations. Reuse of the resulting morphology reduces cost but means velocity-seed replicates quantify stochastic trajectory uncertainty for a fixed configuration, not full configurational uncertainty.",
    54: "The oscillatory protocol imposes sinusoidal strain and fits the first harmonic of the tensor-resolved stress. Axial deformation may use fixed lateral dimensions, lateral pressure relaxation, or volume-conserving transverse deformation; the present main axial results use fixed lateral dimensions. The lock-in fit includes an offset, drift, and first through third harmonics. At the selected 6% amplitude, the first-harmonic response is treated as a finite-amplitude complex observable, and higher harmonics, signal-to-noise, R2, and drift are retained to diagnose departure from an approximately sinusoidal response. The method is not described as an infinitesimal linear modulus unless amplitude convergence independently supports that limit.",
    55: "System size is treated as a convergence variable. The two primary systems are consistently labeled 100 chains×10 monomers (6,200 atoms) and 2 chains×1,600 monomers (19,216 atoms); the alternative 10-chain×100-monomer architecture appears only in supplementary comparisons. Longer chains do not by themselves prove an equilibrated entanglement network on the sampled timescale. Axial fixed-lateral calculations use σzz and report M*, while the simultaneous deviatoric signal is used to obtain G*. No unstable barostat-derived Poisson ratio is used for conversion.",
    57: "Because no universal simulated-DMA strain amplitude exists, DMAx screens amplitude using first-harmonic resolution, residuals, drift, and higher-harmonic content. This procedure selects a reproducible finite-amplitude operating point; it does not by itself identify a plastic-yield boundary or prove infinitesimal linearity.",
    58: "Increasing the simulation-cell size can improve signal resolution but raises computational cost. DMAx therefore screens strain amplitude using the measured first-harmonic signal together with residual, drift, and higher-harmonic diagnostics. The selected point is a workload-specific finite-amplitude compromise; the screen does not define the maximum strain of a linear viscoelastic regime or imply equivalence to the much smaller strains commonly used in experiments.",
    59: "For the submitted convergence analysis, each structure underwent 10 cycles across amplitudes from 0.1% to 50%. M′, M″, tan δ, RMSE, R², offset, drift, and harmonic ratios were evaluated together. The selected 6% point is the lowest practical compromise in these data and is carried forward with its finite-amplitude qualification.",
    61: "The cycle-count screen reduces unnecessary trajectory length while preserving the fitted first-harmonic response at the selected finite-amplitude operating point. Ten cycles were generated for the reference trajectory, and shorter prefixes were evaluated using the same fitting and quality-control procedure. The resulting convergence count is specific to each submitted PVDF configuration and is not generalized to crystalline polymers or to other starting morphologies.",
    62: "The 10-cycle trajectory is subdivided into prefixes containing 1 through 10 cycles. Each prefix is fit independently and compared with the 10-cycle reference; the reported convergence count is the earliest prefix satisfying the selected 10% relative-change and fit-quality criteria.",
    64: "DMAx next quantifies statistical uncertainty under the strain amplitude and production length selected from the convergence analyses. This stage extends prior oscillatory MD studies that often report a single cyclic trajectory or fitted modulus value.17,18 DMAx reports empirical uncertainty directly rather than assuming ideal pressure-fluctuation scaling with atom count alone. For each uncertainty calculation, the equilibrated structure is reused, velocities are reinitialized from a Maxwell–Boltzmann distribution at the target temperature, and the same sinusoidal deformation protocol is repeated with independent velocity seeds. This estimates stochastic trajectory uncertainty for a fixed amorphous morphology; it does not replace configurational sampling from independently packed cells. The PVDF replicate calculations use axial virial stress, 6% strain, and 10, 15, 20, and 25 GHz for the 6,200- and 19,216-atom systems (Figure 10). Five velocity-seed replicates were retained at each frequency. DMAx reports the replicate mean, sample standard deviation, standard error, maximum absolute deviation, mean absolute deviation, and coefficient of variation for each modulus metric.",
    66: "The fixed-frequency temperature screen measures M′, M″, and tan δ at 25 GHz over 40 temperatures from 138.15 to 338.15 K for each primary PVDF system. These quantities are reported as high-frequency response and are not assigned directly to low-frequency Tg. At 297.124 K, the phase angle is calculated as δ=arctan(M″/M′), with replicate uncertainty reported in Table S3. The temperature screen and the separate 10–500 GHz surface do not yield a resolved α-peak series.",
    68: "For transparency, the WLF sensitivity analysis uses log10(aT)=−C1(T−Tref)/(C2+T−Tref) and reduced frequency fr=f aT. The two literature conventions are (C1,C2)=(17.44,51.6 K) at Tref=Tg and (8.86,101.6 K) at Tref=Tg+50 K.27 The submitted Tg+43 K variant is retained only as a labeled legacy calculation. Anchors are displaced by −20, 0, and +20 °C, and both f=1/τ and f=1/(2πτ) conventions are tabulated. No edge maximum is fit. The computational density analysis is separately reported with an interior-breakpoint, branch-support, and bootstrap-width acceptance test; it is not converted into a resolved mechanical loss-peak series.",
    69: "log10(aT) = −C1(T−Tref) / [C2 + (T−Tref)]                                                   (2)",
    70: "fred = f aT                                                                                  (3)",
    71: "τα(T) = 1/fα(T)                                                                              (4)",
    72: "τα(Tg) = 100 s                                                                               (5)",
    73: "DMAx provides a reproducible workflow for high-frequency tensor-resolved response, convergence tests, uncertainty estimates, censoring audits, and optional equilibrium-relaxation analysis. The numerical cost comparison is reported only in the Supplementary Information and qualified as specific to the submitted hardware, system sizes, requested sampling grids, and inclusion of equilibration. It is not presented as a general algorithmic speedup or as compensation for the different information returned by density and oscillatory workflows.",
    75: "All figure source tables, peak-status records, density-bootstrap replicates, literature-observable tables, simulation manifests, random seeds, input files, software versions, and checksums used for this revision are included with the resubmission archive and will be deposited with the public repository. Large trajectories will be deposited subject to repository limits; the analysis-ready correlation functions and fitted-parameter tables will be retained regardless.",
    77: "The workflow is openly available at github.com/atlas-nano/DMAx. The revision adds strict sampled-maximum classification and fit exclusion for lower-edge, upper-edge, and failed-QC peaks without changing the public configuration/API. The accompanying resubmission archive contains reproducible scripts for anchor sensitivity, density bootstrap, complex-modulus conversion, equilibrium correlations, and VFT/Arrhenius acceptance tests; these additions will also be deposited with the public repository.",
    79: "This research used resources of the National Energy Research Scientific Computing Center (NERSC), a U.S. Department of Energy Office of Science User Facility operated under Contract No. DE-AC02-05CH11231. This work used compute hours from NERSC ERCAP projects m4537 and m5397.",
    80: "T. A. P. discloses support for the research of this work from the National Science Foundation, UCSD MRSEC DMR-2011924, and the use of facilities and instrumentation supported by the National Science Foundation through UCSD MRSEC DMR-2011924.",
    98: "13. Afzal, M. A. F. et al. High-Throughput Molecular Dynamics Simulations and Validation of Thermophysical Properties of Polymers for Various Applications. ACS Appl. Polym. Mater. 3, 620–630 (2021). doi:10.1021/acsapm.0c00524.",
    100: "15. Vladkov, M. & Barrat, J.-L. Linear and Nonlinear Viscoelasticity of a Model Unentangled Polymer Melt: Molecular Dynamics and Rouse Modes Analysis. Macromol. Theory Simul. 15, 252–262 (2006). doi:10.1002/mats.200500079.",
    125: "40. Sun, H. COMPASS: An ab Initio Force-Field Optimized for Condensed-Phase Applications—Overview with Details on Alkane and Benzene Compounds. J. Phys. Chem. B 102, 7338–7364 (1998).",
    135: "50. Thompson, A. P., Plimpton, S. J. & Mattson, W. General formulation of pressure and stress tensor for arbitrary many-body interaction potentials under periodic boundary conditions. J. Chem. Phys. 131, 154107 (2009). doi:10.1063/1.3245303.",
    119: "34. Wang, C. H., Cavanaugh, D. B. & Hagashigaki, Y. Brillouin scattering studies of poly(vinylidene fluoride) films subject to uniaxial stretching. J. Polym. Sci. Polym. Phys. Ed. 19, 941–950 (1981). doi:10.1002/pol.1981.180190604.",
    143: "Figure 1: Equilibration of the two primary amorphous PVDF systems. (a) Total energy and (b) density during minimization, 40 ps NVT heating, 100 ps target-temperature NPT relaxation, 150 ps NPT annealing to 400 K, 150 ps NPT cooling, 500 ps target-temperature NPT relaxation, and 100 ps fixed-cell NVT. These durations follow the actual 0.5 fs LAMMPS inputs.",
    144: "Figure 2: High-frequency constrained longitudinal PVDF response across temperature and frequency. Fixed-lateral axial virial-stress loops and the in-phase constrained longitudinal modulus M′ are shown for the 100-chain×10-monomer and 2-chain×1,600-monomer systems at 6% strain. The response is the finite-amplitude observable M*=σzz*/εzz and is not labeled Young’s modulus.",
    145: "Figure 3: Constrained longitudinal response at 25 GHz. M′, M″, and tan δ=M″/M′ are shown for both primary PVDF systems. At 297.124 K the corresponding phases are 18.58±0.37° and 20.04±0.63° (SEM, n=5). Broad features are treated as high-frequency loss signatures, not direct low-frequency Tg assignments.",
    146: "Figure 4: WLF anchor-sensitivity test using the corrected original Tg+50 K convention (C1=8.86, C2=101.6 K). Displacing the supplied experimental anchor by −20, 0, and +20 °C changes the extrapolated 100 s temperature by approximately ±18–19 °C. Input-versus-output slopes are 0.937 and 0.905 for the 100-chain×10-monomer and 2-chain×1,600-monomer systems, respectively. The WLF route is therefore retained as an experiment-anchored sensitivity calculation, not a blind Tg prediction.",
    147: "Figure 5: Finite strain-amplitude screen for PVDF dynamic response. First-harmonic response, loss tangent, fit quality, RMSE, stress offset, drift, and higher-harmonic diagnostics are considered together. The selected 6% amplitude balances resolution against nonlinear indicators and is not asserted to be an infinitesimal-strain modulus.",
    148: "Figure 6: Cycle-count convergence of the PVDF first-harmonic constrained-longitudinal response. M′, M″, tan δ, relative change from the 10-cycle reference, and fit quality are shown at 25 GHz and 6% strain. The 100-chain×10-monomer system reaches the selected convergence criterion after 3 cycles, whereas the 2-chain×1,600-monomer system requires 5 cycles. These convergence counts apply to the finite-amplitude operating point and fixed starting configurations used here.",
    149: "Figure 7: Primary 100-chain×10-monomer amorphous PVDF cell (6,200 atoms) under periodic boundary conditions. The 2-chain×1,600-monomer system provides a chain-length/system-size comparison; longer chains do not alone establish an equilibrated entanglement network on the simulated timescale.",
    150: "Figure 8: DMAx workflow for high-frequency atomistic dynamic response. The workflow automates equilibration, finite-amplitude and cycle-convergence tests, tensor-resolved harmonic analysis, replicate uncertainty, temperature–frequency sweeps, sampled-peak censoring, and optional equilibrium-relaxation analysis. Any low-frequency or Tg inference is reported separately with its anchor and acceptance criteria.",
    151: "Figure 9: Strain-amplitude limits in the PVDF virial-stress signal. At 1% strain the oscillatory response is weak relative to thermal stress fluctuations, whereas at 18% strain larger nonlinear excursions and residuals appear. These cases motivate the selected 6% finite-amplitude operating point, which balances signal resolution and higher-harmonic diagnostics without being asserted as the infinitesimal-strain limit.",
    152: "Figure 10: Replicate and system-size uncertainty for the fixed-lateral PVDF response. (a) Five velocity-seed replicates at 10–25 GHz quantify trajectory-to-trajectory scatter in M′, M″, and tan δ for the fixed 6,200-atom configuration. Error bars are one standard deviation. (b) The 19,216-atom system provides a size/architecture comparison, but both cases reuse one equilibrated morphology; the analysis therefore does not quantify full configurational uncertainty. The approximately threefold cost difference is specific to these systems and workloads.",
}


NEW_REFERENCES = [
    "56. Wang, C. H., Liu, Q.-L. & Li, B. Y. Brillouin scattering of oriented films of poly(vinylidene fluoride) and poly(vinylidene fluoride)-poly(methyl methacrylate) blends. J. Polym. Sci. B 25, 485–494 (1987). doi:10.1002/polb.1987.090250302.",
    "57. Sato, H. et al. Tuning and Switching the Hypersonic Phononic Properties of Elastic Impedance Contrast Nanocomposites. ACS Nano 4, 3471–3481 (2010). doi:10.1021/nn100519h.",
    "58. Osaki, S. Microwave frequency dielectric properties of poly(vinylidene fluoride) films. J. Polym. Sci. B 33, 685–690 (1995). doi:10.1002/polb.1995.090330417.",
    "59. Osaki, S. High Temperature Dielectric Anisotropy of Poly(vinylidene fluoride) Films at Microwave Frequencies. Polym. J. 28, 323–325 (1996). doi:10.1295/polymj.28.323.",
    "60. Kułek, J. et al. Influence of poling and ageing on high-frequency dielectric and piezoelectric response of PVDF-type polymer foils. J. Electrostat. 56, 135–141 (2002). doi:10.1016/S0304-3886(02)00059-1.",
    "61. Tuncer, E., Wegener, M. & Gerhard-Multhaupt, R. Distribution of relaxation times in alpha-phase polyvinylidene fluoride. J. Non-Cryst. Solids 351, 2917–2921 (2005). doi:10.1016/j.jnoncrysol.2005.03.055.",
    "62. Singh, R. et al. Low frequency ac conduction and dielectric relaxation behavior of solution grown and uniaxially stretched poly(vinylidene fluoride) films. Polymer 47, 5919–5928 (2006). doi:10.1016/j.polymer.2006.06.023.",
    "63. Güney, H. Y. Elastic properties and mechanical relaxation behaviors of PVDF at −20 to 100 °C and 2 MHz. J. Polym. Sci. B 43, 2862–2873 (2005). doi:10.1002/polb.20591.",
    "64. Kwan, C. C. Y. et al. Ultrasonic studies of three fluoropolymers. Polymer 16, 481–488 (1975). doi:10.1016/0032-3861(75)90003-8.",
    "65. Bloomfield, P. E., Lo, W. J. & Lewin, P. A. Experimental study of acoustical properties of polymers used for PVDF ultrasonic transducers. IEEE TUFFC 47, 1397–1405 (2000). doi:10.1109/58.883528.",
    "66. Ciocci Brazzano, L., Sorichetti, P. A., Santiago, G. D. & González, M. G. Broadband dielectric characterization of piezoelectric poly(vinylidene fluoride) thin films between 278 K and 308 K. Polym. Test. 32, 1186–1191 (2013). doi:10.1016/j.polymertesting.2013.07.004.",
    "67. Mori, T. et al. Broadband terahertz time-domain spectroscopic study on form II polyvinylidene fluoride. J. Mol. Struct. 1090, 93–97 (2015). doi:10.1016/j.molstruc.2014.12.004.",
    "68. Kaszynska, J., Hilczer, B. & Biskupski, P. Segmental dynamics in poly(vinylidene fluoride) studied by dielectric, mechanical and nuclear magnetic resonance spectroscopies. Polym. Bull. 68, 1121–1134 (2012). doi:10.1007/s00289-011-0660-3.",
    "69. Zhou, J. et al. Reduction of the Thermal Conductivity of Polyurethanes by Fluorination: Impact of Crystallinity, Atomic Density, and Sound Velocity. Angew. Chem. Int. Ed. 64, e202503497 (2025). doi:10.1002/anie.202503497.",
    "70. Mijovic, J., Sy, J.-W. & Kwei, T. K. Reorientational Dynamics of Dipoles in Poly(vinylidene fluoride)/Poly(methyl methacrylate) Blends by Dielectric Spectroscopy. Macromolecules 30, 3042–3050 (1997). doi:10.1021/ma961774w.",
    "71. Sy, J. W. & Mijovic, J. Reorientational Dynamics of Poly(vinylidene fluoride)/Poly(methyl methacrylate) Blends by Broad-Band Dielectric Relaxation Spectroscopy. Macromolecules 33, 933–946 (2000). doi:10.1021/ma9907035.",
    "72. Jiang, X. et al. Investigation on crystalline structure and dielectric relaxation behaviors of hot pressed poly(vinylidene fluoride) film. Curr. Appl. Phys. 17, 15–23 (2017). doi:10.1016/j.cap.2016.10.011.",
]


def final_result_context() -> dict[str, object]:
    density_path = TABLES / "table_s3_density_breakpoint_summary.csv"
    decision_path = TABLES / "m1b_10ns_vft_decision.csv"
    if not all(path.exists() for path in (density_path, decision_path)):
        raise SystemExit("Final document build requires the density result and M1(b) feasibility decision table.")
    density = pd.read_csv(density_path)
    large = density[density["architecture"].eq("PVDF_2chains_1600monomers")]
    if len(large) != 1:
        raise SystemExit("Final document build requires exactly one 2x1600 density result row.")
    large = large.iloc[0]
    if bool(large["accepted_density_anchor"]):
        density_sentence = (
            f"The protocol-matched 2×1,600 density sweep gives an accepted breakpoint of {large['tg_K']:.2f} K "
            f"({large['tg_C']:.2f} °C), with a 95% moving-block-bootstrap interval of "
            f"{large['bootstrap_ci95_low_K']:.2f}–{large['bootstrap_ci95_high_K']:.2f} K."
        )
        density_status = "was accepted"
    else:
        density_sentence = (
            f"The protocol-matched 2×1,600 density sweep gives only a formal two-line intersection at "
            f"{large['tg_K']:.2f} K ({large['tg_C']:.2f} °C), above the 338.15 K sampled limit, with a "
            f"95% moving-block-bootstrap interval of {large['bootstrap_ci95_low_K']:.2f}–"
            f"{large['bootstrap_ci95_high_K']:.2f} K."
        )
        density_status = "was rejected by the preregistered density-anchor criteria"

    decisions = pd.read_csv(decision_path)
    if (set(decisions["system"]) != {"small", "large"}
            or decisions["vft_accepted"].astype(str).str.lower().eq("true").any()):
        raise SystemExit("The response-only M1(b) record must contain two non-accepted systems.")
    labels = {"small": "100×10", "large": "2×1,600"}
    clauses = [
        f"{labels[row.system]}: {int(row.resolved_temperatures)} resolved temperatures, "
        f"{row.relaxation_span_decades:.2f} decades, leave-one-temperature-out range "
        f"{row.loo_Tg_range_K:.1f} K"
        for row in decisions.itertuples(index=False)
    ]
    relaxation_sentence = (
        "The exploratory equilibrium-relaxation campaign did not meet the prespecified requirements for a reliable "
        "100 s VFT extrapolation (" + "; ".join(clauses) + "); no VFT-derived Tg is reported."
    )
    return {
        "density": density, "large_density": large, "m1b_decisions": decisions,
        "density_sentence": density_sentence, "density_status": density_status,
        "relaxation_sentence": relaxation_sentence,
    }


def revisions_for_build(final: bool, context: dict[str, object] | None) -> dict[int, str]:
    revisions = dict(REVISIONS)
    return revisions


def shade_cell(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_doc_defaults(doc: Document) -> None:
    styles = doc.styles
    styles["Normal"].font.name = "Arial"
    styles["Normal"].font.size = Pt(10.5)
    for section in doc.sections:
        section.top_margin = Inches(0.7)
        section.bottom_margin = Inches(0.7)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)


def replace_paragraph(paragraph, text: str, marked: bool) -> None:
    paragraph.clear()
    run = paragraph.add_run(text)
    if marked:
        run.font.color.rgb = RGBColor(192, 0, 0)
        run.font.highlight_color = WD_COLOR_INDEX.YELLOW


def linearize_omml(doc: Document) -> None:
    """Make legacy Word equations visible in non-Microsoft renderers.

    LibreOffice drops OMML equation bodies from these source DOCX files. The
    display equations are replaced explicitly above; remaining inline OMML is
    converted to ordinary Word text in place so the editable DOCX and audited
    PDF carry the same scientific content.
    """
    for paragraph in doc.paragraphs:
        for math in list(paragraph._p.findall(f".//{qn('m:oMath')}")):
            value = "".join(math.itertext())
            run = OxmlElement("w:r")
            text = OxmlElement("w:t")
            text.set(qn("xml:space"), "preserve")
            text.text = value
            run.append(text)
            math.addprevious(run)
            math.getparent().remove(math)


def insert_before(reference_paragraph, text: str, style: str = "Bibliography"):
    paragraph = reference_paragraph._parent.add_paragraph()
    paragraph._p.getparent().remove(paragraph._p)
    reference_paragraph._p.addprevious(paragraph._p)
    paragraph.style = style
    paragraph.add_run(text)
    return paragraph


def build_manuscript(marked: bool, final: bool = False, context: dict[str, object] | None = None) -> Path:
    source = BASE / "DMAx_npj_comp_mat_technical_check_clean.docx"
    doc = Document(source)
    audit = []
    revisions = revisions_for_build(final, context)
    for index, new_text in revisions.items():
        paragraph = doc.paragraphs[index]
        old_text = paragraph.text
        replace_paragraph(paragraph, new_text, marked)
        audit.append({"paragraph_index": index, "old_text": old_text, "new_text": new_text})
    linearize_omml(doc)
    if final:
        doc.paragraphs[1].text = ""
    else:
        doc.paragraphs[1].text = "WORKING SECOND-REVISION DRAFT — INDEPENDENT RELAXATION RESULTS PENDING"
        doc.paragraphs[1].runs[0].font.bold = True
        doc.paragraphs[1].runs[0].font.color.rgb = RGBColor(192, 0, 0)
        doc.paragraphs[1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    figure_heading = next(p for p in doc.paragraphs if p.text.strip() == "Figure legends")
    for reference in NEW_REFERENCES:
        paragraph = insert_before(figure_heading, reference)
        if marked:
            for run in paragraph.runs:
                run.font.color.rgb = RGBColor(192, 0, 0)
                run.font.highlight_color = WD_COLOR_INDEX.YELLOW
    suffix = "marked" if marked else "clean"
    working = "" if final else "_WORKING"
    path = OUT / f"DMAx_npj_comp_mat_R2{working}_{suffix}.docx"
    doc.save(path)
    if not marked:
        pd.DataFrame(audit).to_csv(IMPL / "manifests/manuscript_text_change_audit.csv", index=False)
    return path


def add_figure(doc: Document, heading: str, image: Path, caption: str, pending: bool = False) -> None:
    doc.add_page_break()
    p = doc.add_paragraph()
    run = p.add_run(heading)
    run.bold = True
    run.font.size = Pt(12)
    if pending:
        run.font.color.rgb = RGBColor(192, 0, 0)
        run.font.highlight_color = WD_COLOR_INDEX.YELLOW
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_picture(str(image), width=Inches(6.8))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph(caption)


def replace_picture_paragraph(paragraph, image: Path, width: float = 6.9) -> None:
    paragraph.clear()
    paragraph.add_run().add_picture(str(image), width=Inches(width))
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER


def set_section_orientation(section, landscape: bool) -> None:
    if landscape:
        section.orientation = WD_ORIENT.LANDSCAPE
        section.page_width, section.page_height = section.page_height, section.page_width
        section.left_margin = Inches(0.45)
        section.right_margin = Inches(0.45)
        section.top_margin = Inches(0.5)
        section.bottom_margin = Inches(0.5)
    else:
        section.orientation = WD_ORIENT.PORTRAIT
        section.page_width, section.page_height = section.page_height, section.page_width
        section.left_margin = Inches(0.7)
        section.right_margin = Inches(0.7)
        section.top_margin = Inches(0.6)
        section.bottom_margin = Inches(0.6)


def add_dataframe_table(
    doc: Document, title: str, data: pd.DataFrame, columns: list[str],
    *, page_break: bool = True, source_name: str | None = None,
) -> None:
    if page_break:
        doc.add_page_break()
    heading = doc.add_paragraph()
    run = heading.add_run(title)
    run.bold = True
    table = doc.add_table(rows=1, cols=len(columns))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for idx, column in enumerate(columns):
        table.rows[0].cells[idx].text = column
        shade_cell(table.rows[0].cells[idx], "D9EAF7")
    header_pr = table.rows[0]._tr.get_or_add_trPr()
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    header_pr.append(repeat)
    for row in data[columns].itertuples(index=False):
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            if isinstance(value, float):
                text = f"{value:.4g}"
            else:
                text = str(value)
            cells[idx].text = text
            cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for row in table.rows:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(0)
                for run in paragraph.runs:
                    run.font.size = Pt(7)
    doc.add_paragraph(f"Machine-readable source: {source_name or title.split(':')[0].lower().replace(' ', '_') + '.csv'}")


def build_si(final: bool = False, context: dict[str, object] | None = None) -> Path:
    doc = Document(BASE / "DMAx_Supplementary_Information.docx")
    replace_paragraph(doc.paragraphs[10], "Supplementary Figure 1. Energy and density of the supplementary PVDF and PDMS configurations during equilibration. (a) Energy evolution is reported relative to the median energy of the final fixed-cell NVT stage so that systems with different force-field baselines can be compared on the same axis. (b) Density evolution is shown over the same staged equilibration protocol. Line style identifies the PVDF 10-chain/100-monomer system, PDMS OPLS-AA, PDMS HUANG, and PDMS DREIDING series; color identifies the equilibration stage. Final NVT densities were PVDF 10 chains, 100 monomers/chain = 1.453 g/cm3; PDMS 10 chains, 100 monomers/chain (OPLS-AA) = 0.993 g/cm3; PDMS 10 chains, 100 monomers/chain (HUANG) = 0.901 g/cm3; PDMS 10 chains, 100 monomers/chain (DREIDING) = 1.045 g/cm3.", False)
    replace_paragraph(doc.paragraphs[13], "Supplementary Figure 2. Raw 10–500 GHz PVDF constrained-longitudinal response used for the censoring audit. Sampled loss maxima are marked by status; upper- and lower-boundary maxima are censored and excluded from peak fitting. Thirty-nine of forty PVDF maxima occur at 500 GHz and only one is interior, so the grid does not resolve a usable temperature-dependent loss-peak series.", False)
    replace_picture_paragraph(doc.paragraphs[12], FIGURES / "figure_s2_raw_response_with_censoring.png")
    replace_paragraph(doc.paragraphs[16], "Supplementary Figure 3. Density-based PVDF glass-transition benchmark for the 100-chain×10-monomer system. The specific-volume breakpoint is 264.42 K (−8.73 °C); a 2,000-replicate within-temperature moving-block bootstrap gives a 95% interval of 259.29–266.44 K. The breakpoint is interior and both branches are supported, so this value is accepted as an experiment-independent anchor for sensitivity analysis.", False)
    replace_paragraph(doc.paragraphs[19], "Supplementary Figure 4. Workload-specific cost audit for the submitted PVDF calculations. The reported runtime difference depends on the system sizes, requested temperature/frequency grids, equilibration included in each path, hardware, and scheduler configuration. It is not interpreted as a general 15% algorithmic speedup.", False)
    if final:
        assert context is not None
        replace_picture_paragraph(doc.paragraphs[15], FIGURES / "figure_s3_density_breakpoints_both_systems.png")
        replace_paragraph(
            doc.paragraphs[16],
            "Supplementary Figure 3. Density-based PVDF glass-transition benchmarks. "
            "The 100×10 breakpoint is 264.42 K (−8.73 °C; 95% CI 259.29–266.44 K). "
            + str(context["density_sentence"])
            + f" This large-system result {context['density_status']}.", False,
        )
    else:
        banner = insert_before(
            doc.paragraphs[8],
            "WORKING SECOND-REVISION SI — RELAXATION/VFT RESULTS PENDING",
            style="Normal",
        )
        banner.alignment = WD_ALIGN_PARAGRAPH.CENTER
        banner.runs[0].font.bold = True
        banner.runs[0].font.color.rgb = RGBColor(192, 0, 0)

    add_figure(
        doc, "Supplementary Figure 5", FIGURES / "figure_s5_anchor_and_peak_censor_diagnostics.png",
        "Anchor sensitivity and PVDF peak-censor diagnostics. Panel a uses the corrected original Tg+50 K WLF reference convention. The approximately unit slopes demonstrate that the submitted agreement was largely imposed by the anchor. Panel b shows the per-temperature sampled maximum and its censoring status.",
    )
    add_figure(
        doc, "Supplementary Figure 6" if final else "Supplementary Figure 6 (working)",
        FIGURES / "backbone_structure_factor_q_selection.png",
        "Backbone structure-factor selection for the exploratory equilibrium-relaxation feasibility assessment. The principal backbone-carbon peak occurs at q=1.18 Å−1 in the average of three independent 450 K parent structures for both primary systems (128 reciprocal-space directions per parent). This structural selection check does not provide a VFT-derived Tg and is not used for a manuscript glass-transition claim.",
        pending=not final,
    )
    add_figure(
        doc, "Supplementary Figure 7", FIGURES / "figure_s7_native_frequency_comparison.png",
        "Native-frequency comparison ladder. Mechanical longitudinal modulus/velocity/attenuation and dielectric relaxation are kept as distinct observable classes. The literature establishes frequency scale and qualitative trends; it does not provide a directly equivalent neat amorphous-PVDF 25 GHz phase measurement.",
    )
    add_figure(
        doc, "Supplementary Figure 8", FIGURES / "figure_s8_pdms_validation.png",
        "Existing PDMS high-frequency response, experiment-anchored WLF consistency checks, and peak censor/QC audit. The −129.1 and −135.4 °C values use experimental-reference anchors and are not blind validation. No new PDMS simulations were run.",
    )

    landscape = doc.add_section(WD_SECTION.NEW_PAGE)
    set_section_orientation(landscape, True)
    peaks = pd.read_csv(TABLES / "table_s1_pvdf_peak_status.csv")
    peaks["system"] = peaks["system"].str.replace(" monomers", " mon.", regex=False)
    add_dataframe_table(doc, "Table S1: PVDF loss-maximum status", peaks,
                        ["system", "temperature_K", "peak_frequency_ghz", "peak_status", "interior", "lower_edge", "upper_edge", "failed_qc", "included_in_fit", "exclusion_reason"],
                        page_break=False, source_name="table_s1_pvdf_peak_status.csv")
    literature = pd.read_csv(TABLES / "table_s2_native_frequency_literature.csv")
    add_dataframe_table(doc, "Table S2: Native-frequency literature observables", literature,
                        ["citation", "method", "observable", "frequency_range", "sample", "comparison_use_and_limit"],
                        source_name="table_s2_native_frequency_literature.csv")
    density = pd.read_csv(TABLES / "table_s3_density_breakpoint_summary.csv")
    phase = pd.read_csv(TABLES / "room_temperature_25ghz_phase.csv")
    portrait = doc.add_section(WD_SECTION.NEW_PAGE)
    set_section_orientation(portrait, False)
    doc.add_paragraph("Table S3: Fitted parameters and confidence intervals", style="Heading 1")
    add_dataframe_table(doc, "Table S3a: Density breakpoint", density,
                        ["architecture", "tg_K", "bootstrap_ci95_low_K", "bootstrap_ci95_high_K", "bootstrap_ci95_width_K", "accepted_density_anchor"],
                        page_break=False, source_name="table_s3_density_breakpoint_summary.csv")
    add_dataframe_table(doc, "Table S3b: Room-temperature 25 GHz phase", phase,
                        ["system", "temperature_K", "M_storage_MPa", "M_loss_MPa", "phase_deg", "phase_sem_deg_n5"],
                        source_name="room_temperature_25ghz_phase.csv")
    if not final:
        doc.add_paragraph("VFT/Arrhenius and leave-one-temperature-out rows will be appended after the independent-relaxation campaign completes.")
    working = "" if final else "_WORKING"
    path = OUT / f"DMAx_Supplementary_Information_R2{working}.docx"
    doc.save(path)
    return path


def add_title(doc: Document, title: str, subtitle: str | None = None) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(title)
    r.bold = True
    r.font.size = Pt(16)
    if subtitle:
        p2 = doc.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r2 = p2.add_run(subtitle)
        r2.italic = True


def add_response(
    doc: Document,
    label: str,
    comment: str,
    response: str,
    pending: bool = False,
    comment_prefix: str = "Reviewer comment",
) -> None:
    p = doc.add_paragraph()
    r = p.add_run(label)
    r.bold = True
    r.font.size = Pt(12)
    q = doc.add_paragraph()
    qr = q.add_run(comment_prefix + ": " + comment)
    qr.italic = True
    a = doc.add_paragraph()
    ar = a.add_run("Response: " + response)
    if pending:
        ar.font.highlight_color = WD_COLOR_INDEX.YELLOW
        ar.font.color.rgb = RGBColor(192, 0, 0)


def build_response(final: bool = False, context: dict[str, object] | None = None) -> Path:
    doc = Document()
    set_doc_defaults(doc)
    add_title(doc, "Response to Reviewer — Second Revision", "High-throughput computational dynamic mechanical analysis with DMAx")
    doc.add_paragraph("We thank the reviewer for identifying the experiment-anchor circularity. We agree with all major and minor comments. " + ("All required revision analyses and the scoped feasibility assessment are complete. The latter is documented transparently below but is not used to make a VFT-derived glass-transition claim." if final else "This working response contains the completed static and density analyses and clearly marks the active equilibrium-relaxation campaign as pending."))
    add_response(
        doc,
        "M1: experiment-anchor dependence",
        "With T_ref set to the experimental Tg and literature C1/C2, the extrapolated Tg is strongly constrained toward the anchor: near Tg the universal WLF slope is ~C1/C2 ≈ 0.34 decades/°C, so even an order-of-magnitude error in the simulated alpha-relaxation frequency shifts the result by only a few °C. Agreement within 2–12 °C is close to guaranteed by construction. Please address this by at least one of: (a) a sensitivity test displacing the anchor by ±20 °C and reporting how the output tracks it; (b) an independent C1/C2 or VFT fit from simulated tau_alpha(T) over an expanded window; (c) a fully computational anchor (e.g., the density-based Tg of Fig. S3) so the pipeline contains no experimental input; or (d) validation at native frequencies (see M4).",
        "We agree. We implemented the anchor-sensitivity, computational-density-anchor, and native-frequency alternatives. We additionally completed a scoped equilibrium-relaxation feasibility assessment, but its acceptance tests do not support a 100 s VFT extrapolation; it is therefore documented in this response rather than used as an additional Tg claim. The original experiment-anchored result is no longer presented as an independent prediction, and no predictive-superiority claim is retained.",
    )
    add_response(doc, "M1(a): anchor sensitivity", "Option (a): displace the anchor by −20, 0, and +20 °C and report input–output tracking.", "Completed. Under the corrected Tg+50 K convention, input-versus-output slopes are 0.937 (100×10 system) and 0.905 (2×1600 system); ±20 °C in the anchor produces approximately ±18–19 °C in the output. We now state that the prior agreement was largely imposed by construction and retain the curves only as sensitivity checks.", comment_prefix="Implementation item")
    if final:
        assert context is not None
        add_response(doc, "M1(b): independent simulated relaxation", "Option (b): fit VFT behavior from simulated tau_alpha(T) over an expanded window.", "We completed a deliberately bounded feasibility assessment: three independent 450 K parents per system, branches from 280 to 420 K, and cumulative 2, 5, and nominal 10 ns NVT production. Backbone Fs(q,t) was evaluated at the three-parent structure-factor peak q=1.18 Å−1, with CF₂ orientational C1(t) as an independent check; the primary time was the direct Fs=1/e crossing. The prespecified gate required at least five resolved temperatures, at least two decades of accepted time span, monotonic slowing, a physical T0, and leave-one-temperature-out stability within 25 K. " + str(context["relaxation_sentence"]) + " The lowest-temperature large-system trajectories require 32–44 ns merely to satisfy the conservative Trun≥5τα resolution gate, so a nominal 20 ns extension would still fail. We therefore do not continue this resource-intensive route and do not report its diagnostic parameter values or a VFT-derived Tg in the manuscript or SI. The campaign record is included below solely to make this decision auditable.", comment_prefix="Implementation item")
        add_response(doc, "M1(c): computational density anchor", "Option (c): use the density-based Tg as a fully computational reference anchor.", "Completed. The existing 100×10 sweep gives Tg=264.42 K (95% CI 259.29–266.44 K). " + str(context["density_sentence"]) + f" The large-system result {context['density_status']}. The density-anchored WLF calculation remains a sensitivity only because its DMA maximum is edge-censored.", comment_prefix="Implementation item")
    else:
        add_response(doc, "M1(b): independent simulated relaxation", "Option (b): fit VFT behavior from simulated tau_alpha(T) over an expanded window.", "New simulations are in progress in the full two-system campaign: three 450 K parents per system; branches at 280–420 K; adaptive 2/5/10/20 ns NVT production; backbone Fs(q,t) at the replicate-averaged parent-state peak q=1.18 Å−1; and CF₂ orientational C1(t). VFT and Arrhenius fits will be reported only under the preregistered resolution, span, monotonicity, physical-T0, and leave-one-out criteria. [FINAL RESULTS PENDING ACTIVE SIMULATIONS]", pending=True, comment_prefix="Implementation item")
        add_response(doc, "M1(c): computational density anchor", "Option (c): use the density-based Tg as a fully computational reference anchor.", "Completed. The existing 100-chain×10-monomer sweep gives Tg=264.42 K with 95% CI 259.29–266.44 K, satisfying the interior-breakpoint, branch-support, and <25 K interval criteria. The protocol-matched 2×1600 sweep was completed but rejected by the preregistered criteria: its formal breakpoint lies above the sampled range and its 95% interval is 109.77 K wide. The density-anchored WLF calculation is retained only for the accepted small-system anchor and remains a sensitivity because its DMA maximum is edge-censored.", comment_prefix="Implementation item")
    add_response(doc, "M1(d): native-frequency validation", "Option (d): validate at native frequencies.", "Completed as a literature-only analysis. We compare M* directly with longitudinal BLS/ultrasonic quantities and compare CF2 orientational relaxation with dielectric spectra only as a distinct segmental observable. No equivalent neat amorphous-PVDF 25 GHz mechanical phase measurement was found, so the literature establishes scale and trends rather than exact agreement.", comment_prefix="Implementation item")
    add_response(doc, "M2: predictive-superiority claims", "The statements that DMAx \"reduces the absolute Tg prediction error by 21.5 °C\" and is \"77–91% closer to experiment than traditional computational density-based methods\" must be removed or substantially qualified: an experiment-anchored extrapolation cannot be fairly benchmarked against a blind prediction. These claims may be reinstated if M1(b) or M1(c) is implemented. The Abstract should match the more careful framing already partially present in the Discussion.", "Completed. The Abstract, Results, Discussion, Conclusions, and captions no longer claim superior Tg accuracy. We did not reinstate the claims. The 15% cost statement was moved to the SI and qualified as workload/hardware specific.")
    add_response(doc, "M3: edge-censored maxima", "The Methods note the apparent loss maximum \"often occurs near the upper edge of the simulated frequency window.\" If edge-censored rather than resolved, the one data-derived ingredient of the extrapolation is unreliable. Please state, per system and temperature, whether the maximum lies strictly inside the 10–500 GHz window, and flag or exclude edge-censored points.", "Completed. Table S1 contains interior/lower_edge/upper_edge/failed_qc/included_in_fit/exclusion_reason fields. The audit finds 39/40 maxima at 500 GHz and one interior point. All edge and failed-QC maxima are excluded; no temperature-dependent peak fit is attempted.")
    add_response(doc, "M4: GHz/MHz literature", "Rather than extrapolating ten-plus decades down to conventional DMA — the step that forced the anchoring in M1 — the authors should compare simulated GHz observables against experiments operating at or near those frequencies: Brillouin light scattering (~1–30 GHz longitudinal modulus, with a Poisson-ratio conversion or a longitudinal simulation mode), broadband dielectric spectroscopy (alpha-relaxation frequency–temperature maps to MHz–GHz, comparable to the simulated f_alpha(T) without any WLF anchoring), and picosecond-ultrasonic or MHz ultrasonic/QCM data as intermediate rungs. A literature-only comparison using published PVDF data would suffice, noting sample morphology (typically semicrystalline).", "Completed in a new native-frequency discussion, Figure S7, and Table S2, which retains 19 primary studies after an expanded search and records each frequency range, observable, morphology, and comparison limit. Mechanical longitudinal modulus, dielectric loss, mixed segmental relaxation, and acoustic attenuation are not treated as interchangeable. The closest numerical BLS benchmarks imply M≈11.7 GPa for semicrystalline alpha-PVDF at 20 °C and ≈2.2 GPa for molten PVDF at 180 °C, with morphology/temperature caveats. A targeted search found no neat, fully amorphous PVDF measurement of the equivalent 25 GHz complex longitudinal phase, so no exact-agreement claim is made.")
    add_response(doc, "M5: PDMS", "PDMS validation (suggestion, not a requirement). The PDMS master-curve results shown in the response letter (−129.1 / −135.4 °C vs. −123 °C experimental) directly support the paper's claims; I encourage including them in this paper's SI rather than deferring to a follow-up.", "Completed without new simulations. Figure S8 restores the existing PDMS response and labels −129.1/−135.4 °C as experiment-anchored consistency checks, not blind validation; its peak censoring and QC are reported.")
    add_response(doc, "m1: 25 GHz phase", "The discussion of the simulated phase lag at 25 GHz versus experimental expectations (previous Minor Comment 7) still does not appear in the manuscript; a brief quantitative statement would suffice.", "Completed. At 297.124 K, δ=arctan(M″/M′) is 18.58±0.37° and 20.04±0.63° for the small and large PVDF systems, respectively (SEM, n=5).")
    add_response(doc, "m2: numbering and typographical audit", "Verify SI figure numbering (the response letter credits \"Fig. S3\" for the corrected modulus behavior, but S3 in the manuscript is the density-based Tg analysis) and correct typographical errors, e.g., \"workflwow,\" \"After identify the optimal strain size,\" \"Tgwindow.\"", "Completed. The revision also resolves 100×10 versus 10×100 labels, actual equilibration durations, unsupported entanglement language, duplicate Meng reference, density morphology wording, Tg+43 versus Tg+50, finite-amplitude versus linear claims, and every fixed-lateral use of Young’s modulus.")
    doc.add_paragraph("Simulation scope and final decision: the missing large-system part of M1(c) and the bounded M1(b) feasibility assessment were the only new simulations. No additional DMA frequency grid, M4 simulation, PDMS simulation, phase calculation, or minor-comment simulation is needed. Because M1(a), M1(c), M1(d), M3, and M4 independently address the review, no additional VFT production is required for this revision.")
    if final:
        decision = context["m1b_decisions"].copy()
        decision["system"] = decision["system"].map({"small": "100 chains × 10 monomers", "large": "2 chains × 1600 monomers"})
        decision["decision"] = "not used for a Tg claim"
        add_dataframe_table(
            doc, "M1(b) feasibility record (response-only; no manuscript VFT claim)", decision,
            ["system", "resolved_temperatures", "relaxation_span_decades", "loo_Tg_range_K", "vft_accepted", "decision"],
            source_name="m1b_10ns_vft_decision.csv",
        )
    working = "" if final else "_WORKING"
    path = OUT / f"DMAx_R2_response{working}.docx"
    doc.save(path)
    return path


def build_cover_letter(final: bool = False, context: dict[str, object] | None = None) -> Path:
    doc = Document()
    set_doc_defaults(doc)
    add_title(doc, "Cover Letter — Second Revision")
    doc.add_paragraph("Dear Editors,")
    doc.add_paragraph(("Please find our second-revision package" if final else "Please find our working second-revision package") + " for “High-throughput computational dynamic mechanical analysis with DMAx.” We thank the reviewer for recognizing the substantive first revision and for identifying the remaining circularity in the experiment-anchored WLF comparison.")
    doc.add_paragraph("We have removed all headline Tg-accuracy superiority claims, audited every sampled loss maximum, corrected the fixed-lateral observable from Young’s modulus to the constrained longitudinal modulus M*, added a native-frequency PVDF literature comparison, restored PDMS as an explicitly anchored SI consistency check, and quantified the 25 GHz phase with replicate uncertainty. The anchor-displacement test shows directly that the prior agreement tracked its input. We also reanalyzed the existing density sweep with block-bootstrap uncertainty.")
    p = doc.add_paragraph()
    if final:
        assert context is not None
        r = p.add_run("New simulation results: ")
        r.bold = True
        p.add_run(
            str(context["density_sentence"])
            + f" This large-system result {context['density_status']}. "
            + "We also completed a bounded equilibrium-relaxation feasibility assessment. "
            + str(context["relaxation_sentence"])
            + " Its details are supplied in the point-by-point response; it is not used as a manuscript result."
        )
    else:
        r = p.add_run("Working-package status: ")
        r.bold = True
        p.add_run("the protocol-matched large-system density sweep is complete and fails its preregistered breakpoint criteria, while the two-system equilibrium-relaxation/VFT campaign is actively running on NERSC allocation m5397. The manuscript, SI, response, and Figure 4 therefore remain visibly labeled working drafts and will be finalized only after the adaptive production jobs and acceptance tests complete.")
    doc.add_paragraph("No additional oscillatory DMA grid, equilibrium-relaxation/VFT production, native-frequency simulation, PDMS simulation, or minor-comment simulation is required. The complete archive includes source CSVs, simulation manifests, random seeds, checksums, and reproducible analysis scripts.")
    doc.add_paragraph("Sincerely,\nRicardo Silva Buarque, on behalf of the authors")
    working = "" if final else "_WORKING"
    path = OUT / f"DMAx_R2_cover_letter{working}.docx"
    doc.save(path)
    return path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--final", action="store_true", help="Build submission-final files from completed simulation outputs.")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    context = final_result_context() if args.final else None
    paths = [
        build_manuscript(False, args.final, context), build_manuscript(True, args.final, context),
        build_si(args.final, context), build_response(args.final, context), build_cover_letter(args.final, context),
    ]
    for path in paths:
        print(path)


if __name__ == "__main__":
    main()
