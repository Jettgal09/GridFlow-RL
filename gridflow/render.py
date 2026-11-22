"""
gridflow/render.py — Pygame drawing of a Network onto a surface.

Pure drawing: it never changes the simulation.

What you see
  - City blocks between streets; asphalt roads with a centre line, lane
    dividers, edge lines and painted turn arrows (kept dim so cars stand out).
  - Each approach has 3 lanes (from the centre line outward): left-turn,
    straight, right-turn. Traffic drives on the right.
  - Cars: blue when moving, red when stopped (queueing).
  - The bar across each approach at the junction is its signal:
    green / amber (switching) / red.
  - A pulsing amber frame with a warning sign = a road blocked by an incident.
  - Amber "+n" at the map edge = cars waiting to enter the city.

Smooth motion: the simulation moves cars a whole cell per second. Given the
positions from before the last step (`snapshot()`) and how far we are into the
next second (`alpha`), cars are drawn part-way between cells instead of jumping.
"""

from __future__ import annotations

import math

import pygame

from gridflow.sim import DC, DR, LEFT, RIGHT, STRAIGHT, Network

BG = (18, 19, 23)
BLOCK = (33, 40, 37)
ROAD = (52, 55, 62)
BOX = (60, 63, 71)
DASH = (92, 96, 105)
EDGE = (110, 114, 124)
YELLOW = (150, 126, 58)
ARROW = (86, 90, 99)
CAR_MOVING = (104, 176, 255)
CAR_STOPPED = (255, 92, 76)
CAR_EDGE = (16, 17, 20)
GREEN = (60, 220, 110)
RED = (225, 56, 56)
AMBER = (250, 190, 50)
TEXT = (232, 234, 240)
MUTED = (150, 155, 168)

LANE_ORDER = {LEFT: 0, STRAIGHT: 1, RIGHT: 2}  # from centre line outward (right-hand traffic)


class Renderer:
    def __init__(self, net: Network, cell_px: int = 7, lane_px: int = 8, margin_cells: int = 12):
        self.net = net
        self.c = cell_px
        self.w = lane_px
        self.box = 6 * lane_px                      # junction = width of a 6-lane road
        self.margin = margin_cells * cell_px        # how much of the entry roads is shown
        self.seg = net.L * cell_px                  # length of a road between junctions
        self.spacing = self.box + self.seg
        self.width = 2 * self.margin + net.cols * self.box + (net.cols - 1) * self.seg
        self.height = 2 * self.margin + net.rows * self.box + (net.rows - 1) * self.seg
        self.font = pygame.font.SysFont("consolas", max(12, lane_px + 3), bold=True)
        self._bg = None

    # ------------------------------------------------------------ geometry
    def centre(self, node):
        r, c = divmod(node, self.net.cols)
        return (self.margin + self.box / 2 + c * self.spacing,
                self.margin + self.box / 2 + r * self.spacing)

    def point(self, node, h, dist, lat):
        """Screen point `dist` px before node's stop line on approach h, `lat` px to the right of the centre line."""
        cx, cy = self.centre(node)
        dx, dy = DC[h], DR[h]          # direction of travel on screen (y grows downward)
        rx, ry = -dy, dx               # driver's right-hand side
        d = dist + self.box / 2
        return cx - dx * d + rx * lat, cy - dy * d + ry * lat

    def approach_len(self, node, h):
        return self.seg if self.net.upstream[node][h] is not None else self.margin

    def snapshot(self) -> dict:
        """Where every car is right now: vehicle id -> (lane id, cell). Take it just before a step."""
        return {v: (ln.id, p) for ln in self.net.lanes for v, p in zip(ln.vid, ln.pos)}

    # ------------------------------------------------------- static layer
    def _build_background(self):
        net, w = self.net, self.w
        bg = pygame.Surface((self.width, self.height))
        bg.fill(BLOCK)
        half = self.box / 2
        for node in range(net.n_nodes):
            cx, cy = self.centre(node)
            r, c = divmod(node, net.cols)
            x0 = cx - half - (self.margin if c == 0 else 0)
            x1 = cx + half + (self.margin if c == net.cols - 1 else self.seg)
            pygame.draw.rect(bg, ROAD, (x0, cy - half, x1 - x0, self.box))
            y0 = cy - half - (self.margin if r == 0 else 0)
            y1 = cy + half + (self.margin if r == net.rows - 1 else self.seg)
            pygame.draw.rect(bg, ROAD, (cx - half, y0, self.box, y1 - y0))

        def line(a, b, col):
            pygame.draw.line(bg, col, a, b, 1)

        for node in range(net.n_nodes):
            for h in range(4):
                length = self.approach_len(node, h)
                line(self.point(node, h, 0, 0), self.point(node, h, length, 0), YELLOW)
                for lat in (-3 * w + 1, 3 * w - 1):
                    line(self.point(node, h, 0, lat), self.point(node, h, length, lat), EDGE)
                for lat in (-2 * w, -w, w, 2 * w):
                    d = 0
                    while d < length:
                        seg_len = 4 if d > 4 * self.c else 4 * self.c
                        line(self.point(node, h, d, lat), self.point(node, h, min(d + seg_len, length), lat), DASH)
                        d += seg_len + 8
                for turn, k in LANE_ORDER.items():
                    self._arrow(bg, node, h, turn, 3.2 * self.c, (k + 0.5) * w)
        for node in range(net.n_nodes):
            cx, cy = self.centre(node)
            pygame.draw.rect(bg, BOX, (cx - half, cy - half, self.box, self.box))
        self._bg = bg

    def _arrow(self, surf, node, h, turn, dist, lat):
        dx, dy = DC[h], DR[h]
        rx, ry = -dy, dx
        px, py = self.point(node, h, dist, lat)
        tail = (px - dx * 6, py - dy * 6)
        if turn == STRAIGHT:
            tip = (px + dx * 5, py + dy * 5)
            pts, (hx, hy) = [tail, tip], (dx, dy)
        else:
            s = -1 if turn == LEFT else 1
            elbow = (px + dx, py + dy)
            tip = (elbow[0] + s * rx * 4, elbow[1] + s * ry * 4)
            pts, (hx, hy) = [tail, elbow, tip], (s * rx, s * ry)
        pygame.draw.lines(surf, ARROW, False, pts, 1)
        nx, ny = -hy, hx
        t = pts[-1]
        pygame.draw.polygon(surf, ARROW, [t, (t[0] - hx * 3 + nx * 2, t[1] - hy * 3 + ny * 2),
                                          (t[0] - hx * 3 - nx * 2, t[1] - hy * 3 - ny * 2)])

    # ------------------------------------------------------------ drawing
    def draw(self, surf: pygame.Surface, ox: int = 0, oy: int = 0, prev: dict | None = None,
             alpha: float = 1.0):
        net = self.net
        if self._bg is None:
            self._build_background()
        prev_clip = surf.get_clip()
        surf.set_clip(pygame.Rect(ox, oy, self.width, self.height))
        surf.blit(self._bg, (ox, oy))
        car_len, car_w = max(4, self.c - 1), max(3, self.w - 3)
        outline = car_w >= 5  # on small cars a dark outline swallows the colour
        pulse = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() / 180.0)
        for node in range(net.n_nodes):
            for h in range(4):
                green = net.is_green(node, h)
                if net.trans[node]:
                    col = AMBER if net.phase[node] == (h & 1) else RED
                else:
                    col = GREEN if green else RED
                a = self.point(node, h, -2, 1)
                b = self.point(node, h, -2, 3 * self.w - 1)
                pygame.draw.line(surf, col, (ox + a[0], oy + a[1]), (ox + b[0], oy + b[1]), 3)
                lanes = net.approach[node][h]
                if any(ln.incident_k for ln in lanes):
                    self._incident(surf, ox, oy, node, h, pulse)
                dx = DC[h]
                lw, lh = (car_len, car_w) if dx else (car_w, car_len)
                vis = self.approach_len(node, h) + self.c
                for ln in lanes:
                    lat = (LANE_ORDER[ln.turn] + 0.5) * self.w
                    last = ln.length - 1
                    for idx, p in enumerate(ln.pos):
                        v = ln.vid[idx]
                        was = prev.get(v) if prev is not None else None
                        if was is not None:
                            stopped = was == (ln.id, p)
                            pd = p - 1 + alpha if was == (ln.id, p - 1) else p
                        else:
                            ahead = ln.pos[idx - 1] if idx > 0 else None
                            stopped = (ahead is not None and ahead == p + 1) or p == last
                            pd = p
                        dist = (last - pd + 0.5) * self.c
                        if dist > vis:
                            break  # beyond the visible part of an entry road
                        x, y = self.point(node, h, dist, lat)
                        rect = pygame.Rect(0, 0, lw, lh)
                        rect.center = (round(ox + x), round(oy + y))
                        pygame.draw.rect(surf, CAR_STOPPED if stopped else CAR_MOVING, rect, border_radius=2)
                        if outline:
                            pygame.draw.rect(surf, CAR_EDGE, rect, 1, border_radius=2)
        for s, (node, h) in enumerate(net.sources):
            n = len(net.entry_q[s])
            if n:
                x, y = self.point(node, h, self.margin - 10, 1.5 * self.w)
                txt = self.font.render(f"+{n}", True, AMBER)
                surf.blit(txt, (ox + x - txt.get_width() / 2, oy + y - txt.get_height() / 2))
        surf.set_clip(prev_clip)

    def _incident(self, surf, ox, oy, node, h, pulse):
        """Pulsing frame round the blocked approach and a warning sign beside it."""
        w, reach = self.w, 7 * self.c
        corners = [self.point(node, h, 0, 0), self.point(node, h, 0, 3 * w),
                   self.point(node, h, reach, 3 * w), self.point(node, h, reach, 0)]
        col = (250, int(120 + 90 * pulse), 40)
        pygame.draw.polygon(surf, col, [(ox + x, oy + y) for x, y in corners], 2 + round(pulse))
        x, y = self.point(node, h, reach / 2, 3 * w + 13)
        size = 11
        tri = [(ox + x, oy + y - size), (ox + x - size, oy + y + size * 0.8), (ox + x + size, oy + y + size * 0.8)]
        pygame.draw.polygon(surf, AMBER, tri)
        pygame.draw.polygon(surf, CAR_EDGE, tri, 1)
        mark = self.font.render("!", True, CAR_EDGE)
        surf.blit(mark, (ox + x - mark.get_width() / 2, oy + y - mark.get_height() / 2 + 2))


def draw_hud(surf, font, x, y, title, net: Network, width):
    """A compact stats panel under a simulation view (used for GIF export)."""
    m = net.metrics()
    lines = [
        (title, TEXT),
        (f"time {net.t // 60:02d}:{net.t % 60:02d}   cars on grid {net.vehicles_in_network():4d}", MUTED),
        (f"waiting now {net.stopped_now:4d}   queued outside {net.total_backlog():4d}", MUTED),
        (f"avg wait / car {m['wait_per_vehicle_s']:6.1f} s", TEXT),
        (f"finished trips {m['completed']:6d}", MUTED),
    ]
    pygame.draw.rect(surf, (30, 33, 40), (x, y, width, 18 * len(lines) + 10), border_radius=4)
    for i, (s, col) in enumerate(lines):
        surf.blit(font.render(s, True, col), (x + 10, y + 6 + 18 * i))
