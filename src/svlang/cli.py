"""svlang CLI — Swedish NLP toolkit for translators."""

from __future__ import annotations

import argparse
import gettext
import json
import locale
import re
import sys
from pathlib import Path

from svlang import __version__
from svlang.checkers.typescript import TypeScriptSupportUnavailable

TEXTDOMAIN = "svlang"
LOCALEDIR = "/usr/share/locale"
try:
    locale.bindtextdomain(TEXTDOMAIN, LOCALEDIR)
    locale.textdomain(TEXTDOMAIN)
except AttributeError:
    pass
_ = gettext.gettext

# Interpolation syntax is code, not translatable prose. Mask common printf,
# Qt, Python, JavaScript and Transifex placeholders in PO analysis copies so
# names such as ``item`` or ``name`` do not trigger Swedish spelling and
# anglicism warnings. Placeholder integrity is checked separately by the
# localization-format tools.
_PO_ANALYSIS_PLACEHOLDER_RE = re.compile(
    r"%(?:\{\s*[^{}]+\s*\}|\d+\$[@A-Za-z]|\([^)]+\)[#0\- +]*(?:\d+)?(?:\.\d+)?[A-Za-z]|L?\d+|[A-Za-z])"
    r"|\$\{[^{}]+\}|\{\{[^{}]+\}\}|\{\$[^{}]+\}"
    r"|(?<!\{)\{[A-Za-z_][\w .-]*\}(?!\})"
)


def _po_target_for_analysis(source: str, translation: str) -> str:
    """Remove source-defined terminal alignment from a PO target.

    CLI help and diagnostic tables often reserve columns with runs of spaces.
    Those spaces are part of the rendered layout and must be kept in the PO
    file, but they are not Swedish prose and should not trigger the ordinary
    double-space check.  Only normalize a target line when the corresponding
    source line explicitly uses that layout.
    """
    source_lines = source.splitlines()
    target_lines = translation.splitlines()
    normalized: list[str] = []
    for index, target_line in enumerate(target_lines):
        source_line = source_lines[index] if index < len(source_lines) else ""
        if re.search(r"(?:^|\S)[ \t]{2,}", source_line):
            target_line = re.sub(r"[ \t]{2,}", " ", target_line)
        # Command syntax often intentionally uses ASCII ellipses, spaces
        # before punctuation, and padded parentheses. Mask only syntax that
        # the source uses on the same line; ordinary Swedish prose stays
        # subject to the writing-rule checks.
        if "..." in source_line:
            target_line = target_line.replace("...", "…")
        # gettext writes a literal percent as %%. Keep the syntax in the PO
        # file, but exclude it from prose typography checks.
        if "%%" in source_line:
            target_line = target_line.replace("%%", "procent")
        # Keep interpolation values out of linguistic analysis. They remain
        # unchanged in the PO catalog and are validated by format checks.
        if _PO_ANALYSIS_PLACEHOLDER_RE.search(source_line):
            target_line = _PO_ANALYSIS_PLACEHOLDER_RE.sub("värde", target_line)
        # HTML attributes and element names are markup, not visible Swedish
        # prose. Keep the text between tags for language checks, but don't
        # report anglicisms found only in attributes such as
        # ``data-w-tabs-target="trigger"``.
        target_line = re.sub(r"</?[A-Za-z][^>]*>", " ", target_line)
        # XLIFF/Transifex placeholders carry source-code expressions in
        # equiv-text (for example ``${item.name}``). They are not translated
        # prose and must not trigger anglicism or spelling suggestions.
        target_line = re.sub(r"<x\b[^>]*/>", " ", target_line)
        if re.search(r"[ \t]+[.;?]", source_line):
            target_line = re.sub(r"[ \t]+(?=[.;?])", "", target_line)
        # Diagnostics and expression strings can use colon-separated machine
        # syntax, for example ``%s : %s`` and ``A : -A``. If the source uses
        # that exact compact syntax, retain it in the catalog but remove the
        # spacing only in the analysis copy. Ordinary Swedish punctuation is
        # deliberately left visible to the checker.
        if re.search(r"(?:%[A-Za-z]|\b[A-Z])[ \t]+:[ \t]+(?:%[A-Za-z]|[-+]?\S)", source_line):
            target_line = re.sub(
                r"(?<=[A-Za-z%])[ \t]+:[ \t]+(?=[A-Za-z%+\-])", ":", target_line
            )
        if re.search(r"\([ \t]+|[ \t]+\)", source_line):
            target_line = re.sub(r"\([ \t]+", "(", target_line)
            target_line = re.sub(r"[ \t]+\)", ")", target_line)
        # An em dash copied from the source is source-defined punctuation.
        # Keep it in the catalog, but mask it for the target-only Swedish
        # writing check. A target that introduces additional em dashes remains
        # visible to the checker.
        if target_line.count("—") <= source_line.count("—"):
            target_line = target_line.replace("—", "–")
        normalized.append(target_line)
    return "\n".join(normalized)


def _read_analysis_text(path: Path) -> str:
    """Read user-facing target text from a localization file.

    A PO file contains source strings, translator comments and a metadata
    header.  Treating that whole file as Swedish prose makes the language
    checks report English source text as translation defects.  For PO input,
    analyze only non-obsolete target strings (including every plural form).
    Fluent catalogs use their message identifiers as keys, and include
    variables and expressions that are not Swedish prose. Analyze only target
    patterns and retain literal strings in placeables. Other file types remain
    ordinary text files.
    """
    suffix = path.suffix.lower()
    if suffix in {".ts", ".tsx"}:
        source = path.read_text(encoding="utf-8")
        source_without_bom = source.lstrip("\ufeff")
        if suffix == ".ts" and source_without_bom.lstrip(" \t\r\n").startswith(("<?xml", "<TS")):
            from xml.etree import ElementTree as ET

            root = ET.fromstring(source_without_bom)
            if root.tag.rsplit("}", 1)[-1] == "TS":
                targets: list[str] = []
                for translation in root.iter():
                    if translation.tag.rsplit("}", 1)[-1] != "translation":
                        continue
                    if translation.get("type") in {"unfinished", "vanished", "obsolete"}:
                        continue
                    value = "".join(translation.itertext()).strip()
                    if value:
                        targets.append(value)
                return "\n.\n".join(targets)

        from svlang.checkers.typescript import extract_translation_text

        return extract_translation_text(path, source_without_bom)
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))

        def collect_values(value):
            if isinstance(value, str):
                return [value]
            if isinstance(value, dict):
                return [item for child in value.values() for item in collect_values(child)]
            if isinstance(value, list):
                return [item for child in value for item in collect_values(child)]
            return []

        # JSON localization catalogs map source keys to target values. Analyze
        # values only, since keys and indentation are not Swedish prose.
        return "\n.\n".join(collect_values(data))
    if suffix == ".ftl":
        from fluent.syntax import FluentParser, ast

        resource = FluentParser().parse(path.read_text(encoding="utf-8"))
        targets: list[str] = []
        for entry in resource.body:
            if not isinstance(entry, ast.Message) or entry.value is None:
                continue
            elements: list[str] = []
            for element in entry.value.elements:
                if isinstance(element, ast.TextElement):
                    elements.append(element.value)
                elif isinstance(element, ast.Placeable) and isinstance(
                    element.expression, ast.StringLiteral
                ):
                    # A literal such as {"["} is visible to the user. Names,
                    # variables and Fluent expressions are syntax, not prose.
                    elements.append(element.expression.value)
                elif isinstance(element, ast.Placeable):
                    # Keep a neutral Swedish word between the surrounding
                    # text. Removing {$name} altogether would turn
                    # "fel: {$name}:" into "fel: :" and create a false
                    # punctuation warning.
                    elements.append("värde")
            value = "".join(elements).strip()
            if value:
                if entry.id.name.endswith("-usage"):
                    # In command usage syntax, an ASCII ellipsis denotes a
                    # repeated operand, for example ``[FIL]...``. It is not
                    # Swedish prose and must not be reported as typography.
                    value = re.sub(r"(?<=[\]\w])\.\.\.", "…", value)
                targets.append(value)
        return "\n.\n".join(targets)
    if suffix in {".xlf", ".xliff"}:
        from xml.etree import ElementTree as ET

        root = ET.parse(path).getroot()
        targets: list[str] = []
        for element in root.iter():
            if element.tag.rsplit("}", 1)[-1] != "target":
                continue
            # XLIFF target text can contain inline markup. itertext() retains
            # the user-visible text while excluding source strings and XML
            # indentation that would otherwise create false style warnings.
            value = "".join(element.itertext()).strip()
            if value:
                targets.append(value)
        return "\n.\n".join(targets)
    if suffix != ".po":
        return path.read_text(encoding="utf-8")

    import polib

    po = polib.pofile(str(path))
    targets: list[str] = []
    for entry in po:
        if entry.obsolete:
            continue
        if entry.msgstr:
            targets.append(_po_target_for_analysis(entry.msgid, entry.msgstr))
        # Gettext plural form 0 corresponds to the singular source; later
        # forms correspond to msgid_plural. This matters when source strings
        # use deliberate alignment spaces, since style normalization must use
        # the matching source form for each translation.
        targets.extend(
            _po_target_for_analysis(
                entry.msgid if str(index) == "0" else (entry.msgid_plural or entry.msgid),
                value,
            )
            for index, value in entry.msgstr_plural.items() if value
        )
    # PO entries are independent UI strings.  An explicit sentence boundary
    # prevents a run of labels without punctuation from being reported as one
    # artificial, extremely long sentence by the naturalness checker.
    return "\n.\n".join(targets)


_LOCALIZATION_SUFFIXES = {
    ".arb", ".ftl", ".json", ".po", ".resx", ".strings", ".ts", ".tsx", ".xlf", ".xliff",
}


def _analysis_paths(path: Path) -> list[Path]:
    """Return a deterministic list of localization files for *path*.

    ``skrivregler --file`` is commonly used on an exported translation batch.
    Accepting a directory makes that workflow practical while deliberately
    skipping unrelated files such as build artefacts and binary resources.
    """
    if path.is_file():
        return [path]
    return sorted(
        candidate for candidate in path.rglob("*")
        if candidate.is_file() and candidate.suffix.lower() in _LOCALIZATION_SUFFIXES
    )


def _output(data, as_json=False, quiet=False):
    """Output data as JSON or human-readable text."""
    if as_json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    elif not quiet:
        if isinstance(data, str):
            print(data)
        elif isinstance(data, list):
            for line in data:
                print(line)


def _cmd_svengelska(args):
    """Check for anglicisms."""
    from svlang.checkers.svengelska import SvengelskaChecker
    checker = SvengelskaChecker()

    if args.text:
        text = " ".join(args.text)
    elif args.file:
        path = Path(args.file)
        if not path.exists():
            if args.json:
                _output({"error": _("File not found: {path}").format(path=path)}, as_json=True)
            else:
                print(_("File not found: {path}").format(path=path), file=sys.stderr)
            return 2
        text = _read_analysis_text(path)
    else:
        if args.json:
            _output({"error": _("Specify --text or --file")}, as_json=True)
        else:
            print(_("Specify --text or --file"), file=sys.stderr)
        return 2

    hits = checker.check(text)
    if args.json:
        _output({
            "file": getattr(args, 'file', None),
            "hits": [{"word": h.word, "suggestion": h.suggestion, "context": getattr(h, 'context', '')} for h in hits],
            "count": len(hits),
        }, as_json=True)
    elif not args.quiet:
        if not hits:
            source = Path(args.file).name if args.file else _("text")
            print(_("✅ {source}: No anglicisms found.").format(source=source))
        else:
            if args.file:
                print(_("⚠️  {name}: {count} anglicism(s)").format(name=Path(args.file).name, count=len(hits)))
            for h in hits:
                print(_("  ⚠️  «{word}» → {suggestion}").format(word=h.word, suggestion=h.suggestion))
                if hasattr(h, 'context') and h.context:
                    print(f"    ...{h.context}...")

    return 1 if hits else 0


def _cmd_consistency(args):
    """Check translation consistency."""
    from svlang.checkers.consistency import ConsistencyChecker
    checker = ConsistencyChecker(case_sensitive=not args.ignore_case)
    from xml.etree.ElementTree import ParseError
    errors = []

    for path in args.files:
        p = Path(path)
        if not p.exists():
            errors.append(_("File not found: {path}").format(path=p))
            continue
        try:
            if p.suffix == ".po":
                checker.add_po_file(str(p))
            elif p.suffix == ".ts":
                checker.add_ts_file(str(p))
            else:
                errors.append(_("Unsupported format: {suffix} (use .po or .ts)").format(suffix=p.suffix))
        except (OSError, UnicodeError, ParseError) as exc:
            errors.append(f"{p}: {exc}")

    issues = checker.check()

    if args.json:
        _output({
            "issues": [{"source": i.source, "translations": i.translations,
                        "context": i.context, "plural_source": i.plural_source,
                        "plural_index": i.plural_index,
                        "disambiguation": i.disambiguation} for i in issues],
            "count": len(issues),
            "errors": errors,
        }, as_json=True)
    elif not args.quiet:
        if not issues and not errors:
            print(_("✅ All translations are consistent."))
        elif issues:
            print(_("⚠️  {count} inconsistency(ies) found:").format(count=len(issues)))
            print()
            for issue in issues:
                print(_("  Source: «{source}»").format(source=issue.source))
                if issue.context:
                    print(f"    context: {issue.context}")
                if issue.disambiguation:
                    print(f"    comment: {issue.disambiguation}")
                if issue.plural_index is not None:
                    print(f"    plural[{issue.plural_index}]: {issue.plural_source or issue.source}")
                for trans, locs in issue.translations.items():
                    loc_str = ", ".join(locs[:3])
                    if len(locs) > 3:
                        loc_str += f" (+{len(locs) - 3})"
                    print(f"    → «{trans}»  ({loc_str})")
                print()

    if errors:
        if not args.json:
            for error in errors:
                print(error, file=sys.stderr)
        return 2
    return 1 if issues else 0


def _cmd_compound(args):
    """Split compound words."""
    from svlang.checkers.compound import CompoundSplitter
    splitter = CompoundSplitter()

    results = []
    for word in args.words:
        result = splitter.split(word)
        results.append({
            "word": word,
            "is_compound": result.is_compound,
            "parts": result.parts if result.is_compound else [],
        })

    if args.json:
        _output({"results": results}, as_json=True)
    elif not args.quiet:
        for r in results:
            if r["is_compound"]:
                print(f"  {r['word']} → {' + '.join(r['parts'])}")
            else:
                print(_("  {word} → (not a compound)").format(word=r['word']))
    return 0


def _cmd_lix(args):
    """Calculate LIX readability index."""
    from svlang.checkers.readability import LixCalculator
    calc = LixCalculator()

    if args.text:
        text = " ".join(args.text)
    elif args.file:
        path = Path(args.file)
        if not path.exists():
            if args.json:
                _output({"error": _("File not found: {path}").format(path=path)}, as_json=True)
            else:
                print(_("File not found: {path}").format(path=path), file=sys.stderr)
            return 2
        text = _read_analysis_text(path)
    else:
        if args.json:
            _output({"error": _("Specify --text or --file")}, as_json=True)
        else:
            print(_("Specify --text or --file"), file=sys.stderr)
        return 2

    result = calc.calculate(text)
    if args.json:
        _output({
            "lix": result.score,
            "level": result.level,
            "words": result.words,
            "sentences": result.sentences,
            "long_words": result.long_words,
        }, as_json=True)
    elif not args.quiet:
        print(_("  LIX: {score}").format(score=result.score))
        print(_("  Level: {level}").format(level=result.level))
        print(_("  Words: {count}").format(count=result.words))
        print(_("  Sentences: {count}").format(count=result.sentences))
        print(_("  Long words (>6 chars): {count}").format(count=result.long_words))
    return 0


def _cmd_skrivregler(args):
    """Check Swedish writing rules."""
    from svlang.checkers.skrivregler import STYLE_GUIDE, SkrivreglerChecker
    if getattr(args, 'style_guide', False):
        if args.json:
            _output({"style_guide": [
                {"section": section, "automatic": automatic, "review": review}
                for section, automatic, review in STYLE_GUIDE
            ]}, as_json=True)
        elif not args.quiet:
            for section, automatic, review in STYLE_GUIDE:
                print(f"{section}:\n  Automatiskt: {automatic}\n  Granska: {review}")
        return 0
    checker = SkrivreglerChecker(
        check_sarskrivning=not args.disable_sarskrivning,
        check_dedem=not args.disable_dedem,
        check_stavfel=not args.disable_stavfel,
        check_interpunktion=getattr(args, 'enable_interpunktion', False),
    )

    if args.text:
        text = " ".join(args.text)
    elif args.file:
        path = Path(args.file)
        if not path.exists():
            if args.json:
                _output({"error": _("File not found: {path}").format(path=path)}, as_json=True)
            else:
                print(_("File not found: {path}").format(path=path), file=sys.stderr)
            return 2
        paths = _analysis_paths(path)
        if not paths:
            if args.json:
                _output({"error": _("No localization files found: {path}").format(path=path)}, as_json=True)
            else:
                print(_("No localization files found: {path}").format(path=path), file=sys.stderr)
            return 2
        text = "\n.\n".join(_read_analysis_text(candidate) for candidate in paths)
    else:
        if args.json:
            _output({"error": _("Specify --text or --file")}, as_json=True)
        else:
            print(_("Specify --text or --file"), file=sys.stderr)
        return 2

    issues = checker.check(text)

    if args.json:
        _output({
            "file": getattr(args, 'file', None),
            "issues": [
                {"rule": i.rule, "word": i.word, "suggestion": i.suggestion,
                 "line": i.line, "context": i.context}
                for i in issues
            ],
            "count": len(issues),
            "by_rule": {
                rule: len([i for i in issues if i.rule == rule])
                for rule in sorted(set(i.rule for i in issues))
            },
        }, as_json=True)
    elif not args.quiet:
        if not issues:
            source = Path(args.file).name if args.file else _("text")
            print(_("✅ {source}: Inga skrivregelfel hittades.").format(source=source))
        else:
            if args.file:
                print(_("⚠️  {name}: {count} skrivregelfel").format(
                    name=Path(args.file).name, count=len(issues)))
            by_rule: dict[str, list] = {}
            for i in issues:
                by_rule.setdefault(i.rule, []).append(i)
            for rule, items in sorted(by_rule.items()):
                rule_labels = {
                    "sarskrivning": "📝 Särskrivning",
                    "dedem": "🔤 De/dem",
                    "stavfel": "✏️ Stavfel",
                    "interpunktion": "⚙️ Interpunktion",
                }
                print(f"\n  {rule_labels.get(rule, rule)} ({len(items)}):")
                for i in items:
                    print(f"    rad {i.line}: «{i.word}» → {i.suggestion}")

    return 1 if issues else 0


def _cmd_lookup(args):
    """Dictionary lookup."""
    from svlang.checkers.lexicon import SwedishLexicon
    lex = SwedishLexicon()

    if args.reverse:
        results = lex.reverse_lookup(args.word, limit=args.limit)
        if args.json:
            _output({
                "query": args.word,
                "direction": "en→sv",
                "results": [{"word": r.word, "translations": r.translations} for r in results],
            }, as_json=True)
        elif not args.quiet:
            if not results:
                print(_("No Swedish words found for «{word}»").format(word=args.word))
            else:
                print(_("🔍 English «{word}» → Swedish:").format(word=args.word))
                for r in results:
                    print(f"  {r.word} — {', '.join(r.translations)}")
        return 0 if results else 1

    if args.search:
        results = lex.search(args.word, limit=args.limit)
        if args.json:
            _output({
                "query": args.word,
                "type": "prefix",
                "results": [{"word": r.word, "translations": r.translations} for r in results],
            }, as_json=True)
        elif not args.quiet:
            if not results:
                print(_("No words starting with «{word}»").format(word=args.word))
            else:
                for r in results:
                    print(f"  {r.word} — {', '.join(r.translations)}")
        return 0 if results else 1

    result = lex.lookup(args.word)
    if args.json:
        _output({
            "query": args.word,
            "found": result.found,
            "word": result.word if result.found else None,
            "translations": result.translations if result.found else [],
        }, as_json=True)
    elif not args.quiet:
        if result.found:
            print(f"  {result.word} — {', '.join(result.translations)}")
        else:
            print(_("  «{word}» not found in dictionary").format(word=args.word))
    return 0 if result.found else 1


def _cmd_synonyms(args):
    """Look up contextual synonym candidates from Swesaurus."""
    from svlang.checkers.synonyms import SwedishSynonyms

    lexicon = SwedishSynonyms()
    results = lexicon.lookup(args.word, limit=args.limit, min_degree=args.min_degree)
    if args.json:
        _output({
            "query": args.word,
            "source": "Swesaurus / Språkbanken (CC-BY-4.0)",
            "note": "Betydelseberoende och ibland ungefärliga förslag; kontrollera sammanhanget. Gradvärdet är källans värde, inte en sannolikhet.",
            "results": [
                {
                    "word": item.word,
                    "evidence": [
                        {"source": source, "degree": degree}
                        for source, degree in item.evidence
                    ],
                    "sense_pairs": [list(pair) for pair in item.sense_pairs],
                }
                for item in results
            ],
        }, as_json=True)
    elif not args.quiet:
        if not results:
            print(f"Inga synonymförslag hittades för «{args.word}».")
        else:
            print(f"Möjliga synonymer till «{args.word}» (kontrollera sammanhanget):")
            for item in results:
                evidence = ", ".join(f"{source} ({degree})" for source, degree in item.evidence)
                print(f"  {item.word}  [källor och gradvärden: {evidence}]")
            print("Källa: Swesaurus / Språkbanken, CC-BY-4.0. Synonymer kan vara betydelse- och sammanhangsberoende.")
    return 0 if results else 1


def _cmd_check(args):
    """Comprehensive text analysis."""
    from svlang.checkers.frequency import SwedishFrequency
    from svlang.checkers.naturalness import SwedishNaturalness
    from svlang.checkers.compound import CompoundSplitter
    from svlang.checkers.svengelska import SvengelskaChecker
    from svlang.checkers.skrivregler import SkrivreglerChecker

    if args.text:
        text = " ".join(args.text)
    elif args.file:
        path = Path(args.file)
        if not path.exists():
            if args.json:
                _output({"error": _("File not found: {path}").format(path=path)}, as_json=True)
            else:
                print(_("File not found: {path}").format(path=path), file=sys.stderr)
            return 2
        text = _read_analysis_text(path)
    else:
        if args.json:
            _output({"error": _("Specify --text or --file")}, as_json=True)
        else:
            print(_("Specify --text or --file"), file=sys.stderr)
        return 2

    # Run all checks
    freq_analyzer = SwedishFrequency()
    naturalness_analyzer = SwedishNaturalness()
    svengelska_checker = SvengelskaChecker()
    skrivregler_checker = SkrivreglerChecker()

    # Frequency analysis
    rare_words = freq_analyzer.analyze_text(text, threshold=args.frequency_threshold)
    
    # Naturalness analysis
    naturalness = naturalness_analyzer.analyze(text)
    
    # Anglicisms
    anglicisms = svengelska_checker.check(text)
    
    # Writing rules
    writing_issues = skrivregler_checker.check(text)

    if args.json:
        _output({
            "file": getattr(args, 'file', None),
            "naturalness_score": naturalness.score,
            "rare_words": [
                {"word": w.word, "score": w.frequency_score, "rank": w.rank}
                for w in rare_words
            ],
            "naturalness_issues": [
                {"category": i.category, "description": i.description, "severity": i.severity}
                for i in naturalness.issues
            ],
            "anglicisms": [{"word": a.word, "suggestion": a.suggestion} for a in anglicisms],
            "writing_issues": [
                {"rule": i.rule, "word": i.word, "suggestion": i.suggestion, "line": i.line}
                for i in writing_issues
            ],
            "statistics": {
                "sentence_count": naturalness.sentence_count,
                "avg_sentence_length": naturalness.avg_sentence_length,
                "passive_ratio": naturalness.passive_ratio,
                "rare_word_count": len(rare_words),
                "anglicism_count": len(anglicisms),
                "writing_issue_count": len(writing_issues)
            }
        }, as_json=True)
    elif not args.quiet:
        source = Path(args.file).name if args.file else "text"
        print(f"📊 Analyserar {source}...")
        print()
        
        # Naturalness score
        print(f"🎯 Naturlighetspoäng: {naturalness.score:.1f}/10")
        if naturalness.score < 7:
            print("   ⚠️ Låg poäng kan tyda på maskinöversättning eller onaturlig svenska")
        print()
        
        # Statistics
        print(f"📈 Statistik:")
        print(f"   Meningar: {naturalness.sentence_count}")
        print(f"   Genomsnittlig meningslängd: {naturalness.avg_sentence_length:.1f} ord")
        if naturalness.avg_sentence_length > 25:
            print("   ⚠️ Långa meningar kan påverka läsbarheten")
        print()
        
        # Rare words
        if rare_words:
            print(f"🔍 Ovanliga ord ({len(rare_words)}):")
            for word in rare_words[:10]:  # Show top 10
                level = freq_analyzer.get_word_rarity_level(word.frequency_score)
                rank_str = f" (#{word.rank})" if word.rank else " (saknas i frekvenslistan)"
                print(f"   «{word.word}»{rank_str} — {level}")
            if len(rare_words) > 10:
                print(f"   ... och {len(rare_words) - 10} till")
            print()
        
        # Naturalness issues
        if naturalness.issues:
            print(f"⚠️ Naturlighetsproblem ({len(naturalness.issues)}):")
            for issue in naturalness.issues:
                print(f"   {issue.category}: {issue.description}")
                if issue.context:
                    print(f"     Kontext: {issue.context}")
            print()
        
        # Anglicisms  
        if anglicisms:
            print(f"🇬🇧 Anglicismer ({len(anglicisms)}):")
            for a in anglicisms:
                print(f"   «{a.word}» → {a.suggestion}")
            print()
        
        # Writing issues
        if writing_issues:
            print(f"✏️ Skrivregelfel ({len(writing_issues)}):")
            by_rule = {}
            for i in writing_issues:
                by_rule.setdefault(i.rule, []).append(i)
            for rule, items in sorted(by_rule.items()):
                print(f"   {rule}: {len(items)} fel")
                for i in items[:3]:  # Show first 3 per rule
                    print(f"     rad {i.line}: «{i.word}» → {i.suggestion}")
                if len(items) > 3:
                    print(f"     ... och {len(items) - 3} till")
            print()

        # Summary
        total_issues = len(rare_words) + len(naturalness.issues) + len(anglicisms) + len(writing_issues)
        if total_issues == 0:
            print("✅ Inga problem hittades!")
        else:
            print(f"📋 Sammanfattning: {total_issues} problem hittade")

    # Return non-zero if significant issues found
    major_issues = len([i for i in naturalness.issues if i.severity > 0.5]) + len(anglicisms) + len(writing_issues)
    return 1 if major_issues > 0 else 0


def _cmd_freq(args):
    """Word frequency lookup."""
    from svlang.checkers.frequency import SwedishFrequency
    
    freq = SwedishFrequency()
    result = freq.get_frequency_score(args.word)
    
    if args.json:
        _output({
            "word": result.word,
            "found": result.found,
            "frequency_score": result.frequency_score,
            "rank": result.rank,
            "level": freq.get_word_rarity_level(result.frequency_score)
        }, as_json=True)
    elif not args.quiet:
        level = freq.get_word_rarity_level(result.frequency_score)
        if result.found:
            print(f"📊 «{result.word}»")
            print(f"   Rang: #{result.rank} av {freq.total_words}")
            print(f"   Frekvenspoäng: {result.frequency_score:.3f}")
            print(f"   Nivå: {level}")
        else:
            print(f"📊 «{result.word}»")
            print("   Status: Saknas i frekvenslistan (ingen stavningsbedömning)")
            print(f"   Nivå: {level}")
    
    return 0


def _cmd_natural(args):
    """Naturalness analysis."""
    from svlang.checkers.naturalness import SwedishNaturalness
    
    if args.text:
        text = " ".join(args.text)
    else:
        if args.json:
            _output({"error": _("Specify --text")}, as_json=True)
        else:
            print(_("Specify --text"), file=sys.stderr)
        return 2

    analyzer = SwedishNaturalness()
    result = analyzer.analyze(text)
    
    if args.json:
        _output({
            "text": text,
            "score": result.score,
            "sentence_count": result.sentence_count,
            "avg_sentence_length": result.avg_sentence_length,
            "passive_ratio": result.passive_ratio,
            "anglicism_count": result.anglicism_count,
            "issues": [
                {"category": i.category, "description": i.description, "severity": i.severity, "context": i.context}
                for i in result.issues
            ]
        }, as_json=True)
    elif not args.quiet:
        print(f"🎯 Naturlighetspoäng: {result.score:.1f}/10")
        
        # Interpretation
        if result.score >= 8.5:
            print("   ✅ Mycket naturlig svenska")
        elif result.score >= 7.0:
            print("   ✓ Naturlig svenska")
        elif result.score >= 5.0:
            print("   ⚠️ Något onaturlig svenska")
        else:
            print("   ❌ Onaturlig svenska - misstänkt maskinöversättning")
        
        print()
        print(f"📊 Statistik:")
        print(f"   Meningar: {result.sentence_count}")
        print(f"   Genomsnittlig meningslängd: {result.avg_sentence_length:.1f} ord")
        print(f"   Passiv ratio: {result.passive_ratio:.1%}")
        print(f"   Anglicismer: {result.anglicism_count}")
        
        if result.issues:
            print()
            print(f"⚠️ Problem ({len(result.issues)}):")
            for issue in result.issues:
                severity_icon = "🚨" if issue.severity > 0.7 else "⚠️" if issue.severity > 0.3 else "ℹ️"
                print(f"   {severity_icon} {issue.description}")
                if issue.context:
                    print(f"     Kontext: {issue.context}")
    
    return 0


def main(argv: list[str] | None = None):
    parser = argparse.ArgumentParser(
        prog="svlang",
        description=_("🇸🇪 Swedish NLP toolkit for translators"),
    )
    parser.add_argument("-V", "--version", action="version", version=f"svlang {__version__}")
    parser.add_argument("--about", action="store_true", help=_("Show application info and exit"))
    parser.add_argument("--json", "-j", action="store_true", help=_("JSON output"))
    parser.add_argument("--quiet", "-q", action="store_true", help=_("Suppress non-essential output"))
    sub = parser.add_subparsers(dest="command", help=_("Command"))

    # svengelska
    p_sv = sub.add_parser("svengelska", aliases=["sv"], help=_("Find anglicisms"))
    p_sv.add_argument("--text", "-t", nargs="+", help=_("Text to check"))
    p_sv.add_argument("--file", "-f", help=_("File to check"))
    p_sv.set_defaults(func=_cmd_svengelska)

    # consistency
    p_con = sub.add_parser("consistency", aliases=["con"], help=_("Check consistency"))
    p_con.add_argument("files", nargs="+", help=_(".po or .ts files"))
    p_con.add_argument("--ignore-case", "-i", action="store_true")
    p_con.set_defaults(func=_cmd_consistency)

    # compound
    p_comp = sub.add_parser("compound", aliases=["split"], help=_("Split compound words"))
    p_comp.add_argument("words", nargs="+", help=_("Words to split"))
    p_comp.set_defaults(func=_cmd_compound)

    # lix
    p_lix = sub.add_parser("lix", help=_("Calculate LIX readability index"))
    p_lix.add_argument("--text", "-t", nargs="+", help=_("Text to analyze"))
    p_lix.add_argument("--file", "-f", help=_("File to analyze"))
    p_lix.set_defaults(func=_cmd_lix)

    # skrivregler
    p_skriv = sub.add_parser("skrivregler", aliases=["regler", "sr"], help=_("Check Swedish writing rules"))
    p_skriv.add_argument("--text", "-t", nargs="+", help=_("Text to check"))
    p_skriv.add_argument("--file", "-f", help=_("File to check"))
    p_skriv.add_argument("--style-guide", action="store_true", help=_("Show the Swedish style-guide coverage"))
    p_skriv.add_argument("--disable-sarskrivning", action="store_true", help=_("Disable compound split check"))
    p_skriv.add_argument("--disable-dedem", action="store_true", help=_("Disable de/dem check"))
    p_skriv.add_argument("--disable-stavfel", action="store_true", help=_("Disable misspelling check"))
    p_skriv.add_argument("--enable-interpunktion", action="store_true", help=_("Enable punctuation check (off by default)"))
    p_skriv.add_argument("--disable-interpunktion", action="store_true", help=argparse.SUPPRESS)  # back-compat
    p_skriv.set_defaults(func=_cmd_skrivregler)

    # lookup
    p_look = sub.add_parser("lookup", aliases=["ord"], help=_("Look up sv→en (Folkets lexikon)"))
    p_look.add_argument("word", help=_("Word to look up"))
    p_look.add_argument("--reverse", "-r", action="store_true", help=_("Search en→sv"))
    p_look.add_argument("--search", "-s", action="store_true", help=_("Search prefix"))
    p_look.add_argument("--limit", "-n", type=int, default=20, help=_("Max results"))
    p_look.set_defaults(func=_cmd_lookup)

    # synonym candidates
    p_syn = sub.add_parser("synonyms", aliases=["syn", "synonymer"], help=_("Find Swedish synonym candidates"))
    p_syn.add_argument("word", help=_("Swedish word to look up"))
    p_syn.add_argument("--limit", "-n", type=int, default=20, help=_("Maximum number of candidates"))
    p_syn.add_argument("--min-degree", type=int, default=0, help=_("Minimum source degree (not a probability)"))
    p_syn.set_defaults(func=_cmd_synonyms)

    # check (comprehensive analysis)
    p_check = sub.add_parser("check", help=_("Comprehensive text analysis"))
    p_check.add_argument("--text", "-t", nargs="+", help=_("Text to analyze"))
    p_check.add_argument("--file", "-f", help=_("File to analyze"))
    p_check.add_argument("--frequency-threshold", type=float, default=0.7, help=_("Threshold for flagging rare words (0.0-1.0)"))
    p_check.set_defaults(func=_cmd_check)

    # freq (frequency analysis)
    p_freq = sub.add_parser("freq", help=_("Word frequency lookup"))
    p_freq.add_argument("word", help=_("Word to analyze"))
    p_freq.set_defaults(func=_cmd_freq)

    # natural (naturalness analysis)
    p_natural = sub.add_parser("natural", help=_("Text naturalness analysis"))
    p_natural.add_argument("--text", "-t", nargs="+", help=_("Text to analyze"))
    p_natural.set_defaults(func=_cmd_natural)

    args = parser.parse_args(argv)
    if args.about:
        print(f"svlang {__version__}")
        print(_("Swedish NLP toolkit for translators"))
        print()
        print(f"{_('Author')}:     Daniel Nylander <daniel@danielnylander.se>")
        print(f"{_('License')}:    MIT")
        print(f"{_('Website')}:    https://github.com/yeager/svlang")
        print(f"{_('PyPI')}:       https://pypi.org/project/svlang/")
        print(f"{_('Translate')}:  https://app.transifex.com/danielnylander/svlang/")
        return 0
    if not args.command:
        parser.print_help()
        return 0

    try:
        return args.func(args)
    except TypeScriptSupportUnavailable as exc:
        if args.json:
            _output({"error": str(exc)}, as_json=True)
        else:
            print(f"svlang: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
