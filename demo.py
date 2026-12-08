"""
Side-by-side demo: two traffic-light controllers on identical traffic.

  uv run python demo.py                                   # accident scenario, actuated vs RL agent
  uv run python demo.py --scenario surge --left max_pressure
  uv run python demo.py --grid 4 --scenario rush_hour     # a 4x4 grid the agent never trained on
  uv run python demo.py --gif docs/demo.gif --seconds 600 # headless recording

Keys: SPACE pause, UP/DOWN speed, R restart, ESC quit.

The demo starts a little before the scenario's main event (two minutes before
the accident) and runs at 5x real time with smooth motion.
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
from gridflow.render import DIR_COLOURS, DIR_NAMES, Renderer
from gridflow.sim import Network

BG = (232, 232, 228)
INK = (25, 25, 25)
GREY = (95, 95, 95)
RED_TEXT = (190, 30, 30)
SPEEDS = [1, 2, 3, 5, 8, 12, 20, 30, 60]   # simulated seconds per real second
START = {"incident": 780, "surge": 1080, "rush_hour": 600}  # begin a bit before the main event
TOP_H, BOTTOM_H, GAP, PAD = 84, 86, 20, 14
MARGIN_CELLS = 8  # how much of each entry road is shown beyond the outer junctions


def build(name, model_path):
    if name == "fixed_time":
        return FixedTime(15), "Fixed-time control"
    if name == "actuated":
        return Actuated(5, 40, 4), "Actuated control"
    if name == "max_pressure":
        return MaxPressure(20, use_shield=True), "Max-pressure control"
    from gridflow.policy_io import load_controller
    return load_controller(model_path, use_shield=True), "RL agent"


def pick_scale(rows, cols, max_w, max_h):
    """Largest (cell px, lane px) so both views and the text around them fit the screen."""
    for c in range(14, 3, -1):
        lane = max(4, round(0.8 * c))  # lanes ~0.8 of a cell wide keeps junction crossings at road speed
        box, seg, margin = 6 * lane, 25 * c, MARGIN_CELLS * c
        w = 2 * margin + cols * box + (cols - 1) * seg
        h = 2 * margin + rows * box + (rows - 1) * seg
        if 2 * w + GAP + 2 * PAD <= max_w and h + TOP_H + BOTTOM_H <= max_h:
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
    ap.add_argument("--model", default="runs/neighbour_s2/model.zip")  # median training seed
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

    f_big = pygame.font.Font(None, 30)
    f_text = pygame.font.Font(None, 24)

    def make_sides():
        out = []
        for name in (args.left, args.right):
            net = Network(args.grid, args.grid, S.make(args.scenario), seed=args.seed)
            ctrl, title = build(name, args.model)
            ctrl.reset(net)
            out.append({"net": net, "ctrl": ctrl, "title": title,
                        "rnd": Renderer(net, cell, lane, MARGIN_CELLS), "prev": None})
        return out

    def advance(sides):
        for s in sides:
            s["prev"] = s["rnd"].snapshot()
            net, ctrl = s["net"], s["ctrl"]
            if net.t % ctrl.interval == 0:
                ctrl.decide(net)
            net.step()

    def restart():
        sides = make_sides()
        for _ in range(start):
            advance(sides)
        return sides

    sides = restart()
    rw, rh = sides[0]["rnd"].width, sides[0]["rnd"].height
    W = 2 * rw + GAP + 2 * PAD
    H = TOP_H + rh + BOTTOM_H
    screen = pygame.display.set_mode((W, H)) if not args.gif else pygame.Surface((W, H))
    pygame.display.set_caption("GridFlow-RL traffic simulation")
    clock = pygame.time.Clock()
    events = S.make(args.scenario).events
    horizon = 3600

    def text(font, s, col, x, y, anchor="topleft"):
        img = font.render(s, True, col)
        screen.blit(img, img.get_rect(**{anchor: (x, y)}))

    def draw_frame(t, speed, paused, alpha):
        screen.fill(BG)
        text(f_big, f"{sides[0]['title']} (left)  vs  {sides[1]['title']} (right)", INK, PAD, 12)
        text(f_text, f"{args.grid}x{args.grid} grid, scenario: {args.scenario.replace('_', ' ').replace('incident', 'accident')}, "
             f"same cars on both sides", GREY, PAD, 38)
        text(f_big, f"Time {fmt(t)}", INK, W - PAD, 12, "topright")
        state = "paused" if paused else f"speed {speed}x"
        text(f_text, f"{state}   |   Space: pause   Up/Down: speed   R: restart   Esc: quit", GREY,
             W - PAD, 38, "topright")
        for a, b, label in events:
            if a <= t < b:
                text(f_text, f"{label} ({fmt(a)} to {fmt(b)})", RED_TEXT, PAD, 60)
        # colour legend, right-aligned: "Car colour = direction entering the city:  [] northbound ..."
        x = W - PAD
        for d in (3, 2, 1, 0):
            img = f_text.render(DIR_NAMES[d], True, INK)
            x -= img.get_width()
            screen.blit(img, (x, 60))
            x -= 18
            pygame.draw.rect(screen, DIR_COLOURS[d], (x, 63, 12, 12))
            x -= 14
        text(f_text, "Car colour = direction it entered the city:", GREY, x, 60, "topright")
        for k, s in enumerate(sides):
            x = PAD + k * (rw + GAP)
            s["rnd"].draw(screen, x, TOP_H, s["prev"], alpha)
            net = s["net"]
            m = net.metrics()
            y = TOP_H + rh + 10
            text(f_big, s["title"], INK, x, y)
            text(f_text, f"Average wait per car: {m['wait_per_vehicle_s']:.1f} s", INK, x, y + 26)
            text(f_text, f"Cars waiting now: {net.stopped_now}    Trips finished: {m['completed']}", GREY,
                 x, y + 48)

    def draw_final():
        waits = [s["net"].metrics()["wait_per_vehicle_s"] for s in sides]
        lines = ["Simulation finished (one hour)", ""]
        for k in (0, 1):
            lines.append(f"{sides[k]['title']}: average wait {waits[k]:.1f} s per car")
        if waits[0] > 0:
            d = (waits[0] - waits[1]) / waits[0] * 100
            lines.append(f"{sides[1]['title']} waits {abs(d):.0f}% {'less' if d >= 0 else 'more'} per car")
        lines += ["", "R: replay    Esc: quit"]
        bw, bh = 520, 30 + 26 * len(lines)
        bx, by = (W - bw) // 2, TOP_H + (rh - bh) // 2
        pygame.draw.rect(screen, (250, 250, 248), (bx, by, bw, bh))
        pygame.draw.rect(screen, INK, (bx, by, bw, bh), 2)
        for i, s in enumerate(lines):
            text(f_big if i == 0 else f_text, s, INK, W // 2, by + 16 + 26 * i, "midtop")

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
        draw_frame(sides[0]["net"].t, SPEEDS[speed_i], paused, alpha)
        if finished and (not args.gif or (args.snapshot and sides[0]["net"].t >= horizon)):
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
