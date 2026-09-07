# Extracted text: DMAx_npj_comp_mat_R2_marked.pdf


## Page 1

High-throughput computational dynamic mechanical analysis with DMAx
Ricardo Silva Buarque1,2, Beneen Fune3, Sasawat Jamnuch3,4 and Tod A Pascal1,2,3*
1Program in Material Science and Engineering, University of California San Diego, San Diego,
CA, 92093, United States of America2Sustainable Power and Energy Center, University of California San Diego, San Diego, CA,
92093, United States of America3Aiiso Family Department of Chemical and NanoEngineering, University of California San
Diego, San Diego, CA, 92093, United States of America4Microscopy and Microanalysis Research Group, National Institute of Standards and
Technology, Gaithersburg, MD, 20899, United States of America
*corresponding author: tpascal@ucsd.edu
Abstract
Dynamic Mechanical Analysis (DMA) is a foundational technique for characterizing polymer
viscoelasticity,  but  conventional  instruments  access  a  limited  frequency  window.  Here  we
introduce DMAx, a high-throughput atomistic nonequilibrium molecular-dynamics workflow for
tensor-resolved high-frequency mechanical observables. The workflow automates strain- and
cycle-convergence tests, first-harmonic virial-stress parsing, replicate-seed uncertainty estimates,
and temperature–frequency sweeps. We demonstrate DMAx for two amorphous poly(vinylidene
fluoride) (PVDF) systems modeled with OPLS-AA. The fixed-lateral axial calculations yield a
complex constrained longitudinal modulus M*, not Young’s modulus. An audit of the submitted
10–500 GHz loss surfaces finds 39 of 40 sampled maxima at the 500 GHz boundary and only one
interior maximum; these data are therefore retained as censored high-frequency response rather
than  used  as  a  resolved  α-peak  series.  The  previously  reported  experiment-anchored  WLF
extrapolation is retained only as a sensitivity check: shifting its input anchor by ±20 °C shifts the
output by approximately ±18–19 °C. DMAx is consequently presented as a reproducible high-
frequency observable workflow with explicitly separated experiment-anchored and computational
glass-transition checks, rather than as evidence of superior Tg prediction accuracy.

## Page 2

Introduction
The study of material behavior under dynamic conditions is important across scientific and
engineering disciplines. Dynamic Mechanical Analysis (DMA) probes viscoelastic response by
imposing a sinusoidal stress or strain and measuring the conjugate strain or stress under controlled
temperature and frequency. In a stress-controlled convention, the strain is in phase for an ideal
elastic solid and lags by 90° for an ideal viscous liquid; viscoelastic materials show an intermediate
phase angle δ.2 The corresponding sign convention must be stated when reporting a complex
modulus.
DMA provides a storage component, loss component, and loss tangent for the specified
loading mode. For a strain-controlled modulus with stress amplitude σmax, strain amplitude εmax,
and stress–strain phase angle δ, the components are defined by Equation 1. The symbol for the
complex modulus depends on the boundary condition: the fixed-lateral axial simulations in this
work use M*, whereas an isotropic Young’s modulus E* is only a derived quantity where explicitly
stated.
M′ = (σmax/εmax) cos δ                                                                    (1.1)
M″ = (σmax/εmax) sin δ                                                                    (1.2)
tan δ = M″/M′                                                                             (1.3)
The storage modulus reflects the elastic component of a material’s viscoelastic behavior,
quantifying its ability to store mechanical energy during cyclic deformation and serving as a
measure of intrinsic stiffness.3 This parameter exhibits a notable dependence on the frequency of
the applied load, often increasing with higher deformation rates. In contrast, the loss modulus
captures the viscous response, delineating the fraction of mechanical energy dissipated as heat and
characterizing the material’s damping capacity. Both moduli demonstrate sensitivity to variations

## Page 3

in frequency and temperature, underscoring the dynamic nature of viscoelastic materials. The loss
tangent, defined as the ratio of the loss modulus to the storage modulus, provides a dimensionless
metric of energy dissipation relative to energy storage, thereby offering key insights into a
material’s  damping  performance.  By  evaluating  these  moduli  across  differing  time  scales,
temperatures, and loading frequencies, one can probe essential phenomena such as viscoelasticity,
glass transition, molecular relaxation, and energy dissipation. The breadth of information revealed
through  such  analyses  underscores  the  appeal  of  DMA  for  comprehensive  mechanical
characterization. Nevertheless, several experimental challenges persist, particularly regarding
sensitivity, reproducibility, and the accurate interpretation of complex material responses.
One challenge arises from the instrument’s inertia: the energy required to overcome it
during  oscillatory  loading  can  be  inadvertently  transferred  to  the  sample  as  latent  heat,
complicating efforts to maintain thermal stability. To mitigate this, samples are typically housed
within a heat-controlled chamber during DMA; however, the operational temperature range of
these chambers is often restricted, making it difficult to regulate temperature under high-frequency
stress  conditions,  particularly  for  viscous  materials.4 Dimensional  inaccuracies  in  sample
preparation—commonly on the order of micrometers in rheometric setups—further compromise
measurement fidelity, given the geometry-sensitive nature of viscoelastic property determination.
These factors, compounded by the mechanical actuation limits of rheometers, confine the reliable
perturbation frequency of most DMA systems to approximately 1 kHz 5. Consequently, high-
frequency mechanical characterization of materials such as polymers and microporous frameworks
remains scarce, impeding progress in domains where such properties are critical—including
ultrasound-triggered  drug  delivery  systems6 and  technologies  operating  in  the  megahertz  to
gigahertz frequency spectrum for signal processing7.

## Page 4

Time–temperature superposition (TTS) can extend a measured viscoelastic window when
a material is thermorheologically simple: isothermal curves are shifted using a temperature-
dependent factor described, for example, by WLF or Arrhenius behavior.8,9 A defensible master
curve requires overlapping response features and shift factors that are not imposed by the value
being predicted. Extrapolation over many decades, especially from GHz atomistic observables to
conventional DMA frequencies, must therefore be tested rather than assumed.
Computational dynamic-mechanical approaches provide direct access to high-frequency
response  regimes  that  are  difficult  for  conventional  DMA.  Tens-of-megahertz  to  gigahertz
oscillatory simulations are tractable, but extrapolation to 0.01–1,000 Hz is justified only when the
simulated  data  resolve  a  temperature-dependent  relaxation  series  and  the  shift  model  is
independently constrained. The submitted 10–500 GHz DMAx grid does not meet that condition
and is retained here as censored native-frequency response.
In atomistic Molecular Dynamics (MD), a system can be subjected either to an imposed
periodic  strain  followed  by  direct  analysis  of  the  tensor-resolved  stress  response,  or  to
equilibrium/relaxation  analyses  from  which  frequency-dependent  moduli  are  inferred.  Prior
simulation studies relevant to this objective fall into several related but distinct categories. The
primary  class  uses  density,  specific-volume,  or  pressure–volume–temperature  trajectories  to
estimate glass-transition temperatures rather than dynamic moduli, including early MD-based
estimates of polymer glass-transition temperatures10, atomistic studies of glass transition in model
polyamides and related polymers11,12, and more recent high-throughput GPU-accelerated screening
workflows for polymer thermophysical properties 13. Related multiscale simulation efforts have
also examined static and dynamic mechanical properties of crosslinked polymer matrices in
conjunction with experiments14. A second class estimates viscoelastic response from equilibrium

## Page 5

or  relaxation  information;  for  example,  Vladkov  and  Barrat  compared  Green–Kubo,
nonequilibrium MD, and Rouse-mode analyses for a model unentangled polymer melt 15, while
Iwaoka  et  al.  developed  a  relaxation-mode-analysis  framework  for  estimating  polymer-melt
relaxation  moduli  over broad time  scales16. A third,  more  directly  analogous class imposes
oscillatory deformation or analyzes cyclic stress responses. Ghajar et al. applied all-atom MD to
the dynamic mechanical analysis of a PVDF/ionic-liquid bucky-gel actuator electrolyte, reporting
frequency-dependent storage-modulus and viscosity trends in tensile and shear modes17. Ebrahimi
et  al.  more  recently  simulated  the  dynamical  mechanical  analysis  of  1,4-polybutadiene  and
compared Green–Kubo-derived moduli with moduli extracted from cyclic stress time series 18.
Finally, automated polymer-simulation frameworks such as RadonPy and the Polymer Structure
Predictor have advanced high-throughput structure generation and property prediction, although
they were not designed specifically as tensor-resolved oscillatory-DMA workflows19,20.
DMAx builds on prior atomistic oscillatory NEMD and viscoelastic-simulation studies by
adding an automated, reproducible workflow for selecting strain amplitude and cycle count,
parsing tensor-resolved harmonic stress responses, estimating uncertainty from replicate velocity
seeds, and applying a common protocol across frequency and temperature sweeps. The resulting
MHz–GHz  quantities  are  high-frequency  atomistic  observables,  not  direct  substitutes  for
conventional low-frequency DMA measurements. In the fixed-lateral axial mode used here, the
reported complex response is the constrained longitudinal modulus M*=σzz*/εzz. DMAx also
records the simultaneous deviatoric response D*=2G*, allowing G*=D*/2 and K*=M*−4G*/3 to
be calculated; E* is derived only when an isotropic constitutive interpretation is defensible. These
distinctions permit like-for-like comparison with longitudinal acoustic experiments and prevent
the fixed-lateral response from being mislabeled as Young’s modulus.

## Page 6

Results
PVDF system equilibration
To demonstrate DMAx, we equilibrated two amorphous PVDF systems—100 chains of 10
monomers  (6,200  atoms)  and  2  chains  of  1,600  monomers  (19,216  atoms)—and  analyzed
uncertainty,  temperature–frequency  response,  and  relaxation  behavior.  PVDF  was  selected
because it is technologically important and has relevant atomistic NEMD, dielectric, ultrasonic,
and Brillouin-scattering literature. Because experimental PVDF is generally semicrystalline, the
present cells are morphology-limited amorphous models rather than replicas of a particular film.
Figure 1 shows the total-energy and density histories during the submitted equilibration
protocol;  both  observables  stabilize  during  the  final  NPT  and  fixed-cell  NVT  stages.
Supplementary Figure S1 separately reports an alternative PVDF architecture (10 chains of 100
monomers) and three PDMS force-field cases. Those supplementary systems are not relabeled or
substituted for the two primary PVDF systems.
Dynamic modulus response
After identifying a finite strain amplitude and cycle count that provide a resolvable first
harmonic, we fit the sinusoidal stress response. For fixed lateral cell dimensions, the ratio σzz*/εzz
is the complex constrained longitudinal modulus M*. Figure 2 therefore presents stress–strain
loops and M′ over the sampled temperature–frequency grid. The 6% amplitude is a finite-amplitude
operating point selected to balance signal and nonlinear diagnostics; the reported values are not
claimed to be infinitesimal-strain elastic constants.
High-frequency glass-transition features
Figure 3 shows M′, M″, and tan δ=M″/M′ at 25 GHz. These curves are high-frequency
response data and are not assigned directly to the conventional low-frequency glass transition. At
297.124 K (23.974 °C), δ=arctan(M″/M′) is 18.58±0.37° for the 100-chain/10-monomer system
and 20.04±0.63° for the 2-chain/1,600-monomer system (SEM over five velocity-seed replicates

## Page 7

propagated from tan δ). The broad temperature features are comparable only qualitatively with
other observables and morphologies; an experiment at conventional DMA frequency would probe
a very different timescale.
Independent relaxation and anchor-sensitivity analyses
The submitted WLF result cannot be interpreted as an independent Tg prediction because
its reference temperature was defined using the experimental Tg. Repeating that construction with
the anchor displaced by −20, 0, and +20 °C gives input-versus-output slopes of 0.937 and 0.905
for the small and large PVDF systems, respectively, under the corrected Tg+50 K convention.
Thus a ±20 °C change in the input moves the output by approximately ±18–19 °C. Figure 4 and
Supplementary Figure S5 present this sensitivity explicitly. The existing small-system density
sweep gives an independent breakpoint of 264.42 K (−8.73 °C), with a 95% moving-block-
bootstrap interval of 259.29–266.44 K. The protocol-matched 2×1,600 sweep gives only a formal
intersection at 354.55 K, above the sampled range, with a 248.57–358.34 K interval, and is rejected
by the preregistered density criteria. No global maximum of a shifted curve is used as an alpha
marker because the raw loss maxima are edge-censored.
Discussion
The OPLS-AA densities are below the 1.68 g cm−3 value reported for processed, high-
beta-phase  semicrystalline  PVDF  films.  That  experimental  value  is  a  crystallinity-analysis
reference and is not an amorphous equilibrium density. The discrepancy is therefore discussed in
terms of morphology, finite-cell relaxation, and possible force-field bias rather than as a like-for-
like density error. The PDMS density comparison in the Supplementary Information is retained
only  as  a  separate  force-field/system  consistency  observation.  Mechanical  agreement  is  not
invoked to excuse the morphology mismatch.

## Page 8

The  strain-amplitude  screen  (Figure  5)  identifies  6%  as  a  practical  finite-amplitude
operating point: smaller amplitudes do not resolve the oscillatory signal reliably, whereas larger
amplitudes show stronger changes in harmonic content, residual error, and fitted response. The
first-harmonic quantities at 6% are therefore reported as finite-amplitude dynamic observables.
They are not assumed a priori to be linear, and the higher-harmonic diagnostics remain part of the
acceptance record.
The cycle-count analysis (Figure 6) compares each trajectory prefix with the same 10-cycle
reference; it is a convergence check for the fitted finite-amplitude first harmonic, not a claim of a
general material relaxation time. For the 100-chain×10-monomer system, the selected 3-cycle
prefix gives M′=1.79 GPa, M″=0.60 GPa, and tan δ=0.334, compared with 1.95 GPa, 0.62 GPa,
and 0.317 at 10 cycles. For the 2-chain×1,600-monomer system, the selected 5-cycle prefix gives
M′=1.74 GPa, M″=0.59 GPa, and tan δ=0.338, compared with 1.70 GPa, 0.55 GPa, and 0.326 at
10 cycles. These selected counts apply only to the submitted fixed configurations, 25 GHz drive,
and 6% finite-amplitude operating point. At 25 GHz, three rather than ten cycles remove 280 ps
(560,000 MD steps) from the small-system production segment, while five rather than ten remove
200 ps (400,000 steps) from the large-system segment.
The axial virial-stress results are the complex constrained longitudinal response M*,
because the lateral cell dimensions are fixed during εzz. Across the submitted temperature–
frequency window, M′ spans approximately 0.93–3.27 GPa for the 100-chain/10-monomer system
and 0.74–2.56 GPa for the 2-chain/1,600-monomer system. The simultaneous deviatoric response
obeys  D*=2G*;  we  therefore  calculate  G*=D*/2  and  K*=M*−4G*/3.  An  isotropic
E*=9K*G*/(3K*+G*)  is  provided  only  as  a  derived  sensitivity  quantity,  with  the  isotropy

## Page 9

assumption  flagged.  The  previously  used  barostat-derived  Poisson  ratio  is  not  used.  This
formulation supports direct comparison of M* with longitudinal acoustic data.
At the fixed 25 GHz drive, the PVDF temperature sweep is best interpreted as a high-
frequency viscoelastic spectrum rather than as a direct measurement of the conventional low-
frequency glass transition. Both models show thermal softening in M′ and broad, comparatively
noisy loss behavior. The 100-chain×10-monomer system remains stiffer on average, while the 2-
chain×1,600-monomer system has a larger average tan δ in this dataset; the latter difference is not
assigned to entanglement or a unique molecular mechanism because architecture, cell size, and
morphology all change together. Features near approximately −20 °C and 25 °C are therefore not
assigned directly to the alpha glass transition. Since 25 GHz is more than ten orders of magnitude
above conventional DMA frequencies used to define experimental PVDF Tg near −35 °C, a low-
frequency alpha process would be sampled at a different temperature on the nanosecond timescale.
PVDF  dielectric  and  mechanical  studies  also  report  multiple  morphology-  and  frequency-
dependent relaxation processes, supporting the operational description of these curves as high-
frequency loss signatures rather than a direct Tg peak.
The experiment-anchored WLF curves are retained solely to demonstrate sensitivity and
consistency. Their apparent proximity to the experimental Tg is largely imposed by the reference-
temperature choice and must not be compared as a predictive advantage over a blind density
calculation. The original Williams–Landel–Ferry convention for C1=8.86 and C2=101.6 K is
referenced at Tg+50 K, not Tg+43 K. The submitted Tg+43 K calculation is reproduced in the
Supplementary Information for transparency and labeled as a legacy convention. No independent
VFT-based Tg is reported here; the computational density result is presented only with its own
breakpoint and uncertainty criteria.

## Page 10

Native-frequency  literature  provides  a  more  direct  scale  check  than  a  ten-decade
extrapolation. Brillouin studies show an isotropic longitudinal response in unstretched PVDF films
and strong orientation effects after drawing, and temperature-dependent measurements likewise
show morphology-dependent elastic constants.34,56 Sato et al. report GHz longitudinal velocities
and densities that imply M≈11.7 GPa for semicrystalline α-PVDF at 20 °C and ≈2.2 GPa for
molten PVDF at 180 °C; these bracket different morphologies and temperatures rather than define
an  exact  amorphous  target.57  A  recent  forced-Brillouin  comparison  likewise  places  highly
crystalline PVDF in a high-C11 group at frequencies of order 10 GHz, but does not report an
equivalent amorphous complex phase.69 Microwave dielectric studies span 4–13 GHz and show
strong temperature, orientation, poling, and annealing effects, but dielectric loss is compared only
with  the  CF2  orientational  correlation—not  numerically  equated  with  M″.58–61  Wide-band
dielectric studies of pure PVDF, hot-pressed films, and amorphous/crystallizing PVDF/PMMA
blends further separate amorphous, interphase, crystalline, and charge-transport contributions
rather than support a universal maximum.70–72 Sencadas et al. likewise show that relaxation
names and assignments differ across mechanical and dielectric PVDF literature and depend on
stretching and crystallinity.28 Kaszynska et al. combine mechanical, dielectric, and proton-NMR
relaxation  times  over  ten  decades  and  find  a  common  non-Arrhenius/VFT  temperature
dependence; this supports an orientational segmental check without making the observables
numerically identical.68 MHz ultrasonic studies provide intermediate longitudinal velocity, loss,
and  attenuation  rungs,  while  free-versus-clamped  dielectric  spectra  help  identify
electromechanical contributions.62–66 THz spectroscopy extends the scale above DMAx but is
dominated  by  morphology-dependent  phonon  and  broad  dielectric  features.67  No  directly
equivalent neat, amorphous-PVDF measurement of the 25 GHz mechanical phase angle was

## Page 11

identified; the comparison therefore establishes observable-specific scale and trends, not exact
agreement.
Overall, DMAx is supported here as an automated workflow for high-frequency, tensor-
resolved dynamic response with explicit convergence and censoring diagnostics. The revised
analysis does not claim superior Tg accuracy. Independent density and equilibrium-relaxation
routes are separated from experiment-anchored WLF checks, and all cross-frequency comparisons
are made by observable and morphology.
Methods
Fully atomistic simulations were performed with LAMMPS.32,33 The primary amorphous
PVDF cells comprised 100 chains of 10 monomers (6,200 atoms) and 2 chains of 1,600 monomers
(19,216 atoms) under periodic boundary conditions. The 1.68 g cm−3 build target was taken from
a processed semicrystalline PVDF reference and was used only to initialize packing; it is not
described  as  an  experimental  amorphous  density.25  OPLS-AA  was  used  for  the  reported
calculations, with the force-field and electrostatic settings specified below.36
Given a parameterized structure and DMA settings, DMAx calculates complex high-
frequency  response  at  user-specified  temperatures,  pressures,  and  frequencies.  The  high-
throughput  workflow  automates  equilibration,  finite-amplitude  selection,  cycle  convergence,
uncertainty  estimation,  temperature/frequency  sweeps,  peak-censor  diagnostics,  and  optional
relaxation  analysis  (Figure  8).  Fixed-lateral  axial  output  is  labeled  M*,  while  shear  and
isotropically derived quantities are labeled separately.
Input Selection & Structure Optimization
We provide multiple options for generating polymer systems in DMAx. For simple linear
homopolymers  and  supported  repeat-unit  chemistries,  the  workflow  integrates  with  the
PolymerStructurePredictor package of Sahu et al. 20 In this route, users provide a monomer or

## Page 12

repeat-unit SMILES string together with chain length, number of chains, target density or box
information, and other build parameters. This SMILES-based route is automated for supported
bonding patterns and atom-typing rules, but it should not be interpreted as guaranteed topology
generation for every arbitrary SMILES string without user inspection. More complex architectures,
unusual functional groups, mixed chemistries, additives, or unsupported bonding motifs may
require  user-supplied  structures,  manual  topology  checks,  or  custom  parameter  assignment.
DMAx therefore also accepts atomic structures in MSI Biograf (.bgf), Sybyl (.mol2), and Protein
Data Bank (.pdb) formats. Additional formats such as CIF and POSCAR are supported when
useful, although these formats generally lack explicit bonding information and therefore require
bond inference during preprocessing. Finally, users can directly supply pre-generated LAMMPS
data files, which is the most general route for systems prepared externally or parameterized with
non-default  force  fields32,33.  These  input  options  broaden  DMAx  beyond  the  automatically
generated cases considered here, including systems with impurities, mixed-chain compositions,
tailored bonded topologies, and user-defined force fields.
By  default,  the  automated  DMAx  parameterization  route  uses  OPLS-AA  when  no
alternative force field is specified. OPLS-AA has shown good transferability across many organic
and polymeric systems36, and its bonded terms, nonbonded parameters, and OPLS-style dihedral
form are directly compatible with the LAMMPS input styles used in this work. However, DMAx
itself is not restricted to OPLS-AA: any properly parameterized LAMMPS data file and compatible
input script can be used in the equilibration, oscillatory deformation, and analysis workflow. Full
automation  for  additional  force  fields  such  as  CHARMM,  AMBER,  COMPASS/class2,
DREIDING, or machine-learned interatomic potentials requires more than exchanging parameter
names38–42; the workflow must consistently map atom types, partial charges, bonded functional

## Page 13

forms, nonbonded mixing rules, 1-4 scaling conventions, long-range electrostatics, virial stress
definitions, and LAMMPS pair/bond/angle/dihedral styles. Thus, DMAx can already run non-
OPLS  systems  through  user-supplied  LAMMPS  inputs,  while  fully  automated  force-field
generation for each additional force field requires separate validation.
For the atomistic PVDF simulations reported here, bonded interactions were described with
harmonic bonds and angles and OPLS dihedrals, with special_bonds lj/coul 0.0 0.0 0.5 for OPLS-
compatible 1-4 scaling. Nonbonded interactions used geometric mixing with  lj/cut/coul/long;
long-range electrostatics were treated by particle-particle particle-mesh using  kspace_style pppm
1.0e-5, with real-space cutoffs of 10-11 A depending on the input set43. This treatment is especially
important for polar polymers such as PVDF, where partial-charge interactions can influence
density, chain packing, stress fluctuations, and the resulting storage modulus, loss modulus, and
loss tangent.
Each workflow run begins with minimization and staged equilibration, after which restart
files are reused for the submitted oscillatory sweeps. For both primary PVDF systems the actual
0.5 fs protocol was: 40 ps NVT heating from 1 K to 300 K, 100 ps anisotropic NPT relaxation at
300 K, 150 ps NPT annealing to 400 K, 150 ps NPT cooling to 300 K, 500 ps NPT density
relaxation, and a final 100 ps fixed-cell NVT hold. Figure 1 has been corrected to these durations.
Reuse of the resulting morphology reduces cost but means velocity-seed replicates quantify
stochastic trajectory uncertainty for a fixed configuration, not full configurational uncertainty.
The oscillatory protocol imposes sinusoidal strain and fits the first harmonic of the tensor-
resolved stress. Axial deformation may use fixed lateral dimensions, lateral pressure relaxation, or
volume-conserving  transverse  deformation;  the  present  main  axial  results  use  fixed  lateral
dimensions. The lock-in fit includes an offset, drift, and first through third harmonics. At the

## Page 14

selected 6% amplitude, the first-harmonic response is treated as a finite-amplitude complex
observable, and higher harmonics, signal-to-noise, R2, and drift are retained to diagnose departure
from an approximately sinusoidal response. The method is not described as an infinitesimal linear
modulus unless amplitude convergence independently supports that limit.
System size is treated as a convergence variable. The two primary systems are consistently
labeled 100 chains×10 monomers (6,200 atoms) and 2 chains×1,600 monomers (19,216 atoms);
the alternative 10-chain×100-monomer architecture appears only in supplementary comparisons.
Longer chains do not by themselves prove an equilibrated entanglement network on the sampled
timescale.  Axial  fixed-lateral  calculations  use  σzz  and  report  M*,  while  the  simultaneous
deviatoric signal is used to obtain G*. No unstable barostat-derived Poisson ratio is used for
conversion.
Strain Size Convergence
Because no universal simulated-DMA strain amplitude exists, DMAx screens amplitude
using first-harmonic resolution, residuals, drift, and higher-harmonic content. This procedure
selects a reproducible finite-amplitude operating point; it does not by itself identify a plastic-yield
boundary or prove infinitesimal linearity.
Increasing the simulation-cell size can improve signal resolution but raises computational
cost. DMAx therefore screens strain amplitude using the measured first-harmonic signal together
with residual, drift, and higher-harmonic diagnostics. The selected point is a workload-specific
finite-amplitude  compromise;  the  screen  does  not  define  the  maximum  strain  of  a  linear
viscoelastic  regime  or  imply  equivalence  to  the  much  smaller  strains  commonly  used  in
experiments.
For  the  submitted  convergence  analysis,  each  structure  underwent  10  cycles  across
amplitudes from 0.1% to 50%. M′, M″, tan δ, RMSE, R², offset, drift, and harmonic ratios were

## Page 15

evaluated together. The selected 6% point is the lowest practical compromise in these data and is
carried forward with its finite-amplitude qualification.
Number of Cycles Convergence
The cycle-count screen reduces unnecessary trajectory length while preserving the fitted
first-harmonic response at the selected finite-amplitude operating point. Ten cycles were generated
for the reference trajectory, and shorter prefixes were evaluated using the same fitting and quality-
control  procedure.  The  resulting  convergence  count  is  specific  to  each  submitted  PVDF
configuration and is not generalized to crystalline polymers or to other starting morphologies.
The 10-cycle trajectory is subdivided into prefixes containing 1 through 10 cycles. Each
prefix is fit independently and compared with the 10-cycle reference; the reported convergence
count is the earliest prefix satisfying the selected 10% relative-change and fit-quality criteria.
Error Quantification
DMAx next quantifies statistical uncertainty under the strain amplitude and production
length selected from the convergence analyses. This stage extends prior oscillatory MD studies
that often report a single cyclic trajectory or fitted modulus value.17,18 DMAx reports empirical
uncertainty directly rather than assuming ideal pressure-fluctuation scaling with atom count alone.
For each uncertainty calculation, the equilibrated structure is reused, velocities are reinitialized
from  a  Maxwell–Boltzmann  distribution  at  the  target  temperature,  and  the  same  sinusoidal
deformation  protocol  is  repeated  with  independent  velocity  seeds.  This  estimates  stochastic
trajectory uncertainty for a fixed amorphous morphology; it does not replace configurational
sampling from independently packed cells. The PVDF replicate calculations use axial virial stress,
6% strain, and 10, 15, 20, and 25 GHz for the 6,200- and 19,216-atom systems (Figure 10). Five
velocity-seed replicates were retained at each frequency. DMAx reports the replicate mean, sample

## Page 16

standard deviation, standard error, maximum absolute deviation, mean absolute deviation, and
coefficient of variation for each modulus metric.
Glass Temperature Analysis
The fixed-frequency temperature screen measures M′, M″, and tan δ at 25 GHz over 40
temperatures from 138.15 to 338.15 K for each primary PVDF system. These quantities are
reported as high-frequency response and are not assigned directly to low-frequency Tg. At 297.124
K, the phase angle is calculated as δ=arctan(M″/M′), with replicate uncertainty reported in Table
S3. The temperature screen and the separate 10–500 GHz surface do not yield a resolved α-peak
series.
Master Curve
For transparency, the WLF sensitivity analysis uses log10(aT)=−C1(T−Tref)/(C2+T−Tref)
and reduced frequency fr=f aT. The two literature conventions are (C1,C2)=(17.44,51.6 K) at
Tref=Tg and (8.86,101.6 K) at Tref=Tg+50 K.27 The submitted Tg+43 K variant is retained only
as a labeled legacy calculation. Anchors are displaced by −20, 0, and +20 °C, and both f=1/τ and
f=1/(2πτ) conventions are tabulated. No edge maximum is fit. The computational density analysis
is separately reported with an interior-breakpoint, branch-support, and bootstrap-width acceptance
test; it is not converted into a resolved mechanical loss-peak series.
log10(aT) = −C1(T−Tref) / [C2 + (T−Tref)]                                                   (2)
fred = f aT                                                                                  (3)
τα(T) = 1/fα(T)                                                                              (4)
τα(Tg) = 100 s                                                                               (5)
DMAx provides a reproducible workflow for high-frequency tensor-resolved response,
convergence tests, uncertainty estimates, censoring audits, and optional equilibrium-relaxation
analysis. The numerical cost comparison is reported only in the Supplementary Information and

## Page 17

qualified as specific to the submitted hardware, system sizes, requested sampling grids, and
inclusion of equilibration. It is not presented as a general algorithmic speedup or as compensation
for the different information returned by density and oscillatory workflows.
Data availability
All  figure  source  tables,  peak-status  records,  density-bootstrap  replicates,  literature-
observable  tables,  simulation  manifests,  random  seeds,  input  files,  software  versions,  and
checksums used for this revision are included with the resubmission archive and will be deposited
with the public repository. Large trajectories will be deposited subject to repository limits; the
analysis-ready correlation functions and fitted-parameter tables will be retained regardless.
Code availability
The workflow is openly available at github.com/atlas-nano/DMAx. The revision adds strict
sampled-maximum classification and fit exclusion for lower-edge, upper-edge, and failed-QC
peaks without changing the public configuration/API. The accompanying resubmission archive
contains  reproducible  scripts  for  anchor  sensitivity,  density  bootstrap,  complex-modulus
conversion, equilibrium correlations, and VFT/Arrhenius acceptance tests; these additions will
also be deposited with the public repository.
Acknowledgements
This research used resources of the National Energy Research Scientific Computing Center
(NERSC), a U.S. Department of Energy Office of Science User Facility operated under Contract
No. DE-AC02-05CH11231. This work used compute hours from NERSC ERCAP projects m4537
and m5397.
T.  A.  P.  discloses  support  for  the  research  of  this  work  from  the  National  Science
Foundation,  UCSD  MRSEC  DMR-2011924,  and  the  use  of  facilities  and  instrumentation
supported by the National Science Foundation through UCSD MRSEC DMR-2011924.

## Page 18

Author Contributions
T.A.P.  conceived  the  idea  and  supervised  the  project.  R.S.B.  created  the  workflow,
performed the simulations and analyzed the data. B.F. assisted in designing the workflow and
running the simulations. S.J. assisted in designing the simulations. The manuscript was written by
R.S.B. and T.A.P., with comments and consent from all authors.
Competing Interests
The authors declare no competing financial or non-financial interests.
References
1. Rochman, C. M. Plastics and priority pollutants: A multiple stressor in aquatic habitats.
Polymer 107, 27–34 (2016).
2. Patra, S., Ajayan, P. M. & Narayanan, T. N. Dynamic mechanical analysis in materials
science: The Novice’s Tale. Oxf. Open Mater. Sci. 1, itaa001 (2020).
3. Jones, D. Dynamic mechanical analysis of polymeric systems of pharmaceutical and
biomedical significance. Int. J. Pharm. 179, 167–178 (1999).
4. Schalnat, J. et al. Influencing parameters on measurement accuracy in dynamic mechanical
analysis of thermoplastic polymers and their composites. Polym. Test. 91, 106799 (2020).
5. Oregui, M., de Man, A., Woldekidan, M. F., Li, Z. & Dollevoet, R. Obtaining railpad
properties via dynamic mechanical analysis. J. Sound Vib. 363, 460–472 (2016).
6. Huebsch, N. et al. Ultrasound-triggered disruption and self-healing of reversibly cross-linked
hydrogels for drug delivery and enhanced chemotherapy. Proc. Natl. Acad. Sci. 111, 9762–
9767 (2014).
7. Lionetto, F., Montagna, F. & Maffezzoli, A. Ultrasonic dynamic mechanical analysis of
polymers. Appl. Rheol. 15, 326–335 (2005).

## Page 19

8. O’Connell, P. A. & McKenna, G. B. Arrhenius-type temperature dependence of the segmental
relaxation below Tg. J. Chem. Phys. 110, 11054–11060 (1999).
9. Shangguan, Y. et al. New Insight into Time-Temperature Correlation for Polymer Relaxations
Ranging from Secondary Relaxation to Terminal Flow: Application of a Universal and
Developed WLF Equation. Polymers 9, 567 (2017).
10. Han, J., Gee, R. H. & Boyd, R. H. Glass Transition Temperatures of Polymers from
Molecular Dynamics Simulations. Macromolecules 27, 7781–7784 (1994).
11. Chantawansri, T. L., Yeh, I.-C. & Hsieh, A. J. Investigating the glass transition
temperature at the atom-level in select model polyamides: A molecular dynamics study.
Polymer 81, 50–61 (2015).
12. Patrone, P. N., Dienstfrey, A., Browning, A. R., Tucker, S. & Christensen, S. Uncertainty
quantification in molecular dynamics studies of the glass transition temperature. Polymer 87,
246–259 (2016).
13. Afzal, M. A. F. et al. High-Throughput Molecular Dynamics Simulations and Validation of
Thermophysical Properties of Polymers for Various Applications. ACS Appl. Polym. Mater.
3, 620–630 (2021). doi:10.1021/acsapm.0c00524.
14. Guseva, D. V. et al. Dynamic and Static Mechanical Properties of Crosslinked Polymer
Matrices: Multiscale Simulations and Experiments. Polymers 10, 792 (2018).
15. Vladkov, M. & Barrat, J.-L. Linear and Nonlinear Viscoelasticity of a Model Unentangled
Polymer Melt: Molecular Dynamics and Rouse Modes Analysis. Macromol. Theory Simul.
15, 252–262 (2006). doi:10.1002/mats.200500079.

## Page 20

16. Iwaoka, N., Hagita, K. & Takano, H. Estimation of Relaxation Modulus of Polymer
Melts by Molecular Dynamics Simulations: Application of Relaxation Mode Analysis. J.
Phys. Soc. Jpn. 84, 044801 (2015).
17. Ghajar, M. H., Mosavi Mashhadi, M. & Ghattan Kashani, H. Dynamic mechanical
analysis of Bucky Gel actuator electrolyte by molecular dynamics simulation. Comput. Mater.
Sci. 149, 379–385 (2018).
18. Ebrahimi, S., Meunier, M. & Soldera, A. Molecular dynamics simulation of the
dynamical mechanical analysis of polybutadiene. Polym. Test. 111, 107585 (2022).
19. Hayashi, Y., Shiomi, J., Morikawa, J. & Yoshida, R. RadonPy: automated physical
property calculation using all-atom classical molecular dynamics simulations for polymer
informatics. Npj Comput. Mater. 8, 222 (2022).
20. Sahu, H., Shen, K.-H., Montoya, J. H., Tran, H. & Ramprasad, R. Polymer structure
predictor (PSP): A python toolkit for predicting atomic-level structural models for a range of
polymer geometries. J. Chem. Theory Comput. 18, 2737–2748 (2022).
21. Duncan, J. C. & Price, D. M. Thermomechanical, dynamic mechanical and dielectric
methods. in Principles of Thermal Analysis and Calorimetry 164–213 (2016).
doi:10.1039/BK9781782620518-00164.
22. Menard, K. P. & Menard, N. R. Dynamic Mechanical Analysis. (2020).
doi:10.1201/9780429190308.
23. Mamache, F. E., Mesbah, A., Zaïri, F. & Vozniak, I. A Coupled Electro-Mechanical
Homogenization-Based Model for PVDF-Based Piezo-Composites Considering α → β Phase
Transition and Interfacial Damage. Polymers 15, 2994 (2023).

## Page 21

24. Zhu, W., Ma, J., Nan, X., Osei Lartey, P. & Yang, Y. Study on dispersion of reduced
graphene oxide on physical performance of polyvinylidene fluoride composites by Hansen
solubility parameters. Colloid Polym. Sci. 297, 213–224 (2019).
25. Meng, N. et al. Ultrahigh β-phase content poly(vinylidene fluoride) with relaxor-like
ferroelectricity for high energy density capacitors. Nat. Commun. 10, 4535 (2019).
26. Lou, W., Xie, C. & Guan, X. Understanding radiation-thermal aging of
polydimethylsiloxane rubber through molecular dynamics simulation. Npj Mater. Degrad. 6,
84 (2022).
27. Williams, M. L., Landel, R. F. & Ferry, J. D. The Temperature Dependence of Relaxation
Mechanisms in Amorphous Polymers and Other Glass-forming Liquids. J. Am. Chem. Soc.
77, 3701–3707 (1955).
28. Sencadas, V., Lanceros-Méndez, S., Sabater I Serra, R., Andrio Balado, A. & Gómez
Ribelles, J. L. Relaxation dynamics of poly(vinylidene fluoride) studied by dynamical
mechanical measurements and dielectric spectroscopy. Eur. Phys. J. E 35, 41 (2012).
29. Pei, Y. & Zeng, X. C. Elastic properties of poly(vinyldene fluoride) (PVDF) crystals: A
density functional theory study. J. Appl. Phys. 109, 093514 (2011).
30. Belin, B., Yiannourakou, M., Lachet, V. & Rousseau, B. Modeling Method for
Semicrystalline Polymers Controlling Aspects of the Morphology at the Molecular Scale for
the Study of Mechanical and Physicochemical Properties. J. Phys. Chem. B 126, 9673–9685
(2022).
31. Lin, S.-T., Maiti, P. K. & Goddard, W. A. Two-Phase Thermodynamic Model for
Efficient and Accurate Absolute Entropy of Water from Molecular Dynamics Simulations. J.
Phys. Chem. B 114, 8191–8198 (2010).

## Page 22

32. Plimpton, S. Fast Parallel Algorithms for Short-Range Molecular Dynamics. J. Comput.
Phys. 117, 1–19 (1995).
33. Thompson, A. P. et al. LAMMPS - a flexible simulation tool for particle-based materials
modeling at the atomic, meso, and continuum scales. Comput. Phys. Commun. 271, 108171
(2022).
34. Wang, C. H., Cavanaugh, D. B. & Hagashigaki, Y. Brillouin scattering studies of
poly(vinylidene fluoride) films subject to uniaxial stretching. J. Polym. Sci. Polym. Phys. Ed.
19, 941–950 (1981). doi:10.1002/pol.1981.180190604.
35. Byutner, O. G. & Smith, G. D. Quantum chemistry based force field for simulations of
poly(vinylidene fluoride). Macromolecules 33, 4264–4270 (2000).
36. Jorgensen, W. L., Maxwell, D. S. & Tirado-Rives, J. Development and testing of the
OPLS all-atom force field on conformational energetics and properties of organic liquids. J.
Am. Chem. Soc. 118, 11225–11236 (1996).
37. Ganose, A. M. et al. Atomate2: modular workflows for materials science. Digit. Discov.
4, 1944–1973 (2025).
38. Brooks, B. R. et al. CHARMM: The biomolecular simulation program. J. Comput.
Chem. 30, 1545–1614 (2009).
39. Case, D. A. et al. The Amber biomolecular simulation programs. J. Comput. Chem. 26,
1668–1688 (2005).
40. Sun, H. COMPASS: An ab Initio Force-Field Optimized for Condensed-Phase Applications
—Overview with Details on Alkane and Benzene Compounds. J. Phys. Chem. B 102, 7338–
7364 (1998).

## Page 23

41. Mayo, S. L., Olafson, B. D. & Goddard, W. A. DREIDING: a generic force field for
molecular simulations. J. Phys. Chem. 94, 8897–8909 (1990).
42. Unke, O. T. et al. Machine Learning Force Fields. Chem. Rev. 121, 10142–10186 (2021).
43. Brown, W. M., Kohlmeyer, A., Plimpton, S. J. & Tharrington, A. N. Implementing
molecular dynamics on hybrid high performance computers – Particle–particle particle-mesh.
Comput. Phys. Commun. 183, 449–459 (2012).
44. Nosé, S. A unified formulation of the constant temperature molecular dynamics methods.
J. Chem. Phys. 81, 511–519 (1984).
45. Hoover, W. G. Canonical dynamics: Equilibrium phase-space distributions. Phys. Rev. A
31, 1695–1697 (1985).
46. Martyna, G. J., Tobias, D. J. & Klein, M. L. Constant pressure molecular dynamics
algorithms. J. Chem. Phys. 101, 4177–4189 (1994).
47. Evans, D. J. & Morriss, G. Statistical Mechanics of Nonequilibrium Liquids. (Cambridge
University Press, 2008). doi:10.1017/CBO9780511535307.
48. Shannon, C. E. Communication in the Presence of Noise. Proc. IRE 37, 10–21 (1949).
49. Yang, B. et al. PVDF blended PVDF-g-PMAA pH-responsive membrane: Effect of
additives and solvents on membrane properties and performance. J. Membr. Sci. 541, 558–566
(2017).
50. Thompson, A. P., Plimpton, S. J. & Mattson, W. General formulation of pressure and stress
tensor for arbitrary many-body interaction potentials under periodic boundary conditions. J.
Chem. Phys. 131, 154107 (2009). doi:10.1063/1.3245303.
51. Starkova, O. & Aniskevich, A. Limits of linear viscoelastic behavior of polymers. Mech.
Time-Depend. Mater. 11, 111–126 (2007).

## Page 24

52. Feller, S. E., Zhang, Y., Pastor, R. W. & Brooks, B. R. Constant pressure molecular
dynamics simulation: The Langevin piston method. J. Chem. Phys. 103, 4613–4621 (1995).
53. Mano, J. F., Sencadas, V., Costa, A. M. & Lanceros-Méndez, S. Dynamic mechanical
analysis and creep behaviour of β-PVDF films. Mater. Sci. Eng. A 370, 336–340 (2004).
54. Iyer, K. A. Chain mobility, secondary relaxation, and oxygen transport in terephthalate
copolyesters with rigid and flexible cyclic diols. Polymer 129, 117–126 (2017).
55. Aho, J., Boetker, J. P., Baldursdottir, S. & Rantanen, J. Rheology as a tool for evaluation
of melt processability of innovative dosage forms. Int. J. Pharm. 494, 623–642 (2015).
56. Wang, C. H., Liu, Q.-L. & Li, B. Y. Brillouin scattering of oriented films of poly(vinylidene
fluoride) and poly(vinylidene fluoride)-poly(methyl methacrylate) blends. J. Polym. Sci. B 25,
485–494 (1987). doi:10.1002/polb.1987.090250302.
57. Sato, H. et al. Tuning and Switching the Hypersonic Phononic Properties of Elastic
Impedance Contrast Nanocomposites. ACS Nano 4, 3471–3481 (2010).
doi:10.1021/nn100519h.
58. Osaki, S. Microwave frequency dielectric properties of poly(vinylidene fluoride) films. J.
Polym. Sci. B 33, 685–690 (1995). doi:10.1002/polb.1995.090330417.
59. Osaki, S. High Temperature Dielectric Anisotropy of Poly(vinylidene fluoride) Films at
Microwave Frequencies. Polym. J. 28, 323–325 (1996). doi:10.1295/polymj.28.323.
60. Kułek, J. et al. Influence of poling and ageing on high-frequency dielectric and piezoelectric
response of PVDF-type polymer foils. J. Electrostat. 56, 135–141 (2002). doi:10.1016/S0304-
3886(02)00059-1.

## Page 25

61. Tuncer, E., Wegener, M. & Gerhard-Multhaupt, R. Distribution of relaxation times in alpha-
phase polyvinylidene fluoride. J. Non-Cryst. Solids 351, 2917–2921 (2005).
doi:10.1016/j.jnoncrysol.2005.03.055.
62. Singh, R. et al. Low frequency ac conduction and dielectric relaxation behavior of solution
grown and uniaxially stretched poly(vinylidene fluoride) films. Polymer 47, 5919–5928
(2006). doi:10.1016/j.polymer.2006.06.023.
63. Güney, H. Y. Elastic properties and mechanical relaxation behaviors of PVDF at −20 to 100
°C and 2 MHz. J. Polym. Sci. B 43, 2862–2873 (2005). doi:10.1002/polb.20591.
64. Kwan, C. C. Y. et al. Ultrasonic studies of three fluoropolymers. Polymer 16, 481–488
(1975). doi:10.1016/0032-3861(75)90003-8.
65. Bloomfield, P. E., Lo, W. J. & Lewin, P. A. Experimental study of acoustical properties of
polymers used for PVDF ultrasonic transducers. IEEE TUFFC 47, 1397–1405 (2000).
doi:10.1109/58.883528.
66. Ciocci Brazzano, L., Sorichetti, P. A., Santiago, G. D. & González, M. G. Broadband
dielectric characterization of piezoelectric poly(vinylidene fluoride) thin films between 278 K
and 308 K. Polym. Test. 32, 1186–1191 (2013). doi:10.1016/j.polymertesting.2013.07.004.
67. Mori, T. et al. Broadband terahertz time-domain spectroscopic study on form II
polyvinylidene fluoride. J. Mol. Struct. 1090, 93–97 (2015).
doi:10.1016/j.molstruc.2014.12.004.
68. Kaszynska, J., Hilczer, B. & Biskupski, P. Segmental dynamics in poly(vinylidene fluoride)
studied by dielectric, mechanical and nuclear magnetic resonance spectroscopies. Polym. Bull.
68, 1121–1134 (2012). doi:10.1007/s00289-011-0660-3.

## Page 26

69. Zhou, J. et al. Reduction of the Thermal Conductivity of Polyurethanes by Fluorination:
Impact of Crystallinity, Atomic Density, and Sound Velocity. Angew. Chem. Int. Ed. 64,
e202503497 (2025). doi:10.1002/anie.202503497.
70. Mijovic, J., Sy, J.-W. & Kwei, T. K. Reorientational Dynamics of Dipoles in Poly(vinylidene
fluoride)/Poly(methyl methacrylate) Blends by Dielectric Spectroscopy. Macromolecules 30,
3042–3050 (1997). doi:10.1021/ma961774w.
71. Sy, J. W. & Mijovic, J. Reorientational Dynamics of Poly(vinylidene fluoride)/Poly(methyl
methacrylate) Blends by Broad-Band Dielectric Relaxation Spectroscopy. Macromolecules
33, 933–946 (2000). doi:10.1021/ma9907035.
72. Jiang, X. et al. Investigation on crystalline structure and dielectric relaxation behaviors of hot
pressed poly(vinylidene fluoride) film. Curr. Appl. Phys. 17, 15–23 (2017).
doi:10.1016/j.cap.2016.10.011.
Figure legends
Figure 1: Equilibration of the two primary amorphous PVDF systems. (a) Total energy and (b)
density during minimization, 40 ps NVT heating, 100 ps target-temperature NPT relaxation, 150
ps NPT annealing to 400 K, 150 ps NPT cooling, 500 ps target-temperature NPT relaxation, and
100 ps fixed-cell NVT. These durations follow the actual 0.5 fs LAMMPS inputs.
Figure 2: High-frequency constrained longitudinal PVDF response across temperature and
frequency. Fixed-lateral axial virial-stress loops and the in-phase constrained longitudinal
modulus M′ are shown for the 100-chain×10-monomer and 2-chain×1,600-monomer systems at
6% strain. The response is the finite-amplitude observable M*=σzz*/εzz and is not labeled
Young’s modulus.
Figure 3: Constrained longitudinal response at 25 GHz. M′, M″, and tan δ=M″/M′ are shown for
both primary PVDF systems. At 297.124 K the corresponding phases are 18.58±0.37° and
20.04±0.63° (SEM, n=5). Broad features are treated as high-frequency loss signatures, not direct
low-frequency Tg assignments.
Figure 4: WLF anchor-sensitivity test using the corrected original Tg+50 K convention
(C1=8.86, C2=101.6 K). Displacing the supplied experimental anchor by −20, 0, and +20 °C
changes the extrapolated 100 s temperature by approximately ±18–19 °C. Input-versus-output
slopes are 0.937 and 0.905 for the 100-chain×10-monomer and 2-chain×1,600-monomer
systems, respectively. The WLF route is therefore retained as an experiment-anchored sensitivity
calculation, not a blind Tg prediction.
Figure 5: Finite strain-amplitude screen for PVDF dynamic response. First-harmonic response,
loss tangent, fit quality, RMSE, stress offset, drift, and higher-harmonic diagnostics are

## Page 27

considered together. The selected 6% amplitude balances resolution against nonlinear indicators
and is not asserted to be an infinitesimal-strain modulus.
Figure 6: Cycle-count convergence of the PVDF first-harmonic constrained-longitudinal
response. M′, M″, tan δ, relative change from the 10-cycle reference, and fit quality are shown at
25 GHz and 6% strain. The 100-chain×10-monomer system reaches the selected convergence
criterion after 3 cycles, whereas the 2-chain×1,600-monomer system requires 5 cycles. These
convergence counts apply to the finite-amplitude operating point and fixed starting
configurations used here.
Figure 7: Primary 100-chain×10-monomer amorphous PVDF cell (6,200 atoms) under periodic
boundary conditions. The 2-chain×1,600-monomer system provides a chain-length/system-size
comparison; longer chains do not alone establish an equilibrated entanglement network on the
simulated timescale.
Figure 8: DMAx workflow for high-frequency atomistic dynamic response. The workflow
automates equilibration, finite-amplitude and cycle-convergence tests, tensor-resolved harmonic
analysis, replicate uncertainty, temperature–frequency sweeps, sampled-peak censoring, and
optional equilibrium-relaxation analysis. Any low-frequency or Tg inference is reported
separately with its anchor and acceptance criteria.
Figure 9: Strain-amplitude limits in the PVDF virial-stress signal. At 1% strain the oscillatory
response is weak relative to thermal stress fluctuations, whereas at 18% strain larger nonlinear
excursions and residuals appear. These cases motivate the selected 6% finite-amplitude operating
point, which balances signal resolution and higher-harmonic diagnostics without being asserted
as the infinitesimal-strain limit.
Figure 10: Replicate and system-size uncertainty for the fixed-lateral PVDF response. (a) Five
velocity-seed replicates at 10–25 GHz quantify trajectory-to-trajectory scatter in M′, M″, and tan
δ for the fixed 6,200-atom configuration. Error bars are one standard deviation. (b) The 19,216-
atom system provides a size/architecture comparison, but both cases reuse one equilibrated
morphology; the analysis therefore does not quantify full configurational uncertainty. The
approximately threefold cost difference is specific to these systems and workloads.
