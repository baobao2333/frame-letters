"""Render the two studies from the same blocking and synthesized sound."""
import math
import random
import shutil
import subprocess
import tempfile
import wave
from array import array
from pathlib import Path

from PIL import Image, ImageDraw

HOME = Path(__file__).resolve().parent
W, H, SCALE, FPS, LENGTH = 960, 540, 2, 24, 12
INK, NAVY, DAWN, LIT = "#111329", "#242047", "#ff785d", "#ffe797"
sin, cos, tau = math.sin, math.cos, math.tau


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def frame(t, following):
    rng = random.Random(193)
    img = Image.new("RGB", (W * SCALE, H * SCALE), "#f2a077")
    draw = ImageDraw.Draw(img)

    def poly(c, *pairs):
        draw.polygon([(round(x * SCALE), round(y * SCALE)) for x, y in pairs], fill=c)

    def line(c, width, *pairs):
        draw.line([(round(x * SCALE), round(y * SCALE)) for x, y in pairs],
                  fill=c, width=max(1, round(width * SCALE)), joint="curve")

    def rect(c, x, y, w, h):
        draw.rectangle((x*SCALE, y*SCALE, (x+w)*SCALE, (y+h)*SCALE), fill=c)

    def disk(c, x, y, r):
        rect_xy = ((x-r)*SCALE, (y-r)*SCALE, (x+r)*SCALE, (y+r)*SCALE)
        draw.ellipse(rect_xy, fill=c)

    # Only this camera path changes between the two films.
    distance = 76 * (t - 1.3 * (1 - math.exp(-t / 1.3)))
    cam = distance * ease((t - 2.5) / 5.2) if following else 0
    for y in range(320):
        u = y / 320
        rgb = tuple(round(a + (b - a) * u) for a, b in zip((59, 52, 131), (255, 126, 94)))
        rect(rgb, 0, y, W, 1)
    sun = 664 - cam * 0.08
    disk("#ffb072", sun, 222, 139)
    disk("#ffe294", sun, 222, 126)
    for _ in range(21):
        x, y = rng.uniform(-80, 1010) - cam * 0.12, rng.randrange(40, 266)
        poly("#ff947d", (x, y), (x+108, y+2), (x+36, y-3))
    for k in range(6):
        x, y = 860 - k * 33 - 20*t - cam * .18, 122 - 42*sin(.8*k+.3*t)
        a = 5 * sin(4*t - k)
        line(NAVY, 1.7, (x-9, y-a), (x, y+2), (x+9, y-a))
    for layer, color in enumerate(("#9c5376", "#633e74", "#413560")):
        for j in range(36):
            x = j*55 - 70 - cam*(.15+.12*layer)
            y = 210 + 27*layer + 46*sin(j*.53+layer*1.35) + rng.randint(-25, 22)
            rect(color, x, y, 58, 340-y)
            rect(color, x+17, y-9, 34, 12)
            if j % 6 == 0:
                line(color, 3, (x+24,y), (x+24,y-57))
                disk(DAWN, x+24, y-57, 2)
            for k in range(4):
                rect("#ffbb85", x+5+11*k, y+rng.randint(8, 42), 5, 3)

    rect("#362e65", 0, 323, W, H-323)
    for j in range(290):
        y = rng.randint(323, H)
        x = (rng.uniform(0, 1080) - .64*cam + 6*sin(2*t+j)) % 1080 - 70
        c = rng.choice(("#4e3d76", "#272750", "#71507b"))
        rect(c, x, y, rng.randrange(4, 84), rng.choice([1, 2, 3]))
    for j in range(70):
        y = 324 + j*3
        r = (119 - j) * (0.5 + .4*sin(j*6.7+t))
        rect(DAWN if j%3 else "#ffbe84", sun-r+18*cos(j+t), y, 2*r, 2)
    # A low ferry, with a wake anchored in world space.
    x, y = 474 + distance - cam, 351 + 2*sin(3*t)
    for i in range(24):
        u = (t*.7 + i/24) % 1
        rect("#ffc3a1" if i%3 else "#9e89b7", x-118-148*u, y+10+24*u+6*sin(i*3), 36*(1-u), 2)
    for j in range(8):
        u = (t*.43+j/8) % 1
        disk("#ca7281", x-49-115*u, y-95-46*u, 3+u*12)
    rect(INK, x-64, y-91, 28, 47)
    rect(DAWN, x-64, y-83, 28, 9)
    line(INK, 3, (x+42,y-40), (x+42,y-124))
    poly("#ec3f41", (x+42,y-123), (x+42,y-105), (x-4,y-114+3*cos(9*t)))
    line(INK, 1, (x-115,y-28), (x+42,y-99), (x+135,y-29))
    for j in range(9):
        disk(LIT, x-111+j*17, y-30-j*7.65, 2.3)
    rect(NAVY, x+7, y-70, 60, 32)
    rect(INK, x, y-72, 73, 6)
    for j in range(3):
        rect(LIT, x+12+18*j, y-63, 13, 12)
    rect(INK, x-85, y-50, 181, 31)
    for j in range(11):
        rect(LIT if j%4 else DAWN, x-80+j*16, y-45, 10, 14)
    poly(INK, (x-140,y-26), (x+151,y-33), (x+118,y+5), (x-111,y+5))
    line(DAWN, 4, (x-125,y-12), (x+135,y-16))
    disk(LIT, x+140, y-39, 3.7)
    for j in range(12):
        rect("#201e44", x-99+12*sin(t+j)+j*4, y+8+j*4, 204-12*j, 2.6)
        rect("#e4836e", x+57+14*sin(t+j), y+9+j*5, 16, 2)

    # The near plane leaves the field of view in the tracking shot.
    dx = -1.27*cam
    for j in range(5):
        rect(INK, dx+j*98-36, 410, 26, 148)
        line(INK, 14, (dx+j*98-36, 410), (dx+j*98+64, 527))
    rect(INK, dx-10, 410, 415, 27)
    rect(DAWN, dx-10, 407, 415, 3)
    for j in [36, 105, 381]:
        rect(INK, dx+j-8, 388, 16, 24)
        rect(INK, dx+j-13, 385, 26, 6)
    rect(INK, dx+122, 98, 10, 310)
    line(INK, 5, (dx-6, 173), (dx+127, 106), (dx+213, 106))
    line(INK, 3, (dx+205, 106), (dx+205, 129))
    disk(LIT, dx+205, 139, 12)
    poly(INK, (dx+181,137), (dx+198,123), (dx+212,123), (dx+229,137))
    disk(INK, dx+127, 198, 43)
    disk("#ffbc82", dx+127, 198, 36)
    for i in range(12):
        a = i*tau/12
        disk(INK, dx+127+30*cos(a), 198+30*sin(a), 1.7)
    line(INK, 4, (dx+109,198), (dx+127,198), (dx+127,173))
    a = tau*(.45+t/60)
    line("#c33f47", 1.6, (dx+127,198), (dx+127+29*sin(a),198-29*cos(a)))

    # A last short step, then the umbrella dips.
    u = min(1, max(0, (t-3.3)/3.9))
    run = 1-ease((u-.78)/.22)
    step = u*9*math.pi
    x = dx-86+418*(1.15*u-.15*u*u)
    y = 344-5*abs(sin(step))*run+3*ease((t-7.4)/.8)
    for s in [-1, 1]:
        foot = x+s*(7+20*sin(step)*run)
        lift = max(0, s*cos(step))*17*run
        line(INK, 7, (x,y+24), (x+s*(3+13*sin(step)*run)+5,y+42),
             (foot,404-lift), (foot+10,404-lift))
    poly(INK, (x-6,y-3), (x+12,y), (x+17,y+36), (x-19-10*run,y+36))
    disk(INK, x+7, y-10, 11)
    line("#ff4245", 6, (x+12,y), (x-5,y), (x-25,y+12-15*run),
         (x-39-run*12,y+21-18*run+4*sin(7*t)))
    line(INK, 6, (x+3,y+5), (x+15,y+19), (x+26,y+10))
    dip = ease((t-8)/1.4)
    ax, ay = x+17+13*dip, y-37+10*dip
    line(INK, 2, (ax,ay-18), (x+26,y+18))
    arc = [(ax+49*cos(a), ay-27*sin(a)+cos(a)*(dip*12-6))
           for a in (i*math.pi/32 for i in range(33))]
    poly("#ffca29", *arc)
    poly("#ffee80", *arc[6:18], (ax-6, ay))
    return img.resize((W, H), Image.Resampling.LANCZOS)


def sound(path):
    rate = 44100
    pcm = array("h")
    rng = random.Random(24)
    surf = 0
    for n in range(LENGTH * rate):
        t = n/rate
        surf = .98*surf + rng.uniform(-.018, .018)
        v = surf*(.32+.12*cos(3*t)) + .042*sin(tau*67*t)*(1+.27*sin(19*t))
        for start in (1.6, 2.25, 8.7):
            d = t-start
            if d > 0:
                v += (sin(tau*660*d)+.46*sin(tau*994*d)+.2*sin(tau*1793*d)) * .14 * math.exp(-2.5*d)
        d = t - 3.3
        if 0 < d < 3.95:
            s = d % (3.9/9)
            v += .18*sin(tau*125*s)*math.exp(-35*s)
        pcm.append(int(31000*v*min(1, t/.3, (LENGTH-t)/.7)))
    with wave.open(str(path), "wb") as out:
        out.setparams((1, 2, rate, 0, "NONE", ""))
        out.writeframes(pcm.tobytes())


def main():
    if not shutil.which("ffmpeg"):
        raise SystemExit("Install FFmpeg with libx264 to render these studies.")
    with tempfile.TemporaryDirectory() as temp:
        track = Path(temp) / "pier.wav"
        sound(track)
        for name in ("A", "B"):
            target = HOME / (name + ".mp4")
            cmd = ["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "rawvideo",
                   "-pixel_format", "rgb24", "-video_size", f"{W}x{H}", "-framerate",
                   str(FPS), "-i", "-", "-i", str(track), "-c:v", "libx264",
                   "-crf", "17", "-g", str(FPS), "-pix_fmt", "yuv420p", "-c:a", "aac",
                   "-movflags", "+faststart", str(target)]
            with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
                for i in range(FPS*LENGTH):
                    proc.stdin.write(frame(i/FPS, name == "A").tobytes())
                proc.stdin.close()
                if proc.wait():
                    raise SystemExit(f"Encoding failed: {target}")
            print(target)


if __name__ == "__main__":
    main()
