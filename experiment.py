"""Compute the full numerical experiment from scratch, without network access."""
from __future__ import annotations
import argparse
import csv
import json
import math
import platform
from pathlib import Path
import numpy as np
from quanterpoint.controller import draw, PARITY, probabilities
from quanterpoint.probe import SPLITS, RIDGE, bank, fit, readout, response, moments
from quanterpoint.score import MAPS
from quanterpoint.sound import dry, write_wav, read_mono

LEVELS = np.linspace(-1., 1., 9)
N = len(SPLITS['test'])
SEED = 92173
REPS = 400


def save(path, rows):
    with path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def run(out: Path):
    out.mkdir(exist_ok=True, parents=True)
    (out / 'checks').mkdir(exist_ok=True)
    rng = np.random.default_rng(SEED)
    controls, trials, summary, table, models, paired = [], [], [], [], {}, []
    max_err = max(float(np.max(abs(probabilities(p, v) - (1 + PARITY*v*np.cos(p))/4)))
                  for p in np.linspace(0, 2*np.pi, 361) for v in np.linspace(0, 1, 11))
    # Common draws across maps, separate simulation streams across mechanisms.
    rolls = {}
    for c in LEVELS:
        phi = math.acos(c)
        for method in ('matrix', 'matched', 'independent'):
            k = draw(rng, phi, size=REPS*N, method=method).reshape(REPS, N)
            rolls[float(c), method] = k
            freq = np.bincount(k.ravel(), minlength=4) / k.size
            expected = (1 + PARITY*(0 if method == 'independent' else c)) / 4
            controls.append(dict(c=c, method=method, shots=k.size, mean_parity=np.mean(PARITY[k]),
                                 a_one=np.mean(k//2), b_one=np.mean(k%2),
                                 tv=abs(freq - expected).sum()/2,
                                 **{f'p{i:02b}': p for i, p in enumerate(freq)}))
    cases = [(m, 'test', 'clean') for m in MAPS]
    cases += [('full', 'test', ch) for ch in ('solo', 'echo', 'quiet')]
    cases += [('full', 'transfer', 'clean'), ('pitch', 'transfer', 'clean')]
    # Exploratory extension added after inspecting the initial transfer failure.
    cases += [('full', 'range', 'clean'), ('full', 'test', 'late')]
    cases += [('env', sp, ch) for name, sp, ch in cases if name == 'full']
    # A second exploratory probe uses temporal lags after the offset stress test.
    cases += [('lag', sp, ch) for name, sp, ch in cases if name == 'full']
    residuals = {}
    for mode, split, channel in cases:
        name = f'{mode}-{split}-{channel}'
        probe = mode if mode in ('env', 'lag') else 'mixed'
        mapping = 'full' if probe != 'mixed' else mode
        w, b = fit(mapping, probe)
        models[mode] = dict(weights=w.tolist(), intercept=b)
        scores = bank(split, mapping, channel) @ w + b
        alpha, beta = response(scores)
        for (root, step), four in zip(SPLITS[split], scores):
            table.append(dict(case=name, root=root, step=step,
                              **{f's{i:02b}': val for i, val in enumerate(four)}))
        details, errors, mse = [], [], []
        for c in LEVELS:
            mu, var = moments(scores, c)
            mse.append((mu-c)**2 + var)
            for method in ('matrix', 'matched', 'independent'):
                k = rolls[float(c), method]
                est = scores[np.arange(N), k].mean(axis=1)
                oracle = PARITY[k].mean(axis=1)
                target = float(c) if method != 'independent' else 0.
                if method == 'matrix':
                    errors.append(est - c)
                    details.append(dict(case=name, c=c, expectation=mu, sd=math.sqrt(var),
                                        observed=est.mean(), mcse=est.std(ddof=1)/math.sqrt(REPS),
                                        p025=np.quantile(est, .025), p975=np.quantile(est, .975)))
                for rep, (a, z) in enumerate(zip(est, oracle)):
                    trials.append(dict(case=name, c=c, method=method, target=target, rep=rep,
                                       audio=a, oracle=z))
        errors = np.array(errors)
        residuals[name] = errors
        item = dict(case=name, intercept=alpha, slope=beta, rmse=math.sqrt(np.mean(mse)),
                    mc_rmse=np.sqrt(np.mean(errors**2)),
                    mc_clipped=np.sqrt(np.mean((np.clip(errors + LEVELS[:, None], -1, 1)
                                                - LEVELS[:, None])**2)),
                    max_mc_gap=max(abs(d['observed']-d['expectation']) for d in details))
        print(f"{name:25} intercept={alpha: .5f} slope={beta: .5f} exact_RMSE={item['rmse']:.5f}", flush=True)
        summary.append(item)
        paired.extend(details)
    # A test that the cached path agrees with a separate full WAV read.
    gaps = []
    for c, label in ((-1., 'opposite'), (.5, 'middle'), (1., 'together')):
        ks = rolls[c, 'matrix'][0]
        mix = np.concatenate([dry(r, s, int(k)) for (r, s), k in zip(SPLITS['test'], ks)])
        p = out / 'checks' / (label + '.wav')
        write_wav(p, mix)
        value = readout(read_mono(p), fit('full'))
        expected = residuals['full-test-clean'][np.argmin(abs(LEVELS-c)), 0] + c
        gaps.append(abs(value-expected))
        for probe in ('env', 'lag'):
            got = readout(read_mono(p), fit('full', probe))
            ref = residuals[probe+'-test-clean'][np.argmin(abs(LEVELS-c)), 0] + c
            gaps.append(abs(got-ref))
    assert max(gaps) < 1e-10 and max_err < 1e-12
    # Conditional simulation error only: independent replicate blocks, matched across maps.
    diffs = []
    ref = residuals['full-test-clean']
    for name, array in residuals.items():
        d = (array**2 - ref**2).mean(axis=0)
        diffs.append(dict(case=name, mean_mse_diff_vs_full=d.mean(),
                          mcse=d.std(ddof=1)/math.sqrt(REPS)))
    for fn, data in [('summary',summary),('by_level',paired),('controller',controls),
                     ('trials',trials),('conditional_scores',table),('contrasts',diffs)]:
        save(out / (fn + '.csv'), data)
    meta = dict(seed=SEED, n=N, replicates=REPS, levels=LEVELS.tolist(), ridge=RIDGE,
                context_sets=SPLITS, python=platform.python_version(), numpy=np.__version__,
                os=platform.system(), max_wav_gap=max(gaps), max_probability_error=max_err,
                oracle_rmse=float(np.sqrt(np.mean((1 - LEVELS**2)/N))),
                zero_rmse=float(np.sqrt(np.mean(LEVELS**2))))
    for fn, data in [('metadata', meta), ('models', models)]:
        (out / (fn+'.json')).write_text(json.dumps(data, indent=2), encoding='utf-8')
    print('WAV error', max(gaps), 'matrix error', max_err, 'oracle', meta['oracle_rmse'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=Path('reproduction'))
    run(parser.parse_args().out)
