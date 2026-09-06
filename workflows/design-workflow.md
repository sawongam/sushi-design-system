# Design Workflow & Tooling

> Evidence labels: `SOURCE` · `DOCUMENTED` · `INFERRED` · `RECOMMENDED`
>
> **Headline finding:** there is **no Figma, Sketch, Zeplin, design-token JSON, Style Dictionary or design-tool integration anywhere in this repository.** A full-text search for `figma`, `sketch`, `zeplin`, `design spec` and `design token` across every `.md`, `.kt`, `.kts`, `.yml` and `.json` file returns **zero** hits. This document records the tooling that *does* exist, and what is missing for someone reproducing the design language in a design tool.

---

## 1. What actually exists `SOURCE`

```
┌───────────────────────────────────────────────────────────────────────────┐
│ AUTOMATED — the icon pipeline                                             │
│                                                                           │
│   dev-tools/wasabi/src/main/resources/                                    │
│     ├── config.json      (a Fontello-style glyph manifest)                │
│     └── wasabicons.ttf                                                    │
│                     │  push to either file                                │
│                     ▼                                                     │
│   .github/workflows/wasabi.yml  →  ./gradlew run                          │
│                     │                                                     │
│         ┌───────────┴────────────┐                                        │
│         ▼                        ▼                                        │
│   SushiIconCodes.kt        icon-browser.md                                │
│   ("DO NOT EDIT")          (searchable docs page)                         │
│         │                        │                                        │
│         └──── plus the .ttf copied to 3 locations ────┐                   │
│                                                       ▼                   │
│                                            mkdocs build → docs/           │
│                                            git commit && push (automated) │
└───────────────────────────────────────────────────────────────────────────┘

┌───────────────────────────────────────────────────────────────────────────┐
│ MANUAL — everything else                                                  │
│                                                                           │
│   Kotlin source ──(hand-written)──▶ mkdocs-website/docs/*.md              │
│   Screenshots   ──(hand-captured)─▶ docs/preview_*.png  (26 files)        │
│   Colour/type/spacing tokens ─────▶ nothing. No export, no design tool.   │
└───────────────────────────────────────────────────────────────────────────┘
```

`INFERRED` — the icon pipeline is genuinely mature and worth copying. Everything else is manual, and the documentation has demonstrably drifted from the implementation (see §6).

---

## 2. The icon pipeline in detail `SOURCE`

**Tool:** `dev-tools/wasabi` — a small Kotlin CLI (`Main.kt`, `KtOutput.kt`, `MkDocsOutput.kt`, `data/Config.kt`).

**Input schema:**
```json
{ "glyphs": [ { "code": 59392, "css": "book-table", "selected": true } ] }
```
That is a **Fontello/IcoMoon export format** (`kotlinx.serialization` with `@JsonIgnoreUnknownKeys`, so extra fields from the tool are tolerated). Only `selected: true` glyphs are emitted.

**CLI flags:** `--config`, `--objectName` (default `SushiIconCodes`), `--package` (default `com.zomato.sushi.compose.atoms.icon`).

**Outputs:** `out/SushiIconCodes.kt` and `out/icon-browser.md`.

**CI** (`.github/workflows/wasabi.yml`) triggers on a push to `config.json` **or** `wasabicons.ttf`, then:
1. runs the generator,
2. copies `SushiIconCodes.kt` into `commonMain`,
3. copies the `.ttf` into **three** places — `androidMain/res/font/`, `nonAndroidMain/composeResources/font/`, `mkdocs-website/docs/assets/fonts/`,
4. copies `icon-browser.md` into the docs source,
5. runs `mkdocs build`,
6. commits and pushes everything including the built `docs/`.

`INFERRED` — **the designer's interface to this system is a Fontello project.** A designer adds a glyph, exports `config.json` + the TTF, commits them, and the code and the documentation update themselves. That is the only place in the repository where a design artefact is the source of truth.

---

## 3. The documentation site `SOURCE`

| | |
|---|---|
| Generator | MkDocs + `mkdocs-material` |
| Source | `mkdocs-website/docs/` — 39 markdown pages |
| Output | `docs/` (`site_dir: ../docs`) → GitHub Pages at `zomato.github.io/compose-sushi` |
| Nav | 26 component pages + 3 foundation pages + icon browser + markdown + shapes |
| Fonts | Fira Sans (text), JetBrains Mono (code) — **not** Okra; the docs site does not use the design system's own typeface |
| Palette | `primary: custom` via `stylesheets/extra.css` |

Each component page follows a fixed template: front-matter (`title`, `description`) → prose → a preview screenshot → a code example → a parameter table.

**The preview images are 26 hand-captured PNGs** in `docs/` (`preview_button.png`, `preview_tag.png`, …). Nothing generates them. `INFERRED` — they will go stale, and there is no test that would catch it.

---

## 4. Component previews `SOURCE`

The in-repo visual references:

| Mechanism | Coverage |
|---|---|
| `@SushiPreview` annotation | on nearly every component; renders inside `SushiPreview { }`, which supplies a light or dark scheme via `isSystemInDarkTheme()` and sets `LocalInspectionMode = true` |
| Sample app (`app/`) | **27 showcase screens**, Android + iOS, with a live theme switcher covering all **20 brand variants** and a light/dark toggle |
| Website (`website/`) | a Compose-for-WASM component browser with a syntax-highlighting code viewer |
| Screenshot tests (`screenshotTestXX/`) | **9 atoms only**: Animation, Button, Checkbox, Icon, Image, Loader, RadioButton, Switch, Text |

The `@SushiPreview` source carries a commented-out Android multi-preview (light + dark side by side) with a `// TODO: Use Multi Preview when its supported in CMP.` note — so the both-mode preview is an intent, not a current capability.

`INFERRED` — the **sample app is the real design reference.** It is the only place where every component, every brand variant and both schemes can be seen together, and its `BaseScreen` even animates a circular reveal between theme changes so the transition itself is reviewable.

---

## 5. Release and versioning `SOURCE`

| Workflow | Trigger | Does |
|---|---|---|
| `wasabi.yml` | push to `config.json` / `wasabicons.ttf` | regenerates icons + docs, auto-commits |
| `version-bump.yml` | manual | bumps `version.properties` |
| `publish-release.yml` | push/merge to `master` | detects a version change, publishes `com.eternal.kits:sushi-core` and `:sushi-compose` |
| `android-sample-build-release.yml` | manual, with a patch/minor/major choice | builds and signs the sample APK |

Branch model: development on `dev`, releases via `release/vX.Y.Z` → `master`, then a sync PR back to `dev` (visible in the git log: *"add: sync pr after release"*).

Publishing is centralised in a Gradle convention plugin, `build-logic/publishing`, applied as `id("publishing-convention")` with `publishingName` / `publishingDescription` set per module.

---

## 6. Documentation drift `SOURCE`

Because the component docs are hand-written, they have diverged. Every case found during this extraction:

| Doc | Claim | Reality |
|---|---|---|
| `foundations/theme.md` | `import com.zomato.sushi.compose.theme.SushiTheme` | the package is `…compose.foundation` |
| `foundations/theme.md` | `SushiTheme(colorScheme, typography, shapes)` | **there is no `shapes` parameter** |
| `foundations/theme.md` | `SushiTheme.colors.background.primary` | no `colors.background` group; it is `colors.surface.backgroundPrimary` |
| `foundations/color-scheme.md` | palette roles are "primary, secondary, error, background, surface" | the real groups are text/icon/surface/border/button/stepper/tag/rating/res/dish/crystal/aerobar/shimmer/slider/filter |
| `foundations/typography.md` | customise via `SushiTypography(...)` | that constructor needs all 61 parameters; the entry point is `sushiTypography()` |
| `sushitag.md` | props include `fontColor`, `borderColor`, `markdown` | `SushiTagProps` has none of these — the label is a `SushiTextProps` and the border is a `BorderSpec` |
| `introduction.md` | "Accessibility features are built into every component… follow WCAG guidelines" | 7 accessibility touch-points across 31 components; see [../foundations/accessibility.md](../foundations/accessibility.md) |
| `markdown/overview.md` | documents 5 of the 9 processors | `==background==`, `{gradient(...)\|}`, `<u>…<u>` and the `color.` token path are undocumented |
| nav | 26 components | `SushiStepper`, `SushiScaffold` and the whole calendar package have no page |

**Rule for anyone using this knowledge base or the repository: prefer the implementation.** Every value in `knowledge/data/*.json` was extracted from source, not from documentation.

---

## 7. What is missing for a design tool `SOURCE`

| Missing | Consequence |
|---|---|
| **No Figma file, library or plugin** | a designer cannot pull Sushi components |
| **No design-token export** (no W3C DTCG JSON, no Style Dictionary, no `tokens.json`) | tokens exist only as Kotlin |
| **No colour-swatch export** | reproducing the 22 × 10 palette means reading `SushiRawColorTokens.kt` |
| **No type-ramp export** | same for the 6 × 10 matrix |
| **No spacing/radius export** | same |
| **No icon SVG export** | icons ship only as a TTF; a designer needs the Fontello project |
| **No generated component screenshots** | the 26 PNGs are hand-captured and unverified |
| **No visual-regression testing** | only 9 of 31 components have screenshot tests |
| **No contrast tooling** | no assertion anywhere; `text.tertiary` and below already fail AA |

`INFERRED` — the design→code direction is **not automated for anything except icons**. Colour, type and spacing decisions travel from design to code by hand.

---

## 8. Reproducing Sushi in a design tool `RECOMMENDED`

Everything needed is in this knowledge base. Suggested route:

**1. Colour styles** — from [`../data/colors.json`](../data/colors.json):
- 22 families × 10 steps as a raw palette (`families[*].steps[*].raw_hex`)
- two semantic collections, Light and Dark, from `semantic.*.{light,dark}` — **do not** derive dark from light
- the brand ramp as a separate, swappable collection
- skip `known_placeholders`

**2. Text styles** — from [`../data/typography.json`](../data/typography.json):
- 60 styles named `<weight><size>`, line height **120 %**, letter spacing **0**
- substitute your own typeface; Okra is proprietary
- add the named roles from `semantic_roles` — Figma users will want them

**3. Spacing and radii** — from [`../data/spacing.json`](../data/spacing.json) and [`../data/shapes.json`](../data/shapes.json):
- the 11-step ramp (0/1/2/4/6/8/10/12/16/24/32)
- the observed radius scale (3/4/6/8/10/12/20/28/30)

**4. Effects:**
- one shadow style at 3 dp for floating overlays
- **no shadow styles for dark mode** — that is the design

**5. Icons** — get the Fontello project (`dev-tools/wasabi/src/main/resources/config.json` + the TTF) and import the SVG source. [`../data/icons.json`](../data/icons.json) gives all 1,179 names and codepoints for naming the components.

**6. Components** — build the 31 primitives using the anatomy, variants, sizes and states in [`../components/`](../components/component-matrix.md). Use variant properties for type/size/state so the Figma component matches the code API.

---

## 9. Workflow recommendations for a Flutter port `RECOMMENDED`

Copy the icon pipeline's *shape* and extend it to everything else.

| Practice | Why |
|---|---|
| **One source of truth per token family, generating both code and docs** | it is the only part of Sushi's tooling that has not drifted |
| **Mark generated files** `// GENERATED — DO NOT EDIT` | Sushi does this for `SushiIconCodes.kt` |
| **Generate token code from a design-token JSON** (W3C DTCG or Style Dictionary), not by hand | closes the design→code gap Sushi leaves open |
| **Golden tests for every component × light/dark × state** | Sushi covers 9 of 31, and the docs screenshots are unverified |
| **Contrast tests in CI** | Sushi has none, and already has failing tokens |
| **Generate the docs' component previews from the golden tests** | eliminates hand-captured screenshots |
| **Lint against raw values** — ban `Color(0x` and bare `TextStyle(fontSize:` outside the token package | the cheapest anti-drift measure available |
| **A live component gallery app** | Sushi's sample app with its 20-variant theme switcher is genuinely the best artefact in the repository; build the equivalent early |
| **Keep the design-system package free of product components** | `sushi_patterns` separate from `sushi_ui`; see [../flutter/recommended-flutter-architecture.md §5](../flutter/recommended-flutter-architecture.md) |
