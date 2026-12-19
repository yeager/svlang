"""Tests for the svengelska checker."""

from svlang.checkers.svengelska import SvengelskaChecker


def test_detects_anglicism():
    c = SvengelskaChecker()
    hits = c.check("Vi måste implementera en ny feature")
    words = {h.word.lower() for h in hits}
    assert "implementera" not in words  # established Swedish technical term
    assert "feature" in words


def test_suggestion_exists():
    c = SvengelskaChecker()
    hits = c.check("Ge mig lite feedback")
    assert len(hits) == 1
    assert hits[0].word.lower() == "feedback"
    assert "återkoppling" in hits[0].suggestion


def test_no_false_positives():
    c = SvengelskaChecker()
    hits = c.check("Vi ska uppgradera datorn och uppdatera programmet")
    assert len(hits) == 0  # Both are accepted Swedish


def test_native_address_genitives_and_product_names_are_not_flagged():
    c = SvengelskaChecker()
    assert c.check("Adressens typ anges här.") == []
    assert c.check("Spritt ljus färdas genom dimman.") == []
    assert c.check("Spritens färg påverkas av sprittillverkning.") == []
    assert c.check('Exempelutskriften är "Hello from the Godot Editor!".') == []
    assert c.check(
        "BiDI and Font Features, Accessibility Insights, Inno Setup, "
        "Visual Studio Community and Arm Performance Studio are product or project names."
    ) == []


def test_case_insensitive():
    c = SvengelskaChecker()
    hits = c.check("FEEDBACK från teamet")
    words = {h.word.lower() for h in hits}
    assert "feedback" in words
    # "team" is accepted, should not be flagged
    assert "team" not in words


def test_custom_terms():
    c = SvengelskaChecker(extra_terms={"kodknack": "programmering"})
    hits = c.check("Lite kodknack i kväll")
    assert len(hits) == 1
    assert hits[0].suggestion == "programmering"


def test_plugin_is_flagged_instead_of_accepted_as_swedish():
    c = SvengelskaChecker()
    hits = c.check("Aktivera plugin och plug-in.")
    assert [(h.word.lower(), h.suggestion) for h in hits] == [
        ("plugin", "insticksmodul"),
        ("plug-in", "insticksmodul"),
    ]
    plural = c.check("Inställningen gäller plugins och plug-ins.")
    assert [(h.word.lower(), h.suggestion) for h in plural] == [
        ("plugins", "insticksmoduler"),
        ("plug-ins", "insticksmoduler"),
    ]
    compounds = c.check("Pluginhanteraren och webbläsarpluginen i pluginmodulen är fel.")
    assert [h.word.lower() for h in compounds] == [
        "pluginhanteraren", "webbläsarpluginen", "pluginmodulen",
    ]
    assert all(h.suggestion == "insticksmodul" for h in compounds)
    assert not c.check("Använd EditorPlugin som basklass.")


def test_godot_graphics_anglicisms_are_flagged_but_api_names_are_preserved():
    c = SvengelskaChecker()
    hits = c.check(
        "Spritebildens rotation påverkar spritebilder och tween-sekvensen. "
        "Använd bildark för sprite sheets."
    )
    assert {h.word.lower() for h in hits} >= {
        "spritebildens", "spritebilder", "tween", "sprite sheets",
    }
    assert c.check("Sprite2D, AnimatedSprite2D och SpriteFrames är API-namn.") == []


def test_godot_mesh_and_illumination_terms_are_flagged_but_api_names_are_preserved():
    c = SvengelskaChecker()
    hits = c.check("Meshes behöver global illumination och ett navigeringsmesh.")
    assert {h.word.lower() for h in hits} == {
        "meshes", "global illumination", "navigeringsmesh",
    }
    assert c.check(
        "MeshInstance3D, MultiMesh, NavigationMesh, CSGMesh3D och meshoptimizer är namn."
    ) == []


def test_common_godot_anglicisms_are_not_silently_accepted():
    c = SvengelskaChecker()
    hits = c.check(
        "The community reviews assets in the editor. Blend shapes, skinning, "
        "lightmapping, in-betweening and vertices use global illumination."
    )
    assert {h.word.lower() for h in hits} >= {
        "community", "assets", "editor", "blend shapes", "skinning",
        "lightmapping", "in-betweening", "vertices", "global illumination",
    }
    assert c.check("EditorPlugin and AssetLib are Godot API names.") == []


def test_tween_terms_do_not_match_between_and_preserve_api_class_names():
    c = SvengelskaChecker()
    assert [(h.word, h.suggestion) for h in c.check("Comparison between two values.")] == [
        ("between", "mellan"),
    ]
    assert [(h.word, h.suggestion) for h in c.check("The term in-betweening is English.")] == [
        ("in-betweening", "animering mellan nyckelbilder"),
    ]
    assert c.check("Tweenern avslutas automatiskt.")[0].suggestion == "interpoleringsobjektet"
    assert c.check("Tween, Tweener and CallbackTweener are API classes.") == []


def test_inflected_forms():
    c = SvengelskaChecker()
    # Plural
    hits = c.check("Alla stakeholders var nöjda")
    assert any(h.word.lower() == "stakeholders" for h in hits)
    # Definite
    hits = c.check("Feedbacken var bra")
    assert any("feedback" in h.word.lower() for h in hits)
    # Swedish inflection of a non-established anglicism
    hits = c.check("Vi reviewerade lösningen")
    assert any("review" in h.word.lower() for h in hits)

    # Swedish verb conjugation
    hits = c.check("Vi monitorerade lösningen")
    assert any("monitorer" in h.word.lower() for h in hits)
    assert c.check("Vi implementerade lösningen") == []


def test_empty_text():
    c = SvengelskaChecker()
    assert c.check("") == []


def test_term_count():
    c = SvengelskaChecker()
    assert c.term_count > 50


def test_swedish_blockera_forms_are_not_anglicisms():
    """Native Swedish blockera forms must not match English blocker."""
    checker = SvengelskaChecker()
    assert checker.check("Trafiken är blockerad och blockeringen kan tas bort.") == []
    assert checker.check("Ange IP-adresser och serveradresser.") == []

def test_tp_technical_forms_are_not_english_stems():
    c = SvengelskaChecker()
    assert c.check('Processen blockerar. Icke-blockerande I/O. HTML-taggar och taggen.') == []
    assert c.check('Detta är en blocker')[0].suggestion == 'hinder'
    assert SvengelskaChecker(extra_terms={'taggar': 'egna etiketter'}).check('taggar')


def test_command_flags_are_literal_but_prose_is_checked():
    c = SvengelskaChecker()
    hits = c.check('Använd --backup, --enable-x86-feature och --ignore-backups för backup.')
    assert [h.word for h in hits] == ['backup']
