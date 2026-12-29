#!/usr/bin/env python3
"""
Makes the menu sounds from scratch: plain square waves, nothing sampled.

    python3 tools/build_sounds.py [output folder]     (default: sounds/)

Each sound is a list of steps: (start Hz, end Hz, seconds). A step whose two
frequencies differ slides between them. Change the numbers and run it again.

Python's standard library is enough. Keep sounds above about 60 ms and avoid very low
notes: shorter or lower ones are hard to hear on the PiStation's small speaker.
"""
import os, struct, sys, wave

RATE = 22050
VOLUME = 0.30           # of full scale; square waves are loud
DUTY = 0.25             # share of each cycle spent high; 0.25 is thinner than 0.5
ATTACK = 0.002          # seconds, avoids a click at the start
RELEASE = 0.012         # seconds, avoids a click at the end

SOUNDS = {
    "cursor": [(740, 740, 0.07)],
    "select": [(587, 587, 0.06), (880, 880, 0.11)],
    "back":   [(880, 880, 0.06), (587, 587, 0.11)],
    "save":   [(523, 523, 0.07), (698, 698, 0.07), (880, 880, 0.07), (1047, 1047, 0.17)],
    "delete": [(880, 294, 0.26), (294, 294, 0.08)],
    "denied": [(311, 311, 0.09), (0, 0, 0.04), (311, 311, 0.13)],
    "launch": [(440, 440, 0.07), (587, 587, 0.07), (740, 740, 0.07), (587, 1175, 0.20)],
}


def render(steps):
    total = sum(s[2] for s in steps)
    out, phase, t = [], 0.0, 0.0
    for f0, f1, secs in steps:
        n = int(secs * RATE)
        for i in range(n):
            f = f0 + (f1 - f0) * i / n
            phase = (phase + f / RATE) % 1.0
            v = 0.0 if f == 0 else (1.0 if phase < DUTY else -1.0)
            fade = 1.0 - 0.6 * t / total
            edge = min(1.0, t / ATTACK, max(0.0, total - t) / RELEASE)
            out.append(int(32767 * VOLUME * v * fade * edge))
            t += 1.0 / RATE
    return out


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "sounds")
    os.makedirs(out, exist_ok=True)
    for name, steps in SOUNDS.items():
        data = render(steps)
        with wave.open(os.path.join(out, name + ".wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(struct.pack("<%dh" % len(data), *data))
        print("%-7s %4d ms" % (name, 1000 * len(data) // RATE))


if __name__ == "__main__":
    main()
