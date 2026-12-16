from svlang.checkers.skrivregler import SkrivreglerChecker


def test_accepted_away_spellings_are_not_typos():
    checker = SkrivreglerChecker()
    assert checker.check('Ge dig iväg. Dra i väg reglaget. Iväg med dig!') == []
    assert any(h.suggestion == 'i så fall' for h in checker.check('isåfall'))


def test_tp_ordinal_suffix_is_not_split_email():
    c = SkrivreglerChecker()
    assert c.check('Visa den N:e posten, NUMMER:e posten och den 3:e posten.') == []
    hits = c.check('Läs e posten.')
    assert len(hits) == 1
    assert hits[0].suggestion == 'e-posten'


def test_contextual_word_pairs_are_not_sarskrivning():
    checker = SkrivreglerChecker()
    assert checker.check(
        'Program vara förberett. Det hände var dag. En bana för slaget.'
    ) == []


def test_line_break_after_de_is_not_an_indirect_object():
    checker = SkrivreglerChecker()
    assert checker.check('Visa de\n mest aktiva processerna.') == []


def test_comma_before_och_is_not_flagged_without_syntax_analysis():
    checker = SkrivreglerChecker()
    # Isof recommends comma between coordinated main clauses; the same surface
    # pattern can also be a comma error, so it requires syntactic context.
    assert checker.check('De tyska turisterna har varit flera i Danmark än i Norge, och Sverige har haft det lägsta antalet.') == []
    assert checker.check('Jag öppnade filen, och sparade ändringarna.') == []


def test_swedish_punctuation_spacing_is_reported_but_ellipsis_forms_are_allowed():
    checker = SkrivreglerChecker()
    issues = checker.check('Hej ! ( test ) Vänta...')
    assert {issue.suggestion for issue in issues} == {
        'Ta bort mellanslaget före skiljetecknet',
        'Ta bort mellanslaget innanför parentesen',
    }
    assert checker.check('Hej! (test) Vänta…') == []
    assert checker.check('Vänta...') == []
    assert checker.check("Använd 'set auto-load ...' för kommandot.") == []

def test_cli_question_metavariable_is_not_punctuation():
    checker = SkrivreglerChecker()
    assert checker.check('Använd ? för MIME-typer.') == []
    assert any(issue.suggestion == 'Ta bort mellanslaget före skiljetecknet'
               for issue in checker.check('Hej ?'))
    assert checker.check('matris (?) av ? (<felaktigt formaterad beskrivare>)') == []
    assert checker.check('  - ?') == []


def test_cli_help_indentation_is_not_a_double_space():
    checker = SkrivreglerChecker(check_interpunktion=True)
    assert checker.check('  - första posten\n    fortsatt text') == []
    assert any(issue.suggestion == 'Dubbelt mellanslag → enkelt'
               for issue in checker.check('Två  mellanslag i löpande text.'))


def test_swedish_quotes_numbers_percent_and_ranges_are_reported():
    checker = SkrivreglerChecker()
    text = '“Citat” 1.000.000 besökare, 8,65% mellan 11 - 12.'
    suggestions = {issue.suggestion for issue in checker.check(text)}
    assert suggestions == {
        'Använd svenska citattecken ”…”',
        'Gruppera stora tal med mellanslag, inte punkt',
        'Sätt mellanslag före procenttecknet',
        'Använd tankstreck i talintervall',
    }
    assert checker.check('”Citat” 1 000 000 besökare, 8,65 % mellan 11–12.') == []


def test_ipv4_is_not_mistaken_for_a_dotted_thousands_number():
    checker = SkrivreglerChecker()
    suggestions = {issue.suggestion for issue in checker.check("DNS-servern har adressen 255.255.255.255.")}
    assert "Gruppera stora tal med mellanslag, inte punkt" not in suggestions
    suggestions = {issue.suggestion for issue in checker.check("Det blev 1.000.000 besök.")}
    assert "Gruppera stora tal med mellanslag, inte punkt" in suggestions

def test_em_dash_is_not_flagged_as_an_error():
    checker = SkrivreglerChecker()
    # Isof describes dash choice as a matter of emphasis and permits several
    # punctuation choices; a universal em-dash prohibition is too strict.
    assert checker.check('Status — klar. Gäller 11–12 och Homebrew-appen.') == []
    assert checker.check('Status: klar. Gäller 11–12 och Homebrew-appen.') == []


def test_cli_skrivregler_json_catalog_checks_values_not_format(tmp_path, capsys):
    from svlang.cli import main

    catalog = tmp_path / "sv.json"
    catalog.write_text(
        '{\n  "English source": "Hej, och välkommen…"\n}\n', encoding="utf-8"
    )
    assert main(["skrivregler", "--file", str(catalog), "--enable-interpunktion"]) == 0
    assert "Inga skrivregelfel" in capsys.readouterr().out


def test_three_identical_consonants_in_known_compounds():
    checker = SkrivreglerChecker()
    hits = checker.check("Adressspecifika inställningar och processstatus.")
    assert [(h.word, h.suggestion) for h in hits] == [
        ("Adressspecifika", "adresspecifika"),
        ("processstatus", "processtatus"),
    ]
    assert checker.check("Adresspecifika inställningar och processtatus.") == []
    assert checker.check("En glass-skål, PPP och PPPoE.") == []


def test_unknown_triple_consonants_are_warnings_without_auto_correction():
    checker = SkrivreglerChecker()
    hits = checker.check("Visa upppil och ägggula.")
    assert [(h.word, h.suggestion) for h in hits] == [
        ("upppil", "Stryk en av de tre lika konsonanterna eller använd bindestreck mellan sammansättningsleden"),
        ("ägggula", "Stryk en av de tre lika konsonanterna eller använd bindestreck mellan sammansättningsleden"),
    ]
    assert checker.check("Visa uppil, äggula och glass-skål. https://www.example.org PPP PPPoE {ppp}") == []


def test_isof_fjarrresurs_regression():
    checker = SkrivreglerChecker()
    text = "Aktivera fjärrresurs, fjärrresurser, fjärrresursen och fjärrresurserna."
    assert [issue.suggestion for issue in checker.check(text)] == [
        "fjärresurs", "fjärresurser", "fjärresursen", "fjärresurserna",
    ]
    assert checker.check(text.replace("rrr", "rr")) == []
    assert checker.check("En dörrregel.")[0].suggestion == "dörregel"
    assert checker.check("En dörregel och en fjärr-resurs. ``fjärrresurs``") == []


def test_unquoted_local_paths_are_not_triple_consonant_words():
    checker = SkrivreglerChecker()
    assert checker.check('Spara under /config/www/ och /local/filename.') == []
    assert any(issue.word == 'upppil' for issue in checker.check('Visa upppil.'))


def test_temperature_units_use_degree_sign_not_ordinal_sign():
    checker = SkrivreglerChecker()
    issues = checker.check('Kaffetemperatur 90 ºC, vatten 122ºF och mål 18 °C.')
    degree_issues = [issue for issue in issues if issue.word in {'90 ºC', '122ºF'}]
    assert len(degree_issues) == 2
    assert all('gradtecknet °' in issue.suggestion for issue in degree_issues)
    assert checker.check('Välj 90 °C eller 122 °F.') == []


def test_repeated_vowels_get_separate_editorial_advice():
    issues = SkrivreglerChecker().check("Det går lååångsamt. ÅÅÅÅ-MM-DD ``aaa``")
    assert [(i.rule, i.word) for i in issues] == [("upprepning", "lååångsamt")]


def test_date_fields_and_masked_codes_are_not_swedish_words():
    checker = SkrivreglerChecker()
    for sample in ("åååå-mm-dd", "yyyy/MM/dd", "ddmmåååå", "ååååmmdd",
                   "ddd d mmmm", "xxx-xxx", "www.exempel.se/kalllista"):
        assert not [i for i in checker.check(sample) if i.rule in {"stavfel", "upprepning"}]
    issues = checker.check("Ange åååå-mm-dd för en dörrregel eller en upppil.")
    assert [i.word for i in issues if i.rule == "stavfel"] == ["dörrregel", "upppil"]
    assert any(i.rule == "upprepning" for i in checker.check("En lååång dag."))
