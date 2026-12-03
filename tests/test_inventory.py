import numpy as np
from backend.physics.inventory import Tag, run_inventory


def make_tags(n, distance=0.01):
    return [Tag(uid=f"T{i}", distance=distance) for i in range(n)]


def test_single_close_tag_is_identified():
    identified, events = run_inventory(make_tags(1), rng=np.random.default_rng(1))
    assert [t.uid for t in identified] == ["T0"]
    assert sum(e["outcome"] == "read" for e in events) == 1


def test_many_close_tags_are_all_identified():
    identified, _ = run_inventory(make_tags(20), rng=np.random.default_rng(2))
    assert len(identified) == 20


def test_each_tag_is_identified_only_once():
    identified, _ = run_inventory(make_tags(20), rng=np.random.default_rng(3))
    uids = [t.uid for t in identified]
    assert len(uids) == len(set(uids))


def test_out_of_range_tags_are_never_identified():
    identified, _ = run_inventory(make_tags(5, distance=0.20), rng=np.random.default_rng(4))
    assert identified == []


def test_more_tags_cause_more_collisions():
    def collisions(n):
        _, events = run_inventory(make_tags(n), rng=np.random.default_rng(5))
        return sum(e["outcome"] == "collision" for e in events)
    assert collisions(30) > collisions(2)


def test_same_seed_gives_same_events():
    _, a = run_inventory(make_tags(10), rng=np.random.default_rng(7))
    _, b = run_inventory(make_tags(10), rng=np.random.default_rng(7))
    assert a == b