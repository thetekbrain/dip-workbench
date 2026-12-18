"""Bedingungen mit UND, ODER und NICHT, Filter und der Baustein „Verschieben“ mit WENN/DANN/SONST."""

import os

from dip_workbench import organize, workflows
from dip_workbench.catalog import Catalog
from dip_workbench.workflows import Condition, Facts, Move, Rule, Step
from test_core import photo
from test_ui import make_video


def test_conditions_and_before_or():
    iphone = Facts("photo", 5, 1, "Apple iPhone 13 Pro", 2024, ("Urlaub",), "IMG_1.HEIC")
    film = Facts("video", 0, 0, "", 2022, (), "clip.mov")
    is_video = Condition("kind", "is", "video")
    stars = Condition("rating", "ge", 4)
    apple = Condition("camera", "contains", "iphone")
    assert workflows.matches((), film)
    assert workflows.matches((apple, stars), iphone) and not workflows.matches((apple, stars), film)
    # (iPhone UND 4 Sterne) ODER Video
    either = (apple, stars, Condition("kind", "is", "video", join="or"))
    assert workflows.matches(either, iphone) and workflows.matches(either, film)
    assert not workflows.matches((Condition("kind", "is", "video", negate=True),), film)
    assert workflows.matches((Condition("tag", "has", "urlaub"), Condition("year", "le", 2024),
                              Condition("name", "contains", ".heic"), Condition("label", "is", 1)), iphone)
    assert not workflows.matches((is_video, Condition("year", "ge", 2023)), film)


def test_steps_are_validated_and_round_trip():
    move = Move("/Fotos", (Rule((Condition("kind", "is", "video"),), "Videos/{jahr}"),), "{jahr}/{monat}")
    assert workflows.load_move(workflows.dump_move(move)) == move
    assert Step("move", workflows.dump_move(move)).valid()
    assert Step("move", workflows.DEFAULT_MOVE).valid() is False  # noch ohne Zielordner
    assert not Step("move", workflows.dump_move(Move("/Fotos"))).valid()  # weder Regel noch SONST
    assert not Step("move", workflows.dump_move(Move("/Fotos", (Rule((), "x"),)))).valid()
    assert Step("filter", workflows.DEFAULT_FILTER).valid()
    assert not Step("filter", workflows.dump_conditions((Condition("camera", "is", " "),))).valid()
    assert not Step("filter", workflows.dump_conditions((Condition("rating", "contains", 4),))).valid()
    assert not Step("filter", "kaputt").valid()


def test_filter_and_move_in_preview_and_execution(tmp_path):
    inbox = tmp_path / "Eingang"
    inbox.mkdir()
    star = photo(inbox / "stern.jpg", taken="2024:05:17 10:00:00")
    plain = photo(inbox / "normal.jpg", taken="2023:01:02 10:00:00")
    make_video(inbox / "film.mp4")
    film = str(inbox / "film.mp4")
    (inbox / "stern.jpg.xmp").write_text("<x/>")
    catalog = Catalog(tmp_path / "catalog.db")
    catalog.set_rating([star], 5)
    catalog.set_rating([plain, film], 0)
    library = tmp_path / "Bibliothek"
    move = Move(str(library), (Rule((Condition("rating", "ge", 4),), "Beste/{jahr}"),
                               Rule((Condition("kind", "is", "photo"),), "{jahr}")), "")
    steps = (Step("filter", workflows.dump_conditions((Condition("kind", "is", "raw", negate=True),))),
             Step("move", workflows.dump_move(move)), Step("tag", "Sortiert"))
    selected = (star, plain, film)
    preview = catalog.preview_workflow(selected, steps)
    effect = preview.effects[1]
    assert set(preview.effects[0].paths) == set(selected)
    assert dict(preview.moves) == {star: str(library / "Beste" / "2024" / "stern.jpg"),
                                   plain: str(library / "2023" / "normal.jpg")}
    assert effect.unmatched == 1 and effect.skipped == 0  # das Video passt auf keine Regel
    assert catalog.execute_workflow(selected, steps, preview)
    done, errors = organize.run(list(preview.moves), catalog.moved)
    assert not errors and len(done) == 2
    target = str(library / "Beste" / "2024" / "stern.jpg")
    assert os.path.exists(target + ".xmp") and os.path.exists(film)
    assert catalog.info([target])[target].tags == ("Sortiert",) and catalog.info([target])[target].rating == 5
    # Danach liegt alles richtig: nichts mehr zu verschieben
    again = catalog.preview_workflow((target, str(library / "2023" / "normal.jpg"), film), steps)
    assert again.moves == () and again.effects[1].existing == 2
    catalog.close()


def test_move_skips_files_without_date(tmp_path):
    from PIL import Image
    loose = tmp_path / "ohne.png"
    Image.new("RGB", (8, 8)).save(loose)
    catalog = Catalog(tmp_path / "catalog.db")
    steps = (Step("move", workflows.dump_move(Move(str(tmp_path / "Ziel"), (), "{jahr}"))),)
    effect = catalog.preview_workflow((str(loose),), steps).effects[0]
    assert effect.paths == () and effect.skipped == 1
    two = (Step("move", steps[0].value), Step("move", steps[0].value))
    try:
        catalog.preview_workflow((str(loose),), two)
    except ValueError as error:
        assert "nur einmal" in str(error)
    else:
        raise AssertionError("zwei Verschiebungen dürfen nicht durchgehen")
    catalog.close()


def test_lens_and_iptc_conditions():
    facts = Facts("photo", lens="XF 35mm F1.4 R", texts=(("copyright", "© Ada"), ("creator", "Ada Muster")))
    assert workflows.matches((Condition("lens", "contains", "35mm"),), facts)
    assert workflows.matches((Condition("iptc", "present", "", key="copyright"),), facts)
    assert workflows.matches((Condition("iptc", "present", "", negate=True, key="title"),), facts)  # Titel fehlt
    assert workflows.matches((Condition("iptc", "is", "ada muster", key="creator"),), facts)
    assert not workflows.matches((Condition("iptc", "contains", "bea", key="creator"),), facts)
    filtered = Step("filter", workflows.dump_conditions((Condition("iptc", "present", "", key="copyright"),)))
    assert filtered.valid() and workflows.load_conditions(filtered.value)[0].key == "copyright"
    assert not Step("filter", workflows.dump_conditions((Condition("iptc", "present", "", key="quatsch"),))).valid()
    assert not Step("filter", workflows.dump_conditions((Condition("iptc", "is", "", key="creator"),))).valid()


def test_template_step_shows_and_applies_changes(tmp_path):
    images = [photo(tmp_path / f"{name}.jpg") for name in ("mit", "ohne")]
    make_video(tmp_path / "film.mp4")
    film = str(tmp_path / "film.mp4")
    catalog = Catalog(tmp_path / "catalog.db")
    catalog.set_text([images[0]], "copyright", "© Ada")
    template = Step("iptc", workflows.dump_template("Studio", {"copyright": "© Ada", "creator": "Ada"}))
    assert template.valid() and not Step("iptc", workflows.dump_template("Leer", {"creator": ""})).valid()
    # Nur Dateien ohne Copyright bekommen die Vorlage
    missing = Step("filter", workflows.dump_conditions((Condition("iptc", "present", "", negate=True,
                                                                  key="copyright"),)))
    selected = (*images, film)
    preview = catalog.preview_workflow(selected, (missing, template))
    effect = preview.effects[1]
    assert set(effect.paths) == {images[1], film} and effect.existing == 0
    assert {(os.path.basename(c.path), c.field) for c in effect.changes} == {
        ("ohne.jpg", "copyright"), ("ohne.jpg", "creator"), ("film.mp4", "copyright"), ("film.mp4", "creator")}
    assert catalog.execute_workflow(selected, (missing, template), preview)
    texts = catalog.texts(list(selected))
    assert texts[film] == {"copyright": "© Ada", "creator": "Ada"} and "creator" not in texts[images[0]]
    assert catalog.preview_workflow(selected, (template,)).effects[0].paths == (images[0],)  # dort fehlt der Ersteller
    catalog.close()
