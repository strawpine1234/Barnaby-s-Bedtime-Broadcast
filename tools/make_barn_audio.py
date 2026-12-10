"""Synthesize Tape 1's own sounds (Barnaby's Bowling Barn) into assets/audio, as barn_*.wav.
No samples are used. Run with Blender's Python, like make_audio.py, whose building blocks it uses:
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" tools/make_barn_audio.py
"""
import numpy as np

from make_audio import SR, band, drive, env, glide, modes, noise, put, room, save, secs, thud


def curve(points):
    """A line through (seconds, level) points, as long as its last one. (make_audio's is the length of a scare.)"""
    t = secs(points[-1][0])
    return np.interp(t, [p[0] for p in points], [p[1] for p in points])


def blank(s):
    return np.zeros(int(s * SR))


def tap(hard=1.0):
    """A hard beak on thick glass."""
    x = modes(.25, ((2350, .03, 1.0), (3900, .02, .6), (880, .05, .5)))
    return x + noise(.25, 1500, 9000) * env(.25, .001, .006) * .25 * hard


def crack():
    x = noise(.35, 2500, 14000) * env(.35, .001, .02) * .6
    for at in (.015, .03, .062, .1):
        put(x, noise(.05, 3000, 14000) * env(.05, .001, .008), at, .35)
    return x


def shards():
    r = np.random.default_rng(7)
    x = blank(1.5)
    put(x, noise(.5, 1200, 14000) * env(.5, .001, .09), 0, .7)
    for _ in range(70):
        f = r.uniform(2200, 8000)
        put(x, modes(.2, ((f, r.uniform(.01, .06), 1.0), (f * 1.53, .015, .5))), r.exponential(.18), r.uniform(.05, .3))
    return x


def knuckles():
    x = thud(95, .45, .9)
    put(x, modes(.2, ((210, .05, .6), (470, .03, .35), (900, .012, .2))), 0)
    return x


def gnaw():
    """Wet-free: dry teeth worrying at cable, in bursts."""
    r = np.random.default_rng(11)
    x = blank(2.6)
    for burst in (.0, .75, 1.55):
        for i in range(6):
            at = burst + i * .085 + r.uniform(0, .02)
            put(x, noise(.07, 250, 2600) * env(.07, .004, .018), at, r.uniform(.5, 1.0))
            put(x, modes(.07, ((r.uniform(380, 700), .012, .4),)), at)
    return x


def rattle():
    r = np.random.default_rng(13)
    x = blank(2.4)
    t = 0.0
    while t < 2.1:
        f = r.uniform(240, 340)
        put(x, modes(.25, ((f, .05, 1.0), (f * 2.7, .03, .6), (f * 5.4, .015, .4))), t, r.uniform(.5, 1.0))
        put(x, thud(80, .2, .7), t, .4)
        t += r.uniform(.07, .17)
    return x


def clang(f):
    x = thud(75, .7, .8)
    put(x, modes(.6, ((f, .12, .8), (f * 2.4, .07, .4), (f * 4.1, .04, .25))), 0)
    return x


def slam():
    """Half a tonne of steel door meeting its sill: the blow, the floor giving a boom, the slab ringing low,
    one short bounce and the frame shaking after it."""
    s = 2.0
    t = secs(s)
    x = blank(s)
    # The floor: a pitch that drops as the boom dies.
    boom = np.sin(glide((78, 52, 40, 34), s)) * np.exp(-t / .38) * np.minimum(t / .004, 1)
    put(x, boom, 0, 1.6)
    for at, g in ((0.0, 1.0), (.11, .42)):
        put(x, noise(.4, 40, 700) * env(.4, .001, .045), at, .75 * g)
        put(x, noise(.15, 900, 5000) * env(.15, .001, .012), at, .3 * g)
        put(x, modes(1.4, ((61, .5, 1.0), (97, .42, .9), (148, .33, .7), (233, .22, .5), (389, .13, .3), (640, .07, .18))), at, g)
    put(x, noise(1.1, 50, 260) * env(1.1, .02, .28), .05, .35)
    return room(drive(x, 2.2), 1.8, .35, 40, 1800)


def heavy(s, pitch, every, rising):
    """The drop door on the move: a deep rumble from its weight, the rails groaning, and big links knocking
    through the guides. Rising, it starts with a jolt and strains upward."""
    t = secs(s)
    ends = curve(((0, 0), (.1, 1), (s - .12, 1), (s, 0)))
    rumble = noise(s, 30, 170) * (1 + .35 * np.sin(2 * np.pi * (7 if rising else 11) * t))
    phase = glide((pitch[0], pitch[1]), s)[:len(t)]
    groan = sum(np.sin(k * phase) / k ** .7 for k in (1, 2, 3, 5)) * (1 + .25 * np.sin(2 * np.pi * 3.3 * t))
    grind = noise(s, 200, 1100)
    x = (rumble * .55 + groan * .3 + grind * .14) * ends
    for at in np.arange(.02, s - .2, every):
        put(x, modes(.3, ((84, .09, 1.0), (176, .07, .7), (410, .035, .45), (1150, .012, .2))), at, 1.5)
    if rising:
        put(x, thud(55, .5, .9), 0, 2.2)
    return room(drive(x, 1.8), .9, .3, 40, 1600)


def slide(s, f):
    """A slab running down its rails."""
    grind = noise(s, 120, 1800) * curve(((0, 0), (.08, .8), (s - .15, 1), (s, .2)))
    rumble = np.sin(glide((f, f * .8), s)) * .6
    ticks = blank(s)
    for at in np.arange(.05, s - .05, .11):
        put(ticks, modes(.05, ((1400, .008, 1.0),)), at, .5)
    return grind * .35 + rumble * curve(((0, 0), (.1, 1), (s - .1, 1), (s, 0))) + ticks * .3


def dog_whistle():
    """Mostly above hearing: what is left is a thin, breathy edge."""
    s = 1.1
    x = np.sin(glide((9800, 10400, 10300), s)) * .35 + noise(s, 7000, 12000) * .06
    return x * curve(((0, 0), (.06, 1), (.85, .9), (s, 0)))


def tune():
    """Barnaby whistles two falling notes and one that climbs back."""
    x = blank(1.7)
    for at, s, notes in ((0, .34, (1175, 1190, 1180)), (.42, .34, (988, 992, 985)), (.86, .6, (880, 900, 1050, 1060))):
        t = secs(s)
        wobble = 1 + .006 * np.sin(2 * np.pi * 5.5 * t)
        phase = glide(notes, s)[:len(t)] * wobble
        breath = noise(s, 700, 2600) * .035
        put(x, (np.sin(phase) + .06 * np.sin(2 * phase) + breath) * curve(((0, 0), (.04, 1), (s - .08, .85), (s, 0))), at)
    return room(x, 1.2, .4, 300, 5000)


def scare(base, metal, ring, seed, bite=None, leap=None, last=.82):
    """Right in your ear: the blow of it arriving, a voice box screaming itself apart, tearing metal, the crashes
    of it thrashing about, and one last hit. Driven hard, so there is no quiet moment in it."""
    s = 1.25
    r = np.random.default_rng(seed)
    t = secs(s)
    n = len(t)
    # The pitch leaps about every few hundredths of a second, like a tape being yanked.
    steps = np.repeat(r.uniform(.82, 1.3, int(s / .07) + 1), int(.07 * SR) + 1)[:n]
    bend = curve(((0, 1.1), (.12, 1.7), (.5, 1.35), (.9, 1.55), (s, 1.0))) * steps
    voice = 0.0
    for ratio in (1.0, 1.017, 1.49, 2.03):
        phase = 2 * np.pi * np.cumsum(base * ratio * bend * (1 + .07 * np.sin(2 * np.pi * 29 * t))) / SR
        voice = voice + sum(np.sin(k * phase) / k ** .75 for k in range(1, 14))
    voice = voice * (.65 + .35 * np.sign(np.sin(2 * np.pi * 43 * t)))
    voice = voice * .22 + band(voice, 900, 3400) * .5
    sweep = metal * curve(((0, .8), (.18, 1.45), (.7, 1.0), (s, 1.3))) * steps
    shriek = np.sin(2 * np.pi * np.cumsum(sweep) / SR + 7 * np.sin(2 * np.pi * np.cumsum(sweep * .731) / SR))
    x = voice + shriek * .75 + noise(s, 1200, 12000) * (.35 + .3 * np.abs(np.sin(2 * np.pi * 6.5 * t)))
    x *= curve(((0, 0), (.004, 1), (s - .03, 1), (s, 0)))
    if leap is not None: # Held back while she runs, all of it as she jumps.
        x *= curve(((0, .22), (leap - .12, .5), (leap, 1), (s, 1)))
        for i, at in enumerate((.01, .17, .34, .5, .67, .8)):
            gain = 1.4 + i * .5
            put(x, thud(62, .16, 1.0), at, 2.0 * gain)
            put(x, noise(.07, 150, 2500) * env(.07, .001, .015), at, gain)
    for at, gain in ((0.0, 1.0), (last, .9)) if leap is None else ((leap, 1.0),):
        put(x, thud(ring / 5, .8, 1.0), at, 5.0 * gain)
        put(x, noise(.3, 60, 9000) * env(.3, .001, .05), at, 2.0 * gain)
        put(x, modes(.6, ((ring, .2, 1.0), (ring * 2.76, .12, .7), (ring * 5.4, .07, .4))), at, 1.4 * gain)
    at = .4
    while leap is None and at < .5: # One crash as each lunge lands.
        put(x, noise(.12, 300, 7000) * env(.12, .001, .02), at, r.uniform(1.0, 1.8))
        f = r.uniform(.8, 1.6) * ring
        put(x, modes(.2, ((f, .05, 1.0), (f * 3.1, .03, .5))), at, .9)
        put(x, thud(70, .18, .9), at, 1.4)
        at += .44
    if bite is not None: # Jaws clamping shut: a hard clack and the weight behind it.
        put(x, noise(.09, 700, 9000) * env(.09, .001, .014), bite, 4.0)
        put(x, modes(.3, ((ring * 3.4, .05, 1.0), (ring * 7.1, .03, .6))), bite, 3.0)
        put(x, thud(55, .3, 1.0), bite, 4.0)
    x = drive(x, 6.0)
    return drive(x + band(x, 1800, 4500) * .8, 2.5) # The band the ear flinches at.


if __name__ == "__main__":
    save("barn_peck", room(tap(), .5, .2, 400, 6000), .6)
    cracked = tap(1.4)
    cracked = np.concatenate([cracked, blank(.2)])
    put(cracked, crack(), .01, .8)
    save("barn_peck_crack", room(cracked, .5, .2, 400, 9000), .75)
    save("barn_glass", room(shards(), .8, .25, 500, 9000), .9)
    save("barn_knock", room(knuckles(), 1.0, .3, 90, 2500), .85)
    save("barn_gnaw", room(gnaw(), 1.6, .6, 150, 2000), .55)
    save("barn_rattle", room(rattle(), .6, .25, 120, 4000), .8)
    save("barn_lid", room(clang(310), 1.0, .3, 100, 4000), .8)
    save("barn_slam", slam(), .95)
    save("barn_door", heavy(2.0, (58, 44), .17, False), .85)
    save("barn_door_up", heavy(1.5, (38, 61), .24, True), .8)
    save("barn_shutter", slide(1.0, 105), .5)
    save("barn_dog_whistle", dog_whistle(), .35)
    save("barn_whistle", tune(), .6)
    save("barn_scare_sally", scare(330, 1900, 300, 1, leap=.85), .99)
    save("barn_scare_ricky", scare(520, 2600, 460, 2, bite=.86, last=.86), .99)
    save("barn_scare_hank", scare(150, 1100, 190, 3, bite=.62), .99)
    save("barn_scare_barnaby", scare(210, 1400, 240, 4), .99)
