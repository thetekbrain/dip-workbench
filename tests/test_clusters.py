import random
import time

from dip_workbench.clusters import MAX_ZOOM, MIN_ZOOM, Clusters


def test_groups_split_when_zooming_in():
    places = {"Berlin": (52.52, 13.405), "Potsdam": (52.39, 13.064), "Wien": (48.208, 16.373),
              "Lima": (-12.05, -77.04)}
    located = [(f"{name}{i}", lat + i * 0.001, lon) for name, (lat, lon) in places.items() for i in range(5)]
    clusters = Clusters(located)
    assert len(clusters) == 20
    counts = []
    for level in range(MIN_ZOOM, MAX_ZOOM + 1):
        nodes = clusters.levels[level][0]
        assert sorted(p for n in nodes for p in n.all_paths()) == sorted(p for p, *_ in located)
        assert sum(n.count for n in nodes) == 20
        assert all(n.at(level) is n for n in nodes)
        counts.append(len(nodes))
        if level > MIN_ZOOM:  # jede Gruppe geht genau in einer der gröberen Stufe auf
            coarse = set(map(id, clusters.levels[level - 1][0]))
            assert all(id(n.at(level - 1)) in coarse for n in nodes)
    assert counts == sorted(counts) and counts[0] == 2 and counts[-1] == 20
    assert clusters.leaf_of["Lima0"].at(MIN_ZOOM).count == 5


def test_same_place_and_speed():
    clusters = Clusters([("a", 50, 10), ("b", 50, 10)])
    assert [n.count for n in clusters.levels[MAX_ZOOM][0]] == [2]
    assert len(Clusters()) == 0 and Clusters().visible(5, 0, 0, 1, 1) == []
    dice = random.Random(1)
    many = [(str(i), dice.gauss(50, 5), dice.gauss(10, 8)) for i in range(20_000)]
    start = time.perf_counter()
    clusters = Clusters(many)
    assert time.perf_counter() - start < 8
    print("20000 Fotos:", round(time.perf_counter() - start, 2), "s")
    assert sum(n.count for n in clusters.levels[6][0]) == 20_000
