# Research protocol and data dictionary

## Question

Given only an aligned, dry waveform from a known two-string renderer, how accurately can one estimate the signed dependence of two local note choices? The experimental unit is a 48-slot sequence of measurements. The estimator receives one mono slot at a time and its fixed calibration. It sees neither the score contexts nor the target. Each controller setting has its own known target. No classifier of physical origin is trained.

## Code map

| File | Responsibilities |
|---|---|
| quanterpoint/controller.py | H, CX, phase, phase-flip channel, density matrix, X/X readout, two classical controls, QASM export |
| quanterpoint/score.py | Public contexts, MIDI pitches, local timing, gain, pluck position, archive transcription |
| quanterpoint/sound.py | Finite modal sum, attack and release, dry mono, stereo concert mix, PCM conversion |
| quanterpoint/midi.py | Standard MIDI type 1, two instrument tracks and a tempo track at 960 ticks per quarter |
| quanterpoint/probe.py | Fixed context sets, waveform features, ridge calibration, analytical moments |
| experiment.py | Common measurement sequences across readouts, exact scores, simulation, independent full-WAV check |
| reflections.py | Independent loop over delays 0–180 ms in 5 ms increments and gains 0.20 and 0.45 |
| verify.py | Independent scalar calculation of exact risks from four conditional scores, file and citation checks |
| figures.py | Vector and raster paper figures |
| demo.py | Example audio, MIDI and JSON |
| Quanterpoint_Live.html | Offline Web Audio version, note display, live controls, WAV and JSON export |

## Observations

The bit order is AB in the strings 00, 01, 10, 11. The integer outcome is 2A+B. Positive parity means the bits agree. A slot begins with a fresh pair. In the full map, positive parity means octave spacing and shared attack. Other maps selectively disable that association. The pitch distance is a semitone count and every frequency derives from equal temperament. No amplitude is taken directly from a measured qubit.

The simulated readout uses an explicit four-dimensional density matrix in basis 00,01,10,11. In the phase-flip channel Z acts on A. The example phase_60.qasm uses OpenQASM 2, the qelib1 gate library and visibility one. Qubit 1 represents A, qubit 0 represents B. The circuit is illustrative and has not been submitted to hardware. Hardware validation would require a separately logged provider, device, transpilation, measurement ordering, shots, calibration and uncertainty analysis. The browser samples the equivalent classical distribution using Math.random and stores actual outcomes for replay.

## Evaluation sequence

1. Build calibration data in order of increasing even MIDI root 40–62, then step in (3,5,7,10), then outcome 0–3. One deterministic PCM rendering per combination. Fit each mapping separately with the same ridge penalty. Fit the reduced representations only for the full map.
2. Test the odd MIDI roots 41–63. The step-transfer set replaces all four alternatives by 2,4,6,9. The range set uses 36–39 and 64–71 with steps 1,8,11,12. This last set changes two factors. Its error cannot be assigned solely to register.
3. For each of nine equally weighted couplings and each sampler draw 400 phrases of 48 independent outcomes. Use seed 92173, order C increasing, then matrix, matched and independent. For the independent control the true coupling is always zero. The same indices feed the mapping comparisons, avoiding extra sampling noise.
4. Conditional score banks give exact bias, variance and grid RMSE by averaging over the four possible outcomes at every slot. Monte Carlo summaries are cross-checks. The direct parity baseline gives RMSE 0.11024 and the zero estimate 0.64550. The parity reference is unbiased. A different estimator can trade variance for bias.
5. The initial evaluation contained the five clean mappings, solo, echo, half gain and unseen steps for full and pitch. The failure on new steps motivated the envelope model, range and onset-shift checks. A second design iteration introduced the lag model. The delayed-copy sweep used the frozen probes. This was an exploratory development process with no preregistration or external validation.

## Data products

| File in results/ | Content and units |
|---|---|
| metadata.json | Numeric runtime, seed, contexts, exact baselines and audit discrepancies |
| models.json | Weight vector in the 96-feature layout and scalar intercept for each fitted model. Unused coefficients are zero. |
| controller.csv | 27 rows. Empirical marginals, parity, probabilities and total variation from the expected law. |
| conditional_scores.csv | Four calibrated slot scores in AB order by mapping, context and intervention. 26 × 48 rows. |
| summary.csv | Expected response intercept and slope, exact RMSE, sampled raw and clipped RMSE, maximum absolute difference between empirical and analytical mean across levels |
| by_level.csv | 234 rows for the matrix sampler. Exact mean and phrase SD, sample mean and its standard error, and empirical 2.5/97.5 percentiles. |
| trials.csv.gz (plain trials.csv on rerun) | 280,800 rows. Join on c, method and rep to compare paired readouts. target contains the effective C. oracle is mean bit parity. audio is an unclipped estimate. |
| contrasts.csv | Difference in simulated MSE from the clean full mixed readout. Standard errors use the 400 paired blocks, each averaged across the nine targets. |
| reflections.csv | 37 delays × 2 gains × 3 readouts. Exact response intercept, slope and grid RMSE. |
| checks/ | Complete dry render for replicate 0 at C = −1, 0.5 and 1, in that order for opposite, middle and together. |

Names use the pattern mapping–context set–channel. Full, pitch, time, colour and level use the mixed representation. Env and lag always use the full musical mapping. The quiet channel halves amplitude. Late adds 40 ms of initial silence within each slot. Solo keeps A at its original mix gain. Echo adds a delayed copy at 90 ms and relative amplitude 0.45, with division by 1.45 before PCM quantisation.

## Replay schema

A UTF-8 JSON object has a numeric bpm, a mapping and an ordered rows list. Every row must contain integer root (28–76), step (1–12) and outcome (0–3). Optional fields index, phi in radians, visibility and method record provenance. Playback reads realised outcomes and order, so it remains reproducible without the original random stream. The live preview may overlap manually triggered sounds. WAV export regularises them to a half-second grid.

## Scope of verification

The interactive prototype was exercised in desktop Chrome, including a 375-pixel viewport, MIDI-root shortcuts, play, stop, reset, WAV and JSON downloads and Python replay of one 15-event session. Maximum sample difference there was one PCM quantisation step. Rendering differences across CPUs are possible. No mobile-device audio latency or hardware MIDI input has been measured.
