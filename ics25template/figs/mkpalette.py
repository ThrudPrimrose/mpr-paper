"""Generate palette.tex from palette.yaml, and report colour names nothing defines.

    python3 figs/mkpalette.py            # regenerate palette.tex
    python3 figs/mkpalette.py --check    # scan the sources for unregistered names
"""

import argparse
import re
import sys
from difflib import get_close_matches
from pathlib import Path

import yaml

ROOT: Path = Path(__file__).resolve().parent.parent
REGISTRY: Path = ROOT / "palette.yaml"
GENERATED: Path = ROOT / "palette.tex"

# xcolor's own names, plus the dvipsnames the template loads. A reference to one
# of these is not a missing registry entry.
BUILTIN: frozenset[str] = frozenset({
    "none",
    "red",
    "green",
    "blue",
    "cyan",
    "magenta",
    "yellow",
    "black",
    "white",
    "gray",
    "grey",
    "darkgray",
    "lightgray",
    "brown",
    "lime",
    "olive",
    "orange",
    "pink",
    "purple",
    "teal",
    "violet",
    "Blue",
    "Green",
    "Red",
    "Gray",
    "RoyalBlue",
    "BrickRed",
    "ForestGreen",
    "MidnightBlue",
    "OliveGreen",
    "Sepia",
})

# Every spelling that puts a colour name in an xcolor or TikZ option position.
USES: tuple[re.Pattern[str], ...] = (
    re.compile(r"\\color\{([A-Za-z][A-Za-z0-9]*)"),
    re.compile(r"\\textcolor\{([A-Za-z][A-Za-z0-9]*)"),
    re.compile(r"(?:fill|draw|text|color)\s*=\s*([A-Za-z][A-Za-z0-9]*)"),
)


def load() -> dict[str, dict[str, str]]:
    """Return {name: {hex, note}} flattened across the registry's groups."""
    groups: dict[str, dict[str, dict[str, str]]] = yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))
    flat: dict[str, dict[str, str]] = {}
    for group, entries in groups.items():
        for name, body in entries.items():
            if name in flat:
                raise SystemExit(f"{REGISTRY}: '{name}' is defined twice, second time under '{group}'")
            extra = set(body) - {"hex", "note"}
            if len(extra) != 0:
                raise SystemExit(f"{REGISTRY}: '{name}' has unknown key(s) {sorted(extra)}; "
                                 "a note containing a comma must be quoted")
            hexcode = str(body["hex"]).upper()
            if re.fullmatch(r"[0-9A-F]{6}", hexcode) is None:
                raise SystemExit(f"{REGISTRY}: '{name}' has hex '{hexcode}', which is not six hex digits")
            flat[name] = {"hex": hexcode, "note": str(body.get("note", "")), "group": group}
    return flat


def emit(colors: dict[str, dict[str, str]]) -> str:
    """Render the registry as \\definecolor lines, grouped and aligned."""
    width = max(len(n) for n in colors)
    out = [
        "% Generated from palette.yaml by figs/mkpalette.py. Do not edit by hand.",
        "% Every colour the paper and its figures use is registered there.",
        "",
    ]
    for group in dict.fromkeys(c["group"] for c in colors.values()):
        out.append(f"% ---- {group} " + "-" * (66 - len(group)))
        for name, body in colors.items():
            if body["group"] == group:
                pad = " " * (width - len(name))
                note = f"  % {body['note']}" if body["note"] != "" else ""
                out.append(f"\\definecolor{{{name}}}{{HTML}}{{{body['hex']}}}{pad}{note}")
        out.append("")
    return "\n".join(out)


def check(colors: dict[str, dict[str, str]]) -> int:
    """Report colour references that the registry does not define. Returns a exit status."""
    known = set(colors) | BUILTIN
    unknown: list[tuple[Path, int, str]] = []
    defined_elsewhere: list[tuple[Path, int, str]] = []
    for path in sorted(ROOT.rglob("*.tex")):
        if path == GENERATED:
            continue
        for n, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if line.lstrip().startswith("%"):
                continue
            m = re.search(r"\\definecolor\{([A-Za-z][A-Za-z0-9]*)\}", line)
            if m is not None:
                defined_elsewhere.append((path.relative_to(ROOT), n, m.group(1)))
            for rx in USES:
                for name in rx.findall(line):
                    if name not in known:
                        unknown.append((path.relative_to(ROOT), n, name))

    for path, n, name in defined_elsewhere:
        print(f"{path}:{n}: '{name}' is defined outside the registry; move it into palette.yaml")
    for path, n, name in sorted(set(unknown)):
        near = get_close_matches(name, sorted(colors), n=1)
        hint = f" (did you mean '{near[0]}'?)" if len(near) != 0 else ""
        print(f"{path}:{n}: '{name}' is not in palette.yaml{hint}")

    total = len(defined_elsewhere) + len(set(unknown))
    print(f"{len(colors)} registered colours, {total} problem(s)")
    return 1 if total != 0 else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="report unregistered colour names instead of generating")
    args = ap.parse_args()

    colors = load()
    if args.check:
        return check(colors)

    GENERATED.write_text(emit(colors) + "\n", encoding="utf-8")
    print(f"wrote {GENERATED.relative_to(ROOT)} with {len(colors)} colours")
    return 0


if __name__ == "__main__":
    sys.exit(main())
