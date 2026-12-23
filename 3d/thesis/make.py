"""Thesis loop: a ball runs a program's steps, stops at a link that points the wrong way, the link is turned right,
and the ball passes two checks.  blender -b --factory-startup -P 3d/thesis/make.py -- OUT_DIR W H SAMPLES FRAMES [list]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from studio import *

run = begin()
PALE = 'a9dfe9'; road = paint('road', SKY)
P = Path([(-.72, -.66, 0), (.72, -.66, 0), (.72, .1, 0), (.12, .1, 0), (.12, .7, 0), (-.72, .7, 0)], .26, closed=True)
band([(q.x, q.y) for q in P.points], .13, road, closed=True)
L, R = P.length, .235


def near(x, y):
    return min((i / 2000 * L for i in range(2000)), key=lambda s: (P.at(s) - Vector((x, y, 0))).length)


FAULT = near(.0, -.66)
turn = empty('turn'); turn.location = (0, -.66, 0); fault = paint('fault', HOT); disc(R, .016, (0, 0, TOP), paint('table', INK, .4), .005, turn); box((2 * R - .02, .13, .006), (0, 0, TOP + .0135), fault, .002, turn)
steps = []
for x, y in ((.72, -.28), (.42, .1), (.12, .42), (-.34, .7), (-.72, .3), (-.72, -.26)):
    m = paint('step', PALE); s = near(x, y); q = P.at(s); steps.append((s, m, disc(.115, .019, (q.x, q.y, TOP), m, .006)))
gates = []
for x, y in ((-.36 + .24, .7), (-.72, .02)):   # the two checks: arches over the track
    s = near(x, y); q = P.at(s); d = P.at(s + .01) - P.at(s - .01); m = paint('gate', INK); g = empty('gate'); g.location = (q.x, q.y, TOP); g.rotation_euler = (0, 0, math.atan2(d.y, d.x))
    for side in (-1, 1): box((.06, .05, .3), (0, side * .15, 0), m, .012, g)
    box((.06, .35, .055), (0, 0, .29), m, .014, g); gates.append((s, m))
runner = ball(.066, paint('ball', GOLD, .2))

# speed over the loop: steady, stop at the fault, wait, go on. Distance is its sum, scaled to exactly one lap.
N = 4000
speed = [1 - span(i / N, .13, .25) + span(i / N, .45, .57) for i in range(N)]; far = [0]
for v in speed: far.append(far[-1] + v)
HALT = far[int(.25 * N)] / far[-1] * L; BEGIN = FAULT - R - .075 - HALT


def pose(t):
    i = t * N; k = int(i); gone = (far[k] + (far[min(N, k + 1)] - far[k]) * (i - k)) / far[-1] * L
    q = P.at(BEGIN + gone); right = span(t, .27, .43) - span(t, .80, .96); up = math.sin(math.pi * span(t, .27, .43)) + math.sin(math.pi * span(t, .80, .96))
    turn.rotation_euler = (0, 0, math.radians(90) * (1 - right)); turn.location.z = .09 * up; tint(fault, HOT, SKY, right)
    on = P.at(BEGIN + gone); lifted = .008 * ease((R + .07 - (on - Vector((0, -.66, 0))).length) / .14)
    here = (BEGIN + gone) % L
    for s, m, o in steps:
        d = (here - s) % L; k = ease(1 - ((L - d) if d > L / 2 else 0) / .12) if d > L / 2 else 1 - ease(d / .75)
        tint(m, PALE, GOLD, k); o.location.z = TOP - .005 * k
        near_step = min(d, L - d); lifted = max(lifted, .008 * ease((.185 - near_step) / .14))
    for s, m in gates: d = (here - s) % L; tint(m, INK, GOLD, ease(d / .06) * (1 - ease((d - .9) / .5)) if d < L - .01 else 0, .35)
    runner.location = (q.x, q.y, TOP + .078 + lifted)


run(pose)
