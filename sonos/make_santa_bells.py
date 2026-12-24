#!/usr/bin/env python3
"""
Create santa_bells.wav: sleigh bells that trot closer, give a big happy shake as if
Santa has landed, then trot away again. Played on Christmas Eve at 11pm.

The sound is made from scratch with code, so there are no copyright worries.
You only need to run this again if you want to change how the bells sound.
"""

import math
import os
import random
import struct
import wave

RATE = 44100    # samples per second (higher than the other sounds, to keep the sparkle)
SECONDS = 22.0
TROT = 0.27     # seconds between jingles

# How many jingles in each part. For longer or shorter bells, change these and SECONDS.
CLOSER = 32
BIG_SHAKE = 36
AWAY = 32

random.seed(24)  # same "random" jingles every time, so the file doesn't change
samples = [0.0] * int(RATE * SECONDS)

# A strap of 8 tiny, tinkly bells, each slightly different. (Higher pitch = smaller bell.) A bell rings at several pitches
# at once; these are the multiples of its main pitch, and how loud and long each one is.
BELLS = [random.uniform(4200, 6400) for _ in range(8)]
OVERTONES = [(1.0, 1.0, 0.13), (1.52, 0.4, 0.08), (2.27, 0.2, 0.05)]


def ring(start_time, pitch, loudness):
    """Add one little bell being struck."""
    start = int(start_time * RATE)
    for multiple, level, fade in OVERTONES:
        step = 2 * math.pi * pitch * multiple / RATE
        for i in range(min(int(fade * 5 * RATE), len(samples) - start)):
            samples[start + i] += math.sin(step * i) * loudness * level * math.exp(-i / (fade * RATE))


def jingle(start_time, loudness):
    """Shake the strap once: every bell rings, a tiny moment apart."""
    for pitch in BELLS:
        ring(start_time + random.uniform(0, 0.035), pitch, loudness * random.uniform(0.4, 1.0))


# Trotting closer, strong-weak-strong-weak, getting louder.
t = 0.05
for k in range(CLOSER):
    jingle(t, (0.12 + 0.6 * k / (CLOSER - 1)) * (1.0 if k % 2 == 0 else 0.55))
    t += TROT

# The big shake: fast jingles.
for k in range(BIG_SHAKE):
    jingle(t, 0.9 if k % 2 == 0 else 0.7)
    t += 0.09

# Trotting away, fading out.
for k in range(AWAY):
    jingle(t, 0.65 * (1 - k / AWAY) ** 1.3 * (1.0 if k % 2 == 0 else 0.55))
    t += TROT

peak = max(abs(s) for s in samples)
out_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "santa_bells.wav")
with wave.open(out_file, "wb") as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(RATE)
    f.writeframes(b"".join(struct.pack("<h", int(s / peak * 0.9 * 32767)) for s in samples))
print(f"Saved {out_file}")
