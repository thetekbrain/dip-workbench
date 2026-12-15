"""Fotos auf der Karte je Zoomstufe zu Gruppen zusammenfassen.

Von der höchsten Stufe abwärts werden nahe Gruppen verschmolzen. Jede Gruppe kennt ihre
Teile, deshalb kann die Karte zeigen, wie sie sich beim Hineinzoomen auseinanderzieht.
"""

from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Iterable

import numpy as np

TILE = 256
MIN_ZOOM, MAX_ZOOM = 2, 18
_RADIUS = 60  # Bildpunkte, in denen Gruppen verschmelzen


def project(lat: float, lon: float) -> tuple[float, float]:
    """Web-Mercator auf 0..1."""
    lat = max(-85.05, min(85.05, lat))
    y = math.asinh(math.tan(math.radians(lat)))
    return (lon + 180) / 360, (1 - y / math.pi) / 2


class Node:
    """Eine Gruppe; sie besteht ab Zoomstufe „level“ und geht darunter in „parent“ auf."""

    __slots__ = ("x", "y", "count", "children", "paths", "level", "parent")

    def __init__(self, x: float, y: float, count: int, children=(), paths=()):
        self.x, self.y, self.count = x, y, count
        self.children, self.paths = children, paths
        self.level, self.parent = MIN_ZOOM, None

    def leaves(self) -> list[Node]:
        found, stack = [], [self]
        while stack:
            node = stack.pop()
            if node.children:
                stack.extend(reversed(node.children))
            else:
                found.append(node)
        return found

    def all_paths(self) -> list[str]:
        return [path for leaf in self.leaves() for path in leaf.paths]

    def cover(self) -> str:
        node = self
        while node.children:
            node = node.children[0]
        return node.paths[0]

    def bounds(self) -> tuple[float, float, float, float]:
        leaves = self.leaves()
        xs, ys = [n.x for n in leaves], [n.y for n in leaves]
        return min(xs), min(ys), max(xs), max(ys)

    def at(self, level: int) -> Node:
        """Die Gruppe, die diese auf einer niedrigeren Zoomstufe enthält."""
        node = self
        while node.level > level and node.parent:
            node = node.parent
        return node


class Clusters:
    def __init__(self, located: Iterable[tuple[str, float, float]] = ()):
        spots = defaultdict(list)
        for path, lat, lon in located:
            spots[project(lat, lon)].append(path)
        nodes = [Node(x, y, len(paths), paths=tuple(paths)) for (x, y), paths in spots.items()]
        self.leaf_of = {path: node for node in nodes for path in node.paths}
        self.levels: dict[int, tuple[list[Node], np.ndarray, np.ndarray]] = {}
        for level in range(MAX_ZOOM, MIN_ZOOM - 1, -1):
            nodes = _merge(nodes, level)
            self.levels[level] = (nodes, np.array([n.x for n in nodes]), np.array([n.y for n in nodes]))

    def __len__(self) -> int:
        return len(self.leaf_of)

    def visible(self, level: int, left: float, top: float, right: float, bottom: float) -> list[Node]:
        nodes, xs, ys = self.levels[level]
        hit = (xs >= left) & (xs <= right) & (ys >= top) & (ys <= bottom)
        return [nodes[i] for i in np.flatnonzero(hit)]

    def bounds(self) -> tuple[float, float, float, float]:
        leaves = self.leaf_of.values()
        return (min(n.x for n in leaves), min(n.y for n in leaves),
                max(n.x for n in leaves), max(n.y for n in leaves))


def _merge(nodes: list[Node], level: int) -> list[Node]:
    radius = _RADIUS / (TILE * 2 ** level)
    cells = defaultdict(list)
    for index, node in enumerate(nodes):
        cells[int(node.x / radius), int(node.y / radius)].append(index)
    used = [False] * len(nodes)
    result = []
    # Große Gruppen ziehen kleine an, nicht umgekehrt
    for index in sorted(range(len(nodes)), key=lambda i: -nodes[i].count):
        if used[index]:
            continue
        used[index] = True
        node, members = nodes[index], [nodes[index]]
        cx, cy = int(node.x / radius), int(node.y / radius)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for other in cells.get((cx + dx, cy + dy), ()):
                    if not used[other] and math.hypot(nodes[other].x - node.x,
                                                      nodes[other].y - node.y) < radius:
                        used[other] = True
                        members.append(nodes[other])
        if len(members) == 1:
            result.append(node)
            continue
        count = sum(m.count for m in members)
        group = Node(sum(m.x * m.count for m in members) / count,
                     sum(m.y * m.count for m in members) / count, count, children=tuple(members))
        for member in members:
            member.level, member.parent = level + 1, group
        result.append(group)
    return result
