"""Swedish synonym candidates from Språkbanken's Swesaurus."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SynonymCandidate:
    """A candidate alternative with the evidence retained from Swesaurus."""

    word: str
    evidence: tuple[tuple[str, int], ...]
    sense_pairs: tuple[tuple[str, str], ...]

    @property
    def max_degree(self) -> int:
        return max((degree for _, degree in self.evidence), default=0)

    @property
    def degrees(self) -> tuple[int, ...]:
        return tuple(sorted({degree for _, degree in self.evidence}, reverse=True))

    @property
    def sources(self) -> tuple[str, ...]:
        return tuple(sorted({source for source, _ in self.evidence}))


class SwedishSynonyms:
    """Look up direct synonym relations; do not treat them as interchangeable.

    Swesaurus is a fuzzy, sense-based wordnet. A relation is a sourced
    candidate, not a claim that two words fit every context.
    """

    def __init__(self, path: str | Path | None = None):
        self.path = Path(path) if path else Path(__file__).parent.parent / "data" / "swedish_synonyms.tsv"
        self._data: dict[str, dict[str, dict[str, set]]] = defaultdict(
            lambda: defaultdict(lambda: {"evidence": set(), "senses": set()})
        )
        if not self.path.exists():
            return
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if not line or line.startswith("#") or line.startswith("word\t"):
                continue
            fields = line.split("\t")
            if len(fields) != 6:
                continue
            left, right, source, degree, left_sense, right_sense = fields
            try:
                score = int(degree)
            except ValueError:
                score = 0
            self._add(left, right, source, score, left_sense, right_sense)
            self._add(right, left, source, score, right_sense, left_sense)

    def _add(self, word: str, candidate: str, source: str, degree: int,
             word_sense: str, candidate_sense: str) -> None:
        item = self._data[word][candidate]
        item["evidence"].add((source, degree))
        item["senses"].add((word_sense, candidate_sense))

    def lookup(self, word: str, *, limit: int = 20, min_degree: int = 0) -> list[SynonymCandidate]:
        """Return direct candidates, strongest recorded degree first.

        ``degree`` is passed through from the dataset; it is not a probability.
        """
        key = word.casefold().strip()
        candidates = []
        for candidate, evidence in self._data.get(key, {}).items():
            support = tuple(sorted(evidence["evidence"], key=lambda item: (-item[1], item[0])))
            degrees = [degree for _, degree in support]
            if max(degrees, default=0) < min_degree:
                continue
            candidates.append(SynonymCandidate(
                word=candidate,
                evidence=support,
                sense_pairs=tuple(sorted(evidence["senses"])),
            ))
        return sorted(candidates, key=lambda item: (-item.max_degree, item.word))[:max(0, limit)]

    @property
    def word_count(self) -> int:
        return len(self._data)

    @property
    def relation_count(self) -> int:
        return sum(len(items) for items in self._data.values())
