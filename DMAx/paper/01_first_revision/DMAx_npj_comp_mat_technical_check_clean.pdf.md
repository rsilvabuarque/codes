# Extracted text: DMAx_npj_comp_mat_technical_check_clean.pdf


## Page 1

High-throughput computational dynamic mechanical analysis with DMAx

Ricardo Silva Buarque1,2, Beneen Fune3, Sasawat Jamnuch3,4 and Tod A Pascal1,2,3*

1Program in Material Science and Engineering, University of California San Diego, San Diego,
CA, 92093, United States of America
2Sustainable Power and Energy Center, University of California San Diego, San Diego, CA,
92093, United States of America
3Aiiso Family Department of Chemical and NanoEngineering , University of California San
Diego, San Diego, CA, 92093, United States of America
4Microscopy and Microanalysis Research Group, National Institute of Standards and
Technology, Gaithersburg, MD, 20899, United States of America
*corresponding author: tpascal@ucsd.edu

Abstract
Dynamic Mechanical Analysis (DMA) is a foundational technique for characterizing the
viscoelastic behavior of polymers, soft materials, and porous frameworks, but conventional
instruments access only a limited frequency window. Here we introduce DMAx, a high-throughput
computational workflow that performs atomistic nonequilibrium molecular dynamics (NEMD)
under oscillatory strain to obtain high -frequency dynamic-mechanical observables . DMAx uses
tensor-resolved, first -harmonic virial -stress parsing, automated strain and cycle convergence,
replicate-seed uncertainty estimates, and WLF -based relaxation -time extrapolation from the
simulated GHz regime to construct master curves and cover a broa d range of frequencies. We
validate the workflow using amorphous structures for poly(vinylidene fluoride) (PVDF) modeled
with the OPLS -AA force field.  In these systems , DMAx reduces the absolute glass transition
temperature (𝑇𝑔 ) prediction error by 21.5 °C and yields individual estimates that are 77-91% closer
to experiment than traditional computational  density-based methods, all while being roughly 15%
computationally cheaper. These results demonstrate DMAx’s potential as a scalable and predictive
tool for viscoelastic analysis, enabling rapid screening of polymeric materials for applications in
soft robotics, acoustic manipulation, and high -frequency signal processing.

## Page 2

Introduction
The study of material behavior under dynamic conditions is paramount across a broad
spectrum of scientific and engineering disciplines. Understanding and manipulating the intricate
mechanical properties of polymers, membranes, and porous frameworks, subjec ted to varying
temperature, frequency, and strain rates, is critical for scientific advancement. 1 One way of
quantifying these behaviors is through Dynamic Mechanical Analysis (DMA): a powerful and
versatile tool that offers valuable insights into the viscoelastic and mechanical behavior of
materials over a wide range of conditions. Experimentally, DM A is performed using a Dynamic
Mechanical Analyzer or Rheometer and consists of applying a small periodic stress to the sample
with a defined frequency and under controlled temperature conditions. The oscillatory  stress, in
turn, generates a strain response at the same frequency, although the nature of this response is
material dependent : i n a perfectly elastic material, the sinusoidal stress perfectly matches the
applied strain, while in a perfectly viscous material, the response is offset in phase angle by 90°.
All other viscoelastic materials display a phase lag in their stress response b etween 0° and 90°.2
DMA provides access to key viscoelastic parameters that characterize material response
under oscillatory deformation. Among these, the storage modulus (Ε′), loss modulus (Ε"), and loss
tangent ( tan 𝛿) serve as principal metrics for quantifying elastic energy storage, viscous
dissipation, and damping behavior, respectively. These quantities are derived by evaluating the
ratio of peak stress (σₘₐₓ) to peak strain (εₘₐₓ), modulated by a trigonometric function of the phase
angle (𝛿) that delineates the lag between stress and strain waveforms, as seen in Equation 1.

Ε′ =
𝜎𝑚𝑎𝑥
𝜀𝑚𝑎𝑥
𝑐𝑜𝑠 𝛿 (1.1)
Ε" =
𝜎𝑚𝑎𝑥
𝜀𝑚𝑎𝑥
𝑠𝑖𝑛 𝛿 (1.2)

## Page 3

tan 𝛿 =
Ε"
Ε′ (1.3)
The storage modulus reflects the elastic component of a material’s viscoelastic behavior,
quantifying its ability to store mechanical energy during cyclic deformation and serving as a
measure of intrinsic stiffness. 3 This parameter exhibits a notable dependence on the frequency of
the applied load, often increasing with higher deformation rates. In contrast, the loss modulus
captures the viscous response, delineating the fraction of mechanical energy dissipated as heat and
characterizing the material’s damping capacity. Both moduli demonstrate sensitivity to variations
in frequency and temperature, underscoring the dynamic nature of viscoelastic materials. The loss
tangent, defined as the ratio of the loss modulus to the storage modulus, provides a dimensionless
metric of energy dissipation relative to energy storage, thereby offering key insights into a
material’s damping performance. By evaluating these moduli across differing time scales,
temperatures, and loading frequencies, one can probe essential phenomena such as viscoelasticity,
glass transition, molecular relaxation, and energy dissipation. The breadth of information revealed
through such analyses underscores the appeal of DMA for comprehensive mechanical
characterization. Nevertheless, several experimental challenges persist, particularly regarding
sensitivity, reproducibility, and the accurate interpretation of complex material responses.
One challenge arises from the instrument’s inertia: the energy required to overcome it
during oscillatory loading can be inadvertently transferred to the sample as latent heat,
complicating efforts to maintain thermal stability. To mitigate this, samples a re typically housed
within a heat -controlled chamber during DMA; however, the operational temperature range of
these chambers is often restricted, making it difficult to regulate temperature under high-frequency
stress conditions, particularly for viscous materials. 4 Dimensional inaccuracies in sample
preparation—commonly on the order of micrometers in rheometric setups —further compromise

## Page 4

measurement fidelity, given the geometry-sensitive nature of viscoelastic property determination.
These factors, compounded by the mechanical actuation limits of rheometers, confine the reliable
perturbation frequency of most DMA systems to approximately 1  kHz5. Consequently, high -
frequency mechanical characterization of materials such as polymers and microporous frameworks
remains scarce, impeding progress in domains where such properties are critical —including
ultrasound-triggered drug delivery systems 6 and technologies operating in the megahertz to
gigahertz frequency spectrum for signal processing 7.
To address the limitations of DMA in accessing high -frequency viscoelastic behavior,
researchers often employ the Time -Temperature Superposition (TTS) principle. This approach
rests on the assumption that a material’s mechanical response across varying frequencies conforms
to Arrhenius -like temperature dependence, allowing experimental data to be translated across
unmeasured frequency domains 8. When applied successfully, TTS enables the construction of a
Master Curve (MC) by stitching together data from multiple frequencies and temperatures into a
continuous spectrum spanning broader timescales and loading conditions9. Such extrapolation has
proven effective across many regimes; however, its validity in the very -high-frequency domain
(GHz range) remains unverified due to the lack of experiments capable of operating at these scales.
Moreover, the creation of robust MCs t ypically demands an extensive dataset —often exceeding
100 distinct measurements—which can render the process labor-intensive and limit the technique’s
scalability for high -throughput applications.
Computational approaches to Dynamic Mechanical Analysis (DMA) offer a promising
pathway to access high -frequency viscoelastic regimes that remain difficult to probe
experimentally. Frequencies in the tens of megahertz can be routinely achieved, and simulations
extending into the gigahertz domain are tractable within high -throughput computational

## Page 5

frameworks. Furthermore, reaching the experimental frequency regime of 0.01 – 1000Hz is
achievable by extrapolating the computational high -frequency data with the same TTS principle
utilized experimentally in MC construction.
In atomistic Molecular Dynamics (MD), a system can be subjected either to an imposed
periodic strain followed by direct analysis of the tensor -resolved stress response, or to
equilibrium/relaxation analyses from which frequency -dependent moduli are inferre d. Prior
simulation studies relevant to this objective fall into several related but distinct categories. The
primary class uses density, specific -volume, or pressure –volume–temperature trajectories to
estimate glass -transition temperatures rather than dynamic moduli, including early MD -based
estimates of polymer glass-transition temperatures10, atomistic studies of glass transition in model
polyamides and related polymers 11,12 , and more recent high -throughput GPU -accelerated
screening workflows for polymer thermophysical propertie s13. Related multiscale simulation
efforts have also examined static and dynamic mechanical properties of crosslinked polymer
matrices in conjunction with experiments 14. A second class estimates viscoelastic response from
equilibrium or relaxation information; for example, Vladkov and Barrat compared Green –Kubo,
nonequilibrium MD, and Rouse -mode analyses for a model unentangled polymer melt 15, while
Iwaoka et al. developed a relaxation -mode-analysis framework for estimating polymer -melt
relaxation moduli over broad time scales 16. A third, more directly analogous class imposes
oscillatory deformation or analyzes cyclic stress responses. Ghajar et al. applied all -atom MD to
the dynamic mechanical analysis of a PVDF/ionic-liquid bucky-gel actuator electrolyte, reporting
frequency-dependent storage-modulus and viscosity trends in tensile and shear modes17. Ebrahimi
et al. more recently simulated the dynamical mechanical analysis of 1,4 -polybutadiene and
compared Green –Kubo-derived moduli with moduli extracted from cyclic stress time series 18.

## Page 6

Finally, automated polymer -simulation frameworks such as RadonPy and the Polymer Structure
Predictor have advanced high -throughput structure generation and property prediction, although
they were not designed specifically as tensor -resolved oscillatory -DMA workflows19,20 .
DMAx builds upon prior atomistic oscillatory NEMD and viscoelastic -simulation studies
by adding an automated, reproducible workflow for selecting strain amplitude and cycle count,
parsing tensor-resolved harmonic stress responses, estimating uncertainty from replicate velo city
seeds, and applying the same protocol across frequency and temperature sweeps. Because the
accessible simulation frequencies are typically in the MHz –GHz regime, the resulting quantities
are high-frequency atomistic dynamic -mechanical observables rather than direct substitutes for
conventional low-frequency DMA measurements, unless supported by validated time–temperature
or relaxation-time extrapolation. DMAx enables the construction of such master curves, providing
a direct bridge to low -frequency experimental datasets. From this workflow, we extract key
mechanical descriptors —including Young’s modulus (Ε𝑌), glass transition temperature, storage
modulus, loss modulus, and loss tangent —under controlled thermodynamic conditions. The
transferability  of DMAx facilitates rapid screening of viscoelastic properties across material
libraries, positioning it as a valuable tool for the discovery of materials tailored for applications in
acoustic manipulation, soft robotics, and high -frequency signal transdu ction.
Results
PVDF system equilibration
To validate DMAx, we equilibrated two amorphous PVDF systems with different sizes and
chain lengths  and analyzed error quantification, master -curve construction, and glass-transition
behavior. PVDF was selected as the primary demonstration polymer because it is technologically
important and has prior atomistic NEMD literature for comparison 17. Furthermore, amorphous

## Page 7

PVDF serves to indicate workflow performance within a morphology-limited proxy since it is
commonly found in semicrystalline structure in nature .
Fig. 1  shows the evolution of total energy (Fig. 1a) and density (Fig. 1b) during the
equilibration protocol; both converge and remain stable after the volume -relaxation step. Hoping
to elucidate closer to purely amorphous behavior, data on the equilibration convergence of a 10
chains, 100 monomers/chain PVDF structure parametrized with OPLS -AA and 10 chains , 100
monomers/chain PDMS structure parametrized with OPLS -AA, DREIDING, and HUANG
forcefields are also reported in Fig . S1. Future studies will focus on high -throughput analysis of
purely amorphous systems.
Dynamic modulus response
We then proceed to our NEMD approach. After identify the optimal strain size and number
of cycles to be executed with each of the PVDF systems, b y fitting the sinusoidal virial–strain
response, we obtain the ellipsoidal stress –strain locus whose major-axis slope corresponds to the
Young’s Modulus in the elastic regime 21,22 . For both PVDF systems  (Fig. 2), DMAx yields  Ε𝑌
well within the 1500-3500MPa modelled range reported by Mamache et al. for rubbery and glassy
amorphous PVDF23.
High-frequency glass-transition features
We next assess glass-transition features purely at the high-frequency regime. Fig. 3 shows
Ε′, Ε", and tan 𝛿 for PVDF at 25 GHz using DMAx-optimized strain amplitude and runtime. Such
data was collected around the experimental PVDF glass transition temperature regime of -35 °C24,
and one can see small peaks close to -20 °C and 25 °C in both systems. It is believed , however,
that these small peaks are merely small secondary relaxations or data noise, especially given that
the error margin for these datapoints is within the magnitude of  the peak signals themselves.
Furthermore, since the experimental glass temperature is measured at roughly 0.01Hz in

## Page 8

experimental DMA, it would be expected that, for simulations performed in oscillatory frequencies
9 orders of magnitude higher than experimental procedures, the loss tangent peak that configures
the glass transition temperature regime would be observed at much higher temp eratures.
Master-curve extrapolation
A better approach to determine whether DMAx can a ccurately measure glass transition
temperature is to use the Time-Temperature Superposition principle and construct a Master Curve
out of datapoints collected at a higher temperature regime and with different frequencies spanning
10-500GHz for computational efficien cy. Fig. 4 reports the Master Curve approximation of 𝑇𝑔 ,
which is in good agreement to the experimental value.

Discussion
The simulated densities obtained with OPLS -AA are lower than the experimental
amorphous PVDF density 25 reference of 1.68g/cm 3 as reported by Meng et al . However, t he
literature value is used as a reference density for crystallinity analysis of processed semicrystalline
PVDF films , while t he present structures are finite, fully amorphous OPLS -AA models
equilibrated under ambient -pressure MD conditions . Thus, the absence of crystalline beta -phase
packing, pressure -induced densification, and long -timescale polymer relaxation, together with
possible force-field density bias for polar fluoropolymers  contribute to the discrepancy between
the experimental and computational density. For the PDMS system reported in the Supplementary
Information, the equilibrated density of 0.993 g/cm 3 for OPLS-AA is much closer to the average
experimental value 26 of 0.995 g/cm 3, which only highlights the morphology impact in the
equilibrated density of the studied systems . It is important to notice, nevertheless, that the PVDF
mechanical property predictions further discussed in this section show a good degree of accuracy
with respect to experiments despite the discrepancy in the degree of crystallinity.

## Page 9

The strain size convergence  (Fig. 5) shows that a 6% strain amplitude is a good working
choice because it captures a mechanically meaningful PVDF response without pushing the systems
into the large -strain regime. At smaller amplitudes, the extracted storage modulus, loss modulus,
and loss tangent fluctuate strongly, indicating that the imposed deformation is not large enough to
cleanly separate the oscillatory stress response from thermal stress noise. At 6%, the 100 -chain,
10-monomer/chain system gives Ε′~2.0 𝐺𝑃𝑎, Ε"~0.64 𝐺𝑃𝑎, and tan 𝛿 ~0.38, while the 2-chain,
1600-monomer/chain system gives Ε′~1.62 𝐺𝑃𝑎, Ε"~0.62 𝐺𝑃𝑎, and tan 𝛿 ~0.32. These values
are large enough to resolve both elastic and dissipative components while remaining near the
small-amplitude viscoelastic response. At higher strain amplitudes, especially in the long -chain
system, the storage modulus rises markedly, and tan 𝛿 eventually decreases, consistent with strain-
induced chain orientation/stretching and departure from linear viscoelastic behavior. Thus, 6%
represents a compromise between signal strength and avoiding artificial stiffening from nonlinear
deformation.

The run -time analysis  (Fig. 6)  shows that the full 10 -cycle production length is not
necessary to recover the relevant viscoelastic properties for these PVDF systems. For the 100 -
chain, 10 -monomer/chain structure, 3 cycles recover the main material response with
Ε′~1.79 𝐺𝑃𝑎, Ε"~0.60 𝐺𝑃𝑎, and tan 𝛿 = 0.334, compared with 1.95 GPa, 0.62 GPa, and 0.317
from the 10-cycle reference. For the larger 2-chain, 1600-monomer/chain structure, 5 cycles give
Ε′~1.74 𝐺𝑃𝑎, Ε"~0.59 𝐺𝑃𝑎, and tan 𝛿 = 0.338, close to the 10 -cycle values of 1.70 GPa, 0.55
GPa, and 0.326. The longer chain system reasonably needs more cycles because the response is
governed by fewer, more correlated molecular objects, while the 100-chain system averages over
many independent short chains more quickly. At 25 GHz, each cycle is 40 ps, so using 3 cycles

## Page 10

instead of 10 saves 280 ps, or 560,000 MD steps, for the small system; using 5 cycles instead of
10 saves 200 ps, or 400,000 MD steps, for the large system. On 128 CPU ranks this corresponds
to roughly 70% less production time for the small system and 50% less for the large system, about
7.6 and 12.2 minutes saved per run, respectively.
The axial virial -stress fits should be interpreted as an apparent dynamic Young’s/storage
modulus, (Ε𝑌′), rather than a single temperature-independent tensile modulus. Across the sampled
temperature -frequency window, the small 100 -chain, 10 -monomer/chain PVDF system spans
approximately 0.93 -3.27 GPa, while the large 2 -chain, 1600 -monomer/chain system spans
approximately 0.74 -2.56 GPa, placing the DMAx response between rubbery/amorphous and
glassy or more constrained PVDF literature limits rather than indicating a simple disagreement. At
10 GHz, both structures soften with increasing temperature: the small system decreases from about
1.52 to 0.95 GPa between 26.85 and 159.85 °C, while the large system decreases from about 1.24
to 0.80 GPa over the same range. This behavior is consistent with  increased segmental mobility,
larger accessible free volume, and enhanced conformational sampling of PVDF backbone torsions,
all of which reduce the effective load-bearing stiffness of the amorphous network. Conversely, at
96.85 °C, increasing frequency s tiffens both systems because the deformation period becomes
shorter than the characteristic time for cooperative chain rearrangement; Ε𝑌′ rises from about 1.10
to 2.14 GPa in the small system and from about 0.90 to 1.98 GPa  in the large system, while the
higher loss modulus and tan 𝛿 at high frequency indicate that this stiffening is accompanied by
increased local dissipation rather than purely elastic storage. The large -chain model is slightly
softer on average and more dissipative, which is physically reasonable because long connect ed
chains introduce slower relaxation pathways and more cooperative conformational modes,
whereas the many -short-chain model emphasizes more local, affine packing -level load transfer.

## Page 11

Thus, the DMAx modulus range is best viewed as a viscoelastic envelope controlled by
temperature, frequency, morphology, and finite -size sampling, consistent with standard DMA
interpretation and reported PVDF relaxation behavior 27–29. Further block averaging and
uncertainty propagation should sharpen the numerical bounds, but the observed spread itself
reflects real dynamic mechanical dispersion rather than only fitting uncertainty.
At the fixed 25 GHz drive, the PVDF temperature sweep is best interpreted as a high -
frequency viscoelastic spectrum rather than as a direct measurement of the conventional low -
frequency glass transition. Both PVDF models show the expected thermal softening : the storage
modulus decreases steadily with increasing temperature, while the loss modulus and loss tangent
increase more gradually as segmental and local conformational motions become more accessible.
The smaller 100-chain, 10-monomer/chain system remai ns stiffer on average, whereas the larger
2-chain, 1600 -monomer/chain system exhibits a higher loss tangent, consistent with a larger
contribution from long -chain cooperative damping. The small features observed near
approximately -20 °C and 25 °C therefor e should not be assigned directly to the alpha glass
transition. Since the 25 GHz simulation frequency is more than ten orders of magnitude above
conventional DMA frequencies used to define experimental PVDF 𝑇𝑔  near -35 °C24, the alpha
relaxation associated with that low-frequency 𝑇𝑔  would be expected to shift to substantially higher
temperature at nanosecond loading times. PVDF dielectric and mechanical relaxation studies also
show multiple relaxation processes associated with amorphous segmental motion, crystalline -
phase constraints , and secondary local modes, supporting a more cautious assignment of these
features as high -frequency loss signatures, secondary relaxations, or finite -sampling fluctuations
rather than a direct 𝑇𝑔  peak.

## Page 12

The master -curve analysis provides the more physically meaningful route for comparing
DMAx with experimental 𝑇𝑔  because it maps the high -frequency atomistic response onto a
relaxation-time criterion rather than comparing raw GHz loss peaks to Hz -scale measurements.
Using WLF-based time-temperature shifting and the common alpha -relaxation criterion of tau =
100 s, the 100-chain, 10-monomer/chain PVDF system gives estimated 𝑇𝑔  values of -37.31 °C and
-43.87 °C for the two WLF parameterizations, while the 2 -chain, 1600-monomer/chain system
gives -41.06 °C and -47.41 °C. These values bracket the experimental reference near -35 °C within
approximately 2-12 °C, which is encouraging  given the many -decade extrapolation from 10-500
GHz simulations and the use of fully amorphous PVDF models to compare against experimentally
semicrystalline materials. This agreement should therefore be framed as a WLF-based dynamic 𝑇𝑔
estimate rather than a direct observation of the low -frequency glass transition. The result
nevertheless supports the central DMAx premise: high-frequency atomistic spectra can capture the
temperature -frequency structure of polymer relaxation when interpreted through time-temperature
superposition and relaxation -time criteria.
Several extensions would further improve the physical fidelity of this analysis. First,
semicrystalline PVDF model generation should be incorporated so that crystalline lamellae,
amorphous interphases, and bulk amorphous regions can be sampled explicitly r ather than
represented by a purely amorphous surrogate; workflows such as those of Belin et al. provide a
useful route for constructing morphology -controlled semicrystalline polymer cells at molecular
resolution30. Second, 2PT-based thermodynamic screening can be used to build approximate Gibbs
free-energy trends from short trajectories and algorithmically select the most informative
temperature windows for 𝑇𝑔  scans, enabling broader sampling before expensive full DMAx
production runs 31. Finally, validated machine -learned force fields may reduce stress noise and

## Page 13

improve density, modulus, and relaxation fidelity across temperature and frequency, particularly
for polar polymers such as PVDF where long-range electrostatics, local conformational energetics,
and condensed-phase packing all influence Ε′, Ε", and tan 𝛿 estimates.
Overall, DMAx reproduces key qualitative and quantitative features of PVDF’s
viscoelastic response (including 𝑇𝑔  placement and the frequency dependence of Ε" and tan 𝛿)
while revealing clear paths to improve density accuracy, modulus agreement, and 𝑇𝑔 -regime
robustness through semicrystalline modeling, enhanced uncertainty treatment, and targeted
ensemble controls.
Methods
Fully atomistic MD simulations were performed with the Large -scale Atomic/Molecular
Massively Parallel Simulator (LAMMPS).32,33  We considered a purely amorphous Polyvinylidene
Fluoride (PVDF) structure, built with AmorphousBuilder within PolymerStructurePredictor 20,
comprising 100 chains of 10 monomers (6 200 atoms total) under periodic boundary conditions,
with an initial density of 1.68 g/cm 3 that closely matched experiments (Fig. 7).34 Previous works
described a comparable PVDF system using the forcefield of Byutner and Smith 35, however, we
employed the Optimized Potential for Liquid Simulations (OPLS -AA)36 in this study for
computational convenience and transferability across a range of polymeric systems.
With the appropriate input structure and DMA parameters, the DMAx object -oriented
Python package enables straightforward calculation of storage modulus, loss modulus, and loss
tangent at user-specified temperatures, pressures, and frequencies for a parametrized material. To
extend this capability to high -throughput screening of multiple polymers and detailed property
evaluation—including Young’s modulus, glass transition temperature, and master curves —we

## Page 14

developed a sequential workflow requiring minimal user intervention (Fig. 8). DMAx leverages
the atomate2 package37 to automate the execution and management of tasks.
Input Selection & Structure Optimization
We provide multiple options for generating polymer systems in DMAx. For simple linear
homopolymers and supported repeat -unit chemistries, the workflow integrates with the
PolymerStructurePredictor package of Sahu et al. 20 In this route, users provide a monomer or
repeat-unit SMILES string together with chain length, number of chains, target density or box
information, and other build parameters. This SMILES -based route is automated for supported
bonding patterns and atom -typing rules, but it should not be interpreted as guaranteed topology
generation for every arbitrary SMILES string without user inspection. More complex architectures,
unusual functional groups, mixed chemistries, additives, or unsupported bonding motifs ma y
require user -supplied structures, manual topology checks, or custom parameter assignment.
DMAx therefore also accepts atomic structures in MSI Biograf (.bgf), Sybyl (.mol2), and Protein
Data Bank (.pdb) formats. Additional formats such as CIF and POSCAR are supported when
useful, although these formats generally lack explicit bonding informatio n and therefore require
bond inference during preprocessing. Finally, users can directly supply pre -generated LAMMPS
data files, which is the most general route for systems prepared externally or parameterized with
non-default force fields 32,33 . These input options broaden DMAx beyond the automatically
generated cases considered here, including systems with impurities, mixed -chain compositions,
tailored bonded topologies, and user -defined force fields.
By default, the automated DMAx parameterization route uses OPLS -AA when no
alternative force field is specified. OPLS-AA has shown good transferability across many organic
and polymeric systems 36, and its bonded terms, nonbonded parameters, and OPLS-style dihedral
form are directly compatible with the LAMMPS input styles used in this work. However, DMAx

## Page 15

itself is not restricted to OPLS-AA: any properly parameterized LAMMPS data file and compatible
input script can be used in the equilibration, oscillatory deformation, and analysis workflow. Full
automation for additional force fields such as CHARMM, AMBER , COMPASS/class2,
DREIDING, or machine-learned interatomic potentials requires more than exchanging parameter
names38–42; the workflow must consistently map atom types, partial charges, bonded functional
forms, nonbonded mixing rules, 1 -4 scaling conventions, long -range electrostatics, virial stress
definitions, and LAMMPS pair/bond/angle/dihedral styles. Thus, DMAx can alr eady run non -
OPLS systems through user -supplied LAMMPS inputs, while fully automated force -field
generation for each additional force field requires separate validation.
For the atomistic PVDF simulations reported here, bonded interactions were described with
harmonic bonds and angles and OPLS dihedrals, with special_bonds lj/coul 0.0 0.0 0.5 for OPLS-
compatible 1 -4 scaling. Nonbonded interactions used geometric mixing wit h lj/cut/coul/long;
long-range electrostatics were treated by particle -particle particle-mesh using kspace_style pppm
1.0e-5, with real-space cutoffs of 10-11 A depending on the input set43. This treatment is especially
important for polar polymers such as PVDF, where partial -charge interactions can influence
density, chain packing, stress fluctuations, and the resulting storage modulus, loss modulus, and
loss tangent.
Each DMAx workflow run subjects  the polymer to an equilibration sequence before
dynamic mechanical analysis. In the current workflow, this equilibration is performed once for a
full workflow run, and the resulting equilibrated data and restart files are reused in subsequent
strain-amplitude, cycle-count, temperature, and frequency sweeps to reduce computational cost.
We have tested re-equilibrating the system prior to each NEMD run at the different temperatures
explored during a workflow run, but that has little to no effect on the overall mechanical properties

## Page 16

measured in the workflow. The updated protocol begins with sequential steepest -descent and
conjugate-gradient minimizations, followed by a gentle NVT heating ramp from 1 K to the target
temperature using a Nosé -Hoover thermostat 44,45 . For the PVDF runs reported here, this
corresponds to a 0.5 fs timestep, 40 ps heating ramp, 100 ps target -temperature anisotropic NPT
relaxation, 150 ps NPT anneal to 400 K, 150 ps NPT cooling back to the target temperature, 500
ps long NPT density relaxation, and a final 100 ps fixed-cell NVT hold. The NPT stages use Nosé-
Hoover/extended-system barostatting to relax density and cell dimensions before the production
DMA simulations46. This staged anneal-and-relax protocol is more conservative than a single short
density-equilibration step and is intended to reduce artifacts from unrelaxed chain packing,
residual stresses, and unstable initial velocity assignments.
The DMAx oscillatory protocol imposes a prescribed sinusoidal strain and measures the
resulting stress response. This controlled -strain formulation is equivalent to controlled -stress
DMA for extracting complex moduli in the linear viscoelastic regime, provided tha t the selected
strain amplitude remains sufficiently small. DMA includes multiple axial and shear branches: axial
deformation can be performed with fixed lateral dimensions, lateral pressure relaxation, or
volume-conserving transverse deformation, while sh ear deformation is implemented using a
triclinic cell with SLLOD dynamics and deforming -box remapping47. Mechanical properties are
extracted from the first harmonic of the stress response using a lock -in least -squares fit that
includes a constant offset, linear drift, and first -, second-, and third -harmonic terms. The first
harmonic in-phase and out -of-phase coefficients give the storage and loss moduli, respectively,
while the higher -harmonic amplitudes, first -harmonic signal-to-noise ratio, fit quality, and drift
fraction are retained as diagnostics. Although the Nyquist -Shannon sampling criterion requires
only two samples per oscillation period 48, the current DMA inputs oversample each cycle

## Page 17

substantially; the PVDF production runs at 25 GHz record 400 points per cycle, and validation
templates support 1000 points per cycle.
System size is now treated as a convergence variable rather than as a fixed atom -count
threshold. The PVDF analysis compares a smaller 100 -chain, 10 -monomer-per-chain system
containing 6200 atoms with a larger 2 -chain, 1600-monomer-per-chain system containing 19216
atoms, approaching the experimental molecular weight of PVDF49. This comparison is important
because the stress tensor is a fluctuating microscopic quantity, and finite simulation cells can over-
represent chain conformations, packing motifs, or relaxation pathways. Larger systems generally
improve configurational sampling and reduce sensitivity to individual-chain morphology, but at a
higher computational cost; therefore, DMAx  combines system-size checks with strain -amplitude
and cycle-count convergence rather than assuming that one system size is universally sufficient.
The reported tensile/compressive analyses use the axial virial stress component, while shear
analyses use th e off-diagonal virial stress component; total pressure -tensor components are also
logged as diagnostics 50. This tensor -component treatment is consistent with the imposed
deformation mode and avoids reducing the oscillatory response to a scalar pressure signal.
Strain Size Convergence
There is no clear consensus in the literature on the appropriate strain amplitude for
simulating DMA; guidelines only recommend that it remain within the linear viscoelastic regime.
Thus we implemented an automated strain size criteria in DMAx, which therefore identifies the
onset of plastic deformation and defines the maximum allowable strain, paralleling standard
practice in experimental DMA 51. A further consideration is the trade -off between accuracy and
computational cost under sinusoidal perturbation. The thermostat, when coupled with oscillatory
deformation, introduces pressure fluctuations52 that dominate the stress signal at very small strains,
producing unfilterable noise. This effect is particularly pronounced in amorphous polymers, where

## Page 18

van der Waals interactions provide weaker restoring forces than the directional covalent bonds in
crystalline systems. As a result, the true stress response can be obscured by thermostat -induced
noise at low amplitudes, whereas at high amplitudes nonlinear  drift emerges. This behavior is
illustrated for  the amorphous PVDF structure in Fig. 9a,b.
As noted above, noise can be reduced by enlarging the simulation cell, but this approach
substantially increases computational cost. Instead, DMAx mitigates noise by identifying an
optimal strain amplitude  that minimizes a statistical cost function, in addition to defining the
maximum strain within the linear viscoelastic regime. This strategy also helps align computational
strain values with experimental practice, where strains are typically much smaller f or both
crystalline and amorphous systems.
For convergence analysis, each structure undergoes 10 DMA cycles across a range of strain
amplitudes: 0.1 –50 % for amorphous systems relative to the unit cell length. The various
viscoelastic properties are then evaluated, as well as the  root-mean-squared error (RMSE), R²
score, and pressure offset from the sinusoidal fit. Strains are ranked by lowest RMSE and offset
and highest R², and the best -performing amplitude is selected for subsequent workflow steps.
Number of Cycles Convergence
This convergence step is designed to reduce computational cost while maintaining
accuracy, enabling high-throughput analysis. In the previous stage, 10 complete DMA cycles were
run and fit with a sinusoidal curve. In practice, however, far fewer cycles —particularly for
crystalline structures —are often sufficient to achieve a reliable fit. Moreover, although the
simulations are performed in the elastic regime, continuous oscillations can subtly alter the
hysteresis response in both experimental and computational settings.

## Page 19

To quantify this, the 10 -cycle trajectory at the optimal strain is subdivided into segments
containing 1 through 10 cycles. Data is then evaluated for each segment, and convergence is
defined when the variation between consecutive cycle counts falls below 1 0 %.
Error Quantification
DMAx next quantifies statistical uncertainty under the strain amplitude and production
length selected from the convergence analyses. This stage extends prior oscillatory MD studies
that often report a single cyclic trajectory or a single fitted modulus va lue17,18 . DMAx reports
empirical uncertainty directly rather than assuming ideal pressure -fluctuation scaling with atom
count alone. For each uncertainty calculation, the equilibrated structure is reused, velocities are
reinitialized from a Maxwell -Boltzmann distribution at the target temperature, and the same
sinusoidal deformation protocol is repeated with independent velocity seeds. This procedure
estimates the stochastic uncertainty associated with thermal motion and trajectory initialization for
a fixed amorphous morphology; it does not replace independent configurational sampling from
separately packed polymer cells. In the PVDF va lidation runs, tensile DMA was evaluated from
the axial virial stress, at 6% strain over 10, 15, 20, and 25 GHz for both the 6200-atom and 19216-
atom systems  (Fig. 10a,b). Five velocity-seed replicas were retained at each frequency. For each
modulus metric, DMAx reports the replicate mean, sample standard deviation, standard error of
the mean, maximum absolute deviation from the mean, mean absolute deviation, and coefficie nt
of variation.
Glass Temperature Analysis
The glass-transition workflow is used to distinguish high -frequency dynamic-mechanical
features from low -frequency experimental glass transition. PVDF has an experimental glass -
transition region near -35 °C24, and dynamic-mechanical and dielectric studies show that relaxation
features are strongly frequency dependent 53. The first glass -transition stage is a high -frequency

## Page 20

temperature screen that measures storage modulus, loss modulus, and loss tangent at a fixed
driving frequency. In the final PVDF analysis, fully atomistic LAMMPS NEMD simulations were
run at 25 GHz, 6% strain, and 40 temperatures from -135 to 65 °C for bot h the 100 -chain/10-
monomer and 2 -chain/1600-monomer systems. Due to the high frequency shift compared to
experiments, s mall loss -tangent features observed in this temperature  window are therefore
interpreted as high-frequency mechanical-loss features, possible secondary relaxations, or noise -
limited signals, not as a direct alpha -relaxation 𝑇𝑔 . Instead, t he DMAx 𝑇𝑔 value comparable to
experiment is obtained from the master -curve relaxation -time analysis described below .
Master Curve
 To compare atomistic GHz simulations with experimental DMA timescales, DMAx
constructs a time-temperature superposition analysis rather than comparing raw GHz loss features
directly to low-frequency experimental measurements. The master-curve temperature window was
intentionally shifted to a higher -temperature regime than the experimental PVDF 𝑇𝑔  because the
alpha relaxation is expected to move to substantially higher temperatures at the 10 -500 GHz
frequencies accessible to MD. The WLF horizontal shift factor was calculated using Eq. 2, where
𝑎𝑇 is the shift factor, 𝑇 is the simulation temperature, and 𝑇ref is the reference temperature 27. The
reduced frequency was then obtained from Eq. 3, and the shifted loss-modulus maximum was used
to identify the alpha -relaxation frequency, 𝑓𝛼 (𝑇). This frequency was converted to a relaxation
time using Eq. 4, and the apparent glass -transition temperature was defined by the 100 s criterion
in Eq. 5, equivalent to 𝑓𝛼 = 0.01 Hz54. The WLF shift was evaluated using two literature -based
parameter sets instead of fitting 𝐶1 and 𝐶2 directly from the simulated data. This choice was made
because the high -frequency NEMD loss -modulus surfaces (Fig. S 2) are noisy and the apparent
loss maximum often occurs  near the upper edge of the simulated frequency window, making
unconstrained WLF fitting poorly conditioned and overly sensitive to individual points. The first

## Page 21

parameterization uses the classical WLF constants referenced to the glass -transition temperature,
𝑇ref = 𝑇𝑔 , with 𝐶1 = 17.44 and 𝐶2 = 51.6∘ C27. The second uses the shifted-reference convention
𝑇ref = 𝑇𝑔 + 43∘C, with 𝐶1 = 8.86 and 𝐶2 = 101.6∘C55. These two parameter sets provide a
bounded sensitivity analysis: one is tied directly to the experimental PVDF 𝑇𝑔 , while the other
tests a higher reference -temperature convention more consistent with the elevated -temperature
regime used to collect the GHz simulations. At present, selecting the master -curve temperature
window still requires prior knowledge of an appro ximate experimental or literature 𝑇𝑔 ; DMAx
does not yet determine this window fully autonomously. Future versions will explore automated
pre-screening strategies, such as short temperature sweeps, density or specific -volume scans, and
thermodynamic estimators, to identify suitable temperature ranges before running the full master-
curve workflow. Conventional density- or specific-volume-based 𝑇𝑔  estimation remains available
(Fig. S3) as a comparison method, following established MD approaches 10,13 .
log10 𝑎𝑇 = −
𝐶1 (𝑇−𝑇ref)
𝐶2+(𝑇−𝑇ref) (2)
𝑓red = 𝑓 𝑎𝑇 (3)
𝜏𝛼 (𝑇) =
1
𝑓𝛼 (𝑇) (4)
𝜏𝛼 (𝑇𝑔 ) = 100 s (5)
Overall, DMAx provides an automated and reproducible workflow for converting
atomistic polymer structures into dynamic mechanical observables through staged equilibration,
controlled oscillatory deformation, tensor -resolved stress parsing, convergence test ing, and
uncertainty quantification. From this common framework, DMAx  extracts high -frequency
Young’s modulus, storage modulus, loss modulus, and loss tangent, and extends these outputs to
glass-transition analysis through temperature sweeps and WLF-based master-curve extrapolation.

## Page 22

This approach also improves computational efficiency relative to conventional specific-volume 𝑇𝑔
workflows: for the PVDF benchmark, the DMAx NEMD master -curve workflow sampled 200
temperature -frequency points in 7.65 h, whereas the 40-point specific-volume inflection workflow
required 9.04 h including NPT equilibration and density sampling (Fig . S4). Thus, DMAx
broadens atomistic DMA from a single oscillatory simulation into a complete high -throughput
protocol for converged, uncertainty -aware viscoelastic property prediction.
Data availability
The structure seeds used in this study —the .bgf files for the 6,200-atom and 19,216-atom
PVDF systems —are provided in the project ’s GitHub repository under github.com/atlas-
nano/DMAx. Due to storage and bandwidth constraints, the complete LAMMPS trajectory files
generated in this work are not deposited; however,  these input  structures, together with the
workflow instructions described in the Methods section and in the repository documentation, are
sufficient to reproduce all results reported in this work.
Code availability
The workflow is openly available at github.com/atlas-nano/DMAx and uses atomate2 to
manage all job submissions and ensure information parsing between the stages of the workflwow.
As the additional features outlined in the Discussion (e.g., semicrystalline structure generation,
automated 𝑇𝑔 window identification, and optional MLFF support) are implemented and stabilized,
our goal is to upstream these capabilities and request a merge  into the main atomate2 repository.
Acknowledgements
This research used resources of the National Energy Research Scientific Computing Center
(NERSC), a U.S. Department of Energy Office of Science User Facility operated under Contract
No. DE-AC02-05CH11231. This work used compute hours from NERSC ERCAP project m4537.

## Page 23

T. A. P. discloses support for the research of this work from the National Science
Foundation, UCSD MRSEC DMR -2011924, and the use of facilities and instrumentation
supported by the National Science Foundation through UCSD MRSEC DMR -201192.
Author Contributions
T.A.P. conceived the idea and supervised the project. R.S.B. created the workflow,
performed the simulations and analyzed the data. B.F. assisted in designing the workflow and
running the simulations. S.J. assisted in designing the simulations. The manuscript was written by
R.S.B. and T.A.P., with comments and consent from all authors.
Competing Interests
The authors declare no competing financial or non -financial interests.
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

## Page 24

6. Huebsch, N. et al. Ultrasound-triggered disruption and self -healing of reversibly cross -linked
hydrogels for drug delivery and enhanced chemotherapy. Proc. Natl. Acad. Sci. 111, 9762–
9767 (2014).
7. Lionetto, F., Montagna, F. & Maffezzoli, A. Ultrasonic dynamic mechanical analysis of
polymers. Appl. Rheol. 15, 326–335 (2005).
8. O’Connell, P. A. & McKenna, G. B. Arrhenius-type temperature dependence of the segmental
relaxation below Tg. J. Chem. Phys. 110, 11054–11060 (1999).
9. Shangguan, Y. et al. New Insight into Time-Temperature Correlation for Polymer Relaxations
Ranging from Secondary Relaxation to Terminal Flow: Application of a Universal and
Developed WLF Equation. Polymers 9, 567 (2017).
10. Han, J., Gee, R. H. & Boyd, R. H. Glass Transition Temperatures of Polymers from
Molecular Dynamics Simulations. Macromolecules 27, 7781–7784 (1994).
11. Chantawansri, T. L., Yeh, I.-C. & Hsieh, A. J. Investigating the glass transition
temperature at the atom -level in select model polyamides: A molecular dynamics study.
Polymer 81, 50–61 (2015).
12. Patrone, P. N., Dienstfrey, A., Browning, A. R., Tucker, S. & Christensen, S. Uncertainty
quantification in molecular dynamics studies of the glass transition temperature. Polymer 87,
246–259 (2016).
13. Afzal, M. A. F. et al. Correction to “High-Throughput Molecular Dynamics Simulations
and Validation of Thermophysical Properties of Polymers for Various Applications”. ACS
Appl. Polym. Mater. 7, 17179–17179 (2025).
14. Guseva, D. V. et al. Dynamic and Static Mechanical Properties of Crosslinked Polymer
Matrices: Multiscale Simulations and Experiments. Polymers 10, 792 (2018).

## Page 25

15. Vladkov, M. & Barrat, J.-L. Linear and nonlinear viscoelasticity of a model polymer
melt: Molecular Dynamics and Rouse Modes analysis.
https://doi.org/10.48550/ARXIV.COND-MAT/0507229 (2005) doi:10.48550/ARXIV.COND-
MAT/0507229.
16. Iwaoka, N., Hagita, K. & Takano, H. Estimation of Relaxation Modulus of Polymer
Melts by Molecular Dynamics Simulations: Application of Relaxation Mode Analysis. J.
Phys. Soc. Jpn. 84, 044801 (2015).
17. Ghajar, M. H., Mosavi Mashhadi, M. & Ghattan Kashani, H. Dynamic mechanical
analysis of Bucky Gel actuator electrolyte by molecular dynamics simulation. Comput. Mater.
Sci. 149, 379–385 (2018).
18. Ebrahimi, S., Meunier, M. & Soldera, A. Molecular dynamics simulation of the
dynamical mechanical analysis of polybutadiene. Polym. Test. 111, 107585 (2022).
19. Hayashi, Y., Shiomi, J., Morikawa, J. & Yoshida, R. RadonPy: automated physical
property calculation using all -atom classical molecular dynamics simulations for polymer
informatics. Npj Comput. Mater. 8, 222 (2022).
20. Sahu, H., Shen, K.-H., Montoya, J. H., Tran, H. & Ramprasad, R. Polymer structure
predictor (PSP): A python toolkit for predicting atomic -level structural models for a range of
polymer geometries. J. Chem. Theory Comput. 18, 2737–2748 (2022).
21. Duncan, J. C. & Price, D. M. Thermomechanical, dynamic mechanical and dielectric
methods. in Principles of Thermal Analysis and Calorimetry  164–213 (2016).
doi:10.1039/BK9781782620518-00164.
22. Menard, K. P. & Menard, N. R. Dynamic Mechanical Analysis . (2020).
doi:10.1201/9780429190308.

## Page 26

23. Mamache, F. E., Mesbah, A., Zaïri, F. & Vozniak, I. A Coupled Electro -Mechanical
Homogenization-Based Model for PVDF-Based Piezo-Composites Considering α → β Phase
Transition and Interfacial Damage. Polymers 15, 2994 (2023).
24. Zhu, W., Ma, J., Nan, X., Osei Lartey, P. & Yang, Y. Study on dispersion of reduced
graphene oxide on physical performance of polyvinylidene fluoride composites by Hansen
solubility parameters. Colloid Polym. Sci. 297, 213–224 (2019).
25. Meng, N. et al. Ultrahigh β-phase content poly(vinylidene fluoride) with relaxor -like
ferroelectricity for high energy density capacitors. Nat. Commun. 10, 4535 (2019).
26. Lou, W., Xie, C. & Guan, X. Understanding radiation -thermal aging of
polydimethylsiloxane rubber through molecular dynamics simulation. Npj Mater. Degrad. 6,
84 (2022).
27. Williams, M. L., Landel, R. F. & Ferry, J. D. The Temperature Dependence of Relaxation
Mechanisms in Amorphous Polymers and Other Glass -forming Liquids. J. Am. Chem. Soc.
77, 3701–3707 (1955).
28. Sencadas, V., Lanceros-Méndez, S., Sabater I Serra, R., Andrio Balado, A. & Gómez
Ribelles, J. L. Relaxation dynamics of poly( vinylidene fluoride) studied by dynamical
mechanical measurements and dielectric spectroscopy. Eur. Phys. J. E 35, 41 (2012).
29. Pei, Y. & Zeng, X. C. Elastic properties of poly(vinyldene fluoride) (PVDF) crystals: A
density functional theory study. J. Appl. Phys. 109, 093514 (2011).
30. Belin, B., Yiannourakou, M., Lachet, V. & Rousseau, B. Modeling Method for
Semicrystalline Polymers Controlling Aspects of the Morphology at the Molecular Scale for
the Study of Mechanical and Physicochemical Properties. J. Phys. Chem. B 126, 9673–9685
(2022).

## Page 27

31. Lin, S.-T., Maiti, P. K. & Goddard, W. A. Two-Phase Thermodynamic Model for
Efficient and Accurate Absolute Entropy of Water from Molecular Dynamics Simulations. J.
Phys. Chem. B 114, 8191–8198 (2010).
32. Plimpton, S. Fast Parallel Algorithms for Short -Range Molecular Dynamics. J. Comput.
Phys. 117, 1–19 (1995).
33. Thompson, A. P. et al. LAMMPS - a flexible simulation tool for particle -based materials
modeling at the atomic, meso, and continuum scales. Comput. Phys. Commun. 271, 108171
(2022).
34. Meng, N. & et al. Ultrahigh β -phase content poly(vinylidene fluoride) with relaxor -like
ferroelectricity for high energy density capacitors. Nat. Commun. 10, (2019).
35. Byutner, O. G. & Smith, G. D. Quantum chemistry based force field for simulations of
poly(vinylidene fluoride). Macromolecules 33, 4264–4270 (2000).
36. Jorgensen, W. L., Maxwell, D. S. & Tirado -Rives, J. Development and testing of the
OPLS all-atom force field on conformational energetics and properties of organic liquids. J.
Am. Chem. Soc. 118, 11225–11236 (1996).
37. Ganose, A. M. et al. Atomate2: modular workflows for materials science. Digit. Discov.
4, 1944–1973 (2025).
38. Brooks, B. R. et al. CHARMM: The biomolecular simulation program. J. Comput. Chem.
30, 1545–1614 (2009).
39. Case, D. A. et al. The Amber biomolecular simulation programs. J. Comput. Chem. 26,
1668–1688 (2005).

## Page 28

40. Sun, H. COMPASS: An ab Initio Force-Field Optimized for Condensed -Phase
ApplicationsOverview with Details on Alkane and Benzene Compounds. J. Phys. Chem. B
102, 7338–7364 (1998).
41. Mayo, S. L., Olafson, B. D. & Goddard, W. A. DREIDING: a generic force field for
molecular simulations. J. Phys. Chem. 94, 8897–8909 (1990).
42. Unke, O. T. et al. Machine Learning Force Fields. Chem. Rev. 121, 10142–10186 (2021).
43. Brown, W. M., Kohlmeyer, A., Plimpton, S. J. & Tharrington, A. N. Implementing
molecular dynamics on hybrid high performance computers – Particle–particle particle -mesh.
Comput. Phys. Commun. 183, 449–459 (2012).
44. Nosé, S. A unified formulation of the constant temperature molecular dynamics methods.
J. Chem. Phys. 81, 511–519 (1984).
45. Hoover, W. G. Canonical dynamics: Equilibrium phase -space distributions. Phys. Rev. A
31, 1695–1697 (1985).
46. Martyna, G. J., Tobias, D. J. & Klein, M. L. Constant pressure molecular dynamics
algorithms. J. Chem. Phys. 101, 4177–4189 (1994).
47. Evans, D. J. & Morriss, G. Statistical Mechanics of Nonequilibrium Liquids . (Cambridge
University Press, 2008). doi:10.1017/CBO9780511535307.
48. Shannon, C. E. Communication in the Presence of Noise. Proc. IRE 37, 10–21 (1949).
49. Yang, B. et al. PVDF blended PVDF-g-PMAA pH-responsive membrane: Effect of
additives and solvents on membrane properties and performance. J. Membr. Sci. 541, 558–566
(2017).

## Page 29

50. Thompson, A. P., Plimpton, S. J. & Mattson, W. General formulation of pressure and
stress tensor for arbitrary many -body interaction potentials under periodic boundary
conditions. J. Chem. Phys. 131, (2009).
51. Starkova, O. & Aniskevich, A. Limits of linear viscoelastic behavior of polymers. Mech.
Time-Depend. Mater. 11, 111–126 (2007).
52. Feller, S. E., Zhang, Y., Pastor, R. W. & Brooks, B. R. Constant pressure molecular
dynamics simulation: The Langevin piston method. J. Chem. Phys. 103, 4613–4621 (1995).
53. Mano, J. F., Sencadas, V., Costa, A. M. & Lanceros-Méndez, S. Dynamic mechanical
analysis and creep behaviour of β -PVDF films. Mater. Sci. Eng. A 370, 336–340 (2004).
54. Iyer, K. A. Chain mobility, secondary relaxation, and oxygen transport in terephthalate
copolyesters with rigid and flexible cyclic diols. Polymer 129, 117–126 (2017).
55. Aho, J., Boetker, J. P., Baldursdottir, S. & Rantanen, J. Rheology as a tool for evaluation
of melt processability of innovative dosage forms. Int. J. Pharm. 494, 623–642 (2015).

Figure legends
Figure 1: Equilibration of amorphous PVDF.  a) Total energy convergence during equilibration: (i) conjugate -gradient
minimization , (ii) 10 ps ramped NVT heating (1 K → 300 K), (iii) 200 ps NPT equilibration at target temperature, (iv) 300 ps NPT
annealing to 400 K, (v) 300ps NPT cooling back to 300 K, (vi) 1 ns NPT density equilibration, and (vii) 200ps of NVT at
equilibrated density . b) Density evolution over same protocol:  despite the drastic system size difference (6 200 atoms vs 19216
atoms), both systems equilibrate within a 0.01g/ cm3 difference in density.
Figure 2: High-frequency PVDF Young’s modulus response across temperature and frequency. Axial virial-stress loops
and fitted Young’s moduli for the small and large PVDF systems at 6% strain. Panels (a,b) show stress -strain loops at 10 GHz
across temperature, where increasing temperature softens the response. Panels (c,d) show loops at 96.85 ° C across frequency,
where increasing frequency broadens the hysteresis and stiffens the apparent modulus. Panels (e,f ) summarize the full grid,
showing the expected competition between thermal softening and frequency stiffening; the 100 -chain/10-monomer system spans
934-3268 MPa, while the 2 -chain/1600 -monomer system spans 739 -2561 MPa.
Figure 3: High-frequency dynamic mechanical response near the experimental PVDF glass -transition region. Storage
modulus, loss modulus, and loss tangent were measured at 25 GHz for the two PVDF systems using the axial virial stress signal .
The red vertical line marks the experimental PVDF Tg near -35 °C, but the plotted loss features are interpreted as high -frequency
mechanical -loss features rather than direct low -frequency Tg assignments. The storage modulus decreases with increasing
temperature in both systems, while the loss tangent remains broad and noisy, supporting the need for WLF relaxation -time
extrapolation rather than direct peak matching.
Figure 4: WLF relaxation -time extrapolation of PVDF Tg from high-frequency DMAx data. WLF-shifted alpha relaxation
times are shown for the 100 -chain/10 -monomer and 2 -chain/1600 -monomer PVDF systems. The gray band marks the 10 -500
GHz simulation period range, and the dashed red line marks the 100 s relaxation -time criterion used for experime ntal Tg
comparison. The Tg-referenced WLF parameters give -37.31 °C and -41.06 °C for the small and large systems, while the Tg + 43

## Page 30

°C reference gives -43.87 °C and -47.41 °C. These values remain within 12.5 °C of the experimental PVDF Tg, showing that the
master-curve approach provides a physically meaningful bridge from GHz simulations to low -frequency DMA.
Figure 5: Strain-amplitude convergence of PVDF dynamic mechanical properties. Storage modulus, loss modulus, loss
tangent, fit quality, RMSE, and stress offset are plotted as functions of strain amplitude for both PVDF systems at 25 GHz.
Below 6% strain, the fitted properties are under -resolved because the stress response is too small relative to thermal noise. At and
above 6%, the response becomes more stable, while very large strains begin to increase RMSE and alter the stress offset. The
selected 6% strain therefore represents the lowest reliable amplitude that improves signal qua lity while avoiding the stronger
nonlinear artifacts observed at larger deformation.
Figure 6: Cycle-count convergence of PVDF dynamic mechanical properties. Storage modulus, loss modulus, loss tangent,
relative error versus the 10 -cycle reference, and fit quality are shown as functions of the number of analyzed cycles at 25 GHz
and 6% strain. The 100 -chain/10 -monomer system reaches the selected convergence cri terion after 3 cycles, while the 2 -
chain/1600 -monomer system requires 5 cycles. Additional cycles reduce error more gradually but provide diminishing returns,
showing that cycle -count convergence can shorten production runs while preserving the moduli used  downstream.
Figure 7: Amorphous PVDF simulation cell. The model comprises 10 0 chains of 10 monomers each (6 ,200 atoms total),
terminated and wrapped under periodic boundary conditions at an initial density of 1.68 g cm⁻³. Alternative chain/monomer
configurations yielded similar average properties, the longer -chain setup ensured proper molecular entanglement and reduced
pressure noise, improving the reliability of dynamic mechanical property calculations.
Figure 8: DMAx workflow.  Automated computational framework for extracting polymer mechanical properties . Standard
parameters —strain amplitude, runtime for convergence, and ranges of frequency and temperature —are determined self -
consistently, enabling calculation of glass transition temperature, storage and loss moduli, and master curves.
Figure 9: Strain-amplitude limits in the PVDF virial stress signal. Representative axial virial -stress traces illustrate the need
for strain -amplitude convergence before extracting moduli. At 1% strain, the sinusoidal stress response is weak relative to
thermal stress fluctuations, producing a low-quality fit despite a plausible fitted modulus. At 18% strain, the signal is strong but
shows larger nonlinear excursions and higher residual error. These two limiting cases motivate selecting an intermediate stra in
amplitude that balances signal resolution with approximately line ar viscoelastic response.
Figure 10: Error analysis for amorphous PVDF. a) Uncertainty range for a 6, 200-atom cell. Five replicas at four frequencies
(10–25 GHz) show that scatter in storage, loss, and tangent moduli is frequency -dependent  but not sizable  (±1–5%). Error bars
denote one standard deviation across velocity seeds. b) System -size effect on uncertainty (19,216 atoms). Tripling the atom count
and accounting for experimental -like molecular weights barely reduces the error in property prediction , indicating that the virial
first-harmonic approach produces a consistent signal regardless of the system’s size and initial conditions . The ~3× increase in
computational cost shows little to no  trade-off between precision and throughput.
