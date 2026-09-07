# Extracted text: supplementary_information.docx


High-throughput computational dynamic mechanical analysis with DMAx

Supplementary Information

Ricardo Silva Buarque1,2, Beneen Fune3, Sasawat Jamnuch3,4 and Tod A Pascal1,2,3*

1Program in Material Science and Engineering, University of California San Diego, San Diego, CA, 92093, United States of America

2Sustainable Power and Energy Center, University of California San Diego, San Diego, CA, 92093, United States of America

3Aiiso Family Department of Chemical and NanoEngineering, University of California San Diego, San Diego, CA, 92093, United States of America

4Microscopy and Microanalysis Research Group, National Institute of Standards and Technology, Gaithersburg, MD, 20899, United States of America

*corresponding author: tpascal@ucsd.edu

Supplementary Figure 1. Energy and density of the supplementary PVDF and PDMS configurations during equilibration. (a) Energy evolution is reported relative to the median energy of the final fixed-cell NVT stage so that systems with different force-field baselines can be compared on the same axis. (b) Density evolution is shown over the same staged equilibration protocol. Line style identifies the PVDF 10-chain/100-monomer system, PDMS OPLS-AA, PDMS HUANG, and PDMS DREIDING series; color identifies the equilibration stage. Final NVT densities were PVDF 10 chains, 100 monomers/chain = 1.453 g/cm3; PDMS 10 chains, 100 monomers/chain (OPLS-AA) = 0.993 g/cm3; PDMS 10 chains, 100 monomers/chain (HUANG) = 0.901 g/cm3; PDMS 10 chains, 100 monomers/chain (DREIDING) = 1.045 g/cm3.

Supplementary Figure 2. Raw 10–500 GHz PVDF constrained-longitudinal response used for the censoring audit. Sampled loss maxima are marked by status; upper- and lower-boundary maxima are censored and excluded from peak fitting. Thirty-nine of forty PVDF maxima occur at 500 GHz and only one is interior, so the grid does not resolve a usable temperature-dependent loss-peak series.

Supplementary Figure 3. Density-based PVDF glass-transition benchmarks. The 100×10 breakpoint is 264.42 K (−8.73 °C; 95% CI 259.29–266.44 K). The protocol-matched 2×1,600 density sweep gives only a formal two-line intersection at 354.55 K (81.40 °C), above the 338.15 K sampled limit, with a 95% moving-block-bootstrap interval of 248.57–358.34 K. This large-system result was rejected by the preregistered density-anchor criteria.

Supplementary Figure 4. Workload-specific cost audit for the submitted PVDF calculations. The reported runtime difference depends on the system sizes, requested temperature/frequency grids, equilibration included in each path, hardware, and scheduler configuration. It is not interpreted as a general 15% algorithmic speedup.

Supplementary Figure 5

Anchor sensitivity and PVDF peak-censor diagnostics. Panel a uses the corrected original Tg+50 K WLF reference convention. The approximately unit slopes demonstrate that the submitted agreement was largely imposed by the anchor. Panel b shows the per-temperature sampled maximum and its censoring status.

Supplementary Figure 6

Backbone structure-factor selection for the exploratory equilibrium-relaxation feasibility assessment. The principal backbone-carbon peak occurs at q=1.18 Å−1 in the average of three independent 450 K parent structures for both primary systems (128 reciprocal-space directions per parent). This structural selection check does not provide a VFT-derived Tg and is not used for a manuscript glass-transition claim.

Supplementary Figure 7

Native-frequency comparison ladder. Mechanical longitudinal modulus/velocity/attenuation and dielectric relaxation are kept as distinct observable classes. The literature establishes frequency scale and qualitative trends; it does not provide a directly equivalent neat amorphous-PVDF 25 GHz phase measurement.

Supplementary Figure 8

Existing PDMS high-frequency response, experiment-anchored WLF consistency checks, and peak censor/QC audit. The −129.1 and −135.4 °C values use experimental-reference anchors and are not blind validation. No new PDMS simulations were run.

Table S1: PVDF loss-maximum status

Machine-readable source: table_s1_pvdf_peak_status.csv

Table S2: Native-frequency literature observables

Machine-readable source: table_s2_native_frequency_literature.csv

Table S3: Fitted parameters and confidence intervals

Table S3a: Density breakpoint

Machine-readable source: table_s3_density_breakpoint_summary.csv

Table S3b: Room-temperature 25 GHz phase

Machine-readable source: room_temperature_25ghz_phase.csv


## Table 1


system | temperature_K | peak_frequency_ghz | peak_status | interior | lower_edge | upper_edge | failed_qc | included_in_fit | exclusion_reason

100 chains × 10 mon. | 300 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

100 chains × 10 mon. | 307 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

100 chains × 10 mon. | 314 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

100 chains × 10 mon. | 321 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

100 chains × 10 mon. | 328 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

100 chains × 10 mon. | 335 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

100 chains × 10 mon. | 342 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

100 chains × 10 mon. | 349 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

100 chains × 10 mon. | 356 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

100 chains × 10 mon. | 363 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

100 chains × 10 mon. | 370 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

100 chains × 10 mon. | 377 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

100 chains × 10 mon. | 384 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

100 chains × 10 mon. | 391 | 323.7 | interior | True | False | False | False | True | nan

100 chains × 10 mon. | 398 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

100 chains × 10 mon. | 405 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

100 chains × 10 mon. | 412 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

100 chains × 10 mon. | 419 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

100 chains × 10 mon. | 426 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

100 chains × 10 mon. | 433 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 300 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 307 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 314 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 321 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 328 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 335 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 342 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 349 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 356 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 363 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 370 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 377 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 384 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 391 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 398 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 405 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 412 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 419 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 426 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge

2 chains × 1600 mon. | 433 | 500 | upper_edge | False | False | True | False | False | maximum_at_upper_frequency_edge


## Table 2


citation | method | observable | frequency_range | sample | comparison_use_and_limit

Wang et al. | Brillouin light scattering | mechanical longitudinal response | GHz | unstretched and uniaxially stretched semicrystalline PVDF film | Unstretched-film response treated as isotropic; drawing produces strong directional changes.

Wang et al. | temperature-dependent Brillouin light scattering | elastic constants | GHz | unstretched/stretched PVDF and PVDF-PMMA blends | Elastic constants and their temperature dependence vary with orientation and amorphous matrix.

Sato et al. | Brillouin light scattering | longitudinal acoustic velocity; M=rho*cL^2 | 6–40 GHz | bulk/AAO-confined semicrystalline alpha-PVDF and melt | At 20 C, cL=2480 m/s and rho=1900 kg/m3 imply M=11.69 GPa; at 180 C, cL=1220 m/s and rho=1490 kg/m3 imply M=2.22 GPa.

Zhou et al. | forced Brillouin scattering | longitudinal sound velocity and C11 | order of 10 GHz | standard semicrystalline PVDF included in a comparative polymer panel | A contemporary high-frequency longitudinal comparison that places high-crystallinity PVDF in the high-C11 group; no equivalent complex phase or amorphous-PVDF value is reported in the article text.

Osaki | microwave dielectric spectroscopy | dielectric constant and loss | 4–13 GHz | oriented semicrystalline PVDF films | Dielectric loss and anisotropy decrease with frequency; observable is not a mechanical modulus.

Osaki | temperature-dependent microwave dielectric spectroscopy | dielectric loss | 4 GHz | uniaxially stretched PVDF film, 30–102 C | Loss rises sharply with temperature as the dielectric alpha process shifts; ageing/orientation matter.

Kulek et al. | coaxial dielectric spectroscopy | dielectric absorption and electromechanical resonances | 1 MHz–1 GHz | poled and annealed PVDF-type foils | Absorption/resonance positions depend strongly on poling and annealing; not interchangeable with longitudinal mechanical loss.

Tuncer et al. | broadband dielectric spectroscopy | distribution of dielectric relaxation times | sub-Hz–MHz source spectra | alpha-phase semicrystalline PVDF | Separates amorphous and crystalline relaxation contributions; terminology differs across literatures.

Mijovic et al. | dielectric spectroscopy | dipole reorientation and morphology-resolved relaxation | wide temperature/frequency range; limits not stated in abstract | pure PVDF and PVDF/PMMA blends with crystalline, interphase, and liquid-like amorphous regions | In pure PVDF, amorphous-interphase and liquid-like amorphous dynamics are dielectrically indistinguishable and form one non-Arrhenius mechanism; blend results are not neat-PVDF numerical targets.

Sy and Mijovic | broadband dielectric relaxation spectroscopy | reorientational dynamics of amorphous and crystalline PVDF segments | 11 decades | wholly amorphous, crystalline, and crystallizing PVDF/PMMA blends | Separates alpha_a, alpha_m, and alpha_c processes and demonstrates confinement-dependent crossover; composition prevents direct numerical use for neat amorphous PVDF.

Jiang et al. | broadband dielectric spectroscopy | Cole-Cole/Havriliak-Negami relaxation processes | 20 Hz–5 MHz | hot-pressed semicrystalline PVDF film, 20–200 C | Separates amorphous-segment, crystalline, and charge-hopping/interphase contributions and reports non-single thermally activated behavior; it is an intermediate-frequency morphology check.

Sencadas et al. | dynamic mechanical and dielectric spectroscopy | mechanical/dielectric segmental relaxation | Hz-range experiments | unstretched/stretched semicrystalline PVDF | The amorphous main process is called beta in this convention; stretching reshapes strength and spectrum.

Kaszynska et al. | dielectric, mechanical, and proton-NMR spectroscopy | segmental relaxation time | 1 Hz–1 MHz mechanical/dielectric; 90 MHz NMR | hot-pressed semicrystalline PVDF film and PVDF powder | Technique-specific relaxation times show the same non-Arrhenius trend and fit one VFT law; the samples remain semicrystalline and the observables are projections of segmental dynamics, not identical responses.

Singh et al. | dielectric spectroscopy | conductivity and dielectric loss | 0.1 kHz–10 MHz | solution-grown and uniaxially stretched PVDF, 77–400 K | Maps alpha_c, alpha_a and beta dielectric processes and processing dependence.

Guney | ultrasonic pulse methods | complex longitudinal/transverse elastic constants | 2 MHz | PVDF, -20–100 C | Longitudinal loss has one reported peak at 42 C; transverse response has peaks at 28, 60 and 94 C.

Kwan et al. | pulse echo-overlap/height | velocity and attenuation | 10 MHz | PVDF and two fluoropolymers, 170–300 K | Velocity-slope discontinuities coincide with sharp attenuation increases.

Bloomfield et al. | acoustic transmission/reflection | velocity and attenuation | 0.5–12 MHz | commercial PVDF and P(VDF/TrFE) films | Provides MHz acoustic scale; morphology and transducer-film processing limit direct comparison.

Ciocci Brazzano et al. | broadband dielectric spectroscopy | dielectric relaxation | 10 Hz–10 MHz | commercial stretched/poled PVDF films, free and clamped, 278–308 K | A dielectric peak above 100 kHz follows Arrhenius behavior; clamping separates electromechanical contributions but does not make the loss a longitudinal modulus.

Mori et al. | terahertz time-domain spectroscopy | complex dielectric response, phonons, broad relaxation | 0.2–6 THz | semicrystalline form-II PVDF | Extends the frequency ladder above DMAx; crystalline phonons and a broad amorphous-fraction feature prevent direct mechanical-phase comparison.


## Table 3


architecture | tg_K | bootstrap_ci95_low_K | bootstrap_ci95_high_K | bootstrap_ci95_width_K | accepted_density_anchor

PVDF_100chains_10monomers | 264.4 | 259.3 | 266.4 | 7.151 | True

PVDF_2chains_1600monomers | 354.6 | 248.6 | 358.3 | 109.8 | False


## Table 4


system | temperature_K | M_storage_MPa | M_loss_MPa | phase_deg | phase_sem_deg_n5

100 chains, 10 monomers/chain | 297.1 | 1721 | 578.2 | 18.58 | 0.368

2 chains, 1600 monomers/chain | 297.1 | 1303 | 475.3 | 20.04 | 0.6252
