# Extracted text: advisor_technical_summary.pdf


## Page 1

DMAx second revision — advisor technical summary Final revision status: 4 September 2026
DMAx second-revision executive summary
Final scientific basis, completed simulations, VFT decision, and native-frequency literature analysis
Final status. This is an advisor-facing technical summary, updated after the equilibrium-relaxation campaign
concluded. The revision does not pursue a manuscript VFT-derived Tg. The direct-dynamics exercise was completed
as a prespecified test, failed its acceptance criteria for both PVDF systems, and is retained as a transparent feasibility
result rather than converted into a numerical claim. CPU work used account m5397; no new GPU production work
was required.
Executive outcome
The revision now makes one clear scientific claim: DMAx is a reproducible, high-frequency, tensor-resolved workflow for
generating and quality-controlling complex mechanical response. It is not presented as a blind, more accurate predictor of
conventional experimental Tg. This resolves the central concern in M1/M2 without discarding the useful high-frequency
response data.
The former WLF agreement is retained only as an experiment-anchored consistency calculation and is accompanied by an
explicit sensitivity analysis. The density route is reported only where its fitting criteria pass. The equilibrium VFT route
was tested more extensively than needed for the response letter, but neither system supports a stable extrapolation to the
conventional τα = 100 s definition of Tg. Rather than spend substantial additional resources to force an underidentified
extrapolation, the manuscript will state this limitation plainly and will answer the reviewer through M1(a), the accepted
portion of M1(c), M1(d)/M4, and M3 censoring.
Item Reviewer concern Final action/evidence State
M1(a) Experimental Tg was an input
to the WLF result.
Shifted the experimental anchor by ±20◦C using the
corrected Tg + 50 K convention. Output follows the input
with slopes 0.937 and 0.905.
complete
M1(b) Seek an independent simu-
lated VFT or WLF fit.
48 branches, three parents per system, 2–10 ns adaptive
production and explicit gates. Both VFT fits fail leave-
one-out stability; the large system also lacks two decades
of accepted span.
inconclusive; no Tg
reported
M1(c) Use a fully computational an-
chor.
Small-system density breakpoint: 264.42 K (−8.73◦C), CI
259.29–266.44 K, accepted. Large-system density break-
point rejected by QC.
partial complete
M1(d)/M4 Compare at native frequen-
cies.
Corrected constrained-longitudinal tensor interpretation;
19-study evidence matrix separates like mechanical com-
parisons from dielectric context.
complete
M2/M3 Avoid unsupported accuracy
claims and edge-peak infer-
ence.
Removed superiority claims; 39 of 40 nominal maxima
are upper-edge-censored and excluded from alpha-peak
fitting.
complete
M5/m1/m2PDMS, phase, and presenta-
tion corrections.
PDMS restored as an anchored consistency check; 25 GHz
phase tabulated; terminology, units, equations, references,
and labels audited.
complete
What was run and what is now complete
The equilibrium campaign preserved the submitted OPLS-AA/PPPM and 0.5 fs protocol. It used both primary amorphous
PVDF systems: 100 chains × 10 monomers (“100×10”) and 2 chains × 1600 monomers (“2×1600”). Three independently
seeded 450 K NPT parents per system were cooled and equilibrated at 280, 300, 320, 340, 360, 380, 400, and 420 K, giving
48 temperature branches. Production was adaptive: 2 ns, then 5 ns, then only unresolved/unstable branches to nominal
10 ns.
Page 1 of 11

## Page 2

DMAx second revision — advisor technical summary Final revision status: 4 September 2026
Stage Final result Interpretation
Parents, cooling, and prepara-
tion
6 parents and 48 branches
completed; four early
PPPM issues rerun
using safer decomposi-
tion/neighbor settings.
Independent parent trajectories quantify stochastic/configurational
variation within the selected protocol.
2 ns and 5 ns production 48/48 branches completed
and analyzed.
Established fast-temperature trends and selected only branches
requiring more sampling.
Nominal 10 ns production 16 normally completed
branches; 4 near-complete
large-system jobs timed
out at 97.2–99.8%.
The readable timed-out coordinate segments were used only for
analysis, never represented as normal completions.
Timeout recovery 4 logical trajectory chains:
accepted 2 ns + 3 ns +
readable 4.867–4.991 ns
DCD segment.
Valid for correlation analysis; invalid as a restart endpoint because
DCD lacks velocities and thermostat state.
20 ns decision No 20 ns array submitted. At large-system 280 K, observed τα = 6.46–8.80 ns implies 32–
44 ns merely to satisfy τ ≤ Trun/5. A blanket 20 ns run cannot
meet the stated gate.
The productive campaign consumed 440.7 node-hours before the brief recovery analyses and a cancelled retry that ran for
only 5 min 48 s. It remained below the 700-node-hour guard. The generator now writes alternating binary restart files
every 0.5 ns for any future continuation; this is an operational reliability improvement, not a change in physical dynamics.
M1: why the former WLF agreement was inadequate
Reviewer comment M1 (verbatim). “With Tref set to the experimental Tg and literature C1/C2, the extrapolated Tg
is strongly constrained toward the anchor: near Tg the universal WLF slope is ∼ C1/C2 ≈ 0.34 decades/◦C, so even an
order-of-magnitude error in the simulated alpha-relaxation frequency shifts the result by only a few ◦C. Agreement within
2–12 ◦C is close to guaranteed by construction. Please address this by at least one of: (a) a sensitivity test displacing the
anchor by ±20 ◦C and reporting how the output tracks it; (b) an independent C1/C2 or VFT fit from simulated τα(T)
over an expanded window; (c) a fully computational anchor (e.g., the density-based Tg of Fig. S3) so the pipeline contains
no experimental input; or (d) validation at native frequencies (see M4).”
The submitted calculation used the Williams–Landel–Ferry (WLF) shift factor
log10 aT = − C1(T − Tref)
C2 + T − Tref
, f r = f aT . (1)
Here Tref was constructed from the experimental Tg, and literature C1, C2 values were imposed. Consequently, the
conventional experimental answer was an input to the mapping being evaluated against that same answer. Near Tg, WLF
is steep, so a substantial frequency error produces only a modest shift in the reported temperature. This is the circularity
identified by the reviewer.
With the historically correct WLF convention Tref = Tg + 50 K, displacing the input anchor by −20, 0, and +20 ◦C moves
the final output by nearly the same amount: slopes are 0.937 for 100 ×10 and 0.905 for 2×1600. Thus the original apparent
agreement was largely imposed by construction, not established as a blind prediction.
Four valid responses to M1. (a) The anchor sensitivity result makes the original dependence explicit. (b) The direct
equilibrium-dynamics/VFT study tests a truly experiment-free route and is described fully below. (c) The small-system
density sweep provides a computational anchor only where the breakpoint fit is accepted. (d) Native-frequency comparison
avoids using a ten-decade WLF mapping as a validation claim. The final manuscript uses these routes conservatively
rather than presenting them as interchangeable estimates of one universal Tg.
M3: why loss-maximum censoring changes the conclusion
Reviewer comment M3 (verbatim). “The Methods note the apparent loss maximum ‘often occurs near the upper
edge of the simulated frequency window.’ If edge-censored rather than resolved, the one data-derived ingredient of the
extrapolation is unreliable. Please state, per system and temperature, whether the maximum lies strictly inside the
10–500 GHz window, and flag or exclude edge-censored points.”
At a fixed temperature, a resolved loss maximum means that M′′(f) rises on one side of the sampled frequency and falls
on the other: the sampled grid brackets a local maximum and permits an estimate of its frequency. A maximum at exactly
500 GHz, the final sampled point, is different. The data only establish that M′′ was still rising through the accessible
window; the true peak may be at any frequency above 500 GHz. That is right censoring, not a measured peak. Treating
Page 2 of 11

## Page 3

DMAx second revision — advisor technical summary Final revision status: 4 September 2026
Figure 1: Two central revision audits. Left: the WLF output follows the experimental input anchor almost one-for-one. Right:
39/40 nominal mechanical-loss maxima lie at the 500 GHz upper grid boundary, so they cannot be treated as resolved alpha-loss
peaks.
every 500 GHz boundary value as a peak would spuriously produce a nearly constant “peak frequency,” contaminate a
temperature-dependent shift-factor fit, and reinstate the unreliable data-derived component highlighted by the reviewer.
The audit finds 39 upper-edge-censored maxima out of 40 system–temperature cases and only one nominally interior point.
One point cannot define a temperature-dependent loss-peak series. Our position is therefore deliberately limited: retain
the 10–500 GHz response as useful raw, native-frequency mechanical data; place censor markers in revised Fig. S2 and
a full status/reason table in SI Table S1; exclude every edge/failed-QC point from alpha-peak or master-curve fitting;
and do not call the global shifted-curve maximum an alpha marker. A new full frequency grid is not needed for this
focused response because it would be a separate peak-resolution campaign, while M4 compares the already resolved
native-frequency complex response to like observables.
M1(b): what VFT was intended to test
M1(b) was requested because the reviewer allowed an independent fit of WLF C1/C2 or VFT parameters from an
expanded, fully simulated τα(T) window. Its purpose was to remove the experimental anchor entirely: calculate segmental
relaxation from equilibrium trajectories, fit temperature dependence, and only then extrapolate to the conventional
time-scale definition of glass transition.
What is measured in a trajectory. The static backbone structure factor S(q) describes how strongly backbone-carbon
density fluctuates at a wavevector magnitude q. Its principal first-neighbor peak corresponds to the most prominent
local packing length scale, approximately 2 π/q ≃ 5.32 ˚A. We calculated S(q) from backbone atoms in each of the three
independent 450 K NPT parent structures, averaging 128 directions for every q, then averaged the three structures. After
mild smoothing, the dominant peak in the physically selected 0.8–2.0 ˚A−1 first-neighbor interval was q = 1.18 ˚A
−1
for
both systems; this avoids treating a low- q finite-size/pre-peak feature as local segmental structure.
The self-intermediate scattering function Fs(q, t) asks how much an individual backbone carbon has lost memory of its
initial position on that chosen length scale. It is one at t = 0 and decays toward zero as local segmental motion decorrelates
positions. For each trajectory it was measured at q ≃ 1.18 ˚A
−1
,
Fs(q, t) =
D
eiq·[rj (t)−rj (0)]
E
j,t0,ˆq
. (2)
The brackets average over atoms j, time origins t0, and wavevector directions ˆq. The primary relaxation time is the
directly observed Fs(q, τα) = e−1 crossing. This conventional 63% decorrelation point is reproducible without assuming a
particular curve shape; a stretched-exponential fit is retained only as a sensitivity check. A CF 2 orientational C1(t) was
also computed as an independent segmental-dynamics check; it often relaxes more slowly and therefore cannot be silently
substituted for the backbone Fs time.
The VFT form is
τα(T) = τ0 exp
 B
T − T0

, log10 τα[s] = A + B10
T − T0
. (3)
It is a phenomenological representation of super-Arrhenius slowing. A is a high-temperature log-time prefactor, B10
controls temperature sensitivity, and T0 is the extrapolated divergence temperature. With the reviewer-specified convention
Page 3 of 11

## Page 4

DMAx second revision — advisor technical summary Final revision status: 4 September 2026
Figure 2: How an all-atom trajectory would produce an experiment-free VFT Tg estimate. (a) The selected q is the common
first-neighbor backbone S(q) peak, not an adjustable fitting parameter. (b) τα is the direct Fs = e−1 crossing. (c) Because cooling
makes relaxation slower, the required trajectory length 5 τα increases rapidly at low temperature. (d) The dashed curves are
diagnostic VFT fits only: their long extrapolation to 100 s is why neither is reported as a Tg prediction.
f = 1/τ, conventional Tg would be defined by τα = 100 s:
Tg = T0 + B10
2 − A. (4)
This is not a new experimental definition of Tg; it is a formal extrapolation of a fitted molecular-relaxation model to the
conventional 100 s criterion.
Why a numerical VFT fit is not enough
VFT can fit a small number of smooth points very well even when its long-time extrapolation is scientifically unconstrained.
Therefore, before running the campaign we defined an acceptance gate: at least five resolved temperatures, at least
two decades of accepted relaxation-time span, monotonic slowing within uncertainty, a physical T0 below the observed
temperature range, and leave-one-temperature-out Tg stability within 25 K. Each temperature also required at least two
replicas with τα ≤ Trun/5 and a change below 10% between production extensions.
The final fit results are below. Values marked “diagnostic” are useful for deciding whether VFT is justified; they are not
manuscript predictions.
Page 4 of 11

## Page 5

DMAx second revision — advisor technical summary Final revision status: 4 September 2026
System Resolved T Span (decades) T0 (K) Diagnostic Tg (K) LOO range (K) Decision
100×10 7 2.321 108.42 163.65 ( −109.50◦C) 46.36 Fails leave-one-out stability ( >
25 K).
2×1600 5 1.387 ≃ 0 134.92 ( −138.23◦C) 32.86 Fails span and leave-one-out sta-
bility; T0 at the lower bound
makes VFT effectively Arrhenius-
like.
For perspective, the accepted simulation data are ps–sub-ns relaxation times, whereas the target is 100 s. The fit therefore
reaches roughly 10–11.5 decades beyond the accepted observations. This is qualitatively different from interpolating within
a laboratory DMA master curve. The numerical residuals are small because the observed window is smooth, not because
the extrapolated glass-transition temperature is identified.
The small-system VFT fit has seven accepted temperatures and a 2.32-decade span, but omitting one temperature changes
the derived Tg by 46.4 K. Its parametric 95% interval (129.94–185.58 K) also signals substantial uncertainty. The large
system has five accepted temperatures but only 1.39 decades; it cannot distinguish VFT curvature from an Arrhenius
line. Its formal T0 sits essentially at zero K, and its diagnostic Tg is especially model-dependent. Neither result can be
compared fairly with amorphous PVDF near −35◦C.
Why fitting WLF C1/C2 would not rescue M1(b). For the same relaxation data, define log10 aT =
log10[τ(T)/τ(Tref)]. Algebraically, VFT becomes WLF with C2 = Tref − T0 and C1 = B10/C2. Reparameteriz-
ing the same insufficiently curved data as WLF cannot create new information or make the extrapolation independent.
It would simply hide the same uncertainty behind different parameters.
Why we stop rather than pursue 20 ns or alter LAMMPS
Temperature controls the cost because τα is a physical molecular time. At higher temperature, thermal motion lets a
backbone segment escape its initial local environment sooner, so Fs(q, t) reaches e−1 quickly and the required trajectory is
short. On cooling, the same decorrelation becomes rarer and Fs remains high for longer; the required trajectory therefore
grows as Trun ≥ 5τα. The factor of five is a conservative resolution rule: a trajectory barely as long as one relaxation
time has too few effectively independent relaxation windows and can make the fitted crossing depend strongly on the
final segment. The additional 10% extension-stability check asks whether the inferred time changes materially after more
sampling, rather than merely observing one crossing by chance.
The long 280 K large-system branches provide the decisive cost argument. Their observed τα = 6.46–8.80 ns requires
32–44 ns just to meet the conservative Trun/5 resolution rule. A nominal 20 ns endpoint has a 4 ns threshold and would
still reject all three. At 300 K, the two restartable branches require approximately 19.1 and 21.7 ns merely for that first
gate; stability would still need to be demonstrated. A targeted 300/320 K rescue would consume about 60 additional
node-hours without assuring the missing low-temperature curvature or leave-one-out stability. Figure 2 makes this contrast
visual: the high-temperature points lie well below the 10 ns sampling line, while cooling moves the required 5 τα upward.
Extending only the easy, high-temperature data would add precision but not the low-temperature leverage that VFT
needs.
Changing the timestep, thermostat, force field, hydrogen masses, or temperature to make relaxation “faster” is not a valid
solution: it changes the kinetics whose τα(T) is being extrapolated. Replica exchange can improve equilibrium preparation
but does not directly yield an unbiased real-time correlation function. A calibrated coarse-grained dynamics model, a
Markov-state approach, or GPU-accelerated long trajectories could be worthwhile future work, but each needs a dedicated
dynamical validation study and is outside a focused manuscript revision.
The scientifically appropriate final statement is therefore: equilibrium simulations confirm thermally activated segmental
slowing, but the accessible all-atom time window does not support an independent 100 s Tg prediction for this system at
an acceptable high-throughput cost. This is a result about scope and feasibility, not a failure of the revised paper. M1(a),
M1(c), M3, and M4 directly address the reviewer without converting an unstable diagnostic number into a claim.
M4 theory: what DMAx measures and what can be compared
Reviewer comment M4 (verbatim). “Rather than extrapolating ten-plus decades down to conventional DMA — the
step that forced the anchoring in M1 — the authors should compare simulated GHz observables against experiments
operating at or near those frequencies: Brillouin light scattering ( ∼1–30 GHz longitudinal modulus, with a Poisson-ratio
conversion or a longitudinal simulation mode), broadband dielectric spectroscopy (alpha-relaxation frequency–temperature
maps to MHz–GHz, comparable to the simulated fα(T) without any WLF anchoring), and picosecond-ultrasonic or MHz
ultrasonic/QCM data as intermediate rungs. A literature-only comparison using published PVDF data would suffice,
noting sample morphology (typically semicrystalline).”
Plain-language tensor guide. In an oscillatory deformation, strain is fractional shape change and stress is force per
Page 5 of 11

## Page 6

DMAx second revision — advisor technical summary Final revision status: 4 September 2026
area. A star means a complex, frequency-dependent quantity: the real part (for example M′) is in phase with the imposed
strain and describes stored elastic energy; the imaginary part ( M′′) is 90◦ out of phase and describes dissipative lag. Their
ratio gives the measured phase, δ = tan−1(M′′/M′). The symbol following the star specifies the type of deformation being
probed, not a different material.
The fixed-lateral axial deformation used in DMAx holds the x and y dimensions fixed and oscillates the z dimension. It
therefore yields the complex constrained longitudinal modulus,
M∗ = σ∗
zz
ϵzz
, (5)
not Young’s modulus. M∗ is the stiffness experienced by a longitudinal compression wave when the sides cannot relax; in
an isotropic continuum it is K∗ + 4G∗/3. The simultaneously parsed normal-stress difference is the deviatoric response,
D∗ = 2G∗: it isolates shape-changing (shear-like) stress from purely volumetric compression. Thus G∗ = D∗/2 is the
shear modulus (resistance to changing shape at nearly constant volume), while K∗ = M∗ − 4G∗/3 is the bulk modulus
(resistance to uniform volume change). Only if the amorphous cell is adequately isotropic can these be combined into the
familiar unconstrained Young’s modulus,
E∗ = 9K∗G∗
3K∗ + G∗ . (6)
In short: M∗ is the directly measured longitudinal response and is the quantity Brillouin/longitudinal-ultrasound
experiments probe; D∗ is the simultaneously measured shear-related difference signal; G∗ and K∗ are physically useful
decompositions; and E∗ is conditional, derived, and not the headline DMAx observable. This correction avoids the
previously unstable barostat-derived Poisson-ratio conversion.
Existing DMAx data were reparsed for M′, M′′, tan δ, phase, and tensor-derived G∗, K∗. At 297.124 K and 25 GHz, the
axial mechanical phase is 18 .58 ± 0.37◦ for 100×10 and 20.04 ± 0.63◦ for 2×1600 (SEM, n = 5). The 10–500 GHz surface
remains valuable as raw high-frequency response, but 39/40 apparent loss maxima sit at the 500 GHz boundary and are
explicitly censored. It cannot supply a temperature-dependent alpha-peak series.
M4 therefore follows a strict hierarchy:
1. Direct numerical comparison is reserved for longitudinal mechanical/acoustic observables, especially BLS where
M = ρc2
L.
2. Dielectric data are used only to contextualize polar/segmental processes, their temperature dependence, and processing
sensitivity. Dielectric loss is not M′′.
3. Morphology, crystallinity, orientation, poling, annealing, and temperature are reported as limits. The amorphous
DMAx cells are not expected to equal semicrystalline-film numbers.
Figure 3: Native-frequency evidence ladder used for M4. Mechanical longitudinal/acoustic studies overlap or approach the DMAx
GHz window; dielectric and mixed segmental studies provide mechanistic context but are not numerically interchangeable with M∗.
Page 6 of 11

## Page 7

DMAx second revision — advisor technical summary Final revision status: 4 September 2026
No directly equivalent measurement of the complex longitudinal phase of neat, fully amorphous PVDF at 25 GHz was
identified. The M4 goal is consequently not an artificial pass/fail comparison, but an honest placement of DMAx on the
available mechanical and dielectric frequency ladder.
Page 7 of 11

## Page 8

DMAx second revision — advisor technical summary Final revision status: 4 September 2026
M4 literature evidence matrix: direct longitudinal mechanical comparisons
The following seven studies are the like-for-like mechanical class. They compare most directly because they measure
longitudinal velocity, attenuation, complex longitudinal elastic constants, or BLS response. They still do not provide
exact numerical targets when their samples are semicrystalline, oriented, blended, or processed differently from amorphous
simulation cells.
Reference Observable and window What it contributes to DMAx, and the limitation
Wang et al. (1981) Brillouin light scattering
(BLS); GHz longitudinal
response; unstretched
and uniaxially stretched
semicrystalline PVDF
films.
Establishes that an unstretched PVDF film can be treated approx-
imately isotropically for longitudinal BLS, while drawing generates
strong directional changes. It supports reporting DMAx as a longitudi-
nal tensor response and warns that any comparison to drawn film must
retain orientation explicitly.
Wang et al. (1987) Temperature-dependent
BLS elastic constants; un-
stretched/stretched PVDF
and PVDF–PMMA
blends.
Shows that temperature dependence of elastic constants is controlled
jointly by orientation and amorphous-matrix character. It supports
the revised morphology caveat: a modulus trend from an amorphous
DMAx cell cannot be numerically equated with a semicrystalline blend
or oriented film.
Sato et al. (2010) BLS, 6–40 GHz; longi-
tudinal sound velocity
in bulk/AAO-confined
semicrystalline α-PVDF
and melt.
This is the closest frequency-and-observable comparison. Their cL =
2480 m/s and ρ = 1900 kg/m3 at 20◦C imply M = 11.69 GPa; cL =
1220 m/s and ρ = 1490 kg/m3 at 180◦C imply M = 2.22 GPa. These
give a physically useful longitudinal-modulus scale and temperature
trend, but crystallinity/confinement and the melt state preclude a strict
agreement test.
Zhou et al. (2025) Forced BLS; order-10-GHz
longitudinal sound veloc-
ity and C11; comparative
polymer panel including
semicrystalline PVDF.
A recent high-frequency longitudinal benchmark placing high-
crystallinity PVDF among materials with large C11. It reinforces the
correct comparison class, but the study does not report an equivalent
amorphous-PVDF complex phase, so it cannot validate DMAx M′′ or
the 25 GHz phase angle.
Guney (2005) Ultrasonic pulse methods,
2 MHz; complex longitudi-
nal and transverse elastic
constants of PVDF from
−20 to 100◦C.
The most informative intermediate-frequency mechanical bridge. A
longitudinal loss peak occurs near 42◦C, whereas transverse peaks occur
near 28, 60, and 94 ◦C. This demonstrates why mode specification
matters: DMAx longitudinal loss must not be compared to generic
“PVDF loss” or to transverse features. The six-to-seven-decade frequency
gap remains.
Kwan et al. (1975) Pulse echo-overlap/height,
10 MHz; velocity and at-
tenuation of PVDF and re-
lated fluoropolymers, 170–
300 K.
Connects changes in longitudinal velocity slope with strong attenuation
increases, providing a MHz-scale analogue of the coupled storage/loss
evolution seen in dynamic mechanical response. It supports trend-level
comparison only; the experiment is far below DMAx frequency and uses
real material morphology.
Bloomfield et al. (2000) Acoustic transmis-
sion/reflection, 0.5–
12 MHz; velocity and
attenuation of commercial
PVDF and P(VDF/TrFE)
films.
Supplies a broad MHz acoustic ladder and confirms that PVDF-
family films carry measurable longitudinal acoustic dispersion/loss.
Commercial-film processing, transducer coupling, and copolymer con-
tent make it a scale/context reference rather than a direct numerical
benchmark.
Page 8 of 11

## Page 9

DMAx second revision — advisor technical summary Final revision status: 4 September 2026
M4 literature evidence matrix: dielectric and mixed segmental context
The next twelve studies are deliberately not treated as numerical M∗ comparisons. They explain where polar/segmental
relaxation appears in PVDF, why labels differ across the literature, and why orientation, crystallinity, poling, annealing,
and interphases reshape a spectrum. This distinction is essential because a dielectric susceptibility or dielectric loss peak
is not a constrained longitudinal mechanical modulus or M′′.
Reference Observable and window What it contributes to DMAx, and the limitation
Osaki (1995) Microwave dielectric
spectroscopy, 4–13 GHz;
oriented semicrystalline
PVDF films.
Provides the closest dielectric frequency overlap with DMAx. Dielectric
loss and anisotropy decrease with frequency, demonstrating that polar
response in this band is orientation-sensitive. It is useful background for
the CF2 orientational correlation, but it is not a mechanical modulus
and cannot test M′ or M′′.
Osaki (1996) Temperature-dependent
microwave dielectric
loss at 4 GHz; uniax-
ially stretched PVDF,
30–102◦C.
Shows a sharp temperature increase as the dielectric alpha process shifts
through the microwave window, with ageing and orientation effects. It
supports the qualitative expectation of temperature-dependent polar
slowing, while showing why a single named “alpha” process cannot be
transferred quantitatively to amorphous mechanical DMAx.
Kulek et al. (2002) Coaxial dielectric spec-
troscopy, 1 MHz–1 GHz;
poled and annealed PVDF-
type foils.
Demonstrates that dielectric absorption and electromechanical-
resonance positions change strongly with poling and annealing. It
is a direct warning against treating the dielectric loss peak of processed
foil as a universal material constant or as an equivalent longitudinal
mechanical peak.
Tuncer et al. (2005) Broadband dielectric dis-
tribution of relaxation
times; sub-Hz–MHz source
spectra; α-phase semicrys-
talline PVDF.
Separates amorphous and crystalline contributions and documents that
relaxation nomenclature is not uniform. It supports the manuscript’s
choice to describe observables and morphology rather than assign every
feature a universal alpha label. No GHz mechanical value is supplied.
Mijovic et al. (1997) Dielectric dipole reorien-
tation and morphology-
resolved relaxation; pure
PVDF and PVDF/PMMA
blends.
Finds that amorphous-interphase and liquid-like amorphous dynamics
can be dielectrically inseparable and non-Arrhenius. This provides a
molecular-morphology explanation for why simple one-peak assignments
are hazardous; blend data are not neat-PVDF numerical targets.
Sy and Mijovic (2000) Broadband dielectric re-
laxation over 11 decades;
wholly amorphous, crys-
talline, and crystallizing
PVDF/PMMA blends.
Resolves αa, αm, and αc processes and identifies confinement-dependent
crossover. It validates the need to distinguish amorphous from crys-
talline segmental environments, but composition and dielectric projec-
tion prevent direct use as a DMAx M∗ benchmark.
Jiang et al. (2017) Broadband dielectric
spectroscopy, 20 Hz–
5 MHz; hot-pressed
semicrystalline PVDF
film, 20–200◦C.
Separates amorphous-segment, crystalline, and charge-
hopping/interphase processes with Cole–Cole/Havriliak–Negami
analysis. It gives intermediate-frequency morphology context and
rejects a single universal activation law, but does not measure
longitudinal mechanics.
Sencadas et al. (2012) Dynamic mechanical
and dielectric spec-
troscopy; Hz-scale
unstretched/stretched
semicrystalline PVDF.
The key terminology bridge: the principal amorphous process is termed
“beta” in this convention, and stretching changes both spectral strength
and shape. It supports careful cross-technique language and confirms
that mechanical/dielectric processes need not share a name or peak
position.
Kaszynska et al. (2012) Dielectric/mechanical
spectroscopy (1 Hz–
1 MHz) and proton NMR
(90 MHz); hot-pressed
PVDF film and powder.
Shows that several technique-specific relaxation times can follow a
common non-Arrhenius/VFT trend. This is conceptually relevant
to M1(b), but the samples remain semicrystalline and the probes are
different projections of motion; it does not validate extrapolating DMAx
nanoseconds to 100 s.
Singh et al. (2006) Dielectric spectroscopy,
0.1 kHz–10 MHz; solution-
grown and uniaxially
stretched PVDF, 77–
400 K.
Maps αc, αa, and beta dielectric processes and their processing depen-
dence. It reinforces that crystallinity and drawing reshape the spectrum
and that a label alone does not identify a mechanical mode.
Page 9 of 11

## Page 10

DMAx second revision — advisor technical summary Final revision status: 4 September 2026
Reference Observable and window What it contributes to DMAx, and the limitation
Ciocci Brazzano et al.
(2013)
Broadband dielectric
spectroscopy, 10 Hz–
10 MHz; commercial
stretched/poled PVDF,
free and clamped, 278–
308 K.
A dielectric peak above 100 kHz follows an Arrhenius relation; clamping
separates electromechanical contributions. This is useful evidence that
boundary conditions affect observed loss, but clamped dielectric response
remains distinct from fixed-lateral longitudinal M∗.
Mori et al. (2015) Terahertz time-domain
spectroscopy, 0.2–6 THz;
semicrystalline form-II
PVDF.
Extends the frequency ladder above DMAx and identifies crystalline
phonons plus a broad amorphous-fraction feature. It places the GHz
window below THz vibrational physics, but neither a dielectric THz
spectrum nor form-II crystallinity can be used to validate DMAx me-
chanical phase.
Page 10 of 11

## Page 11

DMAx second revision — advisor technical summary Final revision status: 4 September 2026
What M4 now establishes
M4 does not claim exact agreement with an unavailable experiment. It establishes that DMAx reports a physically
identifiable high-frequency constrained-longitudinal response, on a frequency ladder connected to BLS and ultrasonic
longitudinal measurements. It separately demonstrates that PVDF dielectric and mixed segmental literature is heavily
morphology- and processing-dependent. The revised manuscript therefore compares scale and qualitative trend where
observables match, identifies nonmatching literature as context, and does not conflate a dielectric relaxation frequency
with a mechanical loss maximum.
The closest numerical BLS benchmark remains Sato et al.: approximately 11.7 GPa for semicrystalline α-PVDF at 20◦C
and 2.2 GPa for molten PVDF at 180 ◦C. These values bracket the expected effect of phase/morphology and help interpret
DMAx magnitude. They are explicitly not presented as a scorecard for amorphous cells at 25 GHz.
Other completed revision changes
Reviewer comments (verbatim). M2: “The statements that DMAx ‘reduces the absolute Tg prediction error by
21.5 ◦C’ and is ‘77–91% closer to experiment than traditional computational density-based methods’ must be removed or
substantially qualified: an experiment-anchored extrapolation cannot be fairly benchmarked against a blind prediction.”
M5: “The PDMS master-curve results shown in the response letter ( −129.1/ − 135.4 ◦C vs. −123 ◦C experimental)
directly support the paper’s claims; I encourage including them in this paper’s SI rather than deferring to a follow-up.”
m1: “The discussion of the simulated phase lag at 25 GHz versus experimental expectations ... still does not appear in the
manuscript; a brief quantitative statement would suffice.” m2: “Verify SI figure numbering ... and correct typographical
errors, e.g., ‘workflwow,’ ‘After identify the optimal strain size,’ ‘Tgwindow.”’
• M2. Removed “21.5◦C lower error,” “77–91% closer,” and equivalent predictive-superiority claims throughout. The
15% cost result is now a qualified, workload-specific SI benchmark.
• M3. Added per-system/per-temperature peak status: interior, lower edge, upper edge, failed qc, included in fit,
and reason. Edge-censored points are excluded from fitting.
• M5. Restored PDMS results in SI Fig. S8. The −129.1/ − 135.4◦C values versus −123◦C experiment are experiment-
anchored consistency checks, not blind validation, and carry their own censoring disclosure.
• m1. Reports δ = tan−1(M′′/M′) at 25 GHz with five-replicate uncertainty: 18 .58 ± 0.37◦ (100×10) and 20.04 ± 0.63◦
(2×1600).
• m2 and global audit. Corrected 100 ×10 versus 10 ×100 labels, equilibration durations, unsupported “proper
entanglement” wording, duplicate references, density-morphology wording, the Tg + 43 versus Tg + 50 convention,
finite-amplitude/linear-modulus wording, and every fixed-lateral misuse of “Young’s modulus.”
Final decision and recommended presentation
Topic Final scientific statement Manuscript treatment
Experiment-anchored WLF It is a sensitivity/consistency calculation whose output
tracks the supplied experimental anchor.
Retain with explicit label and
anchor-sensitivity SI figure; never
benchmark as blind Tg predic-
tion.
Density Tg Small-system breakpoint passes QC; large-system break-
point does not.
Report small result with uncer-
tainty; report large result as in-
conclusive rather than averaging
or selecting it.
Equilibrium VFT Direct trajectories show slowing but cannot identify a
stable 100 s extrapolation at a high-throughput cost.
Describe method and nega-
tive feasibility outcome in re-
sponse/SI if needed; do not re-
port diagnostic parameters or a
predicted Tg in the manuscript.
Native-frequency M4 DMAx produces high-frequency constrained longitudinal
response with a defensible BLS/ultrasonic comparison
class.
Compare like mechanical observ-
ables; use dielectric work as la-
belled context; state morphol-
ogy limits and lack of an exact
25 GHz amorphous benchmark.
Overall contribution Automation, tensor-aware analysis, raw response gener-
ation, and transparent QC/censoring remain valuable
independently of conventional Tg prediction.
Center Abstract, Results, Discus-
sion, and Conclusions on this con-
tribution.
Page 11 of 11
