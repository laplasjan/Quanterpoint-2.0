"""Command-line entry point for a score, audio, analysis or circuit."""
import argparse
import json
import math
from pathlib import Path
from .controller import qasm
from .score import compose, MAPS
from .midi import midi_bytes
from .sound import perform, write_wav, read_mono


def main():
    parser = argparse.ArgumentParser(prog='python -m quanterpoint')
    sub = parser.add_subparsers(dest='command', required=True)
    play = sub.add_parser('play', help='generate or replay a score')
    play.add_argument('--prefix', type=Path, default=Path('output/study'))
    play.add_argument('--beats', type=int, default=64)
    play.add_argument('--tonic', type=int, default=50)
    play.add_argument('--seed', type=int, default=2023)
    play.add_argument('--degrees', type=float, default=0.)
    play.add_argument('--visibility', type=float, default=1.)
    play.add_argument('--method', choices=['matrix', 'matched', 'independent'], default='matrix')
    play.add_argument('--form', choices=['fixed','arc','archive'], default='fixed')
    play.add_argument('--bpm', type=float, default=100.)
    play.add_argument('--mapping', choices=MAPS, default='full')
    play.add_argument('--concert', action='store_true')
    play.add_argument('--replay', type=Path, help='JSON score, takes precedence over generation flags')
    probe = sub.add_parser('estimate', help='read coupling from a dry, 120 BPM mono WAV')
    probe.add_argument('file', type=Path)
    probe.add_argument('--probe', choices=['mixed','env','lag'], default='mixed')
    probe.add_argument('--mapping', choices=MAPS, default='full')
    circuit = sub.add_parser('circuit', help='print a v=1 OpenQASM 2 circuit')
    circuit.add_argument('--degrees', type=float, default=0.)
    args = parser.parse_args()
    if args.command == 'circuit':
        print(qasm(math.radians(args.degrees)))
        return
    if args.command == 'estimate':
        from .probe import fit, readout
        x = read_mono(args.file)
        value = readout(x, fit(args.mapping, args.probe))
        print(f"Raw signed coupling estimate: {value:.6f} (calibration assumes complete dry slots)")
        return
    if args.replay:
        spec = json.loads(args.replay.read_text(encoding='utf-8-sig'))
        rows, tempo, mode = spec['rows'], spec['bpm'], spec['mapping']
        if not isinstance(rows, list) or not 1 <= len(rows) <= 2048:
            parser.error("Replay must contain 1..2048 slots")
        if any(type(r[k]) is not int for r in rows for k in ('root','step','outcome')):
            parser.error("Invalid score. Require integer root, step and outcome")
    else:
        rows = compose(args.beats, args.seed, math.radians(args.degrees), args.visibility,
                       args.method, args.form, args.tonic)
        tempo, mode = args.bpm, args.mapping
        spec = dict(version='2.0', seed=args.seed, form=args.form, bpm=tempo, mapping=mode, rows=rows)
    x = perform(rows, tempo, mode, args.concert)
    spec['concert'] = args.concert
    base = args.prefix
    base.parent.mkdir(parents=True, exist_ok=True)
    dest = [Path(str(base)+ext) for ext in ('.wav', '.json', '.mid')]
    if args.replay and args.replay.resolve() == dest[1].resolve():
        parser.error('Choose a prefix different from the source JSON')
    write_wav(dest[0], x)
    dest[1].write_text(json.dumps(spec, indent=2), encoding='utf-8')
    dest[2].write_bytes(midi_bytes(rows, tempo, mode))
    print(f"Wrote {len(rows)} events at {tempo:g} BPM to {base} (.wav .json .mid)")


if __name__ == '__main__':
    main()
