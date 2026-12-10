from kodopolis.analyze import FileStat, RepoStats
from kodopolis.layout import CELL, build_city, heat


def repo(name, n, changes=0):
    return RepoStats(name, [FileStat(f"src/f{i}.py", 10 * (i + 1), changes + i) for i in range(n)])


def test_heat_scale():
    assert heat(0, 10) == 0 and heat(10, 10) == 1 and 0 < heat(3, 10) < 1
    assert heat(5, 0) == 0


def test_city_is_centered_and_districts_do_not_overlap():
    city = build_city("ktos", [repo("a", 50), repo("b", 9), repo("c", 1), repo("pusty", 0)], generated="dziś")
    names = [d["name"] for d in city["districts"]]
    assert names == ["a", "b", "c"]  # od największej, puste pominięte
    d = city["districts"]
    xs = [x for di in d for x in (di["x"], di["x"] + di["width"])]
    zs = [z for di in d for z in (di["z"], di["z"] + di["depth"])]
    assert abs((min(xs) + max(xs)) / 2) < 1e-6 and abs((min(zs) + max(zs)) / 2) < 1e-6
    for i, p in enumerate(d):
        for q in d[i + 1:]:
            apart = (p["x"] + p["width"] <= q["x"] or q["x"] + q["width"] <= p["x"]
                     or p["z"] + p["depth"] <= q["z"] or q["z"] + q["depth"] <= p["z"])
            assert apart, (p["name"], q["name"])
    assert city["totalFiles"] == 60 and city["maxLines"] == 500


def test_buildings_fit_inside_district():
    city = build_city("ktos", [repo("a", 37, changes=3)])
    d = city["districts"][0]
    for b in d["buildings"]:
        assert CELL / 2 <= b["x"] <= d["width"] - CELL / 2 and CELL / 2 <= b["z"] <= d["depth"] - CELL / 2
        assert 0 <= b["heat"] <= 1
    assert max(b["heat"] for b in d["buildings"]) == 1


def test_empty_city():
    city = build_city("ktos", [])
    assert city["districts"] == [] and city["size"] == 0
