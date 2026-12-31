"""Copy this file and make it yours. It is one finished shot of a new episode: "In this server, never touch the red lever."

python starter.py lever 25 8 50 50        one small test picture (size 25 %, 8 samples, picture 50)
python starter.py lever 75 32             the finished shot
python colab_job.py starter.py            the same on Google Colab, all shots of this file at once

The five things to change are marked 1 to 5. Sizes are metres, the hero is about 1.9 m tall and looks at the camera
(minus y). Angles are degrees: the first number bends forward, the second leans sideways, the third turns.
"""
import reel
from reel import *
SHOTS.clear()                                        # only the shots of this file

# 1. YOUR HERO. The SxS Scripting host is here to practice with. Change every color and the hair before you publish.
#    More hero parts (hat, armor, bag) go on with h.add(name, shape, material, bone), see Knight in cast.py.
def hero():
    return Scripter(hoodie='1f6f5c', lining='ffe9b8', mask='2b2140', pants='2a2f45', sole='ffb01f', hair=('12203a', '1f5fae', '43b4ff', 'd6f4ff'))

# 2. YOUR ONE STRANGE THING. Everything the server's rule is about. Build it from rbox (box), blob (ball) and tube.
def red_lever(at):
    stone = paint('Stone', '8d8399', .8, bump=.5, bscale=5, grime=.4)
    brass = paint('Brass', 'd99a2a', .3, metal=.9, grime=.25)
    red = paint('Red', 'd80a1c', .22, coat=.8, grime=0, glow=('e00818', .10))
    wood = paint('SignWood', 'b98a5a', .7, bump=.4, bscale=6)
    ink = paint('SignInk', '2a1626', .6)
    multi('plinth', [(stone, [rbox((.62, .52, .62), .05, at + V((0, 0, .31)), 3, top=.92), rbox((.74, .62, .12), .03, at + V((0, 0, .06)), 2)]),
                     (brass, [rbox((.34, .30, .07), .02, at + V((0, 0, .655)), 3), tube([at + V((-.10, 0, .70)), at + V((.10, 0, .70))], [.075, .075], 20)])])
    top, face = text('DO NOT', .115, .004); low, face2 = text('TOUCH', .135, .004)
    sign = multi('sign', [(wood, [rbox((.66, .035, .42), .02, (0, 0, 0), 2), rbox((.05, .05, 1.1), .01, (0, .04, -.42), 1)]), (ink, [(top + [0, -.022, .075], face), (low + [0, -.022, -.105], face2)])])
    sign.location = (1.02, .45, 1.14)
    return multi('lever', [(brass, [tube([V((0, 0, 0)), V((0, 0, .46))], [.026, .022], 16)]), (red, [blob((.105, .105, .105), (1, 1), 20, 32, c=(0, 0, .53))])])

@shot(2.50)                                          # seconds. The name of the function is the name of the shot
def lever(sh):
    # 3. YOUR SKY AND PLACE. gold = sunset, storm = blue whirl, doom = red sky. Town(desk=True) puts the desk back.
    gold(58, 24); Town(desk=False)
    h = hero(); at = V((.52, -.25, 0)); arm = red_lever(at)

    # 4. THE ACTING. One pose for every moment t (seconds). ss(t, .5, 1.9) goes softly from 0 to 1 between .5 and 1.9 s.
    def act(t, k):
        reach_ = ss(t, .5, 1.9); shiver = .012 * math.sin(t * 26) * reach_
        finger = V((.50 - .30 * (1 - reach_) + shiver, -.27 - .10 * (1 - reach_), 1.20 + .02 * (1 - reach_)))
        P = stand(t, Chest=(8 * reach_, 0, -10 * reach_))                 # the back moves first, then the arm
        headto(P, QZ(-30) @ nod(10, 0, 0))                                # the head looks at the lever
        handto(P, 'L', finger - V((-.20, 0, 0)), QZ(62) @ rot(82, 0, 0), pole=(1, .3, -.8)); P.update(POINT('L'))
        return hair(P, t)
    sh.play(h, act, (-.30, 0, 0)); h.face(0, 'left', 'line'); h.face(34, 'left', 'smirk')          # eyes and mouth from picture 0, new ones from picture 34
    for f in sh.frames(): sh.R.put(arm, f, at + V((0, 0, .70)), rot(14 + 1.2 * math.sin(20 * sh.t(f)) * ss(sh.t(f), 1.4, 2.), 0, 0))   # the lever trembles
    petals(sh, 120, ((-3, 3), (-3, 4), (.1, 3)))                          # something small always moves

    # 5. LIGHT AND CAMERA. A warm light in front, a pink one behind. The camera goes from one place to the next, k runs from 0 to 1.
    lamp('RedGlow', at + V((0, -.12, 1.32)), 'ff2030', 5, .1); key(sh, (-1.6, -2.8, 2.4), (.2, 0, 1.), 1.4, 'ffd9b0', 90); area('Rim', (1.5, 2.4, 2.4), (.2, 0, 1.), 1., 'ff9ae0', 70)
    sh.shot(lambda t, k: ((lerp(-.25, .05, k), lerp(-4.1, -3.5, k), 1.18), (.20, 0, 1.06)), 34, .005, lambda t: (.2, -.1, 1.1), 3.)

if __name__ == '__main__': reel.main()
