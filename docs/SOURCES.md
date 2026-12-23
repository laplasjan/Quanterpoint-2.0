# Provenance and reading list

## Historical source

The original Quanterpoint was created at HackYeah 2023. The project owner identifies the team as Karolina Małgorzata Źróbek, Barbara Sienkiewicz and Joanna Michalska. Confirm the preferred spelling, roles and credit line with the team before publication. This credit describes the historical project only.

The source examined was the user-supplied Quanterpoint-main.zip, dated 11 May 2024 in the ZIP headers. The archive comment contains Git identifier `15da9ddda68011287cb99d2bc6ca86374a7c2473`. No public release URL is assumed. The archive SHA-256 is `bf2f333cbc7c9437adf2158a7f6bd6ac30f1647dc93f62fae43758a047f49c88`.

| Original notebook | Evidence used | SHA-256 |
|---|---|---|
| quanterpoint_real_q_comp.ipynb | Saved output from cells 1 and 5, circuit and shot settings | ea06f053ab44791a8c53b1d36037e38806dbd81b738af63c8a68f215ae5a3ca8 |
| melody_generator.ipynb | Cells 1–3, input probabilities and eleven-term recurrence | ebba915bcbc6bbe281ab4fbc8c693fc80ff7ca64d24eb4177d24c27316905d6d |
| guitar_sounds_generator.ipynb | Cells 3, 7, 11, 13, 23 and 28, string synthesis and layering | 45da0e6aa551d0545792938960ed4b6806aa0bbfb60fababead4c78bb64fdb82 |

For each saved complex number, the real part times 1024 gives the zero count. In notebook order these are **90, 531, 524, 505, 529, 516, 884, 535, 524, 530, 552, 48**. The one counts equal 1024 minus each entry. All twelve were checked against the saved output. The original notebook names ibm_nairobi. We did not independently verify historical job identifiers or repeat them on hardware.

The optional Archive piece converts each zero fraction q into a phase arccos(2q−1) at unit visibility, making q the new octave probability. Four new simulated outcomes follow per group. No historical measurements enter the calibration, primary results or echo sweep. The original README describes eight notes, the current generator loop produces eleven, and the guitar notebook displays nine in one saved output. The manuscript follows the executable recurrence only.

All 2.0 code, scores and graphics were newly prepared for this research package. It does not redistribute the old notebooks, web application, samples or logos. The performance idea draws on the literature below. No assets, firmware or code from Actias or Coecke’s instrument were imported.

## Bibliography and role of each source

Entries 1–5 situate the work among quantum instruments, relational composition and sonification. Entry 6 is the historical comparison. Entry 7 supplies the quantum formalism. Entries 8–9 motivate the simplified model of stiff, damped strings. Entry 10 motivates regularisation. Entry 11 provides musical timing context. All numerical scores, settings, waveform parameters and experimental comparisons are specific to this work.

[1] E. R. Miranda, P. Thomas and P. V. Itaboraí. [Q1Synth: A Quantum Computer Musical Instrument](https://doi.org/10.3390/app13042386). *Applied Sciences*, 13(4), 2386 (2023).

[2] B. Coecke. [A Quantum Guitar](https://doi.org/10.1140/epjs/s11734-026-02616-0). *The European Physical Journal Special Topics*, 235, 10213–10224 (2026).

[3] R.-B. Abdyssagin and B. Coecke. [Quantum concept music from categorical quantum mechanics: musical incarnation of entanglement](https://doi.org/10.1140/epjs/s11734-026-02615-1). *The European Physical Journal Special Topics*, 235, 10153–10169 (2026).

[4] M. Carney. [Qubit Instrumentation of Entanglement](https://doi.org/10.48550/arXiv.2509.18340). *arXiv preprint 2509.18340* (2025).

[5] J. Tudoce, M. Płodzień, M. Lewenstein and R. Yamada. [Sonification of entanglement dynamics in many-qubit systems](https://doi.org/10.1140/epjs/s11734-026-02592-5). *The European Physical Journal Special Topics*, 235, 10251–10262 (2026).

[6] Quanterpoint team. Quanterpoint. *HackYeah 2023 project, source archive dated 11 May 2024. Git archive identifier 15da9ddda68011287cb99d2bc6ca86374a7c2473*.

[7] M. A. Nielsen and I. L. Chuang. [Quantum Computation and Quantum Information](https://doi.org/10.1017/CBO9780511976667). *10th anniversary ed., Cambridge University Press* (2010).

[8] J. O. Smith III. [Physical Audio Signal Processing](https://www.dsprelated.com/freebooks/pasp/Stiff_String.html). *Stanford CCRMA, online book, section “The Stiff String”. Accessed 23 December 2026*.

[9] O. Vodka, M. Shapovalova, V. Ovcharenko and O. Avdieieva. [Modeling Bass Guitar String Vibration with Frequency- and Fret-Dependent Damping for Real-Time Sound Generation](https://doi.org/10.3390/vibration9030046). *Vibration*, 9(3), 46 (2026).

[10] A. E. Hoerl and R. W. Kennard. [Ridge Regression: Biased Estimation for Nonorthogonal Problems](https://doi.org/10.1080/00401706.1970.10488634). *Technometrics*, 12(1), 55–67 (1970).

[11] D. P. W. Ellis. [Beat Tracking by Dynamic Programming](https://doi.org/10.1080/09298210701653344). *Journal of New Music Research*, 36(1), 51–60 (2007).

## Further context

The [WP article](https://wiadomosci.wp.pl/profesor-z-oksfordu-zbudowal-gitare-kwantowa-kubit-zmienia-jej-brzmienie-7361908361091168a) motivated the comparison. The [interview in ScienceAlert](https://www.sciencealert.com/a-physicist-has-built-a-quantum-guitar-and-hes-using-it-to-play-metal) describes the possible use of a computer or a simulator. For implementation claims the manuscript uses the technical publications, including [Coecke’s open manuscript](https://arxiv.org/abs/2509.04526). This is a focused literature review, not a systematic novelty search.
