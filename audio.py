import math
import random
import threading
from array import array

import pygame

A4 = 440.0
NOTE = {"A2": -24, "C3": -21, "E3": -17, "F3": -16, "G3": -14, "A3": -12, "B3": -10, "C4": -9,
        "D4": -7, "E4": -5, "F4": -4, "G4": -2, "A4": 0, "B4": 2, "C5": 3, "E5": 7, "B5": 14}


def freq(name):
    return A4 * 2 ** (NOTE[name] / 12)


class Synth:
    """Builds mono sample lists (floats -1..1) at a given sample rate."""

    def __init__(self, rate, seed=7):
        self.rate = rate
        self.rng = random.Random(seed)
        self._piano = {}

    def silence(self, seconds):
        return [0.0] * int(self.rate * seconds)

    def noise(self, seconds, decay, lowpass=0.0):
        """Random noise with an exponential fade; lowpass 0..0.99 softens it."""
        n = int(self.rate * seconds)
        out, last = [], 0.0
        for i in range(n):
            v = self.rng.uniform(-1, 1)
            last = last * lowpass + v * (1 - lowpass)
            out.append(last * math.exp(-decay * i / self.rate))
        return out

    def tone(self, hz, seconds, decay, harmonics=(1.0,), attack=0.005):
        n = int(self.rate * seconds)
        step = 2 * math.pi * hz / self.rate
        out = []
        for i in range(n):
            env = min(1.0, i / (attack * self.rate)) * math.exp(-decay * i / self.rate)
            out.append(env * sum(a * math.sin(step * i * (k + 1)) for k, a in enumerate(harmonics)))
        return out

    def piano(self, name, seconds=3.0):
        """A soft piano-like note (cached, music reuses the same pitches)."""
        if name not in self._piano:
            self._piano[name] = self.tone(freq(name), seconds, 1.6, (0.6, 0.25, 0.12, 0.05), attack=0.004)
        return self._piano[name]

    @staticmethod
    def add(dest, src, start, gain):
        for i, v in enumerate(src[: max(0, len(dest) - start)]):
            dest[start + i] += v * gain
        return dest


def build_sounds(rate):
    """Return {name: list of float samples}."""
    syn = Synth(rate)
    sounds = {}
    for k in range(4):                                     # typewriter ticks
        hit = syn.noise(0.03, 260, lowpass=0.2 + 0.1 * k)
        sounds[f"tick{k}"] = [v * 0.5 for v in hit]
    thump = syn.tone(170, 0.08, 45, (1.0, 0.3))
    sounds["click"] = [v * 0.5 for v in Synth.add(thump, syn.noise(0.02, 300, 0.5), 0, 0.3)]
    sounds["page"] = [v * 0.5 for v in syn.noise(0.35, 9, lowpass=0.85)]
    bell = syn.silence(1.8)
    Synth.add(bell, syn.tone(freq("E5"), 1.6, 3.0, (0.5, 0.15, 0.08)), 0, 0.6)
    Synth.add(bell, syn.tone(freq("B5"), 1.4, 3.2, (0.5, 0.15, 0.08)), int(rate * 0.14), 0.5)
    sounds["clue"] = bell
    sting = syn.silence(2.6)
    for i, n in enumerate(["A2", "C3", "E3", "F4"]):
        Synth.add(sting, syn.piano(n), int(rate * 0.02 * i), 0.38)
    sounds["sting"] = sting
    sounds["wrong"] = [v * 0.6 for v in syn.tone(98, 0.3, 12, (1.0, 0.5, 0.2))]
    rumble = syn.noise(4.0, 0.9, lowpass=0.985)
    sounds["thunder"] = [v * 9.0 * min(1.0, i / (rate * 0.4)) for i, v in enumerate(rumble)]
    sounds["rain"] = _rain(syn, 8.0)
    sounds["music"] = _music(syn)
    return sounds


def _rain(syn, seconds):
    """Soft rain loop: filtered noise plus random drops, ends cross-faded."""
    base = [v * 0.35 for v in syn.noise(seconds, 0, lowpass=0.6)]
    for _ in range(int(seconds * 40)):
        drop = syn.noise(0.02, 200, 0.3)
        Synth.add(base, drop, syn.rng.randrange(len(base)), 0.25)
    fade = int(syn.rate * 0.5)
    for i in range(fade):                                  # loop seam
        k = i / fade
        base[i] = base[i] * k + base[len(base) - fade + i] * (1 - k)
    return base[: len(base) - fade]


def _music(syn):
    """A slow minor-key piano figure over low bass notes (about 24 s, loops)."""
    beat = 0.75
    bars = [("A2", ["A3", "C4", "E4", "C4"]), ("F3", ["A3", "C4", "F4", "C4"]),
            ("C3", ["G3", "C4", "E4", "G4"]), ("E3", ["G3", "B3", "E4", "B3"])]
    melody = [("E5", 2), ("C5", 6), ("B4", 10), ("A4", 13), ("G4", 18), ("A4", 22)]
    out = syn.silence(beat * 4 * len(bars) * 2 + 1)
    for rep in range(2):
        for b, (bass, arp) in enumerate(bars):
            t0 = (rep * len(bars) + b) * 4 * beat
            Synth.add(out, syn.piano(bass), int(syn.rate * t0), 0.5)
            for j, n in enumerate(arp):
                Synth.add(out, syn.piano(n), int(syn.rate * (t0 + j * beat)), 0.22)
    for n, beat_no in melody:
        Synth.add(out, syn.piano(n), int(syn.rate * (beat_no * beat * 1.0 + 12 * beat)), 0.3)
    return out[: int(syn.rate * beat * 4 * len(bars) * 2)]


class Audio:
    """Plays the generated sounds. Built in a background thread so the window opens at once."""

    def __init__(self):
        self.enabled = True
        self.sounds = {}
        self.ready = False
        self.rng = random.Random()
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(22050, -16, 2, 512)
            self.rate, _, self.channels = pygame.mixer.get_init()
        except pygame.error:
            return                                         # no sound device
        threading.Thread(target=self._build, daemon=True).start()

    def _build(self):
        try:
            for name, samples in build_sounds(self.rate).items():
                self.sounds[name] = self._to_sound(samples)
            self.ready = True
            self.start_ambience()
        except Exception:                                  # sound is a bonus, never crash
            self.sounds = {}

    def _to_sound(self, samples):
        data = array("h")
        for v in samples:
            s = int(max(-1.0, min(1.0, v)) * 30000)
            data.extend([s] * self.channels)
        return pygame.mixer.Sound(buffer=data.tobytes())

    def start_ambience(self, music=True):
        if self.ready and self.enabled:
            pygame.mixer.stop()
            self.sounds["rain"].play(loops=-1).set_volume(0.25)
            if music:
                self.sounds["music"].play(loops=-1).set_volume(0.35)

    def stop_music(self):
        """Fade out the piano (used for the ending); the rain keeps going."""
        if self.ready:
            self.sounds["music"].fadeout(2500)

    def play(self, name, volume=1.0):
        if self.ready and self.enabled and name in self.sounds:
            channel = self.sounds[name].play()
            if channel:
                channel.set_volume(volume)

    def tick(self):
        self.play(f"tick{self.rng.randrange(4)}", 0.35)

    def toggle(self):
        """M key: all sound on or off."""
        self.enabled = not self.enabled
        if not self.ready:
            return
        if self.enabled:
            self.start_ambience()
        else:
            pygame.mixer.stop()
