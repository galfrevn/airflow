from __future__ import annotations

import argparse
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import yaml

from runtime import lang

DECLARATION_PATH = Path(lang.ROOT, "data", "languageblocks.yaml")
KINDS = ("required", "shared", "optional")


@dataclass(frozen=True)
class Declaration:
    required: Mapping[str, str | None]
    shared: frozenset[str]
    optional: frozenset[str]

    def declared(self) -> frozenset[str]:
        """Every block name the declaration lists, whatever its kind."""
        return frozenset(self.required) | self.shared | self.optional


@dataclass(frozen=True)
class Coverage:
    code: str
    carried: Mapping[str, int]
    totals: Mapping[str, int]
    missing: Mapping[str, tuple[str, ...]]
    undeclared: tuple[str, ...]


@dataclass(frozen=True)
class Report:
    languages: tuple[Coverage, ...]
    unused_shared: tuple[str, ...]

    def has_failures(self) -> bool:
        """Whether a required block is missing, a block is undeclared or no pack carries a shared one."""
        return bool(self.unused_shared) or any(
            language.missing["required"] or language.undeclared for language in self.languages
        )


def read_declaration(path: Path = DECLARATION_PATH) -> Declaration:
    """Parse the declaration file, rejecting a block listed under two kinds."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    required = {str(name): (options or {}).get("bundled_in") for name, options in raw["required"].items()}
    declaration = Declaration(required, frozenset(map(str, raw["shared"])), frozenset(map(str, raw["optional"])))
    listed = [*declaration.required, *declaration.shared, *declaration.optional]
    duplicated = sorted({name for name in listed if listed.count(name) > 1})
    if duplicated:
        raise ValueError(f"declared under more than one kind: {', '.join(duplicated)}")

    return declaration


def read_bundled_codes(declaration: Declaration) -> dict[str, frozenset[str]]:
    """The language codes each bundled data file carries, keyed by file path."""
    files = {path for path in declaration.required.values() if path}

    return {
        path: frozenset(yaml.safe_load(Path(lang.ROOT, path).read_text(encoding="utf-8")))
        for path in files
    }


def measure(
    declaration: Declaration,
    documents: Mapping[str, Mapping[str, object]],
    bundled: Mapping[str, frozenset[str]],
) -> Report:
    """Compare every pack with the declaration."""
    languages = tuple(_cover(code, document, declaration, bundled) for code, document in documents.items())
    carried_anywhere = {block for document in documents.values() for block in document}
    unused_shared = tuple(sorted(declaration.shared - carried_anywhere))

    return Report(languages, unused_shared)


def _cover(
    code: str,
    document: Mapping[str, object],
    declaration: Declaration,
    bundled: Mapping[str, frozenset[str]],
) -> Coverage:
    expected = {
        "required": sorted(declaration.required),
        "shared": sorted(declaration.shared),
        "optional": sorted(declaration.optional),
    }
    missing = {
        kind: tuple(name for name in names if not _is_carried(code, name, document, declaration, bundled))
        for kind, names in expected.items()
    }
    carried = {kind: len(names) - len(missing[kind]) for kind, names in expected.items()}
    totals = {kind: len(names) for kind, names in expected.items()}
    undeclared = tuple(sorted(set(document) - declaration.declared()))

    return Coverage(code, carried, totals, missing, undeclared)


def _is_carried(
    code: str,
    name: str,
    document: Mapping[str, object],
    declaration: Declaration,
    bundled: Mapping[str, frozenset[str]],
) -> bool:
    if name in document:
        return True
    path = declaration.required.get(name)

    return bool(path) and code in bundled[path]


def describe(report: Report) -> list[str]:
    """Format the coverage of every language and every failure for the terminal."""
    lines: list[str] = []
    for language in report.languages:
        counts = ", ".join(f"{kind} {language.carried[kind]}/{language.totals[kind]}" for kind in KINDS)
        lines.append(f"{language.code}: {counts}")
        lines.extend(f"  missing {kind}: {', '.join(language.missing[kind])}" for kind in KINDS if language.missing[kind])
        if language.undeclared:
            lines.append(f"  undeclared (add to {DECLARATION_PATH.name}): {', '.join(language.undeclared)}")
    if report.unused_shared:
        lines.append(f"shared blocks no pack carries: {', '.join(report.unused_shared)}")

    return lines


def check_installed_packs() -> Report:
    """Measure every pack in data/lang against the declaration."""
    declaration = read_declaration()
    documents = {code: lang.document(code) for code in lang.available()}

    return measure(declaration, documents, read_bundled_codes(declaration))


def main(argv: Sequence[str] | None = None) -> int:
    """Print the coverage of every language pack and fail when a required block is missing.

    Args:
        argv: Command line arguments, defaulting to sys.argv.

    Returns:
        1 when a required block is missing, a block is undeclared or a shared block is carried by no pack.
    """
    argparse.ArgumentParser(
        prog="python -m tools.checks.languages",
        description="Report which blocks each language pack carries, by declared kind.",
    ).parse_args(argv)
    report = check_installed_packs()
    print("\n".join(describe(report)))

    return 1 if report.has_failures() else 0


if __name__ == "__main__":
    raise SystemExit(main())
