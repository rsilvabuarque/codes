# Extracted text: DMAx_Supplementary_Information.pdf


## Page 1

1
High-throughput computational dynamic mechanical analysis with
DMAx
Supplementary Information
Ricardo Silva Buarque1,2, Beneen Fune3, Sasawat Jamnuch3,4 and Tod A Pascal1,2,3*
1Program in Material Science and Engineering, University of California San Diego, San Diego, CA, 92093, United States
of America
2Sustainable Power and Energy Center, University of California San Diego, San Diego, CA, 92093, United States of
America
3Aiiso Family Department of Chemical and NanoEngineering, University of California San Diego, San Diego, CA,
92093, United States of America
4Microscopy and Microanalysis Research Group, National Institute of Standards and Technology, Gaithersburg, MD,
20899, United States of America
*corresponding author: tpascal@ucsd.edu

## Page 2

2

Supplementary Figure 1 Energy and density of the supplementary PVDF and PDMS configurations during
equilibration. (a) Energy evolution is reported relative to the median energy of the final fixed-cell NVT stage
so that systems with different force-field baselines can be compared on the same axis. (b) Density evolution is
shown over the same staged equilibration protocol. Line style identifies the PVDF 10-chain/100-monomer
system, PDMS OPLS-AA, PDMS HUANG, and PDMS DREIDING series; color identifies the equilibration
stage. Final NVT densities were PVDF 100 chains, 10 monomers/chain = 1.453 g/cm3; PDMS 10 chains, 100
monomers/chain (OPLS-AA) = 0.993 g/cm3; PDMS 10 chains, 100 monomers/chain (HUANG) = 0.901
g/cm3; PDMS 10 chains, 100 monomers/chain (DREIDING) = 1.045 g/cm3.

## Page 3

3

Supplementary Figure 2 PVDF dynamic mechanical data used for master-curve construction. Storage
modulus, loss modulus, and loss tangent are shown as functions of temperature for the 100-chain/10-monomer
and 2-chain/1600-monomer PVDF systems. Data was collected from axial virial-stress NEMD simulations
over 26.85-159.85 °C and 10-500 GHz, providing the high-frequency input used for WLF relaxation-time
extrapolation.

## Page 4

4

Supplementary Figure 3 Density-based PVDF glass-transition benchmark. Specific volume is plotted as a
function of temperature for the 100-chain/10-monomer PVDF system. Low-temperature and high-temperature
linear fits identify a density-slope transition at -8.7 °C, compared with the experimental PVDF Tg marker at -
35.0 °C. This analysis serves as a conventional specific-volume benchmark against the DMAx master-curve
approach.

## Page 5

5

Supplementary Figure 4 Computational cost comparison for PVDF Tg estimation. Runtime and sampling
requirements are compared for the DMAx NEMD master-curve workflow and the conventional specific-
volume inflection method. The DMAx workflow samples 200 temperature-frequency points and required 7.65
h of normalized production time, whereas the 40-point specific-volume workflow required 9.04 h including
NPT equilibration and density sampling. Per-datapoint runtimes are also shown as medians and ranges. The
larger range of datapoint runtimes for DMAx highlights the frequency-dependence on runtime, as an NEMD
simulation on the lower end of the frequency spectrum evaluated (10GHz) is 50x longer than one on the higher
end of the frequency spectrum (500GHz).
