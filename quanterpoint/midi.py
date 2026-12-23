"""Small Standard MIDI File type 1 writer. No external sequencer dependency."""
import struct
from .score import pair

PPQ = 960


def vlq(n: int) -> bytes:
    if n < 0:
        raise ValueError("Negative tick delta")
    data = [n & 127]
    while n > 127:
        n >>= 7
        data.insert(0, (n & 127) | 128)
    return bytes(data)


def track(data: bytes) -> bytes:
    payload = data + b'\x00\xff\x2f\x00'
    return b'MTrk' + struct.pack('>I', len(payload)) + payload


def midi_bytes(rows, bpm, mode):
    tempo = round(60_000_000/bpm).to_bytes(3, 'big')
    chunks = [b'MThd'+struct.pack('>IHHH', 6, 1, 3, PPQ),
              track(b'\x00\xff\x51\x03'+tempo)]
    for v in range(2):
        data = bytearray([0, 0xC0+v, 24+v])
        last = 0
        for i, row in enumerate(rows):
            n = pair(row['root'], row['step'], row['outcome'], mode)[v]
            start = round(PPQ*(i+n.start))
            dur = round(PPQ*n.duration)
            data.extend(vlq(start-last)+bytes([0x90+v, n.midi, round(120*n.gain)]))
            data.extend(vlq(dur)+bytes([0x80+v, n.midi, 0]))
            last = start + dur
        chunks.append(track(bytes(data)))
    return b''.join(chunks)
