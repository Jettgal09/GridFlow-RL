"""
gridflow/render.py — Pygame drawing of a Network onto a surface.

Pure drawing: it never changes the simulation.

What you see
  - Grass between the streets; grey roads with a yellow centre line, white
    lane lines and turn arrows.
  - Each approach has 3 lanes (from the centre line outward): left-turn,
    straight, right-turn. Traffic drives on the right.
  - Cars in ordinary colours. A queue is simply cars bunched up behind a red light.
  - The bar across each approach at the junction is its signal: green, yellow
    (switching) or red.
  - An "ACCIDENT" sign and cones mark a road that an incident has partly blocked.
  - "+n" at the map edge = cars waiting to enter the city.

Smooth motion: the simulation moves cars a whole cell per second. Given the
positions from before the last step (`snapshot()`) and how far we are into the
next second (`alpha`), cars are drawn part-way along — including across the
junction and off the edge of the map — instead of jumping.
"""

from __future__ import annotations

import pygame

from gridflow.sim import DC, DR, LEFT, RIGHT, STRAIGHT, Network, turn_heading

GRASS = (96, 140, 84)
ROAD = (88, 90, 96)
BOX = (96, 98, 104)
LINE = (225, 225, 225)
YELLOW = (230, 196, 60)
GREEN = (40, 200, 70)
RED = (220, 40, 40)
AMBER = (245, 190, 40)
CAR_EDGE = (30, 30, 34)
TEXT = (20, 20, 20)
CAR_COLOURS = [(236, 236, 236), (172, 176, 184), (46, 48, 54), (196, 44, 44),
               (44, 86, 176), (38, 112, 74), (232, 192, 52), (120, 70, 40)]

LANE_ORDER = {LEFT: 0, STRAIGHT: 1, RIGHT: 2}  # from centre line outward (right-hand traffic)


class Renderer:
    def __init__(self, net: Network, cell_px: int = 7, lane_px: int = 8, margin_cells: int = 8):
        self.net = net
        self.c = cell_px
        self.w = lane_px
        self.box = 6 * lane_px                      # junction = width of a 6-lane road
        self.margin = margin_cells * cell_px        # how much of the entry roads is shown
        self.seg = net.L * cell_px                  # length of a road between junctions
        self.spacing = self.box + self.seg
        self.width = 2 * self.margin + net.cols * self.box + (net.cols - 1) * self.seg
        self.height = 2 * self.margin + net.rows * self.box + (net.rows - 1) * self.seg
        self.font = pygame.font.Font(None, max(16, 2 * lane_px))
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

    def lane_xy(self, ln, p: float):
        """Centre of a car at (fractional) cell p of lane ln."""
        dist = (ln.length - 1 - p + 0.5) * self.c
        return self.point(ln.node, ln.heading, dist, (LANE_ORDER[ln.turn] + 0.5) * self.w)

    def exit_xy(self, ln, ahead: float):
        """A point `ahead` px past the far side of the junction, for a car leaving the map."""
        h2 = turn_heading(ln.heading, ln.turn)
        cx, cy = self.centre(ln.node)
        dx, dy = DC[h2], DR[h2]
        lat = 1.5 * self.w
        d = self.box / 2 + ahead
        return cx + dx * d - dy * lat, cy + dy * d + dx * lat

    def approach_len(self, node, h):
        return self.seg if self.net.upstream[node][h] is not None else self.margin

    def snapshot(self) -> dict:
        """Where every car is right now: vehicle id -> (lane id, cell). Take it just before a step."""
        return {v: (ln.id, p) for ln in self.net.lanes for v, p in zip(ln.vid, ln.pos)}

    # ------------------------------------------------------- static layer
    def _build_background(self):
        net, w = self.net, self.w
        bg = pygame.Surface((self.width, self.height))
        bg.fill(GRASS)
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

        def line(a, b, col, width=1):
            pygame.draw.line(bg, col, a, b, width)

        for node in range(net.n_nodes):
            for h in range(4):
                length = self.approach_len(node, h)
                line(self.point(node, h, 0, 0), self.point(node, h, length, 0), YELLOW, 2)
                for lat in (w, 2 * w):
                    d = 0
                    while d < length:
                        seg_len = 6 if d > 4 * self.c else 4 * self.c
                        line(self.point(node, h, d, lat), self.point(node, h, min(d + seg_len, length), lat), LINE)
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
            pts, (hx, hy) = [tail, (px + dx * 5, py + dy * 5)], (dx, dy)
        else:
            s = -1 if turn == LEFT else 1
            elbow = (px + dx, py + dy)
            pts, (hx, hy) = [tail, elbow, (elbow[0] + s * rx * 4, elbow[1] + s * ry * 4)], (s * rx, s * ry)
        pygame.draw.lines(surf, LINE, False, pts, 1)
        nx, ny = -hy, hx
        t = pts[-1]
        pygame.draw.polygon(surf, LINE, [t, (t[0] - hx * 3 + nx * 2, t[1] - hy * 3 + ny * 2),
                                         (t[0] - hx * 3 - nx * 2, t[1] - hy * 3 - ny * 2)])

    # ------------------------------------------------------------ drawing
    def _car(self, surf, ox, oy, x, y, horizontal, vid):
        car_len, car_w = max(4, self.c - 1), max(3, self.w - 3)
        lw, lh = (car_len, car_w) if horizontal else (car_w, car_len)
        rect = pygame.Rect(0, 0, lw, lh)
        rect.center = (round(ox + x), round(oy + y))
        pygame.draw.rect(surf, CAR_COLOURS[vid % len(CAR_COLOURS)], rect, border_radius=2)
        if car_w >= 5:
            pygame.draw.rect(surf, CAR_EDGE, rect, 1, border_radius=2)

    def draw(self, surf: pygame.Surface, ox: int = 0, oy: int = 0, prev: dict | None = None,
             alpha: float = 1.0):
        net = self.net
        if self._bg is None:
            self._build_background()
        prev_clip = surf.get_clip()
        surf.set_clip(pygame.Rect(ox, oy, self.width, self.height))
        surf.blit(self._bg, (ox, oy))
        lanes = net.lanes
        seen = set()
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
                vis = self.approach_len(node, h) + self.c
                for ln in net.approach[node][h]:
                    last = ln.length - 1
                    for idx, p in enumerate(ln.pos):
                        v = ln.vid[idx]
                        seen.add(v)
                        was = prev.get(v) if prev is not None else None
                        if was is not None and was[0] != ln.id:
                            # crossed a junction this second: glide from the old stop line into the new lane
                            x0, y0 = self.lane_xy(lanes[was[0]], was[1])
                            x1, y1 = self.lane_xy(ln, p)
                            x, y = x0 + (x1 - x0) * alpha, y0 + (y1 - y0) * alpha
                            horiz = bool(DC[ln.heading] if alpha >= 0.5 else DC[lanes[was[0]].heading])
                            self._car(surf, ox, oy, x, y, horiz, v)
                            continue
                        pd = p - 1 + alpha if was == (ln.id, p - 1) else p
                        if (last - pd + 0.5) * self.c > vis:
                            break  # beyond the visible part of an entry road
                        x, y = self.lane_xy(ln, pd)
                        self._car(surf, ox, oy, x, y, bool(DC[h]), v)
                if any(ln.incident_k for ln in net.approach[node][h]):
                    self._accident(surf, ox, oy, node, h)
        # cars that left the map this second: let them drive off instead of vanishing
        if prev is not None and alpha < 1.0:
            for v, (lid, p) in prev.items():
                if v in seen:
                    continue
                ln = lanes[lid]
                if p != ln.length - 1 or net.downstream[ln.node][turn_heading(ln.heading, ln.turn)] is not None:
                    continue
                x0, y0 = self.lane_xy(ln, p)
                x1, y1 = self.exit_xy(ln, 3 * self.c)
                h2 = turn_heading(ln.heading, ln.turn)
                self._car(surf, ox, oy, x0 + (x1 - x0) * alpha, y0 + (y1 - y0) * alpha, bool(DC[h2]), v)
        for s, (node, h) in enumerate(net.sources):
            n = len(net.entry_q[s])
            if n:
                x, y = self.point(node, h, self.margin - 10, 1.5 * self.w)
                txt = self.font.render(f"+{n}", True, (255, 255, 255))
                surf.blit(txt, (ox + x - txt.get_width() / 2, oy + y - txt.get_height() / 2))
        surf.set_clip(prev_clip)

    def _accident(self, surf, ox, oy, node, h):
        """Cones across the blocked approach and an 'ACCIDENT' sign beside the road."""
        w = self.w
        for k in range(1, 8):  # a row of cones along the road's edge, beside the blocked stretch
            x, y = self.point(node, h, k * self.c, 3 * w + 3)
            pygame.draw.circle(surf, (250, 120, 20), (round(ox + x), round(oy + y)), max(2, w // 3))
            pygame.draw.circle(surf, (255, 255, 255), (round(ox + x), round(oy + y)), max(1, w // 7))
        x, y = self.point(node, h, 9 * self.c, 3 * w + 6)
        label = self.font.render("ACCIDENT", True, (255, 255, 255))
        r = label.get_rect()
        r.inflate_ip(8, 4)
        r.midleft = (ox + x, oy + y + 6)
        pygame.draw.rect(surf, RED, r)
        surf.blit(label, label.get_rect(center=r.center))


def draw_hud(surf, font, x, y, title, net: Network, width):
    """One plain line of numbers under a simulation view."""
    m = net.metrics()
    surf.blit(font.render(title, True, TEXT), (x, y))
    line = (f"Avg wait per car: {m['wait_per_vehicle_s']:.1f} s     Cars waiting now: {net.stopped_now}"
            f"     Trips finished: {m['completed']}")
    surf.blit(font.render(line, True, TEXT), (x, y + 22))
