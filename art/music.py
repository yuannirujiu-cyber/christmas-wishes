"""Make a music-box loop of the traditional tune We Wish You a Merry Christmas."""

from pathlib import Path
import lameenc
import numpy as np

RATE = 44100
BEAT = 0.535
SCORE = [
    ("C", "G4:1"),
    ("C", "C5:1 C5:.5 D5:.5 C5:.5 B4:.5"),
    ("F", "A4:1 A4:1 A4:1"),
    ("D", "D5:1 D5:.5 E5:.5 D5:.5 C5:.5"),
    ("G", "B4:1 G4:1 G4:1"),
    ("E", "E5:1 E5:.5 F5:.5 E5:.5 D5:.5"),
    ("Am", "C5:1 A4:1 G4:.5 G4:.5"),
    ("F", "A4:1 D5:1 B4:1"),
    ("C", "C5:2 G4:1"),
    ("C", "C5:1 C5:1 C5:1"),
    ("G", "B4:2 B4:1"),
    ("Am", "C5:1 B4:1 A4:1"),
    ("G", "G4:2 D5:1"),
    ("C", "E5:1 D5:1 C5:1"),
    ("Am", "G5:1 G4:1 G4:.5 G4:.5"),
    ("G", "A4:1 D5:1 B4:1"),
    ("C", "C5:4"),
]
CHORDS = {
    "C": ["C3", "G3", "E4"],
    "F": ["F3", "A3", "C4"],
    "D": ["D3", "A3", "F#4"],
    "G": ["G3", "B3", "D4"],
    "E": ["E3", "G#3", "B3"],
    "Am": ["A3", "C4", "E4"],
}


def music():
    notes = []
    beat = 0
    for bar, (key, line) in enumerate(SCORE):
        if bar:
            for k, n in enumerate(CHORDS[key]):
                notes.append((beat + k + 0.021, n, [0.51, 0.33, 0.31][k]))
        for entry in line.split():
            name, length = entry.split(":")
            notes.append((beat, name, 0.98 if float(length) >= 1 else 0.81))
            beat += float(length)
    song = np.zeros((int((beat + 1) * BEAT * RATE), 2))
    t = np.arange(int(3.1 * RATE)) / RATE
    for when, note, amp in notes:
        n = (
            {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[note[0]]
            + (int(note[-1]) + 1) * 12
            + int("#" in note)
        )
        freq = 440 * 2 ** ((n - 69) / 12)
        phase = t * freq * 2 * np.pi
        wave = np.zeros_like(t)
        for partial, volume, tau in [
            (1, 1, 0.56),
            (1.002, 0.19, 0.88),
            (2.002, 0.29, 0.33),
            (3.007, 0.09, 0.22),
            (4.23, 0.064, 0.077),
            (6.13, 0.046, 0.04),
        ]:
            wave += volume * np.sin(partial * phase) * np.exp(-t / tau)
        wave *= (1 - np.exp(-t / 0.004)) * amp
        pan = (n - 63) / 64
        stereo = wave[:, None] * np.array([0.76 - pan, 0.76 + pan])
        start = round((when * BEAT + 0.08) * RATE)
        limit = min(len(t), len(song) - start)
        song[start : start + limit] += stereo[:limit]
    for i, delay in enumerate([0.045, 0.102, 0.205, 0.322, 0.43, 0.577, 0.756, 0.894]):
        offset = int(delay * RATE)
        song[offset:] += song[:-offset, ::-1] * 0.099 * 0.83**i
    song[-RATE:] *= np.linspace(1, 0, RATE)[:, None]
    return (song / np.max(np.abs(song)) * 20200).astype("<i2")


if __name__ == "__main__":
    encoder = lameenc.Encoder()
    encoder.set_bit_rate(128)
    encoder.set_in_sample_rate(RATE)
    encoder.set_channels(2)
    encoder.set_quality(2)
    data = encoder.encode(music().tobytes()) + encoder.flush()
    (Path(__file__).resolve().parents[1] / "docs/assets/music-box.mp3").write_bytes(data)
