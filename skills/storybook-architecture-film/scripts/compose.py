#!/usr/bin/env python3
"""Peony Waltz / 牡丹小夜曲, an original 30-second score for a miniature castle.

Run with Python 3.9+ and NumPy 1.22+ (python3 -m pip install numpy).
All tones and the room response are synthesized locally. No samples are needed.
The score is in D major, in 6/8. One eighth note is one step. One bar lasts
two seconds. The final harp sweep leads into bar 13 at 24 seconds, and the
last chord at 28 seconds leaves room for the decay.
"""

from __future__ import annotations

import argparse
import wave
from pathlib import Path

try:
    import numpy as np
    from numpy import clip, cos, exp, pi, sin, sqrt
except ModuleNotFoundError as exc:
    if exc.name != "numpy":
        raise
    np = None

SAMPLE_RATE = 48_000
DURATION = 30
FRAMES = SAMPLE_RATE * DURATION

# Step, bass, string voicing, harp notes, duration in steps, intensity.
CHORDS = [
    (0, "D2", "A2 D3 F#3 A3 E4", "D3 A3 D4 F#4 A4 F#4", 6, 0.80),
    (6, "C#2", "A2 E3 A3 C#4 E4", "C#3 E3 A3 E4 C#4 A3", 6, 0.75),
    (12, "B1", "F#2 B2 D3 A3 F#4", "B2 F#3 B3 D4 F#4 D4", 6, 0.90),
    (18, "G1", "G2 D3 G3 B3 D4", "G2 D3 B3", 3, 0.86),
    (21, "A1", "A2 E3 A3 C#4 E4", "A2 E3 C#4", 3, 0.76),
    (24, "F#2", "A2 D3 F#3 A3 D4", "F#3 A3 D4 F#4 D4 A3", 6, 0.60),
    (30, "G2", "D3 G3 B3 D4 F#4", "G3 B3 D4 A4 F#4 D4", 6, 0.63),
    (36, "E2", "B2 E3 G3 B3 D4", "E3 B3 D4", 3, 0.68),
    (39, "A1", "A2 E3 G3 C#4 E4", "A2 E3 C#4", 3, 0.74),
    (42, "B1", "F#2 B2 D3 F#3 D4", "B2 F#3 D4 F#4 A4 D5", 6, 0.88),
    (48, "G1", "G2 B2 D3 B3 F#4", "G2 D3 B3 D4 G4 B4", 6, 0.93),
    (54, "E2", "B2 E3 G3 B3 D4", "E3 B3 D4 G4 B4 D5", 6, 1.06),
    (60, "A1", "A2 E3 A3 D4 E4", "A2 E3 A3", 3, 0.87),
    (63, "A1", "A2 E3 G3 C#4 E4", "A2 E3 C#4", 3, 0.77),
    (66, "Bb1", "G2 D3 G3 Bb3 E4", "Bb2 D3 G3", 3, 0.89),
    (69, "A1", "E2 A2 G3 C#4 E4", "A2 E3 C#4", 3, 0.93),
    (72, "D2", "A2 D3 A3 D4 F#4", "D3 A3 D4 F#4 A4 D5", 6, 1.18),
    (78, "G1", "G2 D3 G3 B3 F#4", "G2 D3 B3", 3, 1.04),
    (81, "A1", "A2 E3 G3 C#4 E4", "A2 E3 C#4", 3, 0.916),
    (84, "D2", "A2 D3 F#3 A3 E4", "D3 A3 D4 F#4 A4 D5", 6, 1.026),
]

# Main theme in the celesta. Steps of .5 are sixteenths.
THEME = [
    [(0, "A4", 0.791), (1, "D5", 0.803), (2, "F#5", 0.857), (3, "A5", 1.08), (5, "F#5", 0.69)],
    [
        (0, "E5", 0.975),
        (1.5, "D5", 0.66),
        (2, "C#5", 0.76),
        (3, "E5", 0.88),
        (4.5, "A4", 0.58),
        (5, "C#5", 0.70),
    ],
    [
        (0, "D5", 0.893),
        (1, "F#5", 0.789),
        (2, "A5", 0.841),
        (3, "D6", 0.913),
        (4.5, "C#6", 0.62),
        (5, "B5", 0.713),
    ],
    [
        (0, "G5", 0.913),
        (1.5, "F#5", 0.636),
        (2, "E5", 0.624),
        (3, "E5", 0.831),
        (4, "C#5", 0.663),
        (5, "A4", 0.628),
    ],
    [(0, "F#5", 0.811), (2, "D5", 0.663), (3, "A4", 0.667), (4, "B4", 0.548), (5, "C#5", 0.611)],
    [
        (0, "D5", 0.77),
        (1, "G5", 0.66),
        (2, "B5", 0.781),
        (3.5, "A5", 0.67),
        (4, "G5", 0.58),
        (5, "F#5", 0.53),
    ],
    [
        (0, "E5", 0.79),
        (1, "B4", 0.56),
        (2, "G4", 0.653),
        (3, "A4", 0.74),
        (4, "C#5", 0.67),
        (5, "E5", 0.763),
    ],
    [(0, "F#5", 0.953), (1.5, "A5", 0.631), (2, "B5", 0.79), (3, "D6", 0.945), (5, "B5", 0.743)],
    [
        (0, "G5", 0.977),
        (1, "D5", 0.682),
        (2, "B4", 0.811),
        (3, "B5", 0.902),
        (4.5, "A5", 0.704),
        (5, "G5", 0.76),
    ],
    [
        (0, "G5", 0.891),
        (1, "B5", 0.85),
        (2, "D6", 0.858),
        (3, "E6", 0.905),
        (4.5, "D6", 0.70),
        (5, "B5", 0.787),
    ],
    [(0, "A5", 0.985), (1.5, "F#5", 0.69), (2, "E5", 0.69), (3, "C#5", 0.84), (5, "A4", 0.66)],
    [
        (0, "Bb4", 0.852),
        (1, "D5", 0.74),
        (2, "G5", 0.898),
        (3, "E5", 0.842),
        (4, "A5", 0.732),
        (5, "C#6", 0.744),
    ],
    [
        (0, "D6", 1.148),
        (1.5, "C#6", 0.721),
        (2, "A5", 0.817),
        (3, "F#5", 1.073),
        (4, "A5", 0.791),
        (5, "D6", 0.883),
    ],
    [
        (0, "B5", 0.981),
        (1.5, "A5", 0.75),
        (2, "F#5", 0.826),
        (3, "E5", 0.97),
        (4, "G5", 0.73),
        (5, "C#5", 0.772),
    ],
    [(0, "D5", 1.005), (0.065, "D6", 0.901)],
]


def note(x):
    """Read a pitch name such as F#4 or Bb3, or pass through a MIDI number."""
    if not isinstance(x, str):
        return x
    return (
        12 * (1 + int(x[-1]))
        + {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[x[0]]
        + x.count("#")
        - x.count("b")
    )


def tvec(d):
    return np.arange(int(d * SAMPLE_RATE)) / SAMPLE_RATE


def ramp(x):
    return 0.5 - 0.5 * cos(pi * clip(x, 0, 1))


def tsec(b):
    """Give the players a small rhythmic lilt without moving bar downbeats."""
    return b / 3 + 0.010 * sin(b * 2 * pi / 3) + 0.004 * sin(b * 2 * pi / 6)


def conv(signal, ir):
    M = 2 ** int(np.ceil(np.log2(len(signal) + len(ir))))
    return np.fft.irfft(np.fft.rfft(signal, n=M) * np.fft.rfft(ir, n=M), n=M)[:FRAMES]


class Ensemble:
    """Render a stereo performance with independent players and a shared room."""

    def __init__(self, transpose: int = 0):
        self.transpose = transpose
        self.rng = np.random.default_rng(1703)
        self.mix = np.zeros((2, FRAMES))
        self.send = np.zeros_like(self.mix)

    def hz(self, n):
        return 440 * 2 ** ((note(n) + self.transpose - 69) / 12)

    def put(self, t, y, pan, wet):
        i = round(t * SAMPLE_RATE)
        j = max(0, -i)
        i = max(i, 0)
        f = min(len(y) - j, FRAMES - i)
        if f < 1:
            return
        p = clip(pan, -0.98, 0.98)
        for channel, a in enumerate((sqrt(0.5 - 0.5 * p), sqrt(0.5 + 0.5 * p))):
            u = y[j : j + f] * a
            self.mix[channel, i : i + f] += u
            self.send[channel, i : i + f] += u * wet

    def pluck(self, b, n, vel=0.65, style="harp", pan=None, stretch=1):
        n = note(n)
        freq = self.hz(n) * self.rng.uniform(0.9997, 1.0003)
        if pan is None:
            pan = self.rng.uniform(-0.11, 0.11) + (n - 67) * 0.014
        if style in ("box", "dust"):
            dust = style == "dust"
            tau = (0.362 if dust else 0.59) * (660 / freq) ** 0.35 * stretch
            env = [
                (1, 0.79, 1),
                (1.00172, 0.212, 0.847),
                (1.996, 0.193, 0.359),
                (3.044, 0.042, 0.214),
                (3.961, 0.065, 0.258),
                (5.73, 0.034, 0.202),
                (7.83, 0.016, 0.19),
            ]
            if dust:
                env = [
                    (1, 0.872, 1),
                    (1.0027, 0.172, 0.83),
                    (2.748, 0.177, 0.627),
                    (5.41, 0.067, 0.31),
                ]
            attack = 0.0033
            level = (0.092 if dust else 0.165) * (735 / freq) ** 0.275
            wet = 0.69 if dust else 0.52
            click = 0.042 if dust else 0.049
        else:
            pizz = style == "pizz"
            tau = (0.174 if pizz else 0.415) * (267 / freq) ** 0.26 * stretch
            pos = self.rng.uniform(0.171, 0.26)
            env = [
                (
                    k * sqrt(1 + 0.00011 * k * k),
                    sin(k * pi * pos) / sin(pi * pos) * (1 / k) ** 1.58,
                    1 / (1 + 0.22 * (k - 1)),
                )
                for k in range(1, 14)
            ]
            attack = 0.0062 if pizz else 0.0039
            level = (0.193 if pizz else 0.096) * (256 / freq) ** 0.138
            wet = 0.255 if pizz else 0.432
            click = 0.085 if pizz else 0.045
        t = tvec(max(0.3, 6.2 * tau))
        y = np.zeros(len(t))
        for ratio, amp, d in env:
            f = freq * ratio
            if f > 12600:
                continue
            dur = 5.7 * tau * d
            tt = t[: int(SAMPLE_RATE * dur)]
            bend = 0.002 * freq * 0.011 * (1 - exp(-tt / 0.011))
            y[: len(tt)] += (
                amp
                * min(1, (3200 / f) ** 1.17)
                * sin(2 * pi * (f * tt + bend))
                * exp(-tt / (tau * d))
                * ramp((dur - tt) / 0.025)
            )
        # The short felt impact and a little wooden resonance at the front.
        ts = t[: int(0.068 * SAMPLE_RATE)]
        kn = np.interp(ts, np.linspace(0, 0.068, 346), self.rng.normal(size=346))
        y[: len(ts)] += (
            click
            * (1.64 * kn + 0.93 * sin(ts * 2 * pi * self.rng.uniform(610, 830)))
            * exp(-ts / 0.009)
        )
        y *= vel * level * ramp(t / attack) * ramp((t[-1] - t) / 0.031)
        self.put(tsec(b) + self.rng.uniform(-0.006, 0.006), y, pan, wet)

    def sustain(self, b, n, length, amp, pan, wind=False, solo=False):
        # Independent bowed-string players, with different resonances, pitch and bow changes.
        f = self.hz(n)
        low = f < 150
        hold = tsec(b + length) - tsec(b)
        release = 0.28 if wind else self.rng.uniform(0.37, 0.53)
        attack = 0.115 if wind else min(self.rng.uniform(0.27, 0.49), hold * 0.51)
        t = tvec(hold + release)
        voices = 1 if wind or solo else (3 if low else 5)
        for v in range(voices):
            ff = f * self.rng.uniform(0.9966 if not wind else 0.999, 1.0034 if not wind else 1.001)
            vibrato = self.rng.uniform(0.0016, 0.0041) if not wind else 0.0022
            o = self.rng.uniform(0, 2 * pi)
            bow = ramp(t / attack) * ramp((hold + release - t) / release)
            bow *= (
                0.855
                + 0.114 * sin(pi * t / hold)
                + 0.036 * sin(o + 2 * pi * t * self.rng.uniform(1.31, 2.77))
                + 0.043 * cos(o + 2 * pi * t * self.rng.uniform(0.36, 0.71))
            )
            drift = np.interp(
                t,
                np.linspace(0, t[-1], max(6, int(13 * t[-1]))),
                self.rng.normal(size=max(6, int(13 * t[-1]))),
            )
            rate = self.rng.uniform(4.69, 6.12)
            vf = (
                1
                + vibrato * sin(2 * pi * t * rate + 0.36 * sin(4 * t + o) + o) * ramp(t / 0.329)
                + drift * 0.00092
            )
            a = (ff / SAMPLE_RATE * np.cumsum(vf) + self.rng.uniform(0, 1)) % 1
            w = np.arange(2048) / 2048
            wt = np.zeros(len(w))
            partials = min(30, int(8000 / f))
            for k in range(1, partials + 1):
                if wind:
                    power = (
                        [1, 0.184, 0.069, 0.049, 0.025, 0.018, 0.007, 0.005][k - 1] if k <= 8 else 0
                    )
                else:
                    fq = k * ff
                    # Body and bridge resonances of viola, violin and cello.
                    power = (
                        1
                        / (k**1.21)
                        * (
                            0.85
                            + 0.27 * exp(-(((fq - 485) / 157) ** 2))
                            + 0.43 * exp(-(((fq - 1200) / 435) ** 2))
                            + 0.48 * exp(-(((fq - 2390) / 530) ** 2))
                        )
                        * self.rng.uniform(0.70, 1.22)
                    )
                    power *= 1 / (1 + (fq / 4300) ** 3)
                    if k == 1:
                        power *= 0.93
                wt += power * sin(w * 2 * pi * k + self.rng.uniform(0, 2 * pi))
            wt /= sqrt(np.mean(wt * wt) * 2)
            i = a * len(w)
            k = i.astype("int32")
            y = wt[k] + (wt[(k + 1) % len(w)] - wt[k]) * (i - k)
            if wind:
                y += 0.009 * np.interp(
                    t,
                    np.linspace(0, t[-1], int(6800 * t[-1])),
                    self.rng.normal(size=int(6800 * t[-1])),
                )
            y *= amp * bow / sqrt(voices)
            spread = 0 if voices == 1 else ((v / (voices - 1)) - 0.5) * (0.42 if low else 0.85)
            self.put(
                tsec(b) - min(attack * 0.296, b / 3 * 0.82) + self.rng.uniform(-0.037, 0.029),
                y,
                pan + spread,
                0.55 if wind else 0.69,
            )

    def flourish(self, b, duration, notes, amp, style="harp", pan=(-0.74, 0.62)):
        notes = notes.split()
        for i, n in enumerate(notes):
            f = i / (len(notes) - 1)
            self.pluck(
                b + duration * (f**1.12),
                n,
                amp * (0.68 + f * 0.48),
                style,
                pan[0] + (pan[1] - pan[0]) * f,
                0.734,
            )

    def glint(self, b, notes, vel, pan=0):
        for i, n in enumerate(notes.split()):
            self.pluck(b + i * 0.227, n, vel * (1 - 0.108 * i), "dust", pan + 0.134 * i, 1.014)

    def perform(self):
        """Play the accompaniment, celesta theme, wind replies and chimes."""
        for b, bass, stack, arp, length, v in CHORDS:
            for j, n in enumerate(stack.split()):
                ln = length if b != 84 else 2.13 + j * 0.19
                self.sustain(
                    b,
                    n,
                    ln,
                    v * [0.060, 0.056, 0.041, 0.043, 0.039][j],
                    [0.22, 0.29, -0.04, -0.35, -0.26][j],
                )
            self.sustain(b, bass, length if b != 84 else 2.5, 0.061 * v, 0.034)
            if b == 84:
                continue
            # Harp accompaniment and soft offbeat pizzicato
            for j, n in enumerate(arp.split()):
                if b in [0, 30, 48] and j == 5:
                    continue
                if b in [24, 36] and j == 1:
                    continue
                if b == 69:
                    continue
                self.pluck(
                    b + j,
                    n,
                    self.rng.uniform(0.899, 1.03) * [0.92, 0.611, 0.731, 0.799, 0.58, 0.501][j],
                    pan=-0.37 + self.rng.uniform(-0.112, 0.19),
                )
            if b not in (36, 39, 63, 66, 69):
                self.pluck(b, note(bass) + 12, v * 0.847, "pizz", 0.116)
                if length == 6:
                    self.pluck(b + 3, note(arp.split()[1]), v * 0.468, "pizz", 0.239)
                if b in (0, 6, 12, 18, 42, 48, 54, 72, 78):
                    for k in [1.5, 4.5][: length // 3]:
                        for i, p in enumerate(stack.split()[2:4]):
                            self.pluck(
                                b + k + 0.037 * i, p, 0.249 * v, "pizz", 0.312 + i * 0.135, 0.697
                            )

        for k, line in enumerate(THEME):
            for b, n, v in line:
                self.pluck(
                    k * 6 + b + 0.027,
                    n,
                    v,
                    "box",
                    self.rng.uniform(-0.09, 0.086) + 0.011 * (note(n) - 75),
                    1.19 if k == 14 else 1,
                )
                if k in (2, 7, 8, 9, 12, 13) and b in (0, 3):
                    self.pluck(k * 6 + b + 0.065, note(n) - 12, v * 0.344, "box", -0.196, 0.90)
        # Short woodwind answers and a more sustained singing line near the climax.
        for b, n, ln, v in [
            (2.91, "D5", 1.79, 0.043),
            (5.02, "C#5", 1.92, 0.039),
            (8.8, "A4", 2.81, 0.048),
            (12.06, "B4", 2.77, 0.046),
            (14.93, "F#5", 2.92, 0.048),
            (18, "D5", 2.74, 0.054),
            (21, "C#5", 2.28, 0.042),
            (25.31, "A4", 1.19, 0.053),
            (27.11, "F#4", 2.66, 0.052),
            (30.12, "G4", 2.813, 0.064),
            (33.01, "B4", 2.417, 0.058),
            (36.01, "G4", 1.73, 0.05),
            (38.03, "B4", 0.81, 0.053),
            (39, "C#5", 2.703, 0.062),
            (42, "D5", 3.5, 0.064),
            (45.88, "B4", 1.972, 0.057),
            (48.07, "G4", 2.63, 0.052),
            (51, "D5", 2.63, 0.063),
            (54, "E5", 2.61, 0.076),
            (56.92, "G5", 2.03, 0.067),
            (59.01, "E5", 0.79, 0.05),
            (60, "D5", 2.739, 0.052),
            (63, "C#5", 1.96, 0.053),
            (66, "G4", 2.51, 0.066),
            (69, "A4", 2.629, 0.067),
            (72, "F#5", 2.75, 0.070),
            (75, "D5", 1.889, 0.066),
            (77, "F#5", 1.061, 0.05),
            (78, "G5", 2.12, 0.063),
            (81, "E5", 2.34, 0.057),
            (84, "D5", 1.81, 0.062),
        ]:
            self.sustain(b, n, ln, v, 0.257, True)
        for b, n, d, v in [
            (42, "F#4", 2.8, 0.026),
            (45, "A4", 2.78, 0.029),
            (48, "B4", 3, 0.033),
            (51, "G4", 2.7, 0.03),
            (54, "B4", 3, 0.039),
            (57, "D5", 2.97, 0.041),
            (60, "A4", 5.32, 0.035),
            (66, "Bb4", 2.7, 0.042),
            (69, "A4", 2.8, 0.043),
            (72, "A4", 2.62, 0.053),
            (75, "F#4", 2.9, 0.043),
            (78, "B4", 2.77, 0.046),
            (81, "G4", 2.65, 0.042),
            (84, "F#4", 2.03, 0.042),
        ]:
            self.sustain(b, n, d, v, -0.43)
        # Picking out reflections on the water and the peony.
        self.glint(0.13, "D6 A6 F#6", 0.434, -0.49)
        self.glint(4.31, "E6 F#6 A6", 0.336, 0.37)
        self.glint(15.17, "D6 F#6 A6", 0.302, -0.51)
        self.glint(22.25, "C#6 E6 A6", 0.376, -0.52)
        self.glint(29.42, "A5 D6 F#6", 0.278, 0.25)
        self.glint(38.49, "B5 E6", 0.32, -0.33)
        self.glint(45.18, "F#6 A6 D7", 0.37, 0.28)
        self.glint(52.28, "D6 G6 B6", 0.303, -0.5)
        self.glint(57.02, "B6 E7", 0.40, 0.388)
        self.glint(70.26, "E6 A6 C#7", 0.37, -0.6)
        self.glint(72.12, "D6 F#6 A6 D7", 0.525, 0.047)
        self.glint(76.84, "A6 F#6 D6", 0.412, -0.42)
        self.glint(81.86, "C#6 E6 G6 A6", 0.333, 0.251)
        self.glint(84.2, "F#6 A6 D7", 0.421, -0.14)
        self.flourish(40.20, 1.58, "A3 C#4 E4 A4 C#5 E5 A5", 0.55)
        self.flourish(58.45, 1.386, "E4 G4 B4 D5 E5 G5", 0.464)
        self.flourish(69.05, 2.837, "A2 E3 G3 A3 C#4 E4 G4 A4 C#5 E5 G5 A5 C#6 E6 A6", 0.823)
        self.flourish(84.02, 0.561, "D3 A3 D4 F#4 A4 D5 E5 F#5 A5 D6", 0.54)
        self.pluck(84.01, "D3", 0.896, "pizz", 0.099, 1.537)

    def finish(self):
        """Add stereo reverb, equalize, shape the dynamics and dither to PCM16."""
        # Diffuse concert-hall reflections with a stereo tail.
        for i in range(2):
            source = self.send[i] * 0.84 + self.send[1 - i] * 0.316
            t = tvec(2.886)
            ir = np.zeros(len(t))
            for decay, smooth, v in [(2.76, 15, 0.47), (1.98, 5, 0.33), (1.12, 2, 0.21)]:
                q = self.rng.normal(size=t.size)
                win = np.hanning(smooth * 2 + 1)
                q = np.convolve(q, win, "same") / np.sum(win)
                q *= exp(-6.91 * t / decay) * ramp((t - 0.024) / 0.07)
                ir += q * v / sqrt(np.sum(q * q)) * sqrt(np.sum(win**2)) / np.sum(win)
            for at, a in [
                (17, 0.21),
                (27, 0.17),
                (33, 0.156),
                (46, 0.137),
                (51, 0.149),
                (63, 0.119),
                (74, 0.084),
                (107, 0.047),
            ]:
                ir[int(SAMPLE_RATE * 0.001 * (at + self.rng.uniform(-2, 2)))] += (
                    self.rng.choice([1, -1]) * a
                )
            self.mix[i] += conv(source, ir) * 1.19
        # Gentle LF roll-off, theatrical sound, smooth ceiling.
        for i in range(2):
            freq = np.fft.rfftfreq(FRAMES, 1 / SAMPLE_RATE)
            eq = 1 / (1 + (28 / np.maximum(freq, 0.01)) ** 6) / sqrt(1 + (freq / 11000) ** 6)
            eq *= 1 - 0.104 * exp(-((np.log2(np.maximum(freq, 1) / 1110) / 0.84) ** 2))
            eq *= 1 + 0.094 * exp(-((np.log2(np.maximum(freq, 1) / 2800) / 0.93) ** 2))
            self.mix[i] = np.fft.irfft(np.fft.rfft(self.mix[i]) * eq)
        self.mix *= ramp((DURATION - np.arange(FRAMES) / SAMPLE_RATE) / 0.61) * ramp(
            np.arange(FRAMES) / SAMPLE_RATE / 0.009
        )
        self.mix *= 0.149 / sqrt(np.mean(self.mix**2))
        # Let the intimate interior recede, leave room for the final ascent.
        t = np.arange(FRAMES) / SAMPLE_RATE
        self.mix *= (
            1
            - 0.134 * ramp((t - 7.21) / 1.25) * (1 - ramp((t - 12.82) / 1.40))
            - 0.075 * ramp((t - 19.52) / 0.48) * (1 - ramp((t - 22.01) / 1.57))
        )
        self.mix = 0.853 * np.tanh(self.mix / 0.91)
        self.mix += self.rng.uniform(-1 / 65536, 1 / 65536, self.mix.shape)

        return np.round(32767 * self.mix.T).astype("<i2").tobytes()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Synthesize Peony Waltz (30 seconds, stereo, 48 kHz, 16-bit PCM).",
        epilog="Requires Python 3.9+ and NumPy 1.22+. Install with python3 -m pip install numpy.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        required=True,
        metavar="FILE.wav",
        help="New WAV file. Parent directories will be created. Existing files are preserved.",
    )
    parser.add_argument(
        "--transpose",
        type=int,
        choices=range(-5, 6),
        default=0,
        metavar="SEMITONES",
        help="Shift every pitched instrument by -5 to 5 semitones (default 0, D major).",
    )
    args = parser.parse_args()
    path = args.out.expanduser()
    if path.suffix.lower() != ".wav":
        parser.error("--out must be a .wav file")
    if path.exists() or path.is_symlink():
        parser.error(f"{path} already exists. Choose a new --out path.")
    if np is None:
        parser.error("NumPy is required. Install it with python3 -m pip install numpy.")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        orchestra = Ensemble(args.transpose)
        orchestra.perform()
        pcm = orchestra.finish()
        # Exclusive creation protects against another writer appearing during synthesis.
        with path.open("xb") as stream, wave.open(stream, "wb") as output:
            output.setnchannels(2)
            output.setsampwidth(2)
            output.setframerate(SAMPLE_RATE)
            output.writeframes(pcm)
    except OSError as exc:
        parser.error(f"Cannot write {path}: {exc}")
    print(f"Wrote {path} ({DURATION} s, {SAMPLE_RATE} Hz, stereo PCM16).")


if __name__ == "__main__":
    main()
