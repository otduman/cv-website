"""Sentinel loop: signals run between services, one overheats, the agent (gold ring) checks each service on the way,
opens the bad one and it cools down.  blender -b --factory-startup -P 3d/sentinel/make.py -- OUT_DIR W H SAMPLES FRAMES [list]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from studio import *

run = begin()
AT = {'gate': (-.7, -.62), 'users': (-.68, .22), 'orders': (.02, -.24), 'stock': (.05, .68), 'pay': (.72, .24), 'mail': (.7, -.66)}
HIGH = {'gate': .16, 'users': .24, 'orders': .2, 'stock': .16, 'pay': .3, 'mail': .16}
BAD = 'pay'
LINKS = [('gate', 'users'), ('gate', 'orders'), ('users', 'stock'), ('orders', 'pay'), ('stock', 'pay'), ('orders', 'mail')]
road, white, blue, signal = paint('road', 'a9dfe9'), paint('white', 'ffffff'), paint('blue', SKY), paint('signal', INK, .25)
hot_lid, core = paint('lid', SKY), paint('core', GOLD)

lids = {}
for n, (x, y) in AT.items():
    h = HIGH[n]; bad = n == BAD
    if bad:                                    # the part inside, which comes up with the lid
        heart = box((.24, .24, .2), (x, y, TOP + .04), core, .035)
    box((.38, .38, h), (x, y, TOP), white, .03)
    lids[n] = box((.38, .38, .05), (x, y, TOP + h + .006), hot_lid if bad else blue, .02)

runs = []
for a, b in LINKS:
    (x1, y1), (x2, y2) = AT[a], AT[b]; p = Path([(x1, y1, 0), (x2, y1, 0), (x2, y2, 0)] if abs(x1 - x2) > .1 and abs(y1 - y2) > .1 else [(x1, y1, 0), (x2, y2, 0)], .16)
    band([(q.x, q.y) for q in p.points], .07, road)
    for k in range(2): runs.append((b, p, k / 2, ball(.034, signal)))
agent = ring(.29, .026, paint('agent', GOLD, .25))
STOPS = [('gate', 0, .10), ('orders', .20, .28), ('mail', .37, .43), ('pay', .53, .84), ('gate', .97, 1)]


def pose(t):
    heat = span(t, .06, .2) * (1 - span(t, .70, .80)); lift = span(t, .55, .65) * (1 - span(t, .76, .85)); beat = .5 + .5 * math.sin(t * 2 * math.pi * 9)
    tint(hot_lid, SKY, HOT, heat, .1 + .1 * beat); tint(core, GOLD, HOT, heat, .5 + .4 * beat)
    x, y = AT[BAD]; lids[BAD].location = (x, y, TOP + HIGH[BAD] + .006 + .36 * lift); heart.location.z = TOP + .04 + .24 * lift
    for to, p, k, o in runs:
        s = (t * 4 + k) % 1; q = p.at(s * p.length); small = min(1, s / .12, (1 - s) / .12); o.scale = (max(.001, small * (1 - heat if to == BAD else 1)),) * 3; o.location = (q.x, q.y, TOP + .046)
    for (a, _, leave), (b, come, _) in zip(STOPS, STOPS[1:]):
        if t <= come or b == 'gate':
            k = span(t, leave, come); (x1, y1), (x2, y2) = AT[a], AT[b]; z1, z2 = HIGH[a], HIGH[b]
            agent.location = (x1 + (x2 - x1) * k, y1 + (y2 - y1) * k, TOP + z1 + (z2 - z1) * k + .1 + .24 * math.sin(math.pi * k) + .36 * lift + .012 * math.sin(t * 12 * math.pi)); agent.rotation_euler = (.35 * math.sin(2 * math.pi * k), .35 * math.sin(2 * math.pi * k), 0); break
        if t < leave: break


run(pose)
