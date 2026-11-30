#!/usr/bin/env python3
"""Generate Flutter (Dart) token files from the data/*.json datasets.

Implements the code-generation table in
flutter/recommended-flutter-architecture.md §13:

    raw_colors.dart        <- data/colors.json  (families, neutrals)
    color_ramps.dart       <- data/colors.json  (theme-aware light/dark ramps)
    semantic_colors.dart   <- data/colors.json  (semantic group shapes)
    light_scheme.dart      <- data/colors.json  (semantic, light)
    dark_scheme.dart       <- data/colors.json  (semantic, dark)
    sushi_typography.dart  <- data/typography.json (the 60 primitives)
    spacing_scale.dart     <- data/spacing.json
    icon_codes.dart        <- data/icons.json   (1,179 codepoints)

Usage:
    python3 tools/gen_flutter.py                  # write to generated/flutter/
    python3 tools/gen_flutter.py --out lib/src/tokens
    python3 tools/gen_flutter.py --check          # exit 1 if output is stale

Standard library only. The output contains no brand assets: no font family is
set on the text styles, and icon codes are plain codepoints, so you ship your
own typeface and icon font (see AI_DESIGN_SYSTEM_GUIDE.md §9).
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DEFAULT_OUT = ROOT / "generated" / "flutter"

DART_RESERVED = {
    "abstract", "as", "assert", "async", "await", "break", "case", "catch",
    "class", "const", "continue", "covariant", "default", "deferred", "do",
    "dynamic", "else", "enum", "export", "extends", "extension", "external",
    "factory", "false", "final", "finally", "for", "function", "get", "hide",
    "if", "implements", "import", "in", "interface", "is", "late", "library",
    "mixin", "new", "null", "on", "operator", "part", "required", "rethrow",
    "return", "sealed", "set", "show", "static", "super", "switch", "sync",
    "this", "throw", "true", "try", "typedef", "var", "void", "when", "while",
    "with", "yield",
}

STEPS = ["050", "100", "200", "300", "400", "500", "600", "700", "800", "900"]


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def load(name: str) -> dict:
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


def header(source: str) -> str:
    return (
        "// GENERATED — DO NOT EDIT.\n"
        f"// Source: {source}\n"
        "// Regenerate with: python3 tools/gen_flutter.py\n"
        "//\n"
        "// Values describe Zomato's Sushi design system (Apache-2.0).\n"
        "// See NOTICE for attribution and the brand boundary.\n"
        "\n"
        "// ignore_for_file: constant_identifier_names\n"
    )


def lower_first(s: str) -> str:
    return s[:1].lower() + s[1:]


def ident(name: str, prefix: str = "") -> str:
    """Make a safe Dart identifier."""
    if name[:1].isdigit():
        name = prefix + name if prefix else "v" + name
    if name in DART_RESERVED:
        name += "Value"
    return name


def argb(hex_str: str) -> str:
    """'#FFEF4F5F' -> '0xFFEF4F5F'."""
    h = hex_str.lstrip("#").upper()
    if len(h) == 6:
        h = "FF" + h
    if not re.fullmatch(r"[0-9A-F]{8}", h):
        raise ValueError(f"bad colour {hex_str!r}")
    return "0x" + h


def raw_token_ident(token: str) -> str:
    """'Grey050' -> 'grey050', 'PureBlack' -> 'pureBlack'."""
    return ident(lower_first(token))


def group_class(group: str) -> str:
    """'TextColorScheme' -> 'SushiTextColors'."""
    return "Sushi" + group.removesuffix("ColorScheme") + "Colors"


def group_field(group: str) -> str:
    """'TextColorScheme' -> 'text'."""
    return lower_first(group.removesuffix("ColorScheme"))


# --------------------------------------------------------------------------
# colours
# --------------------------------------------------------------------------

def gen_raw_colors(colors: dict) -> str:
    out = [header("data/colors.json → families, neutrals_and_absolutes"),
           "import 'dart:ui' show Color;\n",
           "/// Layer 1: literal ARGB tokens, theme-agnostic.",
           "///",
           "/// Sushi's own KDoc: \"Direct usage of these colors is not recommended.\"",
           "/// Reach for a semantic role (light_scheme.dart / dark_scheme.dart) instead.",
           "abstract final class SushiRawColors {"]
    for fam, body in colors["families"].items():
        out.append(f"  // {fam}")
        for step in STEPS:
            s = body["steps"][step]
            out.append(f"  static const Color {raw_token_ident(s['raw_token'])} = Color({argb(s['raw_hex'])});")
        out.append("")
    out.append("  // neutrals, absolutes and rating aliases")
    for name, hx in colors["neutrals_and_absolutes"].items():
        out.append(f"  static const Color {raw_token_ident(name)} = Color({argb(hx)});")
    out.append("}")
    return "\n".join(out) + "\n"


def gen_color_ramps(colors: dict) -> str:
    out = [header("data/colors.json → families[*].steps[*].theme_aware"),
           "import 'dart:ui' show Color;\n",
           "/// A 10-step colour family (050 lightest … 900 darkest in light mode).",
           "///",
           "/// Pass one of these as the `brand` of a colour scheme; it fills every",
           "/// semantic role that Sushi binds to `themeColorScheme.vXXX`.",
           "class SushiColorRamp {",
           "  const SushiColorRamp({"]
    out += [f"    required this.v{s}," for s in STEPS]
    out += ["  });", ""]
    out += [f"  final Color v{s};" for s in STEPS]
    out += ["}", ""]

    for scheme in ("light", "dark"):
        doc = {
            "light": "Light-mode ramps: each step is its own raw token.",
            "dark": ("Dark-mode ramps. Most families invert their step index, Grey "
                     "resolves to Slate, and Corn, Avacado, Gold and Lemon are invariant. "
                     "Steps Sushi gives no theme-aware value fall back to the raw token."),
        }[scheme]
        out += [f"/// {doc}", f"abstract final class Sushi{scheme.capitalize()}Ramps {{"]
        # Per-brand overrides, e.g. dark Red uses raw Red600 for v500.
        overrides = {}
        for key, spec in colors["brand_and_theme_variants"]["red_specifics"][scheme].items():
            m = re.fullmatch(r"v(\d{3}): *", key + ": ")
            hx = re.search(r"#([0-9A-Fa-f]{6,8})", spec)
            if m and hx:
                overrides[("red", m.group(1))] = ("#" + hx.group(1), spec + " (brand override)")
        for fam, body in colors["families"].items():
            out.append(f"  static const SushiColorRamp {ident(fam)} = SushiColorRamp(")
            for step in STEPS:
                s = body["steps"][step]
                ta = s.get("theme_aware")
                if (fam, step) in overrides:
                    hx, tok = overrides[(fam, step)]
                elif ta:
                    hx, tok = ta[f"{scheme}_hex"], ta[f"{scheme}_raw_token"]
                else:
                    hx, tok = s["raw_hex"], s["raw_token"] + " (no theme-aware value)"
                out.append(f"    v{step}: Color({argb(hx)}), // {tok}")
            out.append("  );")
        out.append("}")
        out.append("")
    return "\n".join(out)


def semantic_groups(colors: dict) -> list[tuple[str, list[str]]]:
    """Groups that carry roles, with the union of role names (order kept)."""
    groups = []
    for g, schemes in colors["semantic"].items():
        roles: list[str] = []
        for sch in ("light", "dark"):
            for r in schemes.get(sch, {}):
                if r not in roles:
                    roles.append(r)
        if roles:
            groups.append((g, roles))
    return groups


def gen_semantic_classes(colors: dict) -> str:
    stubbed = colors["known_placeholders"]
    stub_groups = set(stubbed["groups_fully_stubbed"])
    stub_roles = {k: set(v) for k, v in stubbed["roles_stubbed"].items()}

    out = [header("data/colors.json → semantic"),
           "import 'dart:ui' show Color;\n",
           "import 'color_ramps.dart';\n",
           "/// Layer 3: semantic roles, grouped as in Sushi's `SushiColorScheme`.",
           "///",
           "/// Fields marked PLACEHOLDER are stubbed to White in Sushi's source",
           "/// (`// ctodo: Fix with actual values`). They are not design values;",
           "/// supply your own before relying on them.",
           ""]
    empty = [g for g, s in colors["semantic"].items() if not any(s.values())]
    for g in empty:
        out.append(f"// {g} has no roles in the dataset and is not generated.")
        if g == "RatingColorScheme":
            out.append("// Sushi never overrides it; see data/colors.json → rating.")
    out.append("")

    for g, roles in semantic_groups(colors):
        short = group_field(g)
        out.append(f"/// Sushi `{g}`.")
        if g in stub_groups:
            out.append("///")
            out.append("/// PLACEHOLDER: every role in this group is a White stub in Sushi.")
        out.append(f"class {group_class(g)} {{")
        out.append(f"  const {group_class(g)}({{")
        out += [f"    required this.{ident(r)}," for r in roles]
        out += ["  });", ""]
        for r in roles:
            if r in stub_roles.get(short, set()):
                out.append("  /// PLACEHOLDER — a White stub in Sushi's source.")
            out.append(f"  final Color {ident(r)};")
        out.append("}")
        out.append("")

    out.append("/// Every semantic group for one brightness.")
    out.append("class SushiColorScheme {")
    out.append("  const SushiColorScheme({")
    out.append("    required this.brand,")
    groups = semantic_groups(colors)
    out += [f"    required this.{group_field(g)}," for g, _ in groups]
    out += ["  });", ""]
    out.append("  /// The ramp that fills `themeColorScheme.vXXX` roles.")
    out.append("  final SushiColorRamp brand;")
    out += [f"  final {group_class(g)} {group_field(g)};" for g, _ in groups]
    out.append("}")
    return "\n".join(out) + "\n"


def gen_scheme(colors: dict, scheme: str) -> str:
    groups = semantic_groups(colors)
    sem = colors["semantic"]

    def resolve(val: dict, seen: tuple = ()) -> str:
        if "token" in val:
            return f"SushiRawColors.{raw_token_ident(val['token'])}"
        ref = val["ref"]
        target, _, role = ref.partition(".")
        if target == "themeColorScheme":
            return f"brand.{role}"
        g = target[:1].upper() + target[1:].replace("ColorScheme", "") + "ColorScheme"
        if ref in seen or g not in sem or role not in sem[g][scheme]:
            raise ValueError(f"unresolvable ref {ref!r} in {scheme}")
        return resolve(sem[g][scheme][role], seen + (ref,))

    cap = scheme.capitalize()
    out = [header(f"data/colors.json → semantic.*.{scheme}"),
           "import 'color_ramps.dart';",
           "import 'raw_colors.dart';",
           "import 'semantic_colors.dart';",
           "",
           f"/// The complete {scheme.upper()} semantic map.",
           "///",
           "/// Sushi's dark scheme is NOT an inversion of light; the two maps are",
           "/// independent, so never derive one from the other.",
           "///",
           "/// [brand] fills every role Sushi binds to the active theme family",
           f"/// (Red by default). Pass your own ramp to rebrand.",
           f"SushiColorScheme sushi{cap}ColorScheme({{",
           f"  SushiColorRamp brand = Sushi{cap}Ramps.red,",
           "}) {",
           "  return SushiColorScheme(",
           "    brand: brand,"]
    for g, roles in groups:
        values = []
        for r in roles:
            val = sem[g][scheme].get(r)
            if val is None:
                raise ValueError(f"{g}.{r} missing in {scheme}")
            values.append((ident(r), resolve(val)))
        const = "" if any(v.startswith("brand.") for _, v in values) else "const "
        out.append(f"    {group_field(g)}: {const}{group_class(g)}(")
        out += [f"      {r}: {v}," for r, v in values]
        out.append("    ),")
    out += ["  );", "}"]
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------
# typography, spacing, icons
# --------------------------------------------------------------------------

def gen_typography(typo: dict) -> str:
    weights = typo["weights"]["scale"]
    sizes = typo["size_scale"]["steps"]
    lh = float(typo["line_height"]["value"].removesuffix("em"))
    ls = float(typo["letter_spacing"]["value"].removesuffix("em"))
    out = [header("data/typography.json → weights, size_scale, style_matrix"),
           "import 'package:flutter/painting.dart';\n",
           "/// The 6 weights × 10 sizes = 60 Sushi text style primitives.",
           "///",
           f"/// Every style: height {lh} (Sushi's relative 1.2em line height), letter",
           f"/// spacing {ls}. No font family is set: Okra is Zomato's brand typeface,",
           "/// so apply your own with `.copyWith(fontFamily: ...)` or a theme.",
           "///",
           "/// Weight note: Sushi's Okra binding renders one step lighter than the",
           "/// weight name (SemiBold 600 draws okra_medium). These styles use the",
           "/// nominal weights; see foundations/typography.md before matching Sushi",
           "/// pixel-for-pixel.",
           "abstract final class SushiTypography {"]
    out.append("  // size scale (sp)")
    for s in sizes:
        out.append(f"  static const double size{s['step']} = {float(s['sp'])};")
    out.append("")
    for w in weights:
        for s in sizes:
            name = lower_first(w["name"]) + s["step"]
            out.append(
                f"  static const TextStyle {name} = TextStyle("
                f"fontSize: size{s['step']}, fontWeight: FontWeight.w{w['weight']}, "
                f"height: {lh}, letterSpacing: {ls});")
        out.append("")
    out[-1] = "}"
    return "\n".join(out) + "\n"


def gen_spacing(sp: dict) -> str:
    out = [header("data/spacing.json → scale, semantic_aliases"),
           "/// Sushi's spacing ramp, in logical pixels (dp).",
           "///",
           "/// Deliberately NOT a 4pt grid: 1, 2, 6 and 10 are load-bearing. Note the",
           "/// names are not ordered intuitively — `macro` (8) < `large` (10) < `base` (12).",
           "abstract final class SushiSpacing {"]
    for s in sp["scale"]:
        out.append(f"  /// {s['kdoc']}.")
        out.append(f"  static const double {ident(s['name'])} = {float(s['dp'])};")
    out.append("")
    out.append("  // semantic aliases")
    for a in sp["semantic_aliases"]:
        out.append(f"  /// {a['purpose']}.")
        out.append(f"  static const double {ident(a['name'])} = {ident(a['aliases'])};")
    out.append("}")
    return "\n".join(out) + "\n"


def gen_icons(icons: dict) -> str:
    out = [header("data/icons.json → icons"),
           f"/// {len(icons['icons'])} Sushi icon codepoints (Private Use Area).",
           "///",
           "/// Sushi renders icons as text glyphs so they inherit colour and text",
           "/// scaling. These are codepoints only: Wasabicons artwork is Zomato's",
           "/// brand asset, so pair them with your own icon font.",
           "abstract final class SushiIconCodes {"]
    seen: set[str] = set()
    for icon in icons["icons"]:
        name = icon["name"].removeprefix("Icon")
        dart = ident(lower_first(name), prefix="icon")
        if dart in seen:
            raise ValueError(f"duplicate icon identifier {dart}")
        seen.add(dart)
        cp = icon["codepoint"].lower()
        out.append(f"  static const String {dart} = '\\u{{{cp}}}';")
    out.append("}")
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------

def build() -> dict[str, str]:
    colors = load("colors")
    return {
        "raw_colors.dart": gen_raw_colors(colors),
        "color_ramps.dart": gen_color_ramps(colors),
        "semantic_colors.dart": gen_semantic_classes(colors),
        "light_scheme.dart": gen_scheme(colors, "light"),
        "dark_scheme.dart": gen_scheme(colors, "dark"),
        "sushi_typography.dart": gen_typography(load("typography")),
        "spacing_scale.dart": gen_spacing(load("spacing")),
        "icon_codes.dart": gen_icons(load("icons")),
        "sushi_tokens.dart": header("tools/gen_flutter.py") + "\n" + "".join(
            f"export '{f}';\n" for f in (
                "raw_colors.dart", "color_ramps.dart", "semantic_colors.dart",
                "light_scheme.dart", "dark_scheme.dart", "sushi_typography.dart",
                "spacing_scale.dart", "icon_codes.dart")),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT,
                    help="output directory (default: generated/flutter)")
    ap.add_argument("--check", action="store_true",
                    help="do not write; exit 1 if files in --out differ")
    args = ap.parse_args()

    files = build()
    out: Path = args.out

    if args.check:
        stale = 0
        for name, text in files.items():
            p = out / name
            current = p.read_text(encoding="utf-8") if p.exists() else ""
            if current != text:
                stale += 1
                sys.stdout.writelines(difflib.unified_diff(
                    current.splitlines(True), text.splitlines(True),
                    f"{p} (on disk)", f"{p} (generated)", n=1))
        print(f"{stale} stale file(s)" if stale else "up to date")
        return 1 if stale else 0

    out.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (out / name).write_text(text, encoding="utf-8")
    try:
        shown = out.relative_to(Path.cwd())
    except ValueError:
        shown = out
    print(f"wrote {len(files)} files to {shown}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
