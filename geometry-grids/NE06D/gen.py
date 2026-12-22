#!/usr/bin/env python3
import heapq
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "NE06D"
TWO_PI = 2.0 * math.pi
DIST_EPS = 1.0e-7
ANGLE_EPS = 1.0e-9
INF = float("inf")

SAMPLE = """1 3
2 7 7 1
3 2 6 4
7 5 9 8
1 8 5 9
2 4
0 0 5 6
8 3 10 6
5 9 9 10
1 4 2 8
3 1 5 3
1 2
0 5 10 5
2 2 4 5
6 5 8 8
"""

SAMPLE_OUT = "10.570796\nno solution\n11.652892\n"


def norm_angle(angle):
    value = math.fmod(angle, TWO_PI)
    if value < 0.0:
        value += TWO_PI
    return value


def point_rect_distance(px, py, rect):
    x1, y1, x2, y2 = rect
    if px < x1:
        dx = x1 - px
    elif px > x2:
        dx = px - x2
    else:
        dx = 0.0
    if py < y1:
        dy = y1 - py
    elif py > y2:
        dy = py - y2
    else:
        dy = 0.0
    return math.hypot(dx, dy)


def point_segment_distance(px, py, ax, ay, bx, by):
    vx = bx - ax
    vy = by - ay
    wx = px - ax
    wy = py - ay
    length_squared = vx * vx + vy * vy
    t = 0.0
    if length_squared > 0.0:
        t = (wx * vx + wy * vy) / length_squared
    t = max(0.0, min(1.0, t))
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


def cross_value(ax, ay, bx, by):
    return ax * by - ay * bx


def segments_intersect(ax, ay, bx, by, cx, cy, dx, dy):
    first = cross_value(bx - ax, by - ay, cx - ax, cy - ay)
    second = cross_value(bx - ax, by - ay, dx - ax, dy - ay)
    third = cross_value(dx - cx, dy - cy, ax - cx, ay - cy)
    fourth = cross_value(dx - cx, dy - cy, bx - cx, by - cy)
    return (((first > 0 and second < 0) or (first < 0 and second > 0)) and
            ((third > 0 and fourth < 0) or (third < 0 and fourth > 0)))


def segment_segment_distance(ax, ay, bx, by, cx, cy, dx, dy):
    if segments_intersect(ax, ay, bx, by, cx, cy, dx, dy):
        return 0.0
    return min(point_segment_distance(ax, ay, cx, cy, dx, dy),
               point_segment_distance(bx, by, cx, cy, dx, dy),
               point_segment_distance(cx, cy, ax, ay, bx, by),
               point_segment_distance(dx, dy, ax, ay, bx, by))


def segment_rect_distance(ax, ay, bx, by, rect):
    x1, y1, x2, y2 = rect
    if x1 <= ax <= x2 and y1 <= ay <= y2:
        return 0.0
    if x1 <= bx <= x2 and y1 <= by <= y2:
        return 0.0
    return min(segment_segment_distance(ax, ay, bx, by, x1, y1, x2, y1),
               segment_segment_distance(ax, ay, bx, by, x2, y1, x2, y2),
               segment_segment_distance(ax, ay, bx, by, x2, y2, x1, y2),
               segment_segment_distance(ax, ay, bx, by, x1, y2, x1, y1))


class SaucerPath:
    def __init__(self, radius, rects):
        self.radius = float(radius)
        self.rects = rects
        self.arcs = []
        for (x1, y1, x2, y2) in rects:
            self.arcs.append((float(x1), float(y1), math.pi, 1.5 * math.pi))
            self.arcs.append((float(x2), float(y1), 1.5 * math.pi, TWO_PI))
            self.arcs.append((float(x2), float(y2), 0.0, 0.5 * math.pi))
            self.arcs.append((float(x1), float(y2), 0.5 * math.pi, math.pi))
        self.nodes = []
        self.graph = []
        self.entries = [[] for _ in self.arcs]
        self.blocked = [self.collect_blocked(index) for index in range(len(self.arcs))]

    def add_node(self, x, y):
        self.nodes.append((x, y))
        self.graph.append([])
        return len(self.nodes) - 1

    def add_edge(self, first, second, weight):
        self.graph[first].append((second, weight))
        self.graph[second].append((first, weight))

    def add_arc_node(self, arc_index, angle):
        cx, cy = self.arcs[arc_index][0], self.arcs[arc_index][1]
        node = self.add_node(cx + self.radius * math.cos(angle),
                             cy + self.radius * math.sin(angle))
        self.entries[arc_index].append((angle, node))
        return node

    def in_arc(self, angle, arc):
        base = norm_angle(angle)
        for shift in (-TWO_PI, 0.0, TWO_PI):
            if arc[2] - ANGLE_EPS <= base + shift <= arc[3] + ANGLE_EPS:
                return True
        return False

    def clamp_arc(self, angle, arc):
        base = norm_angle(angle)
        for shift in (-TWO_PI, 0.0, TWO_PI):
            candidate = base + shift
            if arc[2] - ANGLE_EPS <= candidate <= arc[3] + ANGLE_EPS:
                return min(arc[3], max(arc[2], candidate))
        return arc[2]

    def node_clear(self, x, y):
        return all(point_rect_distance(x, y, rect) >= self.radius - DIST_EPS
                   for rect in self.rects)

    def segment_clear(self, ax, ay, bx, by):
        return all(segment_rect_distance(ax, ay, bx, by, rect) >= self.radius - DIST_EPS
                   for rect in self.rects)

    def collect_blocked(self, arc_index):
        arc = self.arcs[arc_index]
        blocked = []
        for rect_index, rect in enumerate(self.rects):
            if rect_index == arc_index // 4:
                continue
            blocked.extend(self.blocked_for(arc, rect))
        return blocked

    def blocked_for(self, arc, rect):
        cx, cy = arc[0], arc[1]
        x1, y1, x2, y2 = rect
        radius = self.radius
        events = []
        for (px, py) in ((x1, y1), (x2, y1), (x2, y2), (x1, y2)):
            dx = cx - px
            dy = cy - py
            dist = math.hypot(dx, dy)
            if dist < 1.0e-12 or dist > 2.0 * radius + DIST_EPS:
                continue
            mid_x = (cx + px) / 2.0
            mid_y = (cy + py) / 2.0
            half = math.sqrt(max(0.0, radius * radius - (dist / 2.0) ** 2))
            dir_x = -(py - cy) / dist
            dir_y = (px - cx) / dist
            events.append(norm_angle(math.atan2(mid_y + half * dir_y - cy,
                                                mid_x + half * dir_x - cx)))
            events.append(norm_angle(math.atan2(mid_y - half * dir_y - cy,
                                                mid_x - half * dir_x - cx)))
        lines = ((x1, y1 - radius, x2, y1 - radius),
                 (x2 + radius, y1, x2 + radius, y2),
                 (x1, y2 + radius, x2, y2 + radius),
                 (x1 - radius, y1, x1 - radius, y2))
        for (lx1, ly1, lx2, ly2) in lines:
            line_dx = lx2 - lx1
            line_dy = ly2 - ly1
            length = math.hypot(line_dx, line_dy)
            ux = line_dx / length
            uy = line_dy / length
            nx = -uy
            ny = ux
            signed = (cx - lx1) * nx + (cy - ly1) * ny
            dist = abs(signed)
            if dist > radius + DIST_EPS:
                continue
            foot_x = cx - signed * nx
            foot_y = cy - signed * ny
            if dist >= radius - DIST_EPS:
                events.append(norm_angle(math.atan2(foot_y - cy, foot_x - cx)))
            else:
                half = math.sqrt(max(0.0, radius * radius - dist * dist))
                events.append(norm_angle(math.atan2(foot_y + half * uy - cy,
                                                    foot_x + half * ux - cx)))
                events.append(norm_angle(math.atan2(foot_y - half * uy - cy,
                                                    foot_x - half * ux - cx)))
        result = []
        if not events:
            mid = (arc[2] + arc[3]) / 2.0
            if point_rect_distance(cx + radius * math.cos(mid),
                                   cy + radius * math.sin(mid), rect) < radius - DIST_EPS:
                result.append((arc[2], arc[3]))
            return result
        events.sort()
        unique = []
        for event in events:
            if not unique or abs(event - unique[-1]) > 1.0e-12:
                unique.append(event)
        for index in range(len(unique)):
            start = unique[index]
            end = unique[index + 1] if index + 1 < len(unique) else unique[0] + TWO_PI
            mid = (start + end) / 2.0
            if point_rect_distance(cx + radius * math.cos(mid),
                                   cy + radius * math.sin(mid), rect) < radius - DIST_EPS:
                for shift in (-TWO_PI, 0.0, TWO_PI):
                    lo = max(start + shift, arc[2])
                    hi = min(end + shift, arc[3])
                    if hi > lo:
                        result.append((lo, hi))
        return result

    def interval_blocked(self, arc_index, lo, hi):
        for (start, end) in self.blocked[arc_index]:
            if end > lo + ANGLE_EPS and start < hi - ANGLE_EPS:
                return True
        return False

    def add_point_tangents(self, px, py, point_node):
        point = complex(px, py)
        radius = self.radius
        for arc_index, arc in enumerate(self.arcs):
            center = complex(arc[0], arc[1])
            delta = point - center
            dist = abs(delta)
            if dist < radius - DIST_EPS:
                continue
            if dist <= radius + DIST_EPS:
                angle = math.atan2(delta.imag, delta.real)
                if self.in_arc(angle, arc):
                    clamped = self.clamp_arc(angle, arc)
                    node = self.add_arc_node(arc_index, clamped)
                    self.add_edge(point_node, node, 0.0)
            else:
                base = math.atan2(delta.imag, delta.real)
                spread = math.acos(radius / dist)
                for sign in (-1.0, 1.0):
                    angle = base + sign * spread
                    if not self.in_arc(angle, arc):
                        continue
                    clamped = self.clamp_arc(angle, arc)
                    tx = arc[0] + radius * math.cos(clamped)
                    ty = arc[1] + radius * math.sin(clamped)
                    if self.node_clear(tx, ty) and self.segment_clear(px, py, tx, ty):
                        node = self.add_arc_node(arc_index, clamped)
                        self.add_edge(point_node, node, math.hypot(px - tx, py - ty))

    def try_tangent(self, arc_i, point_a, arc_j, point_b):
        arc_a = self.arcs[arc_i]
        arc_b = self.arcs[arc_j]
        angle_a = math.atan2(point_a.imag - arc_a[1], point_a.real - arc_a[0])
        angle_b = math.atan2(point_b.imag - arc_b[1], point_b.real - arc_b[0])
        if not self.in_arc(angle_a, arc_a) or not self.in_arc(angle_b, arc_b):
            return
        clamped_a = self.clamp_arc(angle_a, arc_a)
        clamped_b = self.clamp_arc(angle_b, arc_b)
        ax = arc_a[0] + self.radius * math.cos(clamped_a)
        ay = arc_a[1] + self.radius * math.sin(clamped_a)
        bx = arc_b[0] + self.radius * math.cos(clamped_b)
        by = arc_b[1] + self.radius * math.sin(clamped_b)
        if not self.node_clear(ax, ay) or not self.node_clear(bx, by):
            return
        if not self.segment_clear(ax, ay, bx, by):
            return
        node_a = self.add_arc_node(arc_i, clamped_a)
        node_b = self.add_arc_node(arc_j, clamped_b)
        self.add_edge(node_a, node_b, math.hypot(ax - bx, ay - by))

    def add_pair_tangents(self, arc_i, arc_j):
        center_a = complex(self.arcs[arc_i][0], self.arcs[arc_i][1])
        center_b = complex(self.arcs[arc_j][0], self.arcs[arc_j][1])
        delta = center_b - center_a
        dist = abs(delta)
        if dist < 1.0e-12:
            return
        unit = delta / dist
        radius = self.radius
        for sign in (-1.0, 1.0):
            normal = sign * unit * 1j
            self.try_tangent(arc_i, center_a + radius * normal,
                             arc_j, center_b + radius * normal)
        if dist >= 2.0 * radius - DIST_EPS:
            ratio = 2.0 * radius / dist
            spread = math.sqrt(max(0.0, 1.0 - ratio * ratio))
            for sign in (-1.0, 1.0):
                normal = ratio * unit + sign * spread * (unit * 1j)
                self.try_tangent(arc_i, center_a + radius * normal,
                                 arc_j, center_b - radius * normal)

    def add_arc_line_tangents(self, arc_index, line_start, line_end,
                              endpoint_first, endpoint_second):
        arc = self.arcs[arc_index]
        line_dx = line_end[0] - line_start[0]
        line_dy = line_end[1] - line_start[1]
        length = math.hypot(line_dx, line_dy)
        if length < 1.0e-12:
            return
        ux = line_dx / length
        uy = line_dy / length
        nx = -uy
        ny = ux
        signed = ((arc[0] - line_start[0]) * nx +
                  (arc[1] - line_start[1]) * ny)
        if abs(abs(signed) - self.radius) > DIST_EPS:
            return
        foot_x = arc[0] - signed * nx
        foot_y = arc[1] - signed * ny
        angle = math.atan2(foot_y - arc[1], foot_x - arc[0])
        if not self.in_arc(angle, arc):
            return
        clamped = self.clamp_arc(angle, arc)
        tx = arc[0] + self.radius * math.cos(clamped)
        ty = arc[1] + self.radius * math.sin(clamped)
        if not self.node_clear(tx, ty):
            return
        arc_node = -1
        for endpoint in (endpoint_first, endpoint_second):
            if endpoint < 0:
                continue
            ex, ey = self.nodes[endpoint]
            if not self.segment_clear(tx, ty, ex, ey):
                continue
            if arc_node < 0:
                arc_node = self.add_arc_node(arc_index, clamped)
            self.add_edge(arc_node, endpoint, math.hypot(tx - ex, ty - ey))

    def add_point_line_edges(self, px, py, point_node, line_start, line_end,
                             endpoint_first, endpoint_second):
        line_dx = line_end[0] - line_start[0]
        line_dy = line_end[1] - line_start[1]
        length = math.hypot(line_dx, line_dy)
        if length < 1.0e-12:
            return
        nx = -line_dy / length
        ny = line_dx / length
        if abs((px - line_start[0]) * nx + (py - line_start[1]) * ny) > DIST_EPS:
            return
        for endpoint in (endpoint_first, endpoint_second):
            if endpoint < 0:
                continue
            ex, ey = self.nodes[endpoint]
            if self.segment_clear(px, py, ex, ey):
                self.add_edge(point_node, endpoint, math.hypot(px - ex, py - ey))

    def dijkstra(self, start, target):
        dist = [INF] * len(self.nodes)
        dist[start] = 0.0
        heap = [(0.0, start)]
        while heap:
            current, node = heapq.heappop(heap)
            if current > dist[node] + 1.0e-12:
                continue
            if node == target:
                return current
            for (other, weight) in self.graph[node]:
                candidate = current + weight
                if candidate < dist[other] - 1.0e-12:
                    dist[other] = candidate
                    heapq.heappush(heap, (candidate, other))
        return dist[target]

    def solve(self, ax, ay, bx, by):
        start = self.add_node(float(ax), float(ay))
        target = self.add_node(float(bx), float(by))
        if self.segment_clear(ax, ay, bx, by):
            self.add_edge(start, target, math.hypot(bx - ax, by - ay))
        self.add_point_tangents(ax, ay, start)
        self.add_point_tangents(bx, by, target)
        endpoints = []
        for arc_index, arc in enumerate(self.arcs):
            ids = []
            for angle in (arc[2], arc[3]):
                x = arc[0] + self.radius * math.cos(angle)
                y = arc[1] + self.radius * math.sin(angle)
                ids.append(self.add_arc_node(arc_index, angle)
                           if self.node_clear(x, y) else -1)
            endpoints.append(ids)
        for rect_index, (x1, y1, x2, y2) in enumerate(self.rects):
            base = rect_index * 4
            sides = (
                (x1, y1 - self.radius, x2, y1 - self.radius,
                 endpoints[base][1], endpoints[base + 1][0], x2 - x1),
                (x2 + self.radius, y1, x2 + self.radius, y2,
                 endpoints[base + 1][1], endpoints[base + 2][0], y2 - y1),
                (x2, y2 + self.radius, x1, y2 + self.radius,
                 endpoints[base + 2][1], endpoints[base + 3][0], x2 - x1),
                (x1 - self.radius, y2, x1 - self.radius, y1,
                 endpoints[base + 3][1], endpoints[base][0], y2 - y1),
            )
            for (sx, sy, ex, ey, first, second, length) in sides:
                if first >= 0 and second >= 0 and self.segment_clear(sx, sy, ex, ey):
                    self.add_edge(first, second, length)
        for arc_i in range(len(self.arcs)):
            for arc_j in range(arc_i + 1, len(self.arcs)):
                self.add_pair_tangents(arc_i, arc_j)
        for arc_index in range(len(self.arcs)):
            for rect_index, (x1, y1, x2, y2) in enumerate(self.rects):
                if arc_index // 4 == rect_index:
                    continue
                base = rect_index * 4
                sides = (
                    ((x1, y1 - self.radius), (x2, y1 - self.radius),
                     endpoints[base][1], endpoints[base + 1][0]),
                    ((x2 + self.radius, y1), (x2 + self.radius, y2),
                     endpoints[base + 1][1], endpoints[base + 2][0]),
                    ((x2, y2 + self.radius), (x1, y2 + self.radius),
                     endpoints[base + 2][1], endpoints[base + 3][0]),
                    ((x1 - self.radius, y2), (x1 - self.radius, y1),
                     endpoints[base + 3][1], endpoints[base][0]),
                )
                for (line_start, line_end, first, second) in sides:
                    self.add_arc_line_tangents(arc_index, line_start, line_end,
                                               first, second)
                    self.add_point_line_edges(ax, ay, start, line_start, line_end,
                                              first, second)
                    self.add_point_line_edges(bx, by, target, line_start, line_end,
                                              first, second)
        for arc_index in range(len(self.arcs)):
            items = sorted(self.entries[arc_index])
            for index in range(len(items) - 1):
                (angle_lo, node_lo) = items[index]
                (angle_hi, node_hi) = items[index + 1]
                if angle_hi - angle_lo > 0.0:
                    if not self.interval_blocked(arc_index, angle_lo, angle_hi):
                        self.add_edge(node_lo, node_hi,
                                      self.radius * (angle_hi - angle_lo))
                else:
                    self.add_edge(node_lo, node_hi, 0.0)
        return self.dijkstra(start, target)


def format_answer(value):
    if value >= 1.0e50:
        return "no solution"
    return f"{value:.6f}"


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        radius = int(tokens[position])
        position += 1
        count = int(tokens[position])
        position += 1
        ax = int(tokens[position])
        ay = int(tokens[position + 1])
        bx = int(tokens[position + 2])
        by = int(tokens[position + 3])
        position += 4
        rects = []
        for _ in range(count):
            rects.append(tuple(int(tokens[position + offset]) for offset in range(4)))
            position += 4
        solver = SaucerPath(radius, rects)
        lines.append(format_answer(solver.solve(ax, ay, bx, by)))
    return "\n".join(lines) + "\n"


def case_text(radius, start, target, rects):
    lines = [f"{radius} {len(rects)}",
             f"{start[0]} {start[1]} {target[0]} {target[1]}"]
    for rect in rects:
        lines.append(" ".join(str(value) for value in rect))
    return "\n".join(lines) + "\n"


def pack(blocks):
    return "".join(blocks)


def valid_point(point, rects, radius):
    return all(point_rect_distance(point[0], point[1], rect) >= radius for rect in rects)


def pick_valid_point(rng, rects, radius, span):
    for _ in range(2000):
        candidate = (rng.randint(-span, span), rng.randint(-span, span))
        if valid_point(candidate, rects, radius):
            return candidate
    return None


def make_random_case(rng, max_rects, span, max_radius):
    for _ in range(80):
        radius = rng.randint(1, max_radius)
        wanted = rng.randint(0, max_rects)
        rects = []
        attempts = 0
        while len(rects) < wanted and attempts < 200:
            attempts += 1
            x1 = rng.randint(-span, span)
            y1 = rng.randint(-span, span)
            x2 = x1 + rng.randint(1, max(1, span // 2))
            y2 = y1 + rng.randint(1, max(1, span // 2))
            if x2 > span or y2 > span:
                continue
            if any(not (x2 < a or c < x1 or y2 < b or d < y1)
                   for (a, b, c, d) in rects):
                continue
            rects.append((x1, y1, x2, y2))
        start = pick_valid_point(rng, rects, radius, span)
        if start is None:
            continue
        target = pick_valid_point(rng, rects, radius, span)
        if target is None:
            continue
        return case_text(radius, start, target, rects)
    return case_text(1, (0, 0), (1, 1), [])


def make_large_case(rng, count, span, radius):
    rects = []
    attempts = 0
    while len(rects) < count and attempts < 20000:
        attempts += 1
        width = rng.randint(2, max(2, span // 10))
        height = rng.randint(2, max(2, span // 10))
        x1 = rng.randint(-span, span - width)
        y1 = rng.randint(-span, span - height)
        x2 = x1 + width
        y2 = y1 + height
        if any(not (x2 < a or c < x1 or y2 < b or d < y1) for (a, b, c, d) in rects):
            continue
        rects.append((x1, y1, x2, y2))
    start = pick_valid_point(rng, rects, radius, span) or (0, 0)
    target = pick_valid_point(rng, rects, radius, span) or (1, 1)
    return case_text(radius, start, target, rects)


def random_block(rng, per_seed):
    return pack(make_random_case(rng, 6, 40, 12) for _ in range(per_seed))


def exhaustive_inputs():
    blocks = []
    for radius in (1, 2):
        for rect in ((0, 0, 2, 2), (-2, -2, 0, 0)):
            for ax in range(-2, 3):
                for ay in range(-2, 3):
                    for bx in range(-2, 3):
                        for by in range(-2, 3):
                            start = (ax, ay)
                            target = (bx, by)
                            if not valid_point(start, [rect], radius):
                                continue
                            if not valid_point(target, [rect], radius):
                                continue
                            blocks.append(case_text(radius, start, target, [rect]))
    return [("small_grid_walk", pack(blocks))]


def slalom_rects():
    rects = []
    for index in range(7):
        x1 = index * 12
        if index % 2 == 0:
            rects.append((x1, 20, x1 + 8, 60))
        else:
            rects.append((x1, -60, x1 + 8, -20))
    return rects


def wall_with_gap_rects():
    rects = []
    for row in range(6):
        y1 = -60 + row * 22
        rects.append((-1000, y1, 1000, y1 + 12))
    return rects


def ring_walls():
    return [(-30, -30, 30, -24), (-30, 24, 30, 30),
            (-30, -23, -24, 23), (24, -23, 30, 23)]


def trap_rects():
    rects = []
    for column in range(5):
        rects.append((column * 8, 10, column * 8 + 6, 30))
    for row in range(4):
        rects.append((-4, 10 + row * 6, 40, 12 + row * 6))
    return rects


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=16000, max_output_bytes=5000)

    assert oracle(SAMPLE) == SAMPLE_OUT
    assert oracle("1 0\n0 0 3 4\n") == "5.000000\n"
    symmetric = "1 2\n-5 -5 8 3\n-2 -2 4 1\n5 -1 9 4\n"
    assert oracle(symmetric) == oracle("1 2\n8 3 -5 -5\n-2 -2 4 1\n5 -1 9 4\n")

    suite.sample(SAMPLE)

    suite.add("02_tiny", "zero_length", "1 0\n0 0 0 0\n")
    suite.add("02_tiny", "no_buildings", "1 0\n0 0 3 4\n")
    suite.add("02_tiny", "touch_one_box", "1 1\n-1 0 3 0\n0 0 2 2\n")
    suite.add("02_tiny", "squeeze_corridor", "2 1\n-2 1 4 1\n0 0 2 2\n")
    suite.add("02_tiny", "negative_zero", "1 0\n-0 -0 0 -0\n")

    suite.add("03_boundary", "radius_one_far", "1 0\n-1000 -1000 1000 1000\n")
    suite.add("03_boundary", "radius_hundred_far", "100 0\n-1000 -1000 1000 1000\n")
    suite.add("03_boundary", "box_at_max_corner",
              "1 1\n998 998 999 999\n999 999 1000 1000\n")
    suite.add("03_boundary", "box_at_max_corner_touch",
              "1 1\n998 1000 997 1000\n999 999 1000 1000\n")
    suite.add("03_boundary", "box_at_min_corner",
              "1 1\n-1000 -1000 -999 -999\n-998 -998 -997 -997\n")
    suite.add("03_boundary", "wide_box", "1 1\n-500 20 500 -20\n-1000 -10 1000 10\n")
    suite.add("03_boundary", "tall_box", "100 1\n-200 -900 200 900\n-10 -1000 10 1000\n")

    suite.add("04_structured", "grid_three",
              pack(case_text(1, (-45, -45), (45, 45),
                             [(x * 10, y * 10, x * 10 + 6, y * 10 + 6)
                              for x in range(-2, 3) for y in range(-2, 3)])))
    suite.add("04_structured", "corridor",
              pack(case_text(1, (-30, 0), (30, 0),
                             [(-30, 2, 30, 6), (-30, -6, 30, -2)])))
    suite.add("04_structured", "row_aligned",
              pack(case_text(2, (-40, 30), (40, 30),
                             [(index * 8 - 40, 0, index * 8 - 36, 20)
                              for index in range(12)])))
    suite.add("04_structured", "nested_c",
              pack(case_text(2, (0, 0), (5, 5),
                             [(-30, -30, 30, -25), (-30, 25, 30, 30),
                              (-30, -30, -25, 30), (25, -10, 30, 30)])))
    suite.add("04_structured", "same_size",
              pack(case_text(1, (-15, -15), (15, 15),
                             [(x, y, x + 4, y + 4)
                              for x in range(-10, 8, 6) for y in range(-10, 8, 6)])))

    suite.add("05_adversarial", "slalom",
              pack(case_text(1, (-8, 0), (80, 0), slalom_rects())))
    suite.add("05_adversarial", "slalom_radius_five",
              pack(case_text(5, (-8, 0), (80, 0), slalom_rects())))
    suite.add("05_adversarial", "channel_exact_straight",
              pack(case_text(5, (-900, -43), (900, -43), wall_with_gap_rects())))
    suite.add("05_adversarial", "channel_enter_exact",
              pack(case_text(5, (0, -100), (900, -43), wall_with_gap_rects())))
    suite.add("05_adversarial", "channel_blocked",
              pack(case_text(6, (-900, -100), (-900, 100), wall_with_gap_rects())))
    suite.add("05_adversarial", "sealed_ring",
              pack(case_text(10, (0, 0), (100, 0), ring_walls())))
    suite.add("05_adversarial", "u_trap",
              pack(case_text(1, (10, 5), (10, 80), trap_rects())))
    suite.add("05_adversarial", "u_trap_outside",
              pack(case_text(1, (10, 5), (60, 5), trap_rects())))
    suite.add("05_adversarial", "ring_of_boxes",
              pack(case_text(1, (-7, -7), (13, 13),
                             [(x * 20 - 40, y * 20 - 40, x * 20 - 34, y * 20 - 34)
                              for x in range(5) for y in range(5)])))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    rng = random.Random(41)
    max_blocks = [make_large_case(rng, 30, 1000, rng.choice([1, 5, 100]))
                  for _ in range(18)]
    suite.add("08_max_input", "eighteen_max_cases", pack(max_blocks))

    rng = random.Random(42)
    output_blocks = []
    for index in range(320):
        radius = 1 + index % 5
        rects = [(-1000 + index, -1000, -990 + index, -990),
                 (900, 900 - index, 910, 910 - index)]
        start = (-999, 999)
        target = (999, -999)
        output_blocks.append(case_text(radius, start, target, rects))
    suite.add("09_max_output", "many_output_lines", pack(output_blocks))

    suite.add("10_format", "extra_spaces",
              "1  0 \n 0 0  3 4 \n")
    suite.add("10_format", "tabs",
              "1\t1\n-5\t-5\t5\t5\n-2\t-2\t2\t2\n")
    suite.add("10_format", "carriage_returns",
              "1 1\r\n-5 -5 5 5\r\n-2 -2 2 2\r\n")
    suite.add("10_format", "blank_lines",
              "\n\n1 1\n\n-5 -5 5 5\n\n-2 -2 2 2\n\n\n")
    suite.add("10_format", "all_on_one_line",
              "1 1 -5 -5 5 5 -2 -2 2 2\n")
    suite.add("10_format", "leading_zeros",
              "001 001\n-005 -005 005 005\n-002 -002 002 002\n")

    suite.add("11_state", "same_twice",
              pack([case_text(2, (-9, -9), (9, 9), [(-3, -3, 3, 3)])] * 2))
    suite.add("11_state", "alternating",
              pack([case_text(1, (-9, -9), (9, 9), [(-3, -3, 3, 3)]),
                    case_text(7, (-9, -9), (9, 9), [(-3, -3, 3, 3)])] * 4))
    suite.add("11_state", "big_then_small",
              pack([make_large_case(random.Random(51), 30, 500, 3),
                    case_text(1, (0, 0), (1, 0), []),
                    make_large_case(random.Random(51), 30, 500, 3)]))

    suite.add("12_numeric", "max_span_radius_hundred",
              pack(case_text(100, (-1000, -1000), (1000, 1000),
                             [(-500, -500, 500, 500)])))
    suite.add("12_numeric", "negative_bounds",
              pack(case_text(1, (-1000, 1000), (1000, -1000),
                             [(-1000, -1000, -900, -900),
                              (900, 900, 1000, 1000)])))
    suite.add("12_numeric", "close_points",
              pack(case_text(1, (0, 0), (1, 0), [(-50, -50, 50, -48), (-50, 48, 50, 50)])))
    suite.add("12_numeric", "long_chain",
              pack(case_text(100, (-1000, 0), (1000, 0),
                             [(index * 60 - 800, -900, index * 60 - 780, 900)
                              for index in range(28)])))

    suite.add("13_long_run", "max_case_repeated",
              pack([make_large_case(random.Random(61 + index), 30, 1000, 100)
                    for index in range(10)]))
    suite.add("13_long_run", "dense_maze",
              pack(case_text(100, (-1000, 0), (1000, 0),
                             [(index * 60 - 900, -1000, index * 60 - 870, 1000)
                              for index in range(30)])))

    suite.add("14_extreme", "combined_maxima",
              pack([make_large_case(random.Random(71 + index), 30, 1000, 100)
                    for index in range(4)]))
    suite.add("14_extreme", "combined_maxima_tight",
              pack(case_text(100, (-1000, -1000), (1000, 1000),
                             [(x * 200 - 900, y * 200 - 900,
                               x * 200 - 900 + 150, y * 200 - 900 + 150)
                              for x in range(9) for y in range(4)][:30])))

    suite.add("15_envelope", "no_trailing_newline",
              "1 0\n0 0 3 4", raw=True)
    suite.add("15_envelope", "crlf", "1 0\r\n0 0 3 4\r\n")
    suite.add("15_envelope", "tabs", "1\t0\n0\t0\t3\t4\n")
    suite.add("15_envelope", "leading_zeros", "0001 000\n0000 0000 0003 0004\n")
    suite.add("15_envelope", "trailing_spaces", "1 0 \n0 0 3 4 \n")
    suite.add("15_envelope", "blank_only_separators", "\n\n\n1 0\n\n\n0 0 3 4\n\n")
    suite.add("15_envelope", "no_newline_after_case",
              "1 1\n-5 -5 5 5\n-2 -2 2 2", raw=True)

    suite.add("17_memory", "max_boxes",
              pack([make_large_case(random.Random(81 + index), 30, 1000, 1)
                    for index in range(6)]))

    suite.add("18_precision", "irrational_chain",
              pack(case_text(37, (-999, 999), (999, -999),
                             [(index * 50 - 800, index * 30 - 800,
                               index * 50 - 760, index * 30 - 760)
                              for index in range(30)])))
    suite.add("18_precision", "tiny_arcs",
              pack(case_text(1, (-1000, 0), (1000, 0),
                             [(-999 + index * 3, -2, -997 + index * 3, 2)
                              for index in range(20)])))
    suite.add("18_precision", "large_magnitudes",
              pack(case_text(99, (-1000, -1000), (1000, 1000),
                             [(-501, -501, 501, 501), (-1000, 998, -990, 1000)])))

    suite.add("20_heuristic_trap", "greedy_near_corner_fails",
              pack(case_text(5, (-60, 0), (60, 0),
                             [(-45, -40, -15, 40), (15, -40, 45, 40)])))
    suite.add("20_heuristic_trap", "u_shape",
              pack(case_text(1, (0, -20), (0, 40), trap_rects())))

    suite.skip("16_recursion",
               "the solution runs an iterative heap Dijkstra over a flat node array, so no call can recurse")
    suite.skip("19_collision",
               "the solution has no hash container; every node is an integer index into plain seq arrays")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
