"""Vorgeschlagene Schlagwörter: Begriffsliste, Auswahl, Katalog und Abgleich."""

from pathlib import Path

import numpy as np
import pytest
from PIL import Image
from test_ui import make_video

from dip_workbench import assets, indexer, keywords, ml
from dip_workbench.catalog import Catalog


MODEL_TERMS = set((Path(__file__).parent / "ram_tags.txt").read_text().splitlines())


def test_terms_exist_in_model():
    names = [name for terms in keywords.TERMS.values() for name in terms]
    assert not [name for name in names if name not in MODEL_TERMS]
    assert not set(keywords.DERIVED) & set(keywords.TERMS)
    # kein Begriff und kein Schlüssel doppelt
    assert len({label.casefold() for label in keywords.LABELS.values()}) == len(keywords.LABELS)


def test_people_are_not_classified():
    names = {name for terms in keywords.TERMS.values() for name in terms}
    assert not names & {"man", "woman", "boy", "girl", "senior", "adult", "doctor", "nurse", "religion"}


def test_choose_uses_limits_and_prefers_specific_terms():
    terms = {"sky": [0], "dog": [1, 2], "cat": [3], "sea": [4]}
    values = np.array([0.99, 0.2, 0.8, 0.5, 0.9])
    limits = np.array([0.5, 0.5, 0.6, 0.7, 0.5])
    found = ml.choose(values, limits, terms, 8)
    assert [key for key, _ in found] == ["sea", "dog", "sky"]  # „Himmel“ ist allgemein, „Katze“ zu unsicher
    assert len(ml.choose(values, limits, terms, 2)) == 2


def test_one_or_several_people():
    score = dict.fromkeys(("person", "man", "woman", "child", "boy", "girl"), 0.9)
    kind = lambda hits, faces=0: (ml.people(set(hits), score, faces) or (None,))[0]  # noqa: E731
    assert kind([]) is None
    assert kind([], faces=1) == "person" and kind(["man"], faces=2) == "group"
    assert kind(["person", "man"]) == "person"  # zum Beispiel von hinten
    assert kind(["man", "woman"]) == "group" and kind(["couple"]) == "group"
    assert kind(["person"]) == "group" and kind(["person", "crowd"]) == "group"


def test_kind_of_sky():
    def picture(top, clouds=()):
        im = Image.new("RGB", (400, 300), (60, 90, 40))
        im.paste(top, (0, 0, 400, 150))
        for box in clouds:
            im.paste((235, 235, 238), box)
        return im
    kind = lambda im, score=0.6, hits=(): (ml.sky(set(hits), {"sky": score}, im) or (None,))[0]  # noqa: E731
    blue, gray = (90, 150, 220), (205, 208, 212)
    assert kind(picture(blue)) == "blue sky"
    assert kind(picture(gray)) == "cloudy"
    assert kind(picture(blue, [(0, 0, 200, 150)])) == "partly cloudy"
    assert kind(picture((60, 90, 40))) is None  # keine Himmelsfläche
    assert kind(picture(gray), score=0.3) is None  # helle Decke
    assert kind(picture(blue), hits=["sunset"]) is None and kind(picture(blue), hits=["twilight"]) is None


def test_new_terms_evaluate_again(library, monkeypatch):
    catalog, root, run = library
    run()
    catalog.reject_suggestion([str(root / "0.jpg")], "dog")
    monkeypatch.setattr(keywords, "VERSION", keywords.VERSION + 1)
    run()
    assert len(FakeTagger.calls) == 6
    assert len(catalog.suggested("dog")) == 2  # Verworfenes bleibt verworfen


class FakeTagger:
    def __init__(self, _dir):
        pass

    def suggest(self, images, faces=0):
        FakeTagger.calls.append(len(images))
        return [("dog", 0.9), ("cat", 0.8)]


@pytest.fixture
def library(tmp_path, monkeypatch):
    root = tmp_path / "Bilder"
    root.mkdir()
    for n in range(2):
        Image.effect_noise((60 + n, 40), 50).convert("RGB").save(root / f"{n}.jpg")
    make_video(root / "film.mp4")
    FakeTagger.calls = []
    monkeypatch.setattr(indexer, "TagModel", FakeTagger)
    monkeypatch.setattr(assets, "available", lambda _dir, key: key == "tags")
    catalog = Catalog(tmp_path / "catalog.db")
    catalog.add_root(str(root))
    run = lambda: indexer.run(catalog, tmp_path / "m", lambda *_: None, lambda: False)  # noqa: E731
    return catalog, root, run


def test_index_suggests_once_for_photos_and_videos(library):
    catalog, root, run = library
    assert run()
    assert len(FakeTagger.calls) == 3 and max(FakeTagger.calls) > 1  # aus dem Video mehrere Bilder
    assert {key: n for key, n, _ in catalog.suggestion_counts()} == {"dog": 3, "cat": 3}
    assert catalog.suggestion_number() == 2
    assert catalog.tag_counts() == []  # nur Vorschläge, keine Schlagwörter
    run()
    assert len(FakeTagger.calls) == 3


def test_decided_suggestions_stay_decided(library):
    catalog, root, run = library
    first, second = str(root / "0.jpg"), str(root / "1.jpg")
    catalog.ensure(second)
    catalog.add_tags([second], ["hund"])  # schon von Hand vergeben
    run()
    assert catalog.suggestions([second]) == [("cat", 1)]
    assert catalog.accept_suggestion([first, second], "dog") == 1
    assert catalog.reject_suggestion([first], "cat") == 1
    assert list(catalog.info([first])[first].tags) == ["Hund"]
    catalog.remove_tag([first], "Hund")
    Image.effect_noise((90, 40), 50).convert("RGB").save(first)  # geändert, wird neu ausgewertet
    run()
    assert len(FakeTagger.calls) == 4
    assert catalog.suggestions([first]) == []


def test_many_files_at_once(library):
    catalog, root, run = library
    run()
    paths = catalog.suggested("dog")
    assert len(paths) == 3
    assert catalog.accept_suggestion(paths, "dog") == 3
    assert catalog.suggested("dog") == [] and len(catalog.tagged("Hund")) == 3
