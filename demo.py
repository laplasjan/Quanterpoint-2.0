"""Render the stereo concert demonstrations and a short A/B/C comparison."""
from pathlib import Path
import numpy as np
import json
from quanterpoint.score import compose
from quanterpoint.midi import midi_bytes
from quanterpoint.sound import perform, write_wav, SR


def export(prefix, rows, bpm, form, concert):
    x = perform(rows, bpm, concert=concert)
    write_wav(prefix.with_suffix('.wav'), x)
    prefix.with_suffix('.mid').write_bytes(midi_bytes(rows, bpm, 'full'))
    spec = dict(version='2.0', seed=2023, form=form, bpm=bpm, mapping='full', concert=concert, rows=rows)
    prefix.with_suffix('.json').write_text(json.dumps(spec, indent=2), encoding='utf-8')
    print(prefix, round(len(x) / SR, 2), 'seconds', round(20*np.log10(abs(x).max()), 2), 'dBFS')


def main():
    path = Path('examples')
    path.mkdir(exist_ok=True)
    export(path / 'Quanterpoint_Orbit', compose(80, form='arc'), 100, 'arc', True)
    export(path / 'Archive', compose(48, form='archive'), 90, 'archive', True)
    rows = []
    for phi in [0., np.pi/2, np.pi]:
        rows.extend(compose(16, phi=phi))
    for i, r in enumerate(rows):
        r['index'] = i
    export(path / 'Quanterpoint_ABC', rows, 120, 'three-blocks', False)


if __name__ == '__main__':
    main()
