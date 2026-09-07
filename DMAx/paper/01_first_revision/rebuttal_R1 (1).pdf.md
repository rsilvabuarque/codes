# Extracted text: rebuttal_R1 (1).pdf


## Page 1

University of California San Diego • 9500 Gilman Drive
La Jolla, California 92023
Reviewer 1
We thank the reviewer for a thorough review that has substantially strengthened
the manuscript. We address each comment (in italics) below.
Major Comment 1
Only a few prior simulated DMA studies are mentioned in the introduction. The
introduction would benefit from a slightly broader contextualization of existing
simulation efforts related to dynamic mechanical analysis… A more complete
discussion would help clarify the novelty and positioning of the proposed framework.
Agreed. The Introduction now situates DMAx among four related classes of prior
work: (i) density/specific-volume MD workflows for estimating 𝑇𝑇
𝑔𝑔; (ii)
equilibrium/stress-autocorrelation approaches (Green–Kubo, Rouse-mode
analyses); (iii) explicit oscillatory-deformation or cyclic-stress NEMD studies most
directly analogous to DMAx; and (iv) automated polymer-structure/property-
prediction workflows. This clarifies that DMAx is not the first use of cyclic MD
deformation, but adds an automated, reproducible workflow for strain-
amplitude/cycle-count selection, tensor-resolved harmonic parsing, replicate-seed
uncertainty estimation, and consistent application across frequency/temperature
sweeps — and that raw GHz outputs should be read as high-frequency observables
rather than direct low-frequency DMA measurements, absent validated
TTS/relaxation-time extrapolation.
Revised Introduction (excerpt): “Computational approaches to Dynamic
Mechanical Analysis (DMA) offer a promising pathway to access high-
frequency viscoelastic regimes that remain difficult to probe
experimentally. In atomistic Molecular Dynamics (MD), a system can be
subjected either to an imposed periodic strain followed by direct analysis
of the tensor-resolved stress response, or to equilibrium/relaxation
analyses from which frequency-dependent moduli are inferred. Prior
simulation studies relevant to this objective fall into several related but
distinct categories. The primary class uses density, specific-volume, or
pressure–volume–temperature trajectories to estimate glass-transition
temperatures rather than dynamic moduli, including early MD-based
estimates of polymer glass-transition temperatures (11), atomistic studies
of glass transition in model polyamides and related polymers (12,13), and
more recent high-throughput GPU-accelerated screening workflows for
polymer thermophysical properties (14). Related multiscale simulation
efforts have also examined static and dynamic mechanical properties of
crosslinked polymer matrices in conjunction with experiments (15). A
second class estimates viscoelastic response from equilibrium or
relaxation information; for example, Vladkov and Barrat compared Green–
Kubo, nonequilibrium MD, and Rouse-mode analyses for a model
unentangled polymer melt (16), while Iwaoka et al. developed a
relaxation-mode-analysis framework for estimating polymer-melt
relaxation moduli over broad time scales (17). A third, more directly

## Page 2

University of California San Diego • 9500 Gilman Drive
La Jolla, California 92023
analogous class imposes oscillatory deformation or analyzes cyclic stress
responses. Ghajar et al. applied all-atom MD to the dynamic mechanical
analysis of a PVDF/ionic-liquid bucky-gel actuator electrolyte, reporting
frequency-dependent storage-modulus and viscosity trends in tensile and
shear modes (18). Ebrahimi et al. more recently simulated the dynamical
mechanical analysis of 1,4-polybutadiene and compared Green–Kubo-
derived moduli with moduli extracted from cyclic stress time series (19).
Finally, automated polymer-simulation frameworks such as RadonPy and
the Polymer Structure Predictor have advanced high-throughput structure
generation and property prediction, although they were not designed
specifically as tensor-resolved oscillatory-DMA workflows (20,21).
DMAx builds upon prior atomistic oscillatory NEMD and viscoelastic-
simulation studies by adding an automated, reproducible workflow for
selecting strain amplitude and cycle count, parsing tensor-resolved
harmonic stress responses, estimating uncertainty from replicate velocity
seeds, and applying the same protocol across frequency and temperature
sweeps. Because the accessible simulation frequencies are typically in the
MHz–GHz regime, the resulting quantities are high-frequency atomistic
dynamic-mechanical observables rather than direct substitutes for
conventional low-frequency DMA measurements, unless supported by
validated time–temperature or relaxation-time extrapolation. DMAx
enables the construction of such master curves, providing a direct bridge
to low-frequency experimental datasets. From this workflow, we extract
key mechanical descriptors — including Young’s modulus, glass transition
temperature, storage modulus, loss modulus, and loss tangent — under
controlled thermodynamic conditions. The transferability of DMAx
facilitates rapid screening of viscoelastic properties across material
libraries, positioning it as a valuable tool for the discovery of materials
tailored for applications in acoustic manipulation, soft robotics, and high-
frequency signal transduction.”
Major Comment 2
Figure quality should be improved… In Figure 1, the label font size is small and
overlaps the plotted curves… In Figure 10, the panel labels (a, b) are missing…
Improving figure resolution, font sizes, and layout alignment would significantly
strengthen the manuscript’s presentation.
Agreed: most figures have been regenerated in a consistent, higher-resolution style.
• Figure 1: replotted to better show PVDF equilibration. We include here, for
the reviewers, the 10-chain/100-monomer PVDF configuration and a PDMS
configuration with 10-chain, 100-monomer, the latter with OPLS-AA plus two
additional force fields used by Xiang et al. for PDMS — DREIDING and
HUANG — matching their chain/monomer count. Equilibration was also
revised to include annealing steps that better represent chain entanglement.

## Page 3

University of California San Diego • 9500 Gilman Drive
La Jolla, California 92023
• Figure 2: replotted from the new first-harmonic virial fit (less noisy than raw
pressure) and now shows Young’s Modulus vs. pressure and temperature.
Trends (stiffening with pressure, softening with temperature) match
expected polymer behavior, and the new modulus range agrees with the 1.5–
3.5 MPa range reported for glassy/rubbery PVDF.
• Figure 3: regenerated for the new structures/equilibration and now includes
both the small and large PVDF systems. Noisy peaks now appear near −20°C
and +20°C for both systems. The short-chain system shows a higher low-T
storage modulus and stronger high-T damping (dense packing, chain-end
mobility); the long-chain system is smoother with slightly higher average
loss modulus (continuous backbone stress transfer, broader constrained
relaxation). These peaks correlate more with data noise than with a true
glass transition — they may reflect secondary relaxations — and, as one
reviewer noted, at these frequencies the true 𝑇𝑇
𝑔𝑔 signature should shift to
much higher temperature. We now state explicitly that this raw analysis is
insufficient for the experimental 𝑇𝑇𝑔𝑔 and motivate the master-curve analysis
on that basis.
• Figure 4: rebuilt using the glass-temperature analysis suggested by the
reviewers, using axial virial-stress master-curve data from the 100×10 and
2×1600 PVDF systems across 20 temperatures (26.85–159.85°C) and 10
frequencies (10–500 GHz) each. Rather than assigning the raw GHz loss
feature to 𝑇𝑇𝑔𝑔, we use the WLF-shifted loss-modulus maximum to define 𝑓𝑓𝛼𝛼(𝑇𝑇),
convert to 𝜏𝜏𝛼𝛼(𝑇𝑇) = 1/𝑓𝑓𝛼𝛼(𝑇𝑇), and report the temperature where 𝜏𝜏𝛼𝛼 = 100 s.
The 𝑇𝑇𝑔𝑔-referenced WLF set gives −37.31°C (10×100) and −41.06°C (2×1600);
the 𝑇𝑇𝑔𝑔+43°C reference set gives −43.87°C and −47.41°C. All four
extrapolations are within 12.5°C of the experimental PVDF 𝑇𝑇𝑔𝑔 = −35°C, with
the best (10×100, 𝑇𝑇𝑔𝑔-referenced) differing by only 2.3°C. The
caption/discussion now emphasize this is a model-dependent
WLF/relaxation-time extrapolation, not a direct GHz-peak assignment.
• Figure 5 (Strain Amplitude Convergence): replotted for the new structure.
We retain ~6% strain (close to the original 8%) as the most continuous
regime across SM/LM/loss-tangent with reliable R² and RMSE.
• Figure 6 (Runtime/Cycle Convergence): replotted for the new structure;
modulus and error now converge by roughly cycle 3 (small PVDF) and cycle
5 (large PVDF) of the 10 simulated.
• Figure 7 (PVDF structure snapshot) now reflects the 100-chain/10-
monomer primary system.
• Figure 8 (DMAx workflow diagram) unchanged.
• Figure 9 (strain-noise illustration) unchanged; strain regimes above/below
optimal are described generally since specific frequency values are not
relevant to this illustration.
• Figure 10: replotted for the new structure at the original study’s frequencies
(10, 15, 20, 25 GHz), with proper panel labels and improved readability.

## Page 4

University of California San Diego • 9500 Gilman Drive
La Jolla, California 92023
• Figure S1 (new, SI): equilibration behavior of the other systems (PVDF
100mer-10chain; PDMS 100mer-11chain, multiple force fields).
• Figure S2 (new, SI): dynamic-mechanical data vs. temperature/pressure for
master-curve construction.
• Figure S3 (new, SI): density-based glass transition temperature for the
10mer-100chain PVDF structure.
• Figure S4 (new, SI): computational-cost comparison, DMAx vs. density-based
𝑇𝑇𝑔𝑔 estimation.
Major Comment 3
Experimental PVDF samples often contain semicrystalline domains, which elevate
density and stiffness… the framework’s current inability to simulate semicrystalline
architectures — and how this impacts broader applicability… warrants a more
detailed discussion.
Agreed. The manuscript now states explicitly that fully amorphous PVDF is a
morphology-limited validation target: crystalline domains raise density/modulus,
constrain adjacent amorphous chains, alter interphase mobility, and shift/broaden
loss features, so amorphous PVDF is not a strict one-to-one proxy for
semicrystalline experimental PVDF — despite the good 𝑇𝑇
𝑔𝑔 agreement.
Revised text: “The simulated densities obtained with OPLS-AA are lower
than the experimental amorphous PVDF density reference of 1.68 g/cm³
reported by Meng et al.(25) However, that literature value is a reference
for crystallinity analysis of processed semicrystalline PVDF films, while the
present structures are finite, fully amorphous OPLS-AA models
equilibrated under ambient-pressure MD. The absence of crystalline β-
phase packing, pressure-induced densification, and long-timescale
relaxation — together with possible force-field density bias for polar
fluoropolymers — contribute to the density discrepancy. For the PDMS
system reported in the Supplementary Information, the equilibrated
density (0.993 g/cm³, OPLS-AA) is much closer to the average
experimental value (26) of 0.995 g/cm³, underscoring the morphology
effect on equilibrated density. Nevertheless, PVDF mechanical-property
predictions discussed later in this section remain in good agreement with
experiment despite this crystallinity/density discrepancy.”
We also expanded the future-work statement on semicrystalline-structure
generation (in the spirit of Belin et al.), specifying that a robust extension requires
explicit crystalline lamellae or hybrid amorphous-crystalline cells, orientation
control, interphase equilibration, and morphology-specific validation:
“Two practical improvements follow. First, we will integrate
semicrystalline-structure generation (e.g., workflows in the spirit of Belin
et al. (28)) and ensure crystalline cells are resized to be commensurate
with the amorphous boxes used here.”

## Page 5

University of California San Diego • 9500 Gilman Drive
La Jolla, California 92023
To provide a cleaner amorphous benchmark alongside this discussion, we added
PDMS analyses across several force fields (see Reviewer 2, Major Comment 3).
Major Comment 4
The manuscript uses relatively small simulation systems… Figure 10 discusses the
impact of system size on modulus uncertainty… Could the authors comment on
whether other key outputs (e.g., Tg estimation, master curve construction) are also
robust to system size?
The reworked error analysis (Figure 10) now covers both the 100×10 and 2×1600
PVDF structures with the tensor-resolved harmonic parser. Loss modulus and loss
tangent uncertainty are comparable in magnitude across the two system sizes;
storage-modulus uncertainty is somewhat higher for the larger system at the
highest frequencies (e.g., 25 GHz average error of 89 MPa vs. 27 MPa) but remains
small relative to the reported modulus (<10%). More directly answering whether 𝑇𝑇
𝑔𝑔
estimation itself is robust to system size: the master-curve extrapolation (Figure 4)
gives 𝑇𝑇𝑔𝑔 values within ~3.7°C of each other between the two system sizes for either
WLF parameterization (−37.31 vs. −41.06°C; −43.87 vs. −47.41°C) — a spread
comparable to that introduced by the choice of WLF reference convention alone,
indicating the master-curve 𝑇𝑇𝑔𝑔 is not strongly size-dependent even though raw
stress noise is somewhat higher for the larger system.
Major Comment 5
The simulations use chains of 100 monomers, but does not address how molecular
weight influences viscoelastic properties… A brief justification of the chosen chain
length… would improve clarity and generalizability.
Agreed. We added a chain-length limitation discussion clarifying that the original
10-monomer PVDF chains are computational model chains, not a complete
molecular-weight series.
Revised text: “System size is now treated as a convergence variable rather
than as a fixed atom-count threshold. The PVDF analysis compares a
smaller 100-chain, 10-monomer-per-chain system (6200 atoms) with a
larger 2-chain, 1600-monomer-per-chain system (19216 atoms). This
comparison matters because the stress tensor is a fluctuating microscopic
quantity, and finite cells can over-represent particular chain
conformations, packing motifs, or relaxation pathways. Larger systems
generally improve configurational sampling and reduce sensitivity to
individual-chain morphology, at higher computational cost; DMAx
therefore combines system-size checks with strain-amplitude and cycle-
count convergence rather than assuming one system size is universally
sufficient.”
The larger structure is not a supercell of the 10×100 system but two 1600-monomer
chains — roughly 102 kDa at 64 g/mol per repeat unit, close to the Mn ≈ 107,000 /
Mw ≈ 275,000 reported for a membrane-fabrication PVDF grade. Its glass-

## Page 6

University of California San Diego • 9500 Gilman Drive
La Jolla, California 92023
temperature sweep shows similar room-temperature noise but broadly similar
temperature-dependent behavior near the experimental 𝑇𝑇𝑔𝑔.
Major Comment 6
DMAx currently supports only the OPLS-AA force field… a brief discussion of whether
the framework could be extended to accommodate additional force fields… would help
clarify its generalizability.
The revised Methods clarify that the automated route defaults to OPLS-AA, but
DMAx can run any properly prepared LAMMPS data file, and can also accept
.bgf/.pdb (or other bonded structure files) with an appropriate force field.
Revised text: “By default, the automated DMAx parameterization route
uses OPLS-AA when no alternative force field is specified. OPLS-AA has
shown good transferability across many organic and polymeric systems
(36), and its bonded terms, nonbonded parameters, and dihedral form are
directly compatible with the LAMMPS input styles used here. However,
DMAx itself is not restricted to OPLS-AA: any properly parameterized
LAMMPS data file and compatible input script can be used in the
equilibration, oscillatory deformation, and analysis workflow. Full
automation for additional force fields such as CHARMM, AMBER,
COMPASS/class2, DREIDING, or machine-learned interatomic potentials
requires more than exchanging parameter names (38–42); the workflow
must consistently map atom types, partial charges, bonded functional
forms, nonbonded mixing rules, 1-4 scaling conventions, long-range
electrostatics, virial stress definitions, and LAMMPS pair/bond/angle/
dihedral styles. Thus, DMAx can already run non-OPLS systems through
user-supplied LAMMPS inputs, while fully automated force-field
generation for each additional force field requires separate validation.
We provide multiple options for generating polymer systems in DMAx. For
simple linear homopolymers and supported repeat-unit chemistries, the
workflow integrates with the PolymerStructurePredictor (PSP) package of
Sahu et al. (20), where users supply a monomer/repeat-unit SMILES
string, chain length, chain count, target density/box information, and other
build parameters. This SMILES-based route is automated for supported
bonding patterns and atom-typing rules but should not be interpreted as
guaranteed topology generation for every arbitrary SMILES string without
user inspection; more complex architectures, unusual functional groups,
mixed chemistries, additives, or unsupported bonding motifs may require
user-supplied structures, manual topology checks, or custom parameter
assignment. DMAx also accepts atomic structures in MSI Biograf (.bgf),
Sybyl (.mol2), and Protein Data Bank (.pdb) formats. Additional formats
such as CIF and POSCAR are supported when useful, though these
generally lack explicit bonding information and require bond inference
during preprocessing. Finally, users can supply pre-generated LAMMPS

## Page 7

University of California San Diego • 9500 Gilman Drive
La Jolla, California 92023
data files directly — the most general route for externally prepared
systems or non-default force fields (32,33).”
As concrete evidence of broader force-field use, we added PDMS parameterizations
with OPLS, DREIDING, and a class2-inspired force field (Reviewer 2, Major Comment
3 / PDMS figures), while noting that force-field automation requires care with
bonded styles, 1-4 scaling, charge conventions, mixing rules, and long-range
electrostatics.
Major Comment 7
While the paper justifies the 10-100 GHz simulation range via technical and
computational feasibility, this range is still far above what’s experimentally accessible
in standard DMA (typically 0.01-100 Hz); it would be helpful to clarify the relevance
and transferability of GHz-scale simulation outputs to experimental time scales.
The manuscript now states explicitly that raw GHz-scale moduli/loss features are
high-frequency atomistic observables — useful for mechanistic interpretation and
screening under a consistent protocol, but not directly comparable to low-frequency
DMA without validated TTS/relaxation-time mapping. The updated master-curve
approach (see Major Comment 1’s revised Introduction text, and Figure 4) provides
that mapping to obtain 𝑇𝑇𝑔𝑔 and other properties comparable to the experimental
frequency regime.
Major Comment 8
While the proposed method avoids time-intensive NPT protocols for Tg estimation, it
would strengthen the manuscript to compare this new approach against traditional
volume-based Tg determination to benchmark its accuracy.
We added a PVDF equilibrium specific-volume 𝑇𝑇𝑔𝑔 comparison to the SI, plus a
computational-cost comparison between the two methods (Figure S4). For PVDF
100×10, the density-based method gives a slope change at 𝑇𝑇𝑔𝑔 = −8.7°C, within 30°C
of experiment; the DMAx master-curve approach gives ≤15°C error, usually within
5°C, for both PVDF and PDMS.
Minor Comment 1
Several figures use unit formatting that does not conform to standard scientific
conventions (e.g., “g/cm³”, “R²”)…
All regenerated figures and the manuscript now use standard notation (g/cm³,
cm³/g, R², etc.).
Minor Comment 2
In Figure 4, the distinction between light blue and dark blue dots is unclear… Explicit
labeling would enhance clarity.

## Page 8

University of California San Diego • 9500 Gilman Drive
La Jolla, California 92023
Addressed by the Figure 4 rebuild described under Major Comment 1 (master-curve
construction) above; the new figure and caption clarify what each point represents.
Minor Comment 3
The manuscript states that the master-curve construction used 100 simulations
spanning 10-100 GHz and -70°C to 20°C… it appears that all simulations are
atomistic… but this is not explicitly stated… justification for selecting such high
frequencies… is warranted.
The revised Methods now state explicitly that master-curve simulations are fully
atomistic LAMMPS NEMD:
“Fully atomistic MD simulations were performed with the Large-scale
Atomic/Molecular Massively Parallel Simulator (LAMMPS) (32,33).”
The high-frequency window is justified as the atomistically accessible regime, while
low-frequency comparison requires TTS/relaxation-time extrapolation rather than
a direct GHz-peak reading:
Revised Introduction (opening): “Computational approaches to Dynamic
Mechanical Analysis (DMA) offer a promising pathway to access high-
frequency viscoelastic regimes that remain difficult to probe
experimentally. Frequencies in the tens of megahertz can be routinely
achieved, and simulations extending into the gigahertz domain are
tractable within high-throughput computational frameworks.
Furthermore, reaching the experimental frequency regime of 0.01–1000
Hz is achievable by extrapolating the computational high-frequency data
with the same TTS principle utilized experimentally in MC construction.”
Minor Comment 4
The manuscript does not clarify how electrostatic interactions are handled in the
simulations. For polar polymers like PVDF, long-range charge interactions can
significantly influence viscoelastic properties. Please specify how these interactions are
treated…
The revised Methods specify the electrostatic treatment used in LAMMPS inputs:
Revised text: “For the atomistic PVDF simulations reported here, bonded
interactions were described with harmonic bonds and angles and OPLS
dihedrals, with special_bonds lj/coul 0.0 0.0 0.5 for OPLS-compatible 1-4
scaling. Nonbonded interactions used geometric mixing with
lj/cut/coul/long; long-range electrostatics were treated by particle–
particle particle–mesh using kspace_style pppm 1.0e-5, with real-space
cutoffs of 10–11 Å depending on the input set (43). This treatment is
especially important for polar polymers such as PVDF, where partial-
charge interactions can influence density, chain packing, stress
fluctuations, and the resulting storage modulus, loss modulus, and loss
tangent.”

## Page 9

University of California San Diego • 9500 Gilman Drive
La Jolla, California 92023
Reviewer 2
We thank the reviewer; these comments have also made the work substantially
stronger. We address each concern (in italics) below.
Major Comment 1 — Physical inconsistency in 𝑻𝑻𝒈𝒈 determination
The authors report a Loss Tangent peak at ~−30°C while driving the simulation at 5
GHz… It is physically impossible for the alpha relaxation to remain at −30°C at
nanosecond timescales… The peak observed by the authors at −30°C is likely a
secondary relaxation (beta or gamma) or an artifact, yet it is currently misidentified
as the glass transition. The authors must rigorously justify this assignment or, more
likely, reclassify the peak.
Agreed — this is the most important scientific revision in this round. The
manuscript no longer assigns the raw GHz PVDF loss-tangent peak to the low-
frequency α glass transition; it is now described as a high-frequency dynamic-
mechanical loss feature, potentially a secondary relaxation. We note that secondary
relaxation, morphology, thermostat coupling, and insufficient low-frequency
extrapolation may all contribute to this peak, and we have shifted our primary 𝑇𝑇
𝑔𝑔-
parity claim to the master-curve analysis (see Major Comment 2).
Revised text: “We next assess glass-transition features purely at the high-
frequency regime. Fig. 3 shows 𝐸𝐸′, 𝐸𝐸″, and tan𝛿𝛿 for PVDF at 25 GHz using
DMAx-optimized strain amplitude and runtime. Data were collected
around the experimental PVDF glass transition temperature regime of
−35°C (24); small peaks appear near −20°C and 25°C in both systems.
These are believed to be secondary relaxations or data noise, given that the
error margin at these points is comparable to the peak signal itself.
Because the experimental glass temperature is measured at roughly 0.01
Hz, and these simulations run 9 orders of magnitude higher in frequency,
the loss-tangent peak marking the true glass-transition regime would be
expected at much higher temperature.”
Major Comment 2 — 𝑻𝑻
𝒈𝒈 extraction via α-relaxation at 100 s
The comparison of the raw simulation peak at 5 GHz directly to experimental values
(at ~1 Hz) is methodologically flawed… To make a valid comparison, I recommend…
(1) Construct the Master Curve, (2) Extract the WLF shift factors, (3) Extrapolate to
find the temperature where the relaxation time = 100 s.
Agreed. Revised Figure 4 applies this procedure directly. We build the master curve
from high-temperature, multi-frequency PVDF NEMD data using:
log10(𝑎𝑎𝑇𝑇) = − 𝐶𝐶1�𝑇𝑇 −𝑇𝑇𝑟𝑟𝑟𝑟𝑟𝑟�
𝐶𝐶2 + �𝑇𝑇 −𝑇𝑇𝑟𝑟𝑟𝑟𝑟𝑟�, 𝑓𝑓𝑟𝑟𝑟𝑟𝑟𝑟 = 𝑓𝑓 𝑎𝑎𝑇𝑇, 𝜏𝜏𝛼𝛼(𝑇𝑇) = 1
𝑓𝑓𝛼𝛼(𝑇𝑇)

## Page 10

University of California San Diego • 9500 Gilman Drive
La Jolla, California 92023
The reported 𝑇𝑇𝑔𝑔 is the root of 𝜏𝜏𝛼𝛼�𝑇𝑇𝑔𝑔� = 100 s, equivalently 𝑓𝑓𝛼𝛼�𝑇𝑇𝑔𝑔� = 0.01 Hz. We
evaluate two literature WLF parameter sets: 𝐶𝐶1 = 17.44, 𝐶𝐶2 = 51.6°𝐶𝐶 with 𝑇𝑇𝑟𝑟𝑟𝑟𝑟𝑟 = 𝑇𝑇𝑔𝑔
(the classical “universal” WLF constants of Williams, Landel & Ferry); and 𝐶𝐶1 = 8.86,
𝐶𝐶2 = 101.6°𝐶𝐶 with 𝑇𝑇𝑟𝑟𝑟𝑟𝑟𝑟 = 𝑇𝑇𝑔𝑔 + 43°𝐶𝐶.
System 𝑇𝑇𝑔𝑔-ref. WLF 𝑇𝑇𝑔𝑔+43°C-ref. WLF
PVDF 100×10 −37.31°C (Δ = −2.31°C) −43.87°C (Δ = −8.87°C)
PVDF 2×1600 −41.06°C (Δ = −6.06°C) −47.41°C (Δ = −12.41°C)
(Deviations relative to experimental PVDF 𝑇𝑇𝑔𝑔 = −35°C.)
The WLF constants are literature defaults, not free fits to the noisy GHz data — this
is deliberately framed as a physically motivated extrapolation and sensitivity
analysis, not an automated black-box 𝑇𝑇
𝑔𝑔.
Major Comment 3 — Validation system choice (PVDF vs. purely amorphous PDMS)
The choice of PVDF for validation introduces unnecessary error and confusion due to
partial confusion between the amorphous and crystalline domains… The authors
should strongly consider validating the workflow on a purely amorphous polymer with
a naturally low Tg such as Polydimethylsiloxane (PDMS)…
We added amorphous PDMS as a validation/benchmark system in the SI (multiple
force-field variants), keeping the main narrative on PVDF to stay close to the
original study. Results are equally satisfactory:
• PDMS 10-chain×100-monomer, OPLS, 25 GHz, 5% strain: virial-stress phase-
binned major-axis slope = 1282 MPa.
• Master-curve (WLF/100 s) 𝑇𝑇
𝑔𝑔: −129.1°C (𝑇𝑇𝑔𝑔-referenced WLF) or −135.4°C
(𝑇𝑇𝑔𝑔+43°C reference), vs. experimental PDMS 𝑇𝑇𝑔𝑔 = −123.0°C.
• Conventional specific-volume fit: 𝑇𝑇𝑔𝑔 = −96.7°C.
The PDMS benchmark supports the central revision: master-curve relaxation-time
extrapolation tracks experiment more closely than a density-slope estimate, in both
polymer systems tested. PDMS moduli remain reported as high-frequency atomistic
first-harmonic values, not low-frequency experimental moduli. We plan a follow-up
study extending DMAx across a range of amorphous polymers, including this PDMS
dataset. (See also Reviewer 1, Major Comment 3, on the amorphous/semicrystalline
density discussion.)
Major Comment 4 — Benchmarking against Rouse/KWW frameworks
The current analysis relies on Gaussian Process Regression (curve fitting) to shift
isotherms, treating the data as a “black box”. The authors should benchmark their
analysis against recent high-frequency MD studies on viscoelasticity, such as Wang et
al. (Macromolecules 54, 2021)…

## Page 11

University of California San Diego • 9500 Gilman Drive
La Jolla, California 92023
As described under Major Comment 2, the master-curve methodology now follows
the Iyer et al.-style procedure of extrapolating the GHz regime to the 100 s
relaxation-time criterion. Noise in the GHz-regime data prevents a clean
independent fit of 𝐶𝐶1/𝐶𝐶2, so we instead use the two literature parameter sets
described above — standard defaults for amorphous polymers [Aho, Boetker,
Baldursdottir & Rantanen, Int. J. Pharm. 494, 623–642 (2015)]— while noting this
requires the user to know the experimental 𝑇𝑇𝑔𝑔 used as reference. This limits full
automation, but gives an accurate way to relate the computational regime to
experimental data. We flag improving the determination of the reference 𝑇𝑇
𝑔𝑔, or the
𝐶𝐶1/𝐶𝐶2 parametrization itself, as future work.
Specific/Minor Comment 5 — Quantify the frequency span
Please explicitly quantify the frequency span (e.g., “1 Hz vs 1 GHz”) to highlight the
magnitude of the extrapolation challenge.
Conventional DMA probes ~0.01–100 Hz; the PVDF atomistic simulations span 1–
500 GHz once the master-curve data points are included — roughly a seven- to
thirteen-decade gap depending on the comparison frequency. The revised
Introduction text stating this is quoted under Reviewer 1, Minor Comment 3.
Specific/Minor Comment 6 — PSP and arbitrary SMILES
Clarify if the PolymerStructurePredictor can automatically generate topologies for any
arbitrary SMILES string or if it is limited to a pre-defined library.
Answered together with Reviewer 1’s Major Comment 6, above: PSP supports
automated construction and OPLS-AA/GAFF-2-style parameterization for supported
repeat units and bonding patterns, but arbitrary SMILES still require user inspection
and chemistry-specific validation. DMAx remains compatible with externally
prepared LAMMPS data files and other bonded structure/force-field inputs (.bgf,
.mol2, .pdb, and CIF/POSCAR with bond inference).
Specific/Minor Comment 7 — Phase lag at 25 GHz
The phase lag of 21° at 25 GHz is interesting. A discussion on how this compares to
extrapolated experimental expectations would be valuable.
Revised Figure 2 (now covering both PVDF systems) shows that the phase lag at 25
GHz and room temperature yields an elliptical stress-strain curve within the elastic
regime, whose major-axis slope equals the system’s Young’s Modulus — in good
agreement with literature estimates for amorphous PVDF (see Reviewer 1, Major
Comment 2).
Specific/Minor Comment 8 — Modulus anomaly at high frequency
The authors report a decrease in Storage Modulus at the highest simulated
frequencies… this unphysical behavior… indicates a breakdown in simulation validity…

## Page 12

University of California San Diego • 9500 Gilman Drive
La Jolla, California 92023
It is recommended that this artifactual data be excluded from the Master Curve
construction.
With the improved parser, high-frequency storage modulus no longer shows this
anomaly (Figure S3): modulus decreases with temperature and increases with
frequency, as physically expected, and the same trend appears in the Young’s
Modulus elliptical stress-strain analysis. We removed the text attributing the old
unphysical behavior to thermostat/barostat coupling artifacts, though we note that
remains a plausible source of the residual higher-frequency noise.
Specific/Minor Comment 9 — Data availability / reproducibility
Ensure the provided link points to the specific commit hash/release used for the paper
to guarantee reproducibility.
The Data and Code Availability sections now point to an independent repository
rather than a specific commit:
Revised text: “The workflow is openly available at github.com/atlas-
nano/DMAx and uses atomate2 to manage all job submissions and ensure
information parsing between the stages of the workflow. As the additional
features outlined in the Discussion (e.g., semicrystalline structure
generation, automated 𝑇𝑇
𝑔𝑔 window identification, and optional MLFF
support) are implemented and stabilized, our goal is to upstream these
capabilities and request a merge into the main atomate2 repository.”

PDMS Figures for Reviewer’s review (will be subject of follow-up
manuiscipt)

## Page 13

University of California San Diego • 9500 Gilman Drive
La Jolla, California 92023

## Page 14

University of California San Diego • 9500 Gilman Drive
La Jolla, California 92023
