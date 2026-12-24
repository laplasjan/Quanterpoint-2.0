# Quanterpoint 2.0

**Recovering two-voice coupling from plucked strings**

Research draft · [PDF](Quanterpoint_2_0.pdf) · [Protocol](../docs/METHOD.md) · [Project](../README.md)

### Abstract

A composer can make two lines agree more often without changing the distribution of either line. How much of that relationship survives synthesis and mixing? Quanterpoint 2.0 maps a simulated two-qubit measurement to two plucked strings. A phase control changes the probability of octave doubling while keeping both local choices equiprobable. We derive the exact response of a slot-wise audio estimator and compare it with a classical sampler that reproduces the joint law. A ridge readout on 24-second dry mixtures achieved a root mean squared error of 0.1103 on a signed coupling scale from −1 to 1. Substituting unseen intervals raised the error to 0.3528. An exploratory readout based on envelope autocorrelation reduced that error to 0.1105 but reached 0.5670 under a single delayed reflection. These results identify which musical cues carry a programmed correlation under controlled rendering. The fixed measurement cannot establish physical entanglement or a quantum advantage.

% Keywords · quantum music, sonification, musical interaction, modal synthesis, audio analysis

## 1. A relationship as a musical control

Imagine two players reading a line of notes. On each beat, either player can choose a second, higher note. When they make the same choice, they play an octave. When they disagree, the interval opens or narrows. Listening to a single part gives no statistical evidence of how often the players agreed. Combining the parts introduces a measurable relation.

![Eight slots from each section of the included 24-second study](figures/score.png)

**Figure 1.** Eight slots from each section of the included 24-second study. Orange marks the lower string and green the upper. Horizontal position and length encode onset and duration. The same eight public contexts recur in all three excerpts.

The practical question is whether a recording retains that relation after the note labels have been discarded. The study treats the instrument as both a playable work and a controlled source of labelled audio. The inferential target is the coupling parameter over a phrase, estimated from its mono waveform on a known beat grid.

## 2. Musical context and prior work

Q1Synth connects qubit state vectors and measurement data to sound synthesis [1]. Coecke’s Quantum Guitar uses a MIDI pickup, the Actias synthesizer and foot controllers so that a performer can manipulate a qubit while playing [2]. Abdyssagin and Coecke also propose a score for players interacting like a measured Bell pair [3]. These projects make a relation between musical actions part of performance practice.

Carney’s *Qubit Instrumentation of Entanglement* is particularly close to the present instrument. It estimates tonal proximity from two MIDI streams and uses a simulation to generate correlated or anticorrelated parameters for the players [4]. Tudoce and colleagues sonify dynamical entanglement in many-qubit systems using phase-space methods and an entanglement measure [5]. Here the audible control is a fixed-basis correlation. Its magnitude can change while the entanglement of the underlying pure state stays constant.

### From the first Quanterpoint to a testable duet

The HackYeah prototype [6] stored empirical frequencies of 0 and 1 from twelve single-qubit circuit runs. The archived notebook reports 1,024 shots per circuit and selects the IBM Nairobi backend. The frequencies p0 and p1 supply the real and imaginary parts of a complex number z. These are empirical probabilities, distinct from probability amplitudes.

The source snapshot defines its first term as z² + z and adds z at each later step. The eleven pre-scaling magnitudes therefore obey

```math
u_k=|z^2+kz|=|z|\sqrt{(k+p_0)^2+p_1^2},\qquad k=1,\ldots,11. \tag{1}
```

Since the proportions are nonnegative and sum to one, each magnitude increases strictly with k. Global linear rescaling preserves that order. This explains a constraint in the archived generator. Its recurrence differs from the repeated squaring of a Julia iteration. The notebook text, saved outputs and project description also differ in sequence length. Equation (1) follows the executable loop.

### Contribution

The new implementation preserves plucked-string synthesis and two-part composition. It replaces that rising sequence with local binary choices and provides a forward calculation of the resulting audio statistics. Enumerating four outcomes per context permits exact bias and variance calculations for a chosen readout. A matched classical sampler and a muted-voice test separate properties of the controller from properties of the sound mapping.

## 3. Controller and identifiability

### 3.1 State preparation

Each slot begins in the two-qubit computational basis state 00. A Hadamard on A followed by a controlled X from A to B creates a Bell pair. A phase gate on A sets the relative phase φ. With probability (1 − v)/2 a Z operation reverses its sign, where 0 ≤ v ≤ 1 sets the retained coherence. In standard density-operator notation [7] the state before readout is

```math
|\psi_\phi\rangle=(|00\rangle+e^{i\phi}|11\rangle)/\sqrt{2}, \tag{2}
```

```math
\rho=\frac{1+v}{2}|\psi_\phi\rangle\langle\psi_\phi|+\frac{1-v}{2} Z_A|\psi_\phi\rangle\langle\psi_\phi| Z_A . \tag{3}
```

The implementation propagates the four-dimensional density matrix and uses a final Hadamard on each qubit before computational-basis measurement. Equivalently, both measurements are in the X basis. A fresh preparation is sampled independently for each slot.

### 3.2 Which quantity reaches the score?

Write the outcomes as a and b in {0, 1}. Expanding the rotated diagonal gives

```math
p_{ab}=\frac{1+(-1)^{a+b}C}{4},\qquad C=v\cos\phi . \tag{4}
```

Summing either row or column of this two-by-two table gives 1/2. For signs (−1) raised to each bit, both means vanish and both variances equal one. Their correlation is C. The probability of equal choices is (1 + C)/2. At v = 1, moving φ from zero to π changes that probability from one to zero with no change in either marginal.

With no phase flips, changing φ amounts to a local unitary on A. Tracing out either qubit gives the two-dimensional identity divided by two for all φ. In this pure-state family the entanglement entropy is one bit even at C = 0. Vanishing correlation in the chosen basis is thus consistent with maximal entanglement.

### 3.3 A constructive classical control

Draw a fair bit A and an independent flip F with probability (1 − C)/2 of being one. Return A together with B = A XOR F. Each agreeing pair then has probability (1 + C)/4 and each disagreeing pair has probability (1 − C)/4. This exactly reproduces (4) for the readout used here.

Any deterministic renderer, or a common stochastic renderer conditional on these bits, preserves the equality in distribution. No subsequent audio classifier can distinguish the two sources above chance under equal priors in this model. For example, φ = π/2 and v = 1 produce the same observations as v = 0. Even a perfect estimate of C therefore leaves the phase and the coherence separately unidentified. No Bell test is performed.

## 4. Mapping two bits to two strings

The score supplies a shared MIDI root r and a positive interval d in semitones. Each voice receives its own bit. The lower pitch is r + ad and the upper pitch is r + 12 + bd. The resulting spacing is 12 + (b − a)d semitones. Equal bits give exactly one octave. For a root of D3 and a seven-semitone alternative, the four pairs are D3/D4, D3/A4, A3/D4 and A3/A4.

**Table 1.** Local synthesis controls in the full map. Each value applies to a single voice. A slot lasts 500 ms in the experiment.

| Local bit | Pitch offset | Onset | Length | Pluck position | Peak gain |
|---|---|---|---|---|---|
| 0 | 0 | 15 ms | 425 ms | 0.30 | 0.62 |
| 1 | d | 120 ms | 310 ms | 0.09 | 0.94 |

The same bit controls five attributes, making movement, articulation and colour covary. The ablations enable only pitch, time (onset and duration together), pluck position or gain. Other controls remain at their bit-zero values. The upper string keeps its octave transposition throughout.

### 4.1 Modal rendering

The source is a finite sum of damped string modes. Stiffness stretches the partials [8]. Measured string losses can depend on mode and fret [9]. Our pickup model samples each mode at a fixed point. Our constants are synthesis choices, with no parameter fitting to a recorded guitar. We use equal temperament with MIDI note 69 at 440 Hz. The fundamental f doubles every twelve semitones. The modal frequencies and weights are

```math
f_n=nf\sqrt{\frac{1+B n^2}{1+B}},\qquad A_n=\frac{\sin(\pi n p)\sin(\pi n r_p)}{n^{1.55}} . \tag{5}
```

Here B = 0.000085, p is the fractional pluck position and the pickup fraction is 0.18 for A and 0.14 for B. Triangular initial displacement gives an inverse-square modal envelope up to a common factor. A deliberate tilt by n to the power 0.45 brightens that envelope. The first mode stays at f.

```math
x(t)=\sum_{n} A_n \exp[-(2.35+0.22n+0.016n^2)t]\cos(2\pi f_n t). \tag{6}
```

The sum retains at most 32 modes below 10.8 kHz at 24 kHz sampling. An exponential attack with 1.5 ms time constant and a 52 ms squared-cosine release smooth the boundaries. Each voice is peak normalised before gain. The dry mix averages the two voices and rounds to signed 16-bit PCM. Every slot ends in silence. This makes slot-wise evaluation exact.

## 5. Estimating coupling from audio

For a fixed context j, render each outcome once. Apply any deterministic scalar readout to the complete mixed slot and call the four scores s with indices j and ab. The readout may include nonlinear audio features. For each context, let α be the mean of the four scores and β the mean weighted by the signs (+1, −1, −1, +1).

```math
\alpha_j=\frac{1}{4}\sum_{a,b}s_{j,ab},\qquad \beta_j=\frac{1}{4}\sum_{a,b}(-1)^{a+b}s_{j,ab}. \tag{7}
```

Multiplying the four scores by (4) and summing shows that the expected score is α + βC for that context. The same relation holds for an average over contexts. When the average slope vanishes, this mean carries no linear response to C. A stronger statement holds for a single voice. Removing B makes scores identical within each value of A, so the entire observation law is invariant to C.

![Five-millisecond RMS envelopes for all four outcomes at root D3 and step 7](figures/waveforms.png)

**Figure 2.** Five-millisecond RMS envelopes for all four outcomes at root D3 and step 7. The two matching choices share an attack. Each mismatching choice produces separated attacks. The envelope contains information about the pair even after mono mixing.

### 5.1 Finite-phrase risk

Let the phrase estimate be the mean of the N slot scores. Each slot is sampled independently at constant C and a fixed public context. Writing μ with index j for the expected slot score, the exact variance of the phrase estimate is

```math
V(C)=\frac{1}{N^2}\sum_{j=1}^{N}\left(\sum_{a,b}p_{ab}s_{j,ab}^{\,2}-\mu_j(C)^2\right). \tag{8}
```

The mean squared error at each C is this variance plus the squared bias of the expected phrase estimate. We average these errors equally over nine target values and take the square root. No Monte Carlo approximation is needed for this primary metric. The formula requires independent preparations, isolated slots and a fixed linear average of slot scores.

## 6. Experimental design

### 6.1 Calibration and evaluation material

Each set contains the Cartesian product of twelve roots and four steps. Calibration uses every outcome exactly once in each of 48 contexts, yielding 192 labelled half-second slots. A test phrase contains one independent draw per context in a set. It lasts 24 seconds at 120 beats per minute. All contexts use the same synthesizer.

**Table 2.** MIDI roots and alternative pitch distances. Even and odd refer to MIDI numbers. The last row changes both register and steps.

| Set | Roots | Steps (semitones) |
|---|---|---|
| Calibration | 40 to 62, even | 3, 5, 7, 10 |
| Clean | 41 to 63, odd | 3, 5, 7, 10 |
| Steps | 41 to 63, odd | 2, 4, 6, 9 |
| Range | 36–39 and 64–71 | 1, 8, 11, 12 |

The split holds out root and step combinations. Individual sounding pitches may recur across sets. Test contexts are fixed design points. They do not represent a random sample of repertoires.

### 6.2 Readouts

The mixed readout uses 20 non-overlapping 25 ms RMS values normalised to unit Euclidean norm. It adds 24 positive autocorrelation lags of a square-root power spectrum pooled into 90 nearest-semitone bins starting at 55 Hz, plus absolute RMS and peak amplitude. Bin power is normalised by total retained power before the square root. The spectrum uses a complete 12,000-sample rectangular window. There are 46 features.

For each mapping, subtract the calibration mean from each feature column to obtain X. Regress the outcome parity y, taking values +1 or −1, on these features using ridge regression [10]. Define

```math
w_0=(X^\mathsf{T} X+0.1 I)^{-1}X^\mathsf{T} y,\qquad w=\frac{w_0}{y^\mathsf{T}Xw_0/192}. \tag{9}
```

A slot score is the dot product of w and its centred features. The denominator makes the mean calibration slope one. Equal class counts make the intercept zero on calibration data. The fixed penalty applies to the sum of squared residuals. Test data do not enter the fit.

Two exploratory alternatives use the full musical map. *Envelope* retains only the 20 time features. *Lag* takes the first 50 positive autocorrelation lags (sums of products) of a unit-norm sequence of 100 non-overlapping 5 ms RMS values. It measures within-slot delays, a different use of time structure from beat tracking [11]. Each probe receives its own calibration.

## 7. Results on controlled phrases

### 7.1 Controller checks

The largest probability discrepancy between the matrix calculation and (4) was below 1.12 × 10^−16 over 361 uniformly spaced phases from 0 to 2π and eleven visibility values from 0 to 1. For the phrase experiment we set v = 1 and φ = arccos C, with C ranging from −1 to +1 in increments of 0.25. At each level we sampled 400 phrases for each of three controllers. The third controller draws independent fair bits at every requested setting and has true C = 0 throughout.

Across 19,200 draws per controller and level, the largest total variation distance from the prescribed four-outcome law was 0.0079. For the full map on clean material, Monte Carlo RMSE was 0.1100 for matrix sampling and 0.1108 for matched classical sampling. Both have the same exact risk. The independent control had RMSE 0.1454 relative to its own zero target.

![Expected response (lines) and means of 400 simulated phrases per target (points)](figures/response.png)

**Figure 3.** Expected response (lines) and means of 400 simulated phrases per target (points). The shaded area in A spans the 2.5th to 97.5th empirical percentiles of individual estimates. The dashed line shows identity. In B, unseen interval sizes shift the mixed estimate upward, especially for negative targets.

### 7.2 Mapping ablations

**Table 3.** Mixed readout on clean held-out roots. The intercept and slope refer to the expected phrase estimate. Exact RMSE uses (8). MC denotes sampled RMSE.

| Active choices | Intercept | Slope | Exact RMSE | MC RMSE |
|---|---|---|---|---|
| Pitch only | 0.0052 | 0.9975 | 0.1102 | 0.1099 |
| Time only | 0.0176 | 0.9672 | 0.1130 | 0.1124 |
| Pluck position only | −0.0001 | 0.9973 | 0.1155 | 0.1168 |
| Gain only | −0.0559 | 0.9951 | 0.3243 | 0.3168 |
| Full map | 0.0025 | 0.9992 | 0.1103 | 0.1100 |

## 8. Transfer and failure modes

A score reader with direct access to both bits could average parity. Its variance is (1 − C²)/48, giving a reference RMSE of 0.11024. The constant-zero estimate gives 0.64550. The parity reference is unbiased and is not a universal lower bound. Slightly shrinking a noisy estimate can lower grid-averaged error. Pitch alone nearly matches the full map. Gain alone has a similar mean slope but substantially larger variance.

### 8.1 Perturbations and post hoc design

Four signal interventions use the clean test contexts. Half gain scales the mix by 0.5. Late shifts the entire signal 40 ms right, padding with silence. Echo adds a copy delayed by 90 ms with gain 0.45, divides by 1.45 and truncates at the slot boundary. Solo removes B without increasing A. These changes precede PCM quantisation.

The failure on unseen steps motivated the envelope analysis and an additional range test. A subsequent offset failure motivated the lag readout. These comparisons are exploratory. We reused the same contexts and measurement draws across readouts to isolate changes in the audio representation.

**Table 4.** Exact RMSE by perturbation. All three probes were fitted on clean calibration contexts alone. These are raw estimates without clipping.

| Test condition | Mixed | Envelope | Lag |
|---|---|---|---|
| Clean | 0.1103 | 0.1120 | 0.1106 |
| Steps | 0.3528 | 0.1121 | 0.1105 |
| Range | 0.6622 | 0.1125 | 0.1381 |
| Half gain | 0.3151 | 0.1120 | 0.1106 |
| Late, 40 ms | 0.3921 | 3.0151 | 0.1106 |
| Echo, 90 ms | 0.1775 | 0.4811 | 0.5670 |
| Solo A | 0.6455 | 1.1604 | 1.2151 |

![Errors on the six two-voice conditions](figures/stress.png)

**Figure 4.** Errors on the six two-voice conditions. Vertical position uses a logarithmic scale. The best readout depends on the change applied to the sound. The solo negative control appears in Table 4.

## 9. A delayed copy as a confound

An opposing choice staggers the two attacks by 105 ms. A second arrival could imitate that cue even when the players choose the same variant. To examine this explanation after the initial echo test, we held all three readouts fixed and varied the reflection delay over 37 values from zero to 180 ms in 5 ms increments. Two relative amplitudes, 0.20 and 0.45, yield 74 render conditions. Each uses the 48 clean test contexts and the original grid of nine couplings.

The perturbed signal is the sum of the direct sound and one delayed, scaled copy, divided by one plus the reflection gain. The delay line resets at each boundary. At zero delay the division recovers the original signal. For delays over 60 ms part of the longest possible tail can fall outside the slot. This manipulation represents a controlled signal perturbation. It omits the carryover that would occur in a room.

![Response to a single delayed copy using the original calibrations](figures/reflections.png)

**Figure 5.** Response to a single delayed copy using the original calibrations. The dotted line marks the programmed 105 ms inter-attack separation. Lines connect evaluated grid points. The errors include both systematic bias and finite-phrase variance.

**Table 5.** Largest exact RMSE over the delay grid for each gain. The final column gives RMSE at the programmed attack separation for the stronger reflection.

| Readout | Peak, 0.20 | Delay | Peak, 0.45 | Delay | At 105 ms |
|---|---|---|---|---|---|
| Mixed | 0.1662 | 15 ms | 0.3253 | 5 ms | 0.2107 |
| Envelope | 0.2316 | 170 ms | 0.8626 | 180 ms | 0.3988 |
| Lag | 0.3075 | 130 ms | 0.6414 | 130 ms | 0.5440 |

The largest lag error occurs at 130 ms under both gains. At the stronger gain the expected response there is −0.5965 + 0.6757C. This peak lies 25 ms beyond the programmed separation. A rule that equates the most disruptive echo with the onset gap misses the observed maximum. The interaction can also depend on note decay, the finite window, phase and the fitted readout. A causal attribution would require manipulating those factors separately.

## 10. Interpretation and limitations

### 10.1 What survives the mix?

Changing the step set shifts the mixed readout’s intercept to 0.2869 and its slope to 0.7144. At C = −1 its expected estimate becomes −0.4274. A plausible explanation is reliance on specific interval patterns in the calibration bank. The pitch-only map also degrades on new steps (RMSE 0.2897). The experiment cannot identify a unique cause for each fitted coefficient.

The envelope readout discards absolute level and spectral lags, retaining the positions of the attacks. This helps on new pitches and after scaling. A 40 ms delay moves energy across its fixed feature windows, shifting the intercept to 3.0089. Raw regression predictions can exceed the physical parameter range. Clipping to [−1, 1] reduces the sampled error for this condition from 3.0139 to 1.1902, still above the constant-zero benchmark.

The lag readout is invariant to an integer shift of the short-time envelope when no support is lost. The 40 ms shift moves eight bins of 5 ms each and the latest note ends at 480 ms. The equality in Table 4 follows from this construction. The 90 ms reflection creates another arrival close to the mapped 105 ms onset difference. The lag readout’s intercept falls to −0.5402. Echo and level change favoured different features.

### 10.2 Limits of inference

Solo scores have zero slope in all three cases. A model trained exclusively on mixtures may still return a confident-looking nonzero value on a solo input. The large solo errors for Envelope and Lag illustrate why an audio estimate requires a check of the recording conditions. No threshold here is calibrated for unconstrained music.

The analysis assumes a known grid, isolated attacks, fixed timbres, independent slots, constant coupling within a phrase and a renderer shared by calibration and evaluation. No microphone, compression, time-varying tempo, human timing, listening panel or physical quantum processor entered the benchmark. The tests concern a synthetic system. They do not establish perceptibility, aesthetic merit or performance with unfamiliar instruments.

### 10.3 Conclusion

Quanterpoint 2.0 gives a performer control over the relation between parts while preserving each local choice distribution. In this rendering, the relation is measurable in mono audio. Prediction error depends strongly on which nuisance changes the readout encounters. A useful next test would freeze the lag and mixed probes before rendering a second instrument, then vary reflection delay and attack separation independently.

A separate listening study could match level, counterbalance excerpt order and ask listeners which of two duets contains more octave doubling. An independent judgement of preference would help separate discrimination from musical interest. Neither outcome is measured here.

## 11. Reproducibility and musical use

### 11.1 Computational record

The accompanying package contains the Python sources, tests, model weights, conditional scores, per-phrase results and figure scripts. The recorded run used Python 3.14.0 and NumPy 2.3.3 on Windows with the default NumPy PCG64 generator and seed 92173. Replicate indices pair the same measurement draws across readouts. There are 10,800 independently drawn sequences across controllers and target settings, totalling 518,400 pairs. The 280,800 rows of readout results reuse these sequences across 26 conditions.

The code caches features of the four rendered outcomes for each context and mapping. A trial indexes that table in the order of its sampled bits. This is equivalent to processing a concatenated dry phrase because the analysis windows coincide with the isolated slots. Three complete mono WAV files were separately exported, reloaded and rescored. Across the three probes the maximum discrepancy from cached evaluation was below 4 × 10^−16.

To distinguish numerical uncertainty from musical variability, consider the full map with the mixed readout at C = 0. Its exact phrase mean is 0.0025 with standard deviation 0.1443. The 400 simulated estimates averaged 0.0181 with Monte Carlo standard error 0.0073. These quantities describe a finite synthetic design. They cannot be treated as confidence limits for listeners or instruments.

### 11.2 Performance materials

*Orbit* sweeps φ from zero to π and back across 80 beats. *Archive* uses the twelve historical zero counts from [6] to set the octave probabilities of twelve four-beat groups. It uses new simulations and reuses no audio. The stereo pieces add note overlap, panning and cross-channel echoes. They are artistic demonstrations outside the benchmark. The A/B/C study uses three 16-beat blocks with C equal to +1, 0 and −1.

The browser instrument exposes φ and v during play. Keys 1 through 8 override the next public root. A performer can sustain a repeating motif while changing how often a delayed, stronger entrance coincides with the other voice. It implements the matched sampling law and exports a timed score. The Python implementation also exports MIDI, which preserves note events and velocities but leaves timbre to the receiving synthesizer.

### 11.3 Research transparency

The work uses synthetic audio and a historical software artifact. No human-participant data were collected. OpenAI ChatGPT with Codex assisted in software implementation, experiment execution, analysis, figure production and manuscript drafting. The package is a working research manuscript for author review. No external peer review or independent replication is claimed.

## References

[1] E. R. Miranda, P. Thomas and P. V. Itaboraí. [Q1Synth: A Quantum Computer Musical Instrument](https://doi.org/10.3390/app13042386). Applied Sciences, 13, 2386, 2023.

[2] B. Coecke. [A Quantum Guitar](https://doi.org/10.1140/epjs/s11734-026-02616-0). The European Physical Journal Special Topics, 235, 10213–10224, 2026.

[3] R.-B. Abdyssagin and B. Coecke. [Quantum concept music from categorical quantum mechanics: musical incarnation of entanglement](https://doi.org/10.1140/epjs/s11734-026-02615-1). The European Physical Journal Special Topics, 235, 10153–10169, 2026.

[4] M. Carney. [Qubit Instrumentation of Entanglement](https://doi.org/10.48550/arXiv.2509.18340). arXiv preprint 2509.18340, 2025.

[5] J. Tudoce, M. Płodzień, M. Lewenstein and R. Yamada. [Sonification of entanglement dynamics in many-qubit systems](https://doi.org/10.1140/epjs/s11734-026-02592-5). The European Physical Journal Special Topics, 235, 10251–10262, 2026.

[6] Quanterpoint team. Quanterpoint. HackYeah 2023 project, source archive dated 11 May 2024. Git archive identifier 15da9ddda68011287cb99d2bc6ca86374a7c2473, 2024.

[7] M. A. Nielsen and I. L. Chuang. [Quantum Computation and Quantum Information](https://doi.org/10.1017/CBO9780511976667). 10th anniversary ed., Cambridge University Press, 2010.

[8] J. O. Smith III. [Physical Audio Signal Processing](https://www.dsprelated.com/freebooks/pasp/Stiff_String.html). Stanford CCRMA, online book, section “The Stiff String”. Accessed 23 December 2026.

[9] O. Vodka, M. Shapovalova, V. Ovcharenko and O. Avdieieva. [Modeling Bass Guitar String Vibration with Frequency- and Fret-Dependent Damping for Real-Time Sound Generation](https://doi.org/10.3390/vibration9030046). Vibration, 9, 46, 2026.

[10] A. E. Hoerl and R. W. Kennard. [Ridge Regression: Biased Estimation for Nonorthogonal Problems](https://doi.org/10.1080/00401706.1970.10488634). Technometrics, 12, 55–67, 1970.

[11] D. P. W. Ellis. [Beat Tracking by Dynamic Programming](https://doi.org/10.1080/09298210701653344). Journal of New Music Research, 36, 51–60, 2007.
