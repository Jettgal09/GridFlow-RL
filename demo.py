"""
Side-by-side live demo: two controllers, identical traffic.

  uv run python demo.py                                   # incident, actuated vs GridFlow-RL
  uv run python demo.py --scenario surge --left max_pressure
  uv run python demo.py --grid 4 --scenario rush_hour     # a 4x4 grid the agent never trained on
  uv run python demo.py --gif docs/demo.gif --seconds 600 # headless recording

Keys: SPACE pause · UP/DOWN speed · R restart · ESC quit.

The demo starts a little before the scenario's key event (e.g. two minutes
before the crash) and runs at 5x real time with smooth motion, so viewers can
follow individual cars. A timeline at the top shows when the event happens; the
chart at the bottom shows the waiting cars on each side diverge.
"""

import argparse
import os
import sys

if "--gif" in sys.argv:
    os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

if sys.platform == "win32":
    # Without this, Windows display scaling (e.g. 125 %) makes the program see a smaller
    # screen, pick a tiny layout, and then stretches the window so everything is blurry.
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

import pygame

from gridflow import scenarios as S
from gridflow.controllers import Actuated, FixedTime, MaxPressure
from gridflow.render import AMBER, CAR_MOVING, CAR_STOPPED, GREEN, MUTED, RED, TEXT, Renderer
from gridflow.sim import Network

BG = (16, 17, 21)
CARD = (28, 31, 38)
LINE = (52, 56, 66)
LEFT_C = (245, 160, 60)    # left controller's colour in the chart
RIGHT_C = (104, 176, 255)  # right controller's colour in the chart
SPEEDS = [1, 2, 3, 5, 8, 12, 20, 30, 60]   # simulated seconds per real second
START = {"incident": 780, "surge": 1080, "rush_hour": 600}  # begin a bit before the key event
TOP_H, BOTTOM_H, GAP, PAD = 92, 206, 16, 12
MARGIN_CELLS = 8  # how much of each entry road is shown beyond the outer junctions


def build(name, model_path):
    if name == "fixed_time":
        return FixedTime(15), "Fixed-time (15 s greens)", "Fixed-time"
    if name == "actuated":
        return Actuated(5, 40, 4), "Vehicle-actuated (detector loops)", "Actuated"
    if name == "max_pressure":
        return MaxPressure(20, use_shield=True), "Max-pressure + shield", "Max-pressure"
    from gridflow.policy_io import load_controller
    return load_controller(model_path, use_shield=True), "GridFlow-RL (ours)", "GridFlow-RL"


def pick_scale(rows, cols, max_w, max_h):
    """Largest (cell px, lane px) so both panels and the panels around them fit the screen."""
    for c in range(12, 2, -1):
        lane = c + 1 + (c >= 7)
        box, seg, margin = 6 * lane, 25 * c, MARGIN_CELLS * c
        w = 2 * margin + cols * box + (cols - 1) * seg
        h = 2 * margin + rows * box + (rows - 1) * seg
        if 2 * w + GAP + 2 * PAD <= max_w and h + TOP_H + BOTTOM_H + 30 <= max_h:
            return c, lane
    return 3, 4


def fmt(t):
    return f"{t // 60:02d}:{t % 60:02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--grid", type=int, default=3)
    ap.add_argument("--scenario", default="incident", choices=S.EVAL_SCENARIOS)
    ap.add_argument("--left", default="actuated")
    ap.add_argument("--right", default="rl")
    ap.add_argument("--model", default="runs/neighbour_s3/model.zip")  # median training seed
    ap.add_argument("--seed", type=int, default=10_000)
    ap.add_argument("--start", type=int, default=None, help="second to start showing (default: before the event)")
    ap.add_argument("--speed", type=int, default=5, choices=SPEEDS, help="simulated seconds per real second")
    ap.add_argument("--gif", default=None)
    ap.add_argument("--seconds", type=int, default=3600)
    ap.add_argument("--gif_every", type=int, default=3)
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--fit", default=None, help="lay out for this screen size, e.g. 1918x1198 (default: this screen)")
    ap.add_argument("--snapshot", default=None, help="save the last frame as a PNG (with --gif) for previews")
    args = ap.parse_args()
    start = args.start if args.start is not None else START.get(args.scenario, 300)

    pygame.init()
    if args.fit:
        fw, fh = (int(v) for v in args.fit.lower().split("x"))
        max_w, max_h = fw - 40, fh - 120
    elif args.gif:
        max_w, max_h = 1400, 1000
    else:
        info = pygame.display.Info()
        max_w, max_h = info.current_w - 40, info.current_h - 120  # leave room for taskbar + title bar
    cell, lane = pick_scale(args.grid, args.grid, max_w, max_h)

    f_title = pygame.font.SysFont("segoeui", 20, bold=True)
    f_big = pygame.font.SysFont("segoeui", 30, bold=True)
    f_med = pygame.font.SysFont("segoeui", 16, bold=True)
    f_small = pygame.font.SysFont("segoeui", 14)

    def make_sides():
        out = []
        for name in (args.left, args.right):
            net = Network(args.grid, args.grid, S.make(args.scenario), seed=args.seed)
            ctrl, title, short = build(name, args.model)
            ctrl.reset(net)
            out.append({"net": net, "ctrl": ctrl, "title": title, "short": short,
                        "rnd": Renderer(net, cell, lane, MARGIN_CELLS), "hist": [], "prev": None})
        return out

    def advance(sides):
        for s in sides:
            s["prev"] = s["rnd"].snapshot()
            net, ctrl = s["net"], s["ctrl"]
            if net.t % ctrl.interval == 0:
                ctrl.decide(net)
            net.step()
            s["hist"].append(net.stopped_now)

    def restart():
        sides = make_sides()
        for _ in range(start):
            advance(sides)
        return sides

    sides = restart()
    rw, rh = sides[0]["rnd"].width, sides[0]["rnd"].height
    W = 2 * rw + GAP + 2 * PAD
    H = TOP_H + 26 + rh + BOTTOM_H
    screen = pygame.display.set_mode((W, H)) if not args.gif else pygame.Surface((W, H))
    pygame.display.set_caption("GridFlow-RL — live comparison")
    clock = pygame.time.Clock()
    events = S.make(args.scenario).events
    horizon = 3600

    def text(surface, font, s, col, x, y, anchor="topleft"):
        img = font.render(s, True, col)
        r = img.get_rect(**{anchor: (x, y)})
        surface.blit(img, r)
        return r

    def draw_top(t, speed, paused):
        text(screen, f_title, f"GridFlow-RL  ·  {args.grid}×{args.grid} grid  ·  scenario: "
             f"{args.scenario.replace('_', ' ')}  ·  identical traffic on both sides", TEXT, PAD, 6)
        state = "PAUSED" if paused else f"{speed}× real time"
        text(screen, f_med, f"time {fmt(t)}   ·   {state}", TEXT, W - PAD, 8, "topright")
        # timeline of the hour: event shaded and labelled above it, minutes below, cursor at "now"
        x0, x1, y = PAD + 14, W - PAD - 24, 60
        X = lambda s: x0 + (x1 - x0) * min(s, horizon) / horizon
        pygame.draw.rect(screen, LINE, (x0, y, x1 - x0, 6), border_radius=3)
        for a, b, label in events:
            now = a <= t < b
            pulse = (pygame.time.get_ticks() // 450) % 2
            col = (AMBER if pulse else (255, 225, 150)) if now else (190, 150, 80)
            pygame.draw.rect(screen, (200, 140, 40) if now else (120, 84, 30), (X(a), y, X(b) - X(a), 6),
                             border_radius=3)
            text(screen, f_med if now else f_small, ("NOW: " if now else "") + label, col, X(a), y - 3,
                 "bottomleft")
        for m in range(0, 61, 10):
            text(screen, f_small, f"{m} min", MUTED, X(m * 60), y + 9, "midtop")
        pygame.draw.circle(screen, TEXT, (round(X(t)), y + 3), 6)

    def draw_panels():
        y = TOP_H
        for k, s in enumerate(sides):
            x = PAD + k * (rw + GAP)
            col = LEFT_C if k == 0 else RIGHT_C
            pygame.draw.rect(screen, col, (x, y + 4, 10, 16), border_radius=2)
            text(screen, f_med, s["title"], TEXT, x + 16, y + 1)
            s["rnd"].draw(screen, x, y + 24, s["prev"], alpha)

    def draw_bottom():
        y0 = TOP_H + 26 + rh + 8
        waits = [s["net"].metrics()["wait_per_vehicle_s"] for s in sides]
        # stat cards
        cw, ch = 270, BOTTOM_H - 44
        for k, s in enumerate(sides):
            net = s["net"]
            x = PAD if k == 0 else W - PAD - cw
            col = LEFT_C if k == 0 else RIGHT_C
            pygame.draw.rect(screen, CARD, (x, y0, cw, ch), border_radius=8)
            pygame.draw.rect(screen, col, (x, y0, 6, ch), border_top_left_radius=8,
                             border_bottom_left_radius=8)
            text(screen, f_med, s["short"], col, x + 16, y0 + 8)
            text(screen, f_small, "average wait per car", MUTED, x + 16, y0 + 34)
            text(screen, f_big, f"{waits[k]:.1f} s", TEXT, x + 16, y0 + 50)
            text(screen, f_small, f"waiting right now: {net.stopped_now}", MUTED, x + 16, y0 + 96)
            text(screen, f_small, f"queued outside the city: {net.total_backlog()}", MUTED, x + 16, y0 + 116)
            text(screen, f_small, f"finished trips: {net.completed}", MUTED, x + 16, y0 + 136)
        # verdict + live chart in the middle
        mx0, mx1 = PAD + cw + 16, W - PAD - cw - 16
        pygame.draw.rect(screen, CARD, (mx0, y0, mx1 - mx0, ch), border_radius=8)
        if waits[0] > 0 and sides[0]["net"].t > 60:
            d = (waits[0] - waits[1]) / waits[0]
            better = d >= 0
            msg = (f"{sides[1]['short']}: {abs(d) * 100:.0f}% {'less' if better else 'more'} "
                   f"waiting per car than {sides[0]['short']}")
            text(screen, f_med, msg, GREEN if better else RED, (mx0 + mx1) // 2, y0 + 6, "midtop")
        cx0, cx1, cy0, cy1 = mx0 + 46, mx1 - 14, y0 + 52, y0 + ch - 24
        text(screen, f_small, "cars waiting over the hour", MUTED, cx0, cy0 - 20)
        lx = cx1
        for k in (1, 0):
            r = text(screen, f_small, sides[k]['short'], LEFT_C if k == 0 else RIGHT_C, lx, cy0 - 20, "topright")
            lx = r.left - 16
        pygame.draw.line(screen, LINE, (cx0, cy1), (cx1, cy1))
        t = sides[0]["net"].t
        X = lambda s: cx0 + (cx1 - cx0) * s / horizon
        for a, b, _ in events:
            pygame.draw.rect(screen, (60, 46, 24), (X(a), cy0, X(b) - X(a), cy1 - cy0))
        peak = max(10, max(max(s["hist"], default=0) for s in sides))
        for m in range(0, 61, 15):
            text(screen, f_small, f"{m}′", MUTED, X(m * 60), cy1 + 4, "midtop")
        text(screen, f_small, str(peak), MUTED, cx0 - 6, cy0, "topright")
        text(screen, f_small, "0", MUTED, cx0 - 6, cy1 - 8, "topright")
        step = max(1, len(sides[0]["hist"]) // 300)
        for k, s in enumerate(sides):
            h = s["hist"]
            pts = [(X(i), cy1 - (cy1 - cy0) * sum(h[i:i + step]) / step / peak) for i in range(0, len(h), step)]
            if len(pts) > 1:
                pygame.draw.lines(screen, LEFT_C if k == 0 else RIGHT_C, False, pts, 2)
        pygame.draw.line(screen, TEXT, (X(t), cy0), (X(t), cy1), 1)
        # legend + keys
        ly = H - 24
        items = [(CAR_MOVING, "moving car"), (CAR_STOPPED, "stopped car"), (GREEN, "green"), (AMBER, "switching"),
                 (RED, "red")]
        x = PAD
        for col, lab in items:
            pygame.draw.rect(screen, col, (x, ly + 3, 12, 8), border_radius=2)
            x = text(screen, f_small, lab, MUTED, x + 16, ly - 2).right + 14
        x = text(screen, f_small, "+n  cars waiting to enter", AMBER, x, ly - 2).right + 14
        text(screen, f_small, "SPACE pause  ·  ↑/↓ speed  ·  R restart  ·  ESC quit", MUTED, W - PAD, ly - 2,
             "topright")

    def draw_final():
        """Overlay shown when the hour is over: the result, held on screen."""
        waits = [s["net"].metrics()["wait_per_vehicle_s"] for s in sides]
        ov = pygame.Surface((W, H), pygame.SRCALPHA)
        ov.fill((10, 11, 14, 170))
        screen.blit(ov, (0, 0))
        bw, bh = 640, 230
        bx, by = (W - bw) // 2, TOP_H + 26 + (rh - bh) // 2
        pygame.draw.rect(screen, CARD, (bx, by, bw, bh), border_radius=12)
        pygame.draw.rect(screen, LINE, (bx, by, bw, bh), 1, border_radius=12)
        text(screen, f_title, "One simulated hour complete", TEXT, W // 2, by + 18, "midtop")
        for k in (0, 1):
            cx = bx + bw // 4 + k * bw // 2
            text(screen, f_med, sides[k]["short"], LEFT_C if k == 0 else RIGHT_C, cx, by + 62, "midtop")
            text(screen, f_big, f"{waits[k]:.1f} s", TEXT, cx, by + 86, "midtop")
            text(screen, f_small, "average wait per car", MUTED, cx, by + 128, "midtop")
        if waits[0] > 0:
            d = (waits[0] - waits[1]) / waits[0]
            text(screen, f_med, f"{sides[1]['short']}: {abs(d) * 100:.0f}% {'less' if d >= 0 else 'more'} "
                 f"waiting per car", GREEN if d >= 0 else RED, W // 2, by + 160, "midtop")
        text(screen, f_small, "R  replay      ESC  quit", MUTED, W // 2, by + 196, "midtop")

    frames, paused, running = [], False, True
    speed_i = SPEEDS.index(args.speed)
    acc, alpha = 0.0, 1.0
    end_t = min(horizon, start + args.seconds)
    while running and (not args.gif or sides[0]["net"].t < end_t or (args.snapshot and not frames)):
        finished = sides[0]["net"].t >= end_t
        if not args.gif:
            for e in pygame.event.get():
                if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                    running = False
                elif e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
                    paused = not paused
                elif e.type == pygame.KEYDOWN and e.key == pygame.K_UP:
                    speed_i = min(speed_i + 1, len(SPEEDS) - 1)
                elif e.type == pygame.KEYDOWN and e.key == pygame.K_DOWN:
                    speed_i = max(speed_i - 1, 0)
                elif e.type == pygame.KEYDOWN and e.key == pygame.K_r:
                    sides, acc = restart(), 0.0
        if args.gif:
            for _ in range(args.gif_every):
                if sides[0]["net"].t < end_t:
                    advance(sides)
            alpha = 1.0
        elif not paused and not finished:
            acc += SPEEDS[speed_i] / args.fps
            while acc >= 1.0 and sides[0]["net"].t < end_t:
                advance(sides)
                acc -= 1.0
            alpha = acc if SPEEDS[speed_i] <= 12 else 1.0
        screen.fill(BG)
        draw_top(sides[0]["net"].t, SPEEDS[speed_i], paused)
        draw_panels()
        draw_bottom()
        if finished and (not args.gif or args.snapshot):
            draw_final()
        if args.snapshot:
            if finished:
                frames.append(True)  # one frame of the final state is all a snapshot needs
        elif args.gif:
            frames.append(pygame.image.tostring(screen, "RGB"))
        else:
            pygame.display.flip()
            clock.tick(args.fps)

    if args.snapshot:
        pygame.image.save(screen, args.snapshot)
    if args.gif and not args.snapshot:
        from PIL import Image
        imgs = [Image.frombytes("RGB", (W, H), f).quantize(colors=96) for f in frames]
        os.makedirs(os.path.dirname(args.gif) or ".", exist_ok=True)
        imgs[0].save(args.gif, save_all=True, append_images=imgs[1:], duration=80, loop=0, optimize=True)
        print("saved", args.gif, len(imgs), "frames", f"{W}x{H}")
    pygame.quit()


if __name__ == "__main__":
    main()
