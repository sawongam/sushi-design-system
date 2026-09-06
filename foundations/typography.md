# Typography — Sushi Design System

> Machine-readable companion: [`../data/typography.json`](../data/typography.json)
> Evidence labels: `SOURCE` · `DOCUMENTED` · `INFERRED` · `RECOMMENDED`

---

## 1. Shape of the system `SOURCE`

Sushi's typography is a **pure 6 × 10 matrix**: six weights × ten sizes = **60 `TextStyle` tokens**. There are no named roles (`display`, `headline`, `body`, `caption`) anywhere in the system.

```
                050  100  200  300  400  500  600  700  800  900
                10sp 12sp 13sp 14sp 16sp 18sp 20sp 22sp 25sp 28sp
Light      300   ●    ●    ●    ●    ●    ●    ●    ●    ●    ●
Regular    400   ●    ●    ●    ●    ●    ●    ●    ●    ●    ●
Medium     500   ●    ●    ●    ●    ●    ●    ●    ●    ●    ●
SemiBold   600   ●    ●    ●    ●    ●    ●    ●    ●    ●    ●
Bold       700   ●    ●    ●    ●    ●    ●    ●    ●    ●    ●
ExtraBold  800   ●    ●    ●    ●    ●    ●    ●    ●    ●    ●
```

Every one of the 60 styles is identical except for `fontSize` and `fontWeight`:

```kotlin
TextStyle(
    fontSize      = SushiTextSize<NNN>,
    fontWeight    = SushiFontWeight.<Name>.fontWeight(),
    fontFamily    = OkraFontFamily,
    lineHeight    = 1.2.em,
    letterSpacing = 0.00.em
)
```

Source: `sushi/sushi-compose/src/commonMain/kotlin/com/zomato/sushi/compose/foundation/SushiTypographyTokens.kt`

`INFERRED` — this is a deliberate design decision, not an omission. Sushi is built for **backend-driven UI**: a server sends `{"font": "semibold", "size": 300}` and the client resolves a style. A named-role scale (`headlineMedium`) cannot express that. The cost is that semantic hierarchy must be re-established by the consuming app (see §6).

---

## 2. Font families `SOURCE`

| Purpose | Symbol | Family | Assets |
|---|---|---|---|
| Text | `OkraFontFamily` | **Okra** | `okra_thin`, `okra_extralight`, `okra_light`, `okra_regular`, `okra_medium`, `okra_semibold`, `okra_bold` (`.ttf`) |
| Icons | `WasabiFontFamily` | **Wasabicons** | `wasabicons.ttf` |

Declared as `expect val` in `foundation/Type.kt` with `actual` implementations per platform (`Type.android.kt`, `Type.desktop.kt`, `Type.ios.kt`, `Type.js.kt`, `Type.wasmJs.kt`). Non-Android platforms load the TTFs through a `FontLoader` cache populated by `preloadFonts()` from Compose resources.

> **Brand boundary.** Okra is Zomato's proprietary typeface. It is **brand identity, not reusable design-system mechanics.** A port should substitute its own typeface and keep the *scale*, the *1.2em line height* and the *weight ladder*. Wasabicons is likewise a proprietary icon font — see [iconography.md](iconography.md).

### The weight-binding offset — read this before porting `SOURCE`

The `FontFamily` maps `FontWeight` values to files **one step lighter than the name suggests**:

| `FontWeight` | Okra file loaded |
|---|---|
| `W50` | `okra_thin` |
| `W100` | `okra_thin` |
| `W200` | `okra_extralight` |
| `W300` | `okra_light` |
| `W400` | `okra_regular` |
| **`W500`** | **`okra_regular`** |
| **`W600`** | **`okra_medium`** |
| **`W700`** | **`okra_semibold`** |
| **`W800`** | **`okra_bold`** |
| `W900` | `okra_bold` |

So `SushiFontWeight.Medium` (numeric 500) actually renders **okra_regular**; `SemiBold` (600) renders **okra_medium**; `Bold` (700) renders **okra_semibold**; `ExtraBold` (800) renders **okra_bold**.

The same shifted binding is repeated in every platform `actual`, so it is deliberate, not an Android bug. `INFERRED` — Okra's optical weights run heavy, and the shift compensates.

**Porting consequence:** if you map `SushiFontWeight` numerically onto a variable font, your UI will render **one step heavier than Sushi**. Either replicate the offset, or re-tune the numeric weights against your chosen typeface and document the change.

Note also that `okra_extrabold.ttf` ships in resources but is **never referenced** by any `FontFamily`.

---

## 3. The size scale `SOURCE`

| Step | Symbol | sp | Δ from previous |
|---|---|---|---|
| 050 | `SushiTextSize050` | 10 | — |
| 100 | `SushiTextSize100` | 12 | +2 |
| 200 | `SushiTextSize200` | 13 | +1 |
| 300 | `SushiTextSize300` | 14 | +1 |
| 400 | `SushiTextSize400` | 16 | +2 |
| 500 | `SushiTextSize500` | 18 | +2 |
| 600 | `SushiTextSize600` | 20 | +2 |
| 700 | `SushiTextSize700` | 22 | +2 |
| 800 | `SushiTextSize800` | 25 | +3 |
| 900 | `SushiTextSize900` | 28 | +3 |

Source: `foundation/Dimen.kt`

`INFERRED` — this is **not** a modular scale (no constant ratio) and it is not a 4pt grid. It is hand-tuned, and the tuning has a clear intent: the **10/12/13/14 cluster** is where a dense commerce UI lives (price, metadata, list rows, chips, badges), so it is finely graded with 1–2 sp steps. Above 16 sp the steps widen because display sizes need fewer, more distinct options.

**Do not "regularise" this scale in a port.** The 13 sp step in particular is load-bearing: it is the Small-button label, the Small-tag label and the icon size that pairs with them.

The **same numeric ladder is reused for icons** (`SushiIconSize.Size50 … Size900`), which is what makes icons and text align optically at every size. See [iconography.md](iconography.md).

---

## 4. Line height and letter spacing `SOURCE`

| Property | Value | Applies to |
|---|---|---|
| `lineHeight` | **`1.2.em`** | all 60 styles, no exception |
| `letterSpacing` | **`0.00.em`** | all 60 styles, no exception |

Two consequences that matter:

1. **Line height is relative, not absolute.** Because it is `em`, it scales with the font size *and* with `SushiTheme.fontSizeMultiplier`. A port that substitutes fixed sp line heights will break at large accessibility text sizes.
2. **1.2 is tight.** Material's body styles sit around 1.43–1.5. At 1.2, multi-line body text in Sushi is noticeably denser. This is consistent with the rest of the system (see [../principles/design-principles.md](../principles/design-principles.md) on density) but it means **Sushi's type is optimised for one- and two-line strings, not for paragraphs.** If your app has long-form copy, override `lineHeight` per call via `SushiTextProps.lineHeight`.

Sushi ships **no tracking at all**. There is no tightened display style and no loosened caption style. Per-call override is available via `SushiTextProps.letterSpacing`.

`SushiIcon` additionally forces `LineHeightStyle(alignment = Center, trim = Both)` on its glyph so the icon box has no extra leading and baselines with adjacent text.

---

## 5. Weights `SOURCE`

```kotlin
enum class SushiFontWeight(val label: String, val weight: Int) {
    Light("light", 300), Regular("regular", 400), Medium("medium", 500),
    SemiBold("semibold", 600), Bold("bold", 700), ExtraBold("extrabold", 800)
}
```

`SushiFontWeight.fromLabel("semibold")` resolves from a string — again, the backend-driven path. The lowercase labels are part of the wire contract.

Note there is no `Thin` (100) or `Black` (900) in the enum even though the `FontFamily` binds files for them.

---

## 6. Semantic roles — the layer Sushi does *not* ship `INFERRED`

Because there are no named roles, the only evidence of intended semantics is what components actually use. This is the de-facto role map:

| Inferred role | Style | Bound by |
|---|---|---|
| **body / default** | `Regular100` — 12 sp / 400 | `SushiTextDefaults.textType` (the default for any `SushiText` with no `type`) |
| control label, small | `regular200` — 13 sp / 400 | `SushiButton` Small |
| control label, medium | `regular300` — 14 sp / 400 | `SushiButton` Medium; `SushiCheckBox`/`SushiRadioButton`/`SushiSwitch` labels; `SushiTextField` input |
| control label, large | `regular400` — 16 sp / 400 | `SushiButton` Large |
| control label, compact | `regular100` — 12 sp / 400 | `SushiCheckBox` Mini |
| field label | `regular100` — 12 sp / 400 | `SushiTextFieldDefaults.labelTextStyle` |
| support / error text | `regular100` — 12 sp / 400 | `SushiTextFieldDefaults.supportTextStyle` |
| tag label | `semiBold050/100/200/300/400` by tag size | `getTagTextType()` |
| stepper value | `SemiBold300/400/600` or `Bold600` by stepper size | `StepperDefaults.getStepperTextFontType()` |
| button subtext | **0.75 × the button's own font size**, same weight | `SushiButtonDefaults.getSubtextTextStyle()` |

Three things to take from this:

1. **The default body size is 12 sp, not 14 or 16.** That is small. It confirms the density thesis.
2. **Regular (400) is the weight of prose and controls; SemiBold (600) is the weight of compact chrome** (tags, steppers). Bold and ExtraBold are never a component default — they are always opt-in by the caller.
3. `getSubtextTextStyle` is the only **ratio-derived** style in the whole system (`fontSize × 0.75`). Everything else is a lookup. Port it as a ratio, not as fixed values, or button subtext will break when the caller supplies a custom `fontType`.

**A port must add the semantic layer.** See [../flutter/recommended-flutter-architecture.md](../flutter/recommended-flutter-architecture.md) — the recommendation is to keep Sushi's 60-token primitive matrix *and* layer named roles on top, so both the server-driven and the human-authored paths work.

---

## 7. `TextTypeSpec` — the typography abstraction `SOURCE`

Mirrors `ColorSpec`:

```kotlin
sealed interface TextTypeSpec { @get:Composable val typeStyle: TextStyle }
```

| Implementation | Use |
|---|---|
| `SushiTextType` (enum, 60 entries) | `SushiTextType.Bold300` — resolves against `SushiTheme.typography` at read time, so it follows theme overrides |
| `TextStyleTextType` via `TextStyle.asTextTypeSpec()` | wrap an arbitrary `TextStyle` |
| `ProviderTextTypeSpec` | lazily computed |
| `TextTypeSpec.transform { … }` | adapt a style at the call site: `SushiTextType.Bold700.transform { it.copy(letterSpacing = 1.sp) }` |

**Naming inconsistency to carry carefully:** the enum's smallest step is `SushiTextType.Regular50` (two digits) while the theme property is `SushiTheme.typography.regular050` (three digits). Everything from 100 up agrees.

---

## 8. Consuming typography through the theme `SOURCE`

```kotlin
SushiTheme.typography.semiBold300     // a TextStyle
SushiTextType.SemiBold300.typeStyle   // the same TextStyle, resolved via the theme
```

`SushiTextType` reads `SushiTheme.typography` internally, so **overriding the theme changes the enum's output too**. That is the mechanism that makes theme-level typography overrides actually take effect at every call site.

### Customisation `SOURCE`

```kotlin
// Cheapest useful override — swaps the typeface everywhere, keeps the whole scale
SushiTheme(typography = sushiTypography(fontFamily = MyBrandFont)) { … }

// Finest override — one style
SushiTheme(typography = sushiTypography(bold900 = myDisplayStyle)) { … }
```

`sushiTypography()` is the factory; it defaults all 60 styles and applies `.with(fontFamily)` to each. `SushiTypography` itself is a plain data class with 61 required parameters — **do not construct it directly.**

### Material bridge `SOURCE`

`SushiTypography.materialTypography` is Material 3's default `Typography` with `fontFamily` replaced by Okra on all 15 Material roles. Sushi does **not** remap Material's sizes onto the Sushi scale. So a raw Material component placed inside `SushiTheme` inherits the typeface but keeps Material's type scale — a visible inconsistency if you mix libraries.

---

## 9. Accessibility scaling `SOURCE`

```kotlin
typealias SushiFontSizeMultiplier = (TextUnit) -> TextUnit
```

Provided through `SushiTheme(fontSizeMultiplier = …)`, default identity. Its KDoc says it is applied **on top of** the platform's own font scaling — it is an app-level multiplier, not a replacement.

| Component | Behaviour |
|---|---|
| `SushiIcon` | **always** applies it — icons grow with the user's text-size preference |
| `SushiText` | applies it unless `props.disableLinearFontScaling == true` |

`INFERRED` — that icons scale with text is a real accessibility strength, and it is a direct consequence of the icon-font architecture. Preserve it in a port (Flutter's `Icon` does *not* do this by default — see [iconography.md](iconography.md) §Porting).

`SushiTextProps.autoSize: TextAutoSize` additionally lets text shrink to fit its constraints, taking precedence over the size in `type`.

---

## 10. Porting checklist `RECOMMENDED`

1. Port the **10-step sp ladder verbatim**. Do not regularise it.
2. Port **1.2 line height as a multiplier**, never as fixed logical pixels.
3. Port **zero letter spacing** and resist the urge to add tracking.
4. Decide explicitly about the **weight-binding offset** (§2) and document the decision.
5. Keep the **60-token primitive matrix** for server-driven styling.
6. **Add** a named semantic role layer on top — Sushi's biggest gap.
7. Reproduce **`getSubtextTextStyle` as a 0.75 ratio**.
8. Reproduce **`fontSizeMultiplier` applying to icons as well as text**.
9. Substitute your own typeface; Okra is brand, not system.

---

## 11. Discrepancies

| Documentation says | Implementation | Prefer |
|---|---|---|
| `foundations/typography.md` shows `SushiTypography(materialTypography = …, bold400 = …)` and "fill every required style (see Type.kt)" | The intended entry point is the `sushiTypography()` factory, which defaults all 60. Direct construction requires all 61 parameters. | implementation |
| `foundations/typography.md`: "Sizes: 050 to 900 (increments, see code for details)" | Accurate but unspecific; the concrete ladder is in §3 above. | implementation |
| No documentation mentions the weight→file offset | See §2. | implementation |
| Blog: "Weights: light, regular, medium, semiBold, bold, extraBold" | Correct. | agree |
