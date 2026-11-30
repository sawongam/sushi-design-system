# Extraction Summary

> What was analysed, what was found, what could not be resolved, and what to do next.
> Generated as the final step of a full source-first extraction of `Zomato/compose-sushi` (branch `dev`).

---

## 1. Scope of the analysis

| Area | Coverage |
|---|---|
| Kotlin source read | `sushi/sushi-core` (1 file) and `sushi/sushi-compose` (~300 files) — every foundation, atom, component, modifier, shape and markdown processor |
| Sample app | all 27 showcase screens, the 20-variant theme controller, `BaseScreen`, `AppTopBar` |
| Documentation | all 39 mkdocs pages, `mkdocs.yml`, the announcement blog, the root README |
| Tooling | `dev-tools/wasabi` (icon codegen), `build-logic/publishing`, all 4 CI workflows, `settings.gradle.kts`, both module `build.gradle.kts` |
| Assets | fonts (9), drawables (2), Lottie (1), 26 documentation screenshots |
| Not read line-by-line | the `website/` module's vendored syntax highlighter (`com.wakaztahir.codeeditor`, ~40 files — third-party, no design content) and the 30+ calendar files beyond their public API |

---

## 2. Outputs

| Metric | Count |
|---|---|
| **Foundation areas analysed** | **11** — colours, typography, spacing, dimensions, shapes, borders, elevation, iconography, motion, accessibility, theme architecture |
| **Components analysed** | **31** (+5 undocumented calendar variants inventoried) |
| **Modifiers/utilities analysed** | **16** |
| **Token categories extracted** | **9** — raw colours, semantic colours, typography, spacing, dimensions, shapes, borders, elevation, motion |
| **JSON datasets created** | **9** — 8 domain datasets + 1 master summary |
| **Markdown documents** | **31** (8,535 lines, ~441 KB) — plus this repository’s `README.md` and `CONTRIBUTING.md` |
| **Total knowledge base** | ~833 KB (docs + datasets, excluding licence files and tooling) |
| **Values verified against source** | **143 automated assertions, 0 failures** |
| **Relative cross-links verified** | 208, all resolve |
| **JSON files validated** | 9/9 |

### Extracted token counts

| Token family | Count |
|---|---|
| Raw colour tokens | **230** (224 literal ARGB + 6 rating aliases) |
| Colour families × steps | **22 × 10** |
| Theme-aware `ColorSpec` values | **226** light/dark pairs + 4 plain |
| Semantic colour roles | **280** across 15 groups, ×2 schemes |
| Brand variants | **20** |
| Typography tokens | **60** (6 weights × 10 sizes) |
| Spacing steps | **11** + 4 semantic aliases |
| Icon codepoints | **1,179** (`U+E800`–`U+F4D4`, all PUA) |
| Distinct corner radii observed | **9** |
| Elevation values | **2** |

---

## 3. Major architectural findings

1. **Sushi is a rendering target for server-described UI.** This is nowhere in the documentation, but it explains almost every other decision: string-addressable colours (`ColorName` + `ColorVariation`), hex-string icon codes, a colour-token mapper, nullable-everything props, a sealed image-or-animation media type, a markdown dialect whose syntax reaches into the token system, and a 60-token type matrix with *no named roles* (because a server cannot ask for "headlineMedium").

2. **The colour system has four layers, and layers 2 and 3 are parallel, not stacked.** Semantic roles bind directly to raw tokens; light/dark divergence is expressed by supplying *different raw tokens per scheme*, not by an adaptive wrapper. A port needs two complete semantic maps, not one plus a transform.

3. **Dark mode is not an inversion.** Grey maps onto **Slate**, the 400–600 band compresses rather than mirroring, four families are theme-invariant, and surfaces get *lighter* to express elevation.

4. **Hierarchy comes from colour and size, never from elevation.** The entire elevation vocabulary is `0` and `3` dp; `SushiCard` defaults to zero; `Modifier.sushiShadow` is a **no-op in dark mode**. Light mode separates with 1 dp hairlines, dark mode with a luminance ladder.

5. **Semantic colour is deliberately decoupled from brand.** `error` is **Orange** precisely because Red is the brand. `offer` (Blue) is a **fourth first-class status state** with no Material equivalent, and `aerobar` adds a fifth (`discover`).

6. **One brandable slot re-skins everything.** `ThemeColorScheme` is referenced by ~15 roles across 8 groups plus the text-selection colours. Twenty variants ship. This is the most portable idea in the repository.

7. **Density is a design position, not an accident.** 12 sp body, 1.2 em line height, 12 dp margins, and Material's minimum touch target **actively disabled**. Coherent for dense commerce listings; a deliberate decision a port must consciously accept or override.

8. **The library is small by design.** 31 primitives, no product components, no app bar, no list component, no carousel. Everything else is a composition — which is exactly why it is reusable.

9. **The commerce layer is real and reusable.** `SushiStepper`'s ADD→counter interaction, the `res` rating ramp (darker = better), the `dish` chip, the `crystal` tracking states (including a rain delay), the `aerobar` five-state strip, `TicketShape`, and grayscale-for-unavailable are genuine encodings of food-ordering problems.

10. **Performance is a sustained discipline.** `@Immutable` everywhere, `@JvmInline value class` for every spec, two colours bit-packed into one `ULong`, `staticCompositionLocalOf`, `@ReadOnlyComposable`, memoised markdown, `PassThroughBox` to avoid a constraint-loosening pass, and Material's `Button` and `Switch` forked to strip minimum sizing.

11. **The icon pipeline is the one mature piece of tooling.** A Fontello config generates both `SushiIconCodes.kt` and the docs page, automated in CI. Everything else — including the component documentation — is hand-written and has drifted.

---

## 4. Important limitations

### Of Sushi itself

| Limitation | Detail |
|---|---|
| **Accessibility does not match the claim** | The docs say accessibility is "built into every component" and follows WCAG. In fact there are **7 accessibility touch-points across 31 components**. Snackbars are not announced; checkbox and switch state is not announced; the switch announces the wrong role; touch-target minimums are disabled; `SushiStepper` has no semantics; `Modifier.contentDescription` is a **test hook** that assistive technology does not read. |
| **~40 colour roles are placeholder `White` stubs** | Marked `// ctodo: Fix with actual values, after defaults are merged in View sushi.` The `shimmer`, `slider` and `filter` groups are entirely stubbed, as are all 11 `button.tertiary*` roles. |
| **Three colour groups have no component** | `slider` and `filter` (stubbed) and `aerobar` (real values). The colour layer was ported from Zomato's older View-based Sushi ahead of the Compose components. |
| **No responsive layer at all** | No breakpoints, no `WindowSizeClass`, no max content width, no adaptive anything — despite targeting desktop and web. |
| **No motion tokens** | No `SushiMotion` object; durations are per-component constants. No reduced-motion handling anywhere. |
| **No shape scale** | One themeable radius (8 dp) that almost no component reads. |
| **No named typography roles** | A bare 6 × 10 matrix. |
| **No determinate progress** | Nowhere in the library. |
| **Documentation drift** | Nine concrete discrepancies found (a non-existent `shapes` parameter, a wrong import path, a non-existent `colors.background` group, props documented that do not exist, 4 of 9 markdown processors undocumented, and the accessibility over-claim). |
| **Known bugs** | `SushiSwitch` announces `Role.Checkbox`; `SushiDropDown` reads `tonalElevation` where it means `shadowElevation`; `icon.success` is darker in dark mode than in light. |

### Of this extraction

| Limitation | Detail |
|---|---|
| **Static analysis only** | No code was executed and nothing was rendered. Compose's shadow rendering in particular will not match a naive Flutter `BoxShadow` translation — calibrate visually. |
| **Contrast ratios are computed, not sourced** | Sushi ships no contrast tooling; the ratios in `colors.md §9` and `colors.json → contrast` were calculated for this knowledge base and are labelled `INFERRED`. |
| **Icon categories are inferred** | The repository ships no taxonomy. The 11 categories in `icons.json` come from keyword-matching name tokens, and 281 of 1,179 icons remain uncategorised. |
| **The calendar was inventoried, not analysed** | 30+ files, undocumented, absent from the nav and sample app, and its API closely mirrors `kizitonwose/Calendar`. Treated as vendored and marked do-not-port. |
| **Principles in Part B are inferred** | They are supported by cited evidence, but they are *this extraction's* reading, not Zomato's stated position. They are labelled and separated from Part A for exactly that reason. |
| **Screenshots not analysed** | The 26 `preview_*.png` files were catalogued but not visually inspected; every visual claim comes from source. |
| **`website/` skimmed** | Its vendored syntax highlighter contains no design-system content. |

---

## 5. Unresolved areas

| Question | Status |
|---|---|
| What were the *intended* values for the ~40 stubbed roles? | Unknowable from this repository — the comment points at "View sushi", a Zomato-internal predecessor. |
| Is there an `Aerobar` component elsewhere? | The colour group has real, complete values but no composable here. |
| Why does the `FontFamily` bind weights one step lighter than their names? | Consistent across all five platform `actual`s, so deliberate. `INFERRED`: it compensates for Okra's optical weights. Not documented. |
| Why is `icon.success` darker in dark mode? | Inconsistent with every other status role. Probably a bug; flagged, not replicated. |
| Are there official icon categories? | None in the repository. The Fontello config carries only `code`, `css` and `selected`. |
| What are Zomato's actual rating thresholds? | The `res` ramp implies 5.0/4.5/4.0/3.5/3.0/2.5 bands, but the mapping logic lives in product code, not here. |
| Is there a Figma library? | **No design-tool artefact of any kind exists in this repository** — a full-text search for `figma`, `sketch`, `zeplin` and `design token` returns zero hits. |
| What is the intended `SushiTag` selected state? | No selected state exists; the caller swaps `type` and `color`. The composition in `food-commerce.md §8.4` is `RECOMMENDED`, not sourced. |

---

## 6. Confidence

| Area | Confidence | Why |
|---|---|---|
| Colour values and structure | **Very high** | Parsed programmatically from source; 230 raw tokens and 280 semantic roles extracted without transcription |
| Typography, spacing, dimensions, shapes | **Very high** | 143 automated assertions against source, all passing |
| Icons | **Very high** for names/codepoints; **low** for categories | The catalogue is generated; the taxonomy is inferred |
| Component APIs, variants, sizes, states | **High** | Read from `*Props`, `*Defaults` and implementations |
| Motion | **High** | Every value located, though no motion token system exists to extract |
| Accessibility | **Very high** | Exhaustive grep across `commonMain` for every semantics API |
| Documented principles | **Very high** | Quoted verbatim |
| Inferred principles | **Medium-high** | Each cites its evidence, but they remain interpretation |
| Rendered appearance | **Not assessed** | Static analysis only |

---

## 7. Recommended next step

**Start with token generation, not with components.**

1. **Generate `sushi_tokens`** (pure Dart, no Flutter dependency) from `data/colors.json`, `data/typography.json`, `data/spacing.json` and `data/icons.json`. Mark the output `// GENERATED — DO NOT EDIT`. [`tools/gen_flutter.py`](tools/gen_flutter.py) does exactly this. This alone gives you 230 colours, 280 semantic roles ×2 schemes, 60 type tokens and 1,179 icons with zero transcription risk.
2. **Build the theme layer** — one `ThemeExtension` per concern, a `SushiTheme.of` facade, and the Material neutralisation (`NoSplash`, `surfaceTintColor: transparent`, card elevation 0).
3. **Build `SushiText` and `SushiIcon`** — everything composes them, and this is where you decide the text-scaling behaviour that everything else inherits. Verify at 2.0× text scale before going further.
4. **Add the shared state resolver and a `SushiTouchTarget` wrapper** *before* the first real component, so every component gets correct state precedence and a 48 dp target for free.
5. **Then `SushiButton`** — it exercises the whole stack: tokens, states, press feedback, ink policy, semantics, intrinsic sizing.

Full plan: [`flutter/recommended-flutter-architecture.md §14`](flutter/recommended-flutter-architecture.md) (milestones M1–M9) and [`flutter/flutter-porting-guide.md §15`](flutter/flutter-porting-guide.md) (component order).

Before writing any UI, read [`AI_DESIGN_SYSTEM_GUIDE.md`](AI_DESIGN_SYSTEM_GUIDE.md) — particularly §5 (the ten most-misunderstood facts), §7 (do not port) and §9 (the brand boundary).

---

## 8. Quality-control results

| Audit | Result |
|---|---|
| **1 — Completeness** | All 30 required deliverables present. Every one of the 31 components appears in both the matrix and a detail document. All 11 foundation areas documented. |
| **2 — Source correctness** | **143 automated assertions against the Kotlin source, 0 failures.** Spacing, type scale, weights, button/tag/stepper/switch/OTP/divider/loader/shimmer/snackbar/tooltip/dropdown/card/rating geometry, squircle smoothing, spring constants, theme wiring and the three known bugs all verified. |
| **3 — Consistency** | Counts agree across every markdown file and JSON dataset (1,179 icons · 31 components · 60 type tokens · 22 families · 20 brands · 280 roles · 2 elevation values). No terminology variants found. |
| **4 — JSON validity** | 9/9 files parse. |
| **5 — Cross-references** | 199 relative links checked; all resolve. |
| **6 — AI usability** | *Could another AI implement a coherent Flutter design system from these files without reading the Sushi repository?* **Yes** — every token value, component API, state rule and architectural relationship is present, machine-readable, and source-cited; the gaps and bugs are explicitly listed rather than silently inherited; and the four evidence labels let a consumer distinguish fact from inference from recommendation. |
