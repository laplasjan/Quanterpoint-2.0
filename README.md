# Quanterpoint 2.0

A playable duet and a reproducible study of how a musical relationship survives mono mixing. Two virtual plucked strings make local choices. A phase control changes the odds of octave doubling while keeping both voices individually balanced.

[Polska instrukcja](START_PL.md) · [Read the article](paper/ARTICLE.md) · [Download PDF](paper/Quanterpoint_2_0.pdf) · [Method and result files](docs/METHOD.md) · [Sources](docs/SOURCES.md)

## Recovering two-voice coupling from plucked strings

In the [24-second listening example](examples/Quanterpoint_ABC.wav), listen for the two attacks. In the first eight seconds they coincide on every beat. In the last eight seconds they always fall 105 ms apart. Across repeated trials, each player still has a 50% chance of taking the early attack.

![Three settings of the duet illustrated by eight slots each](paper/figures/score.png)

The [research draft](paper/ARTICLE.md) asks how accurately a calibrated estimator can recover that relationship from a mono recording. It includes the mathematical model, comparisons across 280,800 estimates and a test of how echoes can mislead the estimator.

## Play without installation

Open **Quanterpoint_Live.html** in a recent browser and press **Graj w pętli**. Turn the phase from 0 to 180 degrees at full visibility. The octave probability falls from one to zero. Use keys 1 through 8 to choose the next root. Stop to save mono WAV and a JSON score. The interface is in Polish. The file contains all its assets and runs offline. A file preview may block Web Audio, so open the downloaded file in your browser.

The browser uses an exact classical sampler for the joint law, with fresh pseudorandom numbers. The Python default evaluates a two-qubit density matrix and uses a seeded generator. The live instrument never sends your inputs to a server. Scores from the two implementations share the same schema. This project neither needs credentials nor connects to a quantum processor.

## Hear the contrast

| Audio | Duration | Listen for |
|---|---:|---|
| [Orbit](examples/Quanterpoint_Orbit.wav) | 51 s | A sweep from octave doubling through a staggered duet and back. Stereo tails. |
| [Archive](examples/Archive.wav) | 35 s | Twelve older measurement summaries shape a new stereo composition. |
| [A/B/C](examples/Quanterpoint_ABC.wav) | 24 s | The same motif with C = +1, 0, −1, changing at 8 and 16 seconds. Dry mono. |

Each example also includes a MIDI type 1 file and a JSON score. The two stereo pieces are demonstrations. The research benchmark uses only isolated dry slots. The three sections of A/B/C restart the seed deliberately and are not independent experimental replicates.

## Quick start in Python

Run commands in the directory containing this file. Python 3.10+ and NumPy are sufficient for composition, synthesis, evaluation and tests. The recorded experiment used Python 3.14.0 with NumPy 2.3.3. A virtual environment is recommended.

~~~sh
python -m pip install -r requirements.txt
python -m quanterpoint play --form arc --beats 80 --bpm 100 --concert --prefix output/my_duet
python -m quanterpoint play --degrees 60 --beats 48 --bpm 120 --prefix output/dry
python -m quanterpoint estimate output/dry.wav --probe lag
python -m quanterpoint play --replay examples/Quanterpoint_Orbit.json --concert --prefix output/replay
python -m quanterpoint circuit --degrees 60
~~~

Each play command writes WAV, JSON and MIDI files. Give a new prefix to keep previous renders. A replay uses the score's tempo, mapping, contexts and bits. Select the stereo renderer again with `--concert` if desired. Quantised MIDI timing approximates the dry score. The external synthesizer determines MIDI timbre.

| Option | Meaning |
|---|---|
| `--degrees`, `--visibility` | Fixed relative phase in degrees and v in [0,1]. Signed coupling C = v cos φ. |
| `--form fixed / arc / archive` | Fixed angle, smooth out-and-back sweep, or phase from the historical counts. Use one value. The latter two override degrees. |
| `--method matrix / matched / independent` | Simulated density matrix, exact classical control, or independent fair bits. |
| `--mapping full / pitch / time / colour / level` | Joint expressive map or a single family of active attributes. |
| `--tonic`, `--bpm`, `--beats`, `--seed` | MIDI tonic 30–66, tempo 40–220, 1–2048 events and nonnegative random seed. |
| `--probe mixed / env / lag` | Readout for known-grid dry audio. A raw estimate can exceed [−1,1]. |

Estimation assumes signed 16-bit mono PCM, 24 kHz, complete half-second slots, the corresponding mapping and a constant coupling. The estimate for a single short recording can differ from its setting. The published errors are conditional on the published context sets. Avoid applying those errors to the performance motifs.

## Reproduce the study

The complete set of 280,800 estimates is stored in [trials.csv.gz](results/trials.csv.gz). The verifier reads the compressed file directly. To load it in pandas use `pd.read_csv("results/trials.csv.gz")`. A fresh run writes plain CSV to reproduction/.

~~~sh
python verify.py
python reproduce.py
~~~

The first command checks the stored results with the Python standard library. The second runs the tests, repeats the controlled study and delay sweep in `reproduction/`, and compares the deterministic statistics with the supplied reference. Rerunning it replaces files only in that output directory. To use the recorded numerical versions choose Python 3.14 and `python -m pip install -r requirements-research.txt`. A package installation can need a network connection. Execution itself is offline.

~~~sh
python -m unittest discover -s tests -v
python experiment.py --out reproduction
python reflections.py --out reproduction
python verify.py reproduction
~~~

To regenerate the audio or figures, work on a copy. `python demo.py` writes to `examples/`. `python figures.py reproduction` reads regenerated results and writes the figures used by the manuscript. A newly generated vector PDF may have different bytes if fonts or software versions differ. The accompanying SHA256SUMS covers the unmodified distribution. See [paper build instructions](paper/README.md).

## What the experiment establishes

With 48 slots per phrase, the mixed readout's exact root mean squared error is 0.1103 on held-out roots and 0.3528 after changing step sizes. The exploratory lag model scores 0.1105 on the new steps but 0.5670 under a delayed reflection of 90 ms. No human preference, real-hardware performance or quantum advantage was tested. A classical joint sampler reproduces the same observations by construction.

## Authorship and release

This is a research draft for review. The [source and credit record](docs/SOURCES.md) distinguishes the historical team and dataset from this implementation. No publication consent, byline, affiliation, grant, software licence or external repository deposit is assumed. The package includes an [author checklist](docs/PRZED_PUBLIKACJA.md).
