"""Exploratory echo sweep. Calibration stays fixed at the first dry bank."""
from pathlib import Path
import math
import csv
import argparse
import numpy as np
from quanterpoint.probe import SPLITS, fit, features, response, moments
from quanterpoint.sound import dry, pcm, SR


def sweep(dest):
    models = {k: fit('full', k) for k in ('mixed', 'env', 'lag')}
    x = np.array([dry(r,s,k) for r,s in SPLITS['test'] for k in range(4)])
    dest.mkdir(exist_ok=True,parents=True)
    records = []
    for ms in range(0,181,5):
        d = round(ms*SR/1000)
        echo = np.zeros_like(x)
        echo[:,d:] = x[:,:x.shape[1]-d]
        for gain in (.20,.45):
            bank = np.stack([features(y) for y in pcm((x+gain*echo)/(1+gain))/32767.])
            for probe,(w,b) in models.items():
                scores = (bank@w+b).reshape(-1,4)
                a, slope = response(scores)
                mse = []
                for c in np.linspace(-1,1,9):
                    mu,var = moments(scores,c)
                    mse.append(var+(mu-c)**2)
                records.append(dict(probe=probe, delay_ms=ms, gain=gain, intercept=a, slope=slope,
                                    rmse=math.sqrt(np.mean(mse))))
    with (dest/'reflections.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)
    for probe in models:
        for gain in (.20,.45):
            v = [r for r in records if r['probe']==probe and r['gain']==gain]
            worst = max(v,key=lambda r:r['rmse'])
            print(probe, gain, 'peak', worst, 'at 105ms', v[21]['rmse'],
                  'mean across 37 RMSEs',np.mean([r['rmse'] for r in v]))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path, default=Path('reproduction'))
    sweep(parser.parse_args().out)
