# Sushi Design System — Knowledge Base

A portable, evidence-traced extraction of **Sushi**, Zomato's Compose Multiplatform design system, structured so that a developer or an AI agent can implement a Sushi-inspired design system in **Flutter** without reading the Kotlin repository.

---

## 1. What this is

| | |
|---|---|
| **Subject** | [`Zomato/compose-sushi`](https://github.com/Zomato/compose-sushi) — Sushi Design System for Compose Multiplatform (`com.eternal.kits:sushi-core`, `:sushi-compose`) |
| **Extracted from** | branch `dev`, the full repository — ~300 Kotlin files, 39 documentation pages, the sample app, the icon tooling and the CI workflows |
| **Contains** | 11 foundation areas · 31 components · 16 utilities · 280 semantic colour roles · 60 typography tokens · 1,179 icons · 8 machine-readable datasets |
| **Method** | source-first. Every numeric value was read from the Kotlin implementation, and most were extracted programmatically rather than transcribed. |
| **Does not contain** | Zomato brand assets, the Okra typeface, Wasabicons artwork, or any product-specific icon |

---

## 2. How it was generated

1. **Full repository survey** — directory structure, module graph, Gradle configuration, source sets, CI workflows.
2. **Foundation extraction** — every token file read in full: raw colours, the theme-aware palette, the two semantic colour maps, typography, spacing, dimensions, shapes, borders, elevation, motion, icons.
3. **Component extraction** — every `*Props`, `*Defaults`, `*Type`, `*Size` and implementation file, plus the `Modifier` and `shapes` packages.
4. **Programmatic dataset generation** — `colors.json` and `icons.json` were produced by parsing the Kotlin source directly, so 230 raw tokens, 280 semantic roles and 1,179 icon codepoints are transcription-error-free. Contrast ratios were computed, not estimated.
5. **Documentation cross-check** — every claim in the mkdocs site and the blog was compared against the implementation. Nine discrepancies were found and are recorded.
6. **Audit** — completeness, source correctness, terminology consistency, JSON validity, cross-reference validity.

---

## 3. Source truth vs recommendation — the four labels

Every claim carries one of these. **They are not interchangeable.**

| Label | Means |
|---|---|
| **`SOURCE`** | Read directly from the Kotlin implementation. Fact. |
| **`DOCUMENTED`** | Stated in Zomato's own documentation. Useful for intent; **the implementation wins on conflicts.** |
| **`INFERRED`** | Concluded from repeated implementation patterns. Reasonable — but **never official Zomato guidance.** |
| **`RECOMMENDED`** | A proposal for a Flutter port. **Not present in Sushi.** |

Where documentation and implementation disagree, this knowledge base **records the discrepancy and follows the implementation**. Nine such cases exist; they are listed in [`workflows/design-workflow.md §6`](workflows/design-workflow.md) and repeated in the relevant foundation documents.

Where a value could not be verified, this knowledge base says **"not defined"** rather than inventing one. No token in `data/` was fabricated to fill a schema.

---

## 4. Map of the knowledge base

### Start here

| File | What it is |
|---|---|
| **[`AI_DESIGN_SYSTEM_GUIDE.md`](AI_DESIGN_SYSTEM_GUIDE.md)** | **Instructions for an AI agent.** Rules, reading order, the ten most-misunderstood facts, the do-not-port list, the brand boundary. |
| [`design-system.json`](design-system.json) | The single machine-readable summary of everything. |
| [`EXTRACTION_SUMMARY.md`](EXTRACTION_SUMMARY.md) | What was analysed, what was found, what remains unresolved. |
| [`inventory.md`](inventory.md) | Every foundation, component, utility and asset with its source location and maturity. |
| [`architecture.md`](architecture.md) | How Sushi is put together, and why it works. |
| [`NOTICE`](NOTICE) | Attribution, the independence statement, and what is deliberately not redistributed. |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | How to submit a correction, and the citation each evidence label requires. |
| [`tools/gen_flutter.py`](tools/gen_flutter.py) | Generates Flutter token files (colours, schemes, typography, spacing, icons) from `data/*.json`. |

### Foundations

| File | Covers |
|---|---|
| [`foundations/colors.md`](foundations/colors.md) | The 4-layer architecture · 22 families · 280 semantic roles · dark-mode strategy · brand theming · the two rating systems · placeholder roles · computed contrast |
| [`foundations/typography.md`](foundations/typography.md) | The 6 × 10 matrix · the hand-tuned sp ladder · 1.2 em line height · the weight-binding offset · inferred semantic roles |
| [`foundations/spacing.md`](foundations/spacing.md) | The non-grid ramp · the misleading names · where each token is actually used |
| [`foundations/dimensions.md`](foundations/dimensions.md) | Control heights · icon sizes · divider thickness · **touch targets** |
| [`foundations/shapes.md`](foundations/shapes.md) | The absent shape scale · the de-facto radius ladder · Squircle, Ticket, Tooltip · `CornerConfig` |
| [`foundations/borders.md`](foundations/borders.md) | `BorderSpec` · widths · state borders · dashed patterns |
| [`foundations/elevation.md`](foundations/elevation.md) | Two elevation values · shadows off in dark · how hierarchy is really expressed |
| [`foundations/iconography.md`](foundations/iconography.md) | Icons-as-text · 1,179 codepoints · the generation pipeline · naming · sizing · the accessibility gap |
| [`foundations/motion.md`](foundations/motion.md) | The critically-damped spring · duration bands · ripple policy · per-component motion · reduced motion |
| [`foundations/accessibility.md`](foundations/accessibility.md) | **A full audit.** What exists, what is broken, and a prioritised fix list. |

### Principles

| File | Covers |
|---|---|
| [`principles/design-principles.md`](principles/design-principles.md) | **Part A** — the five documented principles, audited against the code. **Part B** — thirteen principles inferred from the implementation, each with evidence. |

### Components

| File | Covers |
|---|---|
| [`components/component-matrix.md`](components/component-matrix.md) | Every component in one table: variants, sizes, states, tokens, Flutter equivalent |
| [`components/actions.md`](components/actions.md) | `SushiButton` · `SushiStepper` |
| [`components/inputs.md`](components/inputs.md) | `SushiTextField` · `SushiOTPTextField` · Calendar |
| [`components/selection-controls.md`](components/selection-controls.md) | `SushiCheckBox` · `SushiRadioButton` · `SushiSwitch` |
| [`components/content.md`](components/content.md) | `SushiText` · `SushiIcon` · `SushiTag` · `SushiRatingBar` · `SushiViewFlipper` |
| [`components/feedback.md`](components/feedback.md) | `SushiSnackbar` · `SushiLoader` · `SushiShimmer` · `SushiIndicator` · Toast |
| [`components/overlays.md`](components/overlays.md) | `SushiAlertDialog` · `SushiBottomSheet` · `SushiDropDown` · `SushiTooltip` |
| [`components/structure.md`](components/structure.md) | `SushiCard` · `SushiDivider` · `SushiScaffold` · pagers · layout helpers |
| [`components/media.md`](components/media.md) | `SushiImage` · `SushiAnimation` · `SushiMedia` |

### Patterns

| File | Covers |
|---|---|
| [`patterns/layout.md`](patterns/layout.md) | Margins · rhythm · lists · grids · rails · media · CTAs · **the absent responsive layer** |
| [`patterns/states.md`](patterns/states.md) | The complete state model and the resolver a port should build |
| [`patterns/food-commerce.md`](patterns/food-commerce.md) | What Sushi genuinely encodes about food ordering, and how to compose the rest |
| [`patterns/markdown-text.md`](patterns/markdown-text.md) | The 9-processor inline markup engine |

### Flutter

| File | Covers |
|---|---|
| [`flutter/flutter-porting-guide.md`](flutter/flutter-porting-guide.md) | **Semantic translation** of every Sushi concept, plus what to add, what not to port, and the brand boundary |
| [`flutter/recommended-flutter-architecture.md`](flutter/recommended-flutter-architecture.md) | A proposed three-package structure, token flow, testing and a milestone plan |

### Workflows

| File | Covers |
|---|---|
| [`workflows/design-workflow.md`](workflows/design-workflow.md) | The icon pipeline · the docs site · previews · release · **documentation drift** · reproducing Sushi in a design tool |

### Machine-readable data

| File | Contents |
|---|---|
| [`data/colors.json`](data/colors.json) | 22 families × 10 steps with light/dark pairs · 280 semantic roles per scheme · brand variants · rating ramps · placeholder list · computed contrast |
| [`data/typography.json`](data/typography.json) | Font families · 6 weights · the 10-step sp ladder · the 60-token matrix · inferred semantic roles · the weight-binding offset |
| [`data/spacing.json`](data/spacing.json) | The 11-step ramp · 4 aliases · observed usage per component · hard-coded leaks |
| [`data/dimensions.json`](data/dimensions.json) | Control heights · stepper sizes · icon sizes · divider thickness · elevation · touch-target findings |
| [`data/shapes.json`](data/shapes.json) | The observed radius scale · custom shapes · clipping rules · porting notes |
| [`data/motion.json`](data/motion.json) | The shared spring · every duration · easing · per-component motion |
| [`data/icons.json`](data/icons.json) | All **1,179** icons: name, codepoint, inferred category |
| [`data/components.json`](data/components.json) | All 31 components: purpose, anatomy, variants, sizes, states, tokens, behaviour, accessibility, Flutter mapping |

---

## 5. How to navigate — by role

### A developer implementing UI
1. [`AI_DESIGN_SYSTEM_GUIDE.md`](AI_DESIGN_SYSTEM_GUIDE.md) §§2, 5 — the rules and the easy-to-get-wrong facts
2. [`components/component-matrix.md`](components/component-matrix.md) — find your component
3. The relevant `components/*.md` — anatomy, states, behaviour
4. [`patterns/states.md`](patterns/states.md) — get the states right

### A developer porting to Flutter
1. [`flutter/flutter-porting-guide.md`](flutter/flutter-porting-guide.md) §0 — the five decisions
2. [`flutter/recommended-flutter-architecture.md`](flutter/recommended-flutter-architecture.md) — the structure
3. `data/*.json` — generate your token files from these
4. [`flutter/flutter-porting-guide.md`](flutter/flutter-porting-guide.md) §15 — the porting order

### A designer reproducing the language
1. [`principles/design-principles.md`](principles/design-principles.md) — what the system is *for*
2. [`workflows/design-workflow.md`](workflows/design-workflow.md) §8 — a step-by-step design-tool recipe
3. `data/colors.json`, `data/typography.json`, `data/spacing.json` — the values

### An AI agent
Read [`AI_DESIGN_SYSTEM_GUIDE.md`](AI_DESIGN_SYSTEM_GUIDE.md) in full, then load [`design-system.json`](design-system.json). Follow the per-task reading order in §3 of that guide. Obey the four evidence labels — never present an `INFERRED` conclusion as Zomato's stated position, and never present a `RECOMMENDED` addition as something Sushi does.

---

## 6. How a Flutter implementation should use this

1. **Generate, do not transcribe.** `data/colors.json`, `data/typography.json`, `data/spacing.json` and `data/icons.json` are shaped for code generation. Emit `raw_colors.dart`, `light_scheme.dart`, `dark_scheme.dart`, `sushi_typography.dart` and `icon_codes.dart` from them, and mark the output `// GENERATED — DO NOT EDIT`. [`tools/gen_flutter.py`](tools/gen_flutter.py) does this for you — see [Generating Flutter tokens](#generating-flutter-tokens).
2. **Two complete colour maps.** Never derive dark from light; Sushi's dark scheme is not an inversion.
3. **Build `SushiText` and `SushiIcon` first.** Everything composes them, and their text-scaling behaviour is the accessibility foundation.
4. **Add the shared state resolver and the 48 dp touch-target wrapper before the first component**, so every component gets them for free.
5. **Fix the accessibility gaps as you go** — [`foundations/accessibility.md §11`](foundations/accessibility.md) is a prioritised list, and none of the fixes conflicts with the design language.
6. **Keep product compositions out of the design-system package.** A `RestaurantCard` belongs in your app.
7. **Respect the brand boundary** — ship your own colour ramp in the single brandable slot, and your own typeface and icon set.

### Generating Flutter tokens

```bash
python3 tools/gen_flutter.py                       # writes generated/flutter/*.dart
python3 tools/gen_flutter.py --out lib/src/tokens  # straight into your package
python3 tools/gen_flutter.py --out lib/src/tokens --check   # CI: fail if stale
```

Python 3.9+, standard library only. Output passes `dart analyze` with no issues:

| File | Contents |
|---|---|
| `raw_colors.dart` | `SushiRawColors` — 220 family steps + neutrals and rating aliases |
| `color_ramps.dart` | `SushiColorRamp`, plus `SushiLightRamps` / `SushiDarkRamps` for all 22 families (dark Red's `v500 → Red600` override included) |
| `semantic_colors.dart` | One class per semantic group and the `SushiColorScheme` aggregate; Sushi's White stubs are marked `PLACEHOLDER` |
| `light_scheme.dart` / `dark_scheme.dart` | `sushiLightColorScheme({brand})` / `sushiDarkColorScheme({brand})` — two independent maps, rebrandable via any ramp |
| `sushi_typography.dart` | The 60 `TextStyle` primitives (no font family — bring your own) |
| `spacing_scale.dart` | `SushiSpacing` — the 11-step ramp and its 4 aliases |
| `icon_codes.dart` | `SushiIconCodes` — all 1,179 codepoints (no glyphs — bring your own icon font) |
| `sushi_tokens.dart` | Barrel export |

```dart
import 'tokens/sushi_tokens.dart';

final colors = sushiDarkColorScheme(brand: SushiDarkRamps.teal);
Text('Order now', style: SushiTypography.semiBold300.copyWith(color: colors.text.primary));
```

---

## 7. Honest limitations

- Contrast ratios were **computed for this knowledge base**, not taken from the repository — Sushi ships no contrast tooling.
- Icon **categories are inferred** from name tokens; the repository ships no taxonomy.
- Several colour roles are **placeholder `White` stubs** in the source; they are listed and excluded rather than documented as design values.
- The **calendar package is undocumented and appears vendored**; it was inventoried but not deeply analysed, because it carries no Sushi design language.
- No runtime behaviour was executed — the extraction is static. Rendered appearance (particularly Compose shadow rendering) should be validated visually against the sample app.
- Sushi is **stable on Android** and, per its own blog, still maturing on iOS, desktop and web.

Full detail in [`EXTRACTION_SUMMARY.md`](EXTRACTION_SUMMARY.md).

---

## 8. Attribution and licence

**This is an independent, unofficial documentation project.** It is not produced, endorsed, sponsored or reviewed by Eternal Ltd. (Zomato), and is not affiliated with them.

The subject, [`Zomato/compose-sushi`](https://github.com/Zomato/compose-sushi), is © 2025 Eternal Ltd. (Zomato) and Apache-2.0 licensed. This knowledge base documents that design system's **mechanics** so they can be reimplemented in another stack. It deliberately excludes Zomato's brand identity — the Okra typeface, Wasabicons artwork, product-specific icons, and the brand red *as a brand*. See [`AI_DESIGN_SYSTEM_GUIDE.md §9`](AI_DESIGN_SYSTEM_GUIDE.md) for the full brand boundary, and [`NOTICE`](NOTICE) for the attribution statement.

"Zomato", "Eternal" and "Sushi" are used here only to identify the system being described; those marks belong to their owners.

### Licence

This repository is licensed under the **Apache License 2.0** — see [`LICENSE`](LICENSE). That matches the upstream project, so a derivative work built from these documents stays compatible with it.

Using this to build your own design system is exactly the intended use. Two conditions carry through from the licence and the brand boundary: keep the attribution in [`NOTICE`](NOTICE), and ship your own brand — your own colour ramp in the brandable slot, your own typeface, your own icon set.

### Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). In short: corrections are welcome, especially ones that catch a value this extraction got wrong. Because every claim here is evidence-labelled, a correction should say which label it carries and, for a `SOURCE` claim, cite the file in `Zomato/compose-sushi` it was read from. Please do not submit Zomato brand assets, and do not relabel an `INFERRED` or `RECOMMENDED` claim as `SOURCE` or `DOCUMENTED` without a citation.
