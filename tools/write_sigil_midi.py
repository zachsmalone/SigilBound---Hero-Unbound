"""Original GBA tracks for the prologue. mid2agb turns these into m4a.

Voice 1 is the petalburg piano split. Voice 24 is a pulse wave in that
same voicegroup, so the songs use the engine's Ruby/Sapphire instruments.
"""

import struct
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "engine/sound/songs/midi"
PPQ = 24


def vlq(n):
    parts = [n & 0x7F]
    n >>= 7
    while n:
        parts.append((n & 0x7F) | 0x80)
        n >>= 7
    return bytes(reversed(parts))


def meta_text(delta, text):
    raw = text.encode()
    return vlq(delta) + bytes([0xFF, 0x01, len(raw)]) + raw


def tempo(bpm):
    us = int(60_000_000 / bpm)
    return vlq(0) + bytes([0xFF, 0x51, 0x03, (us >> 16) & 0xFF, (us >> 8) & 0xFF, us & 0xFF])


def program(ch, voice):
    return vlq(0) + bytes([0xC0 | ch, voice])


def note(delta, ch, pitch, vel, dur):
    on = vlq(delta) + bytes([0x90 | ch, pitch, vel])
    off = vlq(dur) + bytes([0x80 | ch, pitch, 0])
    return on + off


def rest(ticks):
    # A zero-velocity note is unnecessary. mid2agb uses waits between events.
    return b""


def end():
    return vlq(0) + bytes([0xFF, 0x2F, 0x00])


def track(blob):
    return b"MTrk" + struct.pack(">I", len(blob)) + blob


def midi(tracks):
    head = b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), PPQ)
    return head + b"".join(track(t) for t in tracks)


def melody(bpm, voice, phrases, loop=True):
    """phrases: list of (pitch, duration_ticks, velocity). pitch 0 is a rest."""
    ev = tempo(bpm) + program(0, voice)
    if loop:
        ev += meta_text(0, "[")
    first = True
    for pitch, dur, vel in phrases:
        ev += note(0, 0, pitch, vel, dur)
        first = False
    if loop:
        ev += meta_text(0, "]")
    ev += end()
    return midi([ev])


def write(name, blob):
    path = OUT / name
    path.write_bytes(blob)
    print(path.name, len(blob))


# Title: a short hopeful phrase in D, looping.
D, F, A, B = 62, 65, 69, 71
write("mus_sigil_title.mid", melody(104, 1, [
    (D + 12, 24, 90), (F + 12, 12, 80), (A + 12, 12, 80),
    (D + 24, 24, 96), (A + 12, 24, 70),
    (B + 12, 12, 84), (A + 12, 12, 80), (F + 12, 24, 76),
    (D + 12, 48, 88),
]))

# Hall: slow A minor, low and high.
E, G, C = 64, 67, 72
write("mus_sigil_hall.mid", melody(72, 1, [
    (A, 48, 80), (C + 12, 24, 70), (E + 12, 24, 74),
    (A + 12, 48, 86), (G + 12, 24, 70), (E + 12, 24, 66),
    (D + 12, 36, 72), (C + 12, 12, 64), (A, 48, 78),
]))

# Town: bouncy G major, the starter-town pace.
G = 67
write("mus_sigil_town.mid", melody(126, 1, [
    (G, 12, 90), (B, 12, 80), (D + 12, 12, 84), (G + 12, 12, 96),
    (D + 12, 12, 70), (B, 12, 70), (G, 24, 80),
    (A, 12, 84), (C + 12, 12, 80), (E + 12, 12, 84), (A + 12, 12, 90),
    (E + 12, 12, 66), (C + 12, 12, 66), (G, 24, 86),
]))

# Street: the same palette, slower and minor, for the rain.
write("mus_sigil_street.mid", melody(84, 24, [
    (A, 24, 70), (C + 12, 24, 64), (E + 12, 24, 68), (G + 12, 24, 60),
    (A + 12, 36, 76), (G + 12, 12, 60), (E + 12, 24, 64), (D + 12, 24, 58),
    (C + 12, 48, 70),
]))


def sting(notes):
    ev = tempo(96) + program(0, 1)
    for i, (pitch, dur, vel) in enumerate(notes):
        ev += note(0, 0, pitch, vel, dur)
    ev += end()
    return midi([ev])


write("se_sigil_orb.mid", sting([
    (G + 24, 8, 100), (E + 24, 8, 90), (C + 24, 8, 80), (G + 12, 18, 110),
]))
write("se_sigil_sage.mid", sting([
    (C + 24, 10, 70), (E + 24, 10, 80), (G + 24, 10, 90), (C + 36, 24, 100),
]))
write("se_sigil_zero.mid", sting([
    (C + 12, 6, 100), (C + 12, 6, 80), (G, 20, 110),
]))
