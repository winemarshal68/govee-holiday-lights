"""Holiday animations for the Govee H70B1 curtain (20 columns over LAN).

Usage:
  python3 lights/animate.py twinkle [seconds]
  python3 lights/animate.py candycane [seconds]
  python3 lights/animate.py fire [seconds]
  python3 lights/animate.py countdown          # 10 s countdown, then 10 s celebration
  python3 lights/animate.py playlist [seconds] # twinkle → candycane → fire, repeating

Seconds default to forever (Ctrl-C stops). On exit the curtain goes back to warm white.
"""
import colorsys, itertools, random, sys, time

from govee_lan import color, frame, send, stream

N, FPS = 20, 15
WARM = (255, 140, 40)


def twinkle():
    level = [0.0] * N
    while True:
        for i in range(N):
            if random.random() < 0.04:
                level[i] = 1.0
            level[i] *= 0.85
        yield [(int(40 + 215 * l), int(25 + 205 * l), int(8 + 170 * l)) for l in level]


def candycane():
    for t in itertools.count():
        yield [(255, 0, 0) if ((i + t // 3) // 3) % 2 else (255, 255, 255) for i in range(N)]


def fire():
    heat = [0.5] * N
    while True:
        heat = [min(1, max(0.15, 0.7 * h + 0.3 * random.random())) for h in heat]
        yield [(255 * h, 80 * h * h, 0) for h in heat]


def countdown():
    for sec in range(10, 0, -1):
        lit = sec * 2
        for f in range(FPS):
            pulse = 1.0 if f < 3 else 0.6
            yield [(0, int(120 * pulse), int(255 * pulse)) if i < lit else (0, 0, 0) for i in range(N)]
    for t in range(10 * FPS):
        if t % 4 < 2:
            yield [(255, 200, 60)] * N
        else:
            yield [tuple(int(255 * v) for v in colorsys.hsv_to_rgb(random.random(), 1, 1)) for _ in range(N)]


def playlist(each=60):
    while True:
        for anim in (twinkle, candycane, fire):
            yield from itertools.islice(anim(), each * FPS)


ANIMS = {"twinkle": twinkle, "candycane": candycane, "fire": fire, "countdown": countdown, "playlist": playlist}


def play(name, seconds=None):
    frames = ANIMS[name]()
    if seconds:
        frames = itertools.islice(frames, int(seconds * FPS))
    send("turn", {"value": 1})
    send("brightness", {"value": 100})
    stream(True)
    time.sleep(0.3)
    try:
        nxt = time.monotonic()
        for cols in frames:
            frame([tuple(int(c) for c in col) for col in cols])
            nxt += 1 / FPS
            time.sleep(max(0, nxt - time.monotonic()))
    except KeyboardInterrupt:
        pass
    finally:
        stream(False)
        time.sleep(0.3)
        color(*WARM)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ANIMS:
        sys.exit(__doc__)
    play(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else None)
