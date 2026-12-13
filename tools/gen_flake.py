"""ASCII snowflake spinning around its vertical axis, as a list of frames (rows of (char, class))."""
import math

COLS, ROWS = 37, 19
FRAMES = 36
SX, SY = 17.5, 9.2            # world -> columns / rows


def segments():
    segs = []
    for k in range(6):
        a = math.radians(90 + 60 * k)
        ux, uy = math.cos(a), math.sin(a)
        segs.append(((0.14 * ux, 0.14 * uy), (ux, uy), "arm"))
        for r, ln in ((0.58, 0.3),):
            px, py = r * ux, r * uy
            for side in (-1, 1):
                b = a + side * math.radians(55)
                segs.append(((px, py), (px + ln * math.cos(b), py + ln * math.sin(b)), "branch"))
    return segs


SEGS = segments()


def char_for(dx, dy):
    ang = math.degrees(math.atan2(dy, dx)) % 180
    if ang < 22 or ang >= 158:
        return "-"
    if ang < 68:
        return "/"
    if ang < 112:
        return "|"
    return "\\"


def frame(theta):
    c = math.cos(theta)
    grid = [[(" ", "")] * COLS for _ in range(ROWS)]
    for (x0, y0), (x1, y1), kind in SEGS:
        X0, X1 = x0 * c, x1 * c
        ch = char_for((X1 - X0) * SX, (y1 - y0) * SY)
        steps = 40
        for i in range(steps + 1):
            t = i / steps
            x, y = X0 + (X1 - X0) * t, y0 + (y1 - y0) * t
            col = int(round(COLS / 2 - 0.5 + x * SX))
            row = int(round(ROWS / 2 - 0.5 - y * SY))
            if 0 <= col < COLS and 0 <= row < ROWS:
                tip = kind == "arm" and t > 0.93
                grid[row][col] = ("*" if tip else ch, "a" if tip else ("" if abs(c) > 0.35 else "d"))
    mid = (ROWS // 2, COLS // 2)
    grid[mid[0]][mid[1]] = ("@" if abs(c) > 0.3 else "|", "a")
    return grid


def frames():
    return [frame(2 * math.pi * f / FRAMES) for f in range(FRAMES)]


if __name__ == "__main__":
    import sys
    g = frame(2 * math.pi * int(sys.argv[1]) / FRAMES)
    print("\n".join("".join(ch for ch, _ in row) for row in g))
