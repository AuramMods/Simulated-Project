#!/usr/bin/env python3
"""Synthesize the 1.20.1 bundle's audio. Requires NumPy and SoundFile."""

import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np
import soundfile


ROOT = Path(__file__).resolve().parents[1]
RATE = 24000
TAU = 2 * np.pi

# Duration, resonance, noise color, and transient noise level for each cue.
CUES = {
    "foulbeast": (0.42, 94, 650, 0.65),
    "dock": (0.20, 124, 2200, 0.44),
    "retract": (0.42, 156, 1500, 0.56),
    "ding": (0.35, 1108, 3200, 0.04),
    "tap": (0.07, 520, 2900, 0.24),
    "untap": (0.08, 310, 2400, 0.32),
    "assemble": (0.52, 192, 2000, 0.36),
    "disassemble": (0.58, 154, 1800, 0.47),
    "fail": (0.24, 125, 950, 0.70),
    "shift": (0.16, 260, 3000, 0.55),
    "tick": (0.08, 840, 3600, 0.52),
    "break": (0.22, 228, 2400, 0.72),
    "place": (0.18, 140, 1150, 0.68),
    "puff": (0.32, 83, 850, 0.82),
    "rope_stretch": (0.31, 118, 420, 0.59),
    "check": (0.21, 830, 2900, 0.16),
    "erase": (0.24, 630, 4200, 0.70),
    "extinguish": (0.50, 145, 1500, 0.72),
    "ignite": (0.33, 320, 1600, 0.35),
    "lock": (0.21, 414, 2200, 0.30),
    "fwoomp": (0.35, 125, 950, 0.80),
    "crystallize": (0.55, 1260, 2800, 0.14),
    "empty": (0.47, 220, 800, 0.83),
    "fill": (0.45, 270, 1000, 0.78),
    "open": (0.48, 78, 1900, 0.90),
    "cloud_skipper_transform": (0.71, 622, 2300, 0.12),
}
LOOPS = {
    "ambient": (24, 180, 1.5, 0.50),
    "idle": (28, 380, 1.0, 0.55),
    "large_loop": (22, 680, 2.0, 0.48),
    "small_loop": (39, 1050, 2.5, 0.52),
    "burner_idle": (16, 610, 1.0, 0.77),
    "burner_heat": (33, 1190, 2.0, 0.80),
    "vent_idle": (10, 1350, 1.5, 0.92),
    "vent_heat": (18, 2500, 2.0, 0.96),
}
SONGS = {
    # Beats per minute, MIDI tonic, relative chord roots, duration in seconds.
    "cirrus": (68, 52, (0, 5, 7, 2), 144),
    "cloud_skipper": (96, 52, (0, 9, 5, 7), 225),
    "glide": (76, 48, (0, 4, 9, 5), 144),
    "mammatus": (58, 45, (0, 8, 3, 10), 144),
    "windstream": (84, 50, (0, 2, 7, 5), 144),
}


def noise(generator, length, lowpass):
    spectrum = np.fft.rfft(generator.normal(size=length))
    frequency = np.fft.rfftfreq(length, 1 / RATE)
    spectrum[0] = 0
    signal = np.fft.irfft(spectrum / (1 + (frequency / lowpass) ** 2), n=length)
    return signal / max(1e-8, np.max(np.abs(signal)))


def cue(name, generator):
    duration, frequency, cutoff, noise_level = CUES[name]
    t = np.arange(round(RATE * duration)) / RATE
    frequency *= generator.uniform(0.9, 1.09)
    decay = np.exp(-5.5 * t / duration)
    attack = np.minimum(1, t / 0.007)
    tail = np.clip((duration - t) / 0.024, 0, 1)
    resonance = np.sin(TAU * frequency * t * (1 - 0.14 * t / duration))
    resonance += 0.22 * np.sin(TAU * frequency * 2.22 * t)
    return 0.34 * attack * decay * tail * (
        (1 - noise_level) * resonance + noise_level * noise(generator, len(t), cutoff)
    )


def loop(name, generator):
    frequency, cutoff, pulse_rate, noise_level = LOOPS[name]
    t = np.arange(RATE * 2) / RATE
    fundamental = frequency + int(generator.integers(-2, 3))
    phase = generator.uniform(0, TAU)
    pulse = 0.78 + 0.22 * np.sin(TAU * pulse_rate * t + phase)
    motor = (np.sin(TAU * fundamental * t) + 0.39 * np.sin(TAU * 3 * fundamental * t)) / 1.39
    return 0.22 * pulse * ((1 - noise_level) * motor + noise_level * noise(generator, len(t), cutoff))


def score(name):
    bpm, tonic, progression, duration = SONGS[name]
    beat = 60 / bpm
    audio = np.zeros(round(RATE * duration), dtype=np.float32)
    minor = name in ("mammatus", "cirrus")
    melody = (0, 7, 2, 9, 4 if not minor else 3, 7, 12, 9)

    def note(start, length, midi, volume, soft=False):
        first = round(start * RATE)
        count = min(round(length * RATE), len(audio) - first)
        if count <= 0:
            return
        t = np.arange(count) / RATE
        phase = TAU * 440 * 2 ** ((midi - 69) / 12) * t
        attack = 0.22 if soft else 0.014
        envelope = np.minimum(1, t / attack) * np.clip((length - t) / 0.4, 0, 1)
        envelope *= np.exp(-t / (length * (0.8 if soft else 0.44)))
        tone = np.sin(phase) + 0.19 * np.sin(2 * phase) + 0.08 * np.sin(3 * phase)
        audio[first:first + count] += volume * envelope * tone

    for measure in range(int(duration / (4 * beat)) + 1):
        start = measure * beat * 4
        root = tonic + progression[measure % 4]
        chord_third = 3 if minor and measure % 4 != 2 else 4
        for interval in (-12, 0, chord_third, 7):
            note(start, 4.6 * beat, root + interval, 0.045, soft=True)
        if measure % 8 not in (0, 7):
            for step in range(4):
                pitch = melody[(measure * 3 + step * 2) % len(melody)]
                note(start + beat * (step + 0.25), 1.45 * beat, root + 12 + pitch, 0.065)
        if name == "cloud_skipper":
            note(start + 2 * beat, 2.3 * beat, root - 7, 0.07, soft=True)

    fade = RATE * 3
    audio[:fade] *= np.linspace(0, 1, fade)
    audio[-fade:] *= np.linspace(1, 0, fade)
    return audio


def names(module):
    path = ROOT / f"{module}/common/src/generated/resources/assets/{module}/sounds.json"
    result = set()
    for definition in json.loads(path.read_text()).values():
        for entry in definition.get("sounds", []):
            if isinstance(entry, dict) and entry.get("type") == "event":
                continue
            name = entry if isinstance(entry, str) else entry["name"]
            namespace, path = name.split(":", 1)
            if namespace == module:
                result.add(path)
    return sorted(result)


def write_sound(module, path):
    kind = re.sub(r"_\d+$", "", Path(path).name)
    seed = int.from_bytes(hashlib.blake2b(path.encode(), digest_size=8).digest(), "big")
    generator = np.random.default_rng(seed)
    if path.startswith("music/"):
        signal = score(kind)
    elif kind in LOOPS:
        signal = loop(kind, generator)
    else:
        signal = cue(kind, generator)
    destination = ROOT / f"{module}/forge/src/main/resources/assets/{module}/sounds/{path}.ogg"
    destination.parent.mkdir(parents=True, exist_ok=True)
    with soundfile.SoundFile(destination, "w", RATE, 1, format="OGG", subtype="VORBIS") as audio:
        for start in range(0, len(signal), RATE):
            audio.write(signal[start:start + RATE])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--module", choices=("simulated", "aeronautics"))
    module = parser.parse_args().module
    modules = (module,) if module else ("simulated", "aeronautics")
    for module in modules:
        for path in names(module):
            write_sound(module, path)


if __name__ == "__main__":
    main()
