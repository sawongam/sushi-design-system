# Architecture — Sushi Design System

> Evidence labels: `SOURCE` · `DOCUMENTED` · `INFERRED` · `RECOMMENDED`
> Flutter translation: [flutter/recommended-flutter-architecture.md](flutter/recommended-flutter-architecture.md)

---

## 1. Repository map `SOURCE`

```
compose-sushi/
├── sushi/
│   ├── sushi-core/          ← 1 Kotlin file. Pure Kotlin, no Compose.
│   └── sushi-compose/       ← the design system (≈300 Kotlin files)
├── app/                     ← sample app: 27 showcase screens, Android + iOS
├── website/                 ← Compose-for-Web/WASM component browser
├── docs/                    ← generated mkdocs site (build output)
├── mkdocs-website/          ← mkdocs source (39 markdown pages + nav)
├── dev-tools/wasabi/        ← icon-font codegen CLI
├── build-logic/publishing/  ← Gradle convention plugin for Maven publishing
├── blog/                    ← the announcement post
├── iosApp/                  ← Xcode wrapper for the sample app
└── gradle/                  ← version catalog
```

Gradle: `settings.gradle.kts` includes `:sushi-core` and `:sushi-compose` unconditionally, and `:app` only when the build is standalone or `compositeBuild.includeSampleApps=true` is set. `:website` is commented out. This matters: **the sample app is not a dependency of the library**, so the library has no reverse coupling to product code.

Published artefacts: `com.eternal.kits:sushi-core` and `com.eternal.kits:sushi-compose`.

Targets: `androidTarget` (JVM 17), `jvm("desktop")`, `js(IR)`, `wasmJs`, `iosArm64`, `iosSimulatorArm64`. (`iosX64` was dropped — Compose Multiplatform 1.11.1 no longer publishes it.)

---

## 2. The layer stack `SOURCE`

```
┌────────────────────────────────────────────────────────────────────────┐
│  PRODUCT CODE                       app/, website/, or your app        │
│  Composes primitives into screens. Owns state, navigation, data.       │
└──────────────────────────────┬─────────────────────────────────────────┘
                               │ SushiTheme { … }
┌──────────────────────────────▼─────────────────────────────────────────┐
│  COMPONENTS      components/    bottomsheet, dialogs, dropdown, media,  │
│  (composed)                     otptextfield, pager, ratingbar,         │
│                                 scaffold, stepper, tooltip, viewflipper,│
│                                 calender                                │
│                  Built FROM atoms. May own state (SushiOTPState,        │
│                  SushiSnackbarHostState, CalendarState).                │
└──────────────────────────────┬─────────────────────────────────────────┘
                               │
┌──────────────────────────────▼─────────────────────────────────────────┐
│  ATOMS           atoms/         animation, border, button, card,        │
│  (irreducible)                  checkbox, color, icon, image,           │
│                                 indicators, loader, radio, separator,   │
│                                 shimmer, snackbar, switch, tag, text,   │
│                                 textfield                               │
│                  Stateless. Read the theme. Never own business state.   │
└──────────────────────────────┬─────────────────────────────────────────┘
                               │
┌──────────────────────────────▼─────────────────────────────────────────┐
│  CROSS-CUTTING   modifiers/  shapes/  markdown/  gestures/  layout/     │
│                  animation/  accessibility/  utils/  toast/  internal/  │
│                  Reusable behaviour, usable by any layer.               │
└──────────────────────────────┬─────────────────────────────────────────┘
                               │
┌──────────────────────────────▼─────────────────────────────────────────┐
│  FOUNDATION      foundation/    Theme.kt, SushiColorScheme.kt,          │
│                                 SushiTypography.kt, SushiDimension.kt,  │
│                                 Dimen.kt, Color.kt, SushiRawColorTokens,│
│                                 SushiFontWeight, Type.kt, Indication.kt │
│                  + foundation/colorscheme/  (20 brand variants)         │
│                  Tokens and the CompositionLocal plumbing.              │
└──────────────────────────────┬─────────────────────────────────────────┘
                               │
┌──────────────────────────────▼─────────────────────────────────────────┐
│  CORE            sushi-core     SushiColorToken (interface + factory)   │
│                  Pure Kotlin, NO Compose dependency.                    │
└────────────────────────────────────────────────────────────────────────┘
```

### Why `sushi-core` exists at all `INFERRED`

`sushi-core` contains **one file, 39 lines**: the `SushiColorToken` interface and a factory function. No Compose dependency.

That looks like over-engineering until you see the purpose: a **non-UI module** (a networking layer, a server-driven-UI payload model, a shared KMP domain module) can depend on `sushi-core` and produce colour tokens *without pulling in Compose*. The UI layer resolves them later through `SushiColorTokenMapper`.

`INFERRED` — this is the seam between "the server describes a colour" and "Compose renders it," and it is the cleanest architectural idea in the repository. The Flutter equivalent is a plain-Dart `sushi_tokens` package that `sushi_ui` depends on but not vice versa.

---

## 3. The theme mechanism `SOURCE`

`foundation/Theme.kt` defines eight `staticCompositionLocalOf` values, seven of which are `internal`:

| Local | Type | Default |
|---|---|---|
| `LocalSushiColorScheme` | `SushiColorScheme` | `sushiDefaultLightColorScheme()` |
| `LocalSushiTypography` | `SushiTypography` | `sushiTypography()` |
| `LocalSushiDimension` | `SushiDimension` | `sushiDimension()` |
| `LocalSushiFontSizeMultiplier` | `(TextUnit) -> TextUnit` | identity |
| `LocalSushiIconFontFamily` | `FontFamily` | `WasabiFontFamily` |
| `LocalSushiColorTokenMapper` | `(SushiColorToken) -> ColorSpec` | returns `Unspecified` |
| `SushiDefaultIcons` | `SushiDefaultIconSet` | `SushiDefaultIconSet()` |
| *(`LocalIndication`)* | Compose's own | overridden to `noIndication()` |

They are read through a single object:

```kotlin
object SushiTheme {
    val colors: SushiColorScheme       @Composable @ReadOnlyComposable get() = …
    val typography: SushiTypography    @Composable @ReadOnlyComposable get() = …
    val dimens: SushiDimension         @Composable @ReadOnlyComposable get() = …
    val iconTypography: FontFamily     @Composable @ReadOnlyComposable get() = …
    val fontSizeMultiplier: …          @Composable @ReadOnlyComposable get() = …
    val colorTokenMapper: …            @Composable @ReadOnlyComposable get() = …
    val defaultIconSet: SushiDefaultIconSet @Composable @ReadOnlyComposable get() = …
}
val SushiTheme.isDarkMode: Boolean         @Composable @ReadOnlyComposable get() = …
val SushiTheme.colorSchemeType: …          @Composable @ReadOnlyComposable get() = …
```

Three deliberate choices here:

1. **`staticCompositionLocalOf`, not `compositionLocalOf`.** Reads do not register as dependencies; changing a theme value invalidates the *entire* subtree rather than tracking readers. That is the right trade when the value changes rarely (a theme switch) and is read constantly.
2. **`@ReadOnlyComposable`** on every accessor — the compiler can skip generating a restart group.
3. **The locals are `internal`.** Consumers cannot bypass `SushiTheme` and read the local directly. The public surface is exactly one object.

### Material 3 is wrapped, not replaced `SOURCE`

```kotlin
@Composable
fun SushiTheme(colorScheme, typography, dimens, fontSizeMultiplier,
               colorTokenMapper, iconFontFamily, defaultIconSet, content) {
    MaterialTheme(
        colorScheme = colorScheme.material,          // a real Material3 ColorScheme
        shapes      = MaterialTheme.shapes,          // forwarded UNCHANGED
        typography  = typography.materialTypography  // Material scale + Okra
    ) {
        val textSelectionColors = TextSelectionColors(
            handleColor     = colorScheme.theme.v500.value,
            backgroundColor = colorScheme.theme.v200.value
        )
        CompositionLocalProvider(
            /* the seven Sushi locals */,
            LocalIndication provides noIndication(),
            LocalTextSelectionColors provides textSelectionColors,
            content = content
        )
    }
}
```

This is a **coexistence strategy**, not a replacement:

- `SushiColorScheme.material` carries a genuine Material 3 `ColorScheme`, so raw Material components still work inside a Sushi theme.
- Several Sushi components are thin wrappers over Material 3: `SushiCard` → `Card`, `SushiTextField` → `OutlinedTextField`, `SushiBottomSheet` → `ModalBottomSheet`, `SushiScaffold` → `Scaffold`, `SushiDropDown` → `DropdownMenu`, `SushiCheckBox`/`SushiRadioButton` → `Checkbox`/`RadioButton`.
- Others are **forks** of Material internals: `ButtonImpl` (strips min-size and min-width/height), `SwitchImpl` (custom track geometry).
- Two globals are overridden: **indication** (ripple off) and **text-selection colours** (branded).
- Shapes are pointedly **not** overridden — `MaterialTheme.shapes` is forwarded through untouched, which is why Sushi has no shape scale.

`INFERRED` — the strategy is pragmatic: inherit Material's correctness (accessibility plumbing, gesture handling, IME integration, popup positioning) while overriding its *appearance*. The cost is a Material dependency and occasional leakage — a raw Material component inside `SushiTheme` gets Okra but keeps Material's type scale.

**A Flutter port faces the identical decision.** See [flutter/recommended-flutter-architecture.md §Material](flutter/recommended-flutter-architecture.md).

---

## 4. The component contract `SOURCE`

Every component is four files:

```
Sushi<Name>.kt          the @Composable
Sushi<Name>Props.kt     @Immutable data class, every field nullable
Sushi<Name>Defaults.kt  object with defaults + `xOrDefault` extension properties
Sushi<Name>Type.kt      enum/sealed variants (where the component has them)
                        + Sushi<Name>Size.kt where sizes exist
```

and the resolution chain runs:

```
caller value  →  props field (nullable)
                     ↓ ?:
              *Defaults.<value>          ← per-component constant
                     ↓ ?:
              SushiTheme.<token>         ← theme
                     ↓
              SushiRawColorTokens        ← literal (only inside the theme layer)
```

Two idioms make this uniform:

```kotlin
// 1. Defaults expose resolution as extension properties on the Props type
internal val SushiButtonProps.sizeOrDefault get() = this.size ?: SushiButtonDefaults.size
// used as: with(SushiButtonDefaults) { props.sizeOrDefault }

// 2. `takeIfSpecified()` treats Color.Unspecified as "not set"
val color = props.color?.takeIfSpecified() ?: SushiTheme.colors.button.primaryBackground
```

`takeIfSpecified()` matters: it means a props object round-tripped through serialisation, which may materialise `Color.Unspecified` rather than `null`, still falls back correctly.

### Tracing a value end to end `SOURCE`

A worked example — where does a disabled Solid button's background come from?

```
SushiButton(props)
 └─ SushiButtonImpl → when(type) → SushiSolidButton
     └─ disabledColor = SushiTheme.colors.button.primaryBackgroundDisabled
         └─ LocalSushiColorScheme.current.button.primaryBackgroundDisabled
             └─ sushiLightColorScheme(...).buttonColorScheme.primaryBackgroundDisabled
                 └─ SushiRawColorTokens.Grey400.asColorSpec()
                     └─ Color(0xFFAFB4C0)
```

Five hops, each one greppable. **This traceability is the architecture's best property** and the reason a knowledge base like this one can be built at all.

---

## 5. The spec pattern — deferred, polymorphic values `SOURCE`

Sushi never passes a raw `Color`, `TextStyle` or size into a props object. It passes a **spec**: a sealed interface with a `@Composable` accessor.

| Spec | Accessor | Implementations |
|---|---|---|
| `ColorSpec` | `val value: Color` | `ComposeColorSpec`, `IntColorSpec`, `HexColorSpec`, `ProviderColorSpec`, `ColorSchemeTypeAdaptedColorSpec`, `SushiColorData`, `SushiGradientColorSpec`, `ComposeBrushSpec` |
| `BrushSpec : ColorSpec` | `val brush: Brush` | `ComposeBrushSpec`, `SushiGradientColorSpec` |
| `TextTypeSpec` | `val typeStyle: TextStyle` | `SushiTextType` (enum, 60), `TextStyleTextType`, `ProviderTextTypeSpec` |
| `IconSizeSpec` | `val size: TextUnit` | `SushiIconSize` (enum, 10), `TextUnitIconSizeSpec`, `DpIconSizeSpec` |

Four things this buys:

1. **Theme-awareness at read time.** A `ColorSpec` stored in a props object resolves against whichever theme is active where it is *read*, not where it was *constructed*.
2. **Polymorphism without variance.** A hex string, an ARGB int, a gradient and a theme token are all the same type at the call site.
3. **Cheap value types.** Most implementations are `@JvmInline value class` — no allocation.
4. **A serialisation seam.** `SushiColorData` and `SushiIconCode` can be built from JSON; everything downstream is unchanged.

`BrushSpec extends ColorSpec` is the neat part: **every colour slot in the system accepts a gradient**, with no separate API. Components that care check `if (color is BrushSpec)` and draw a brush; components that do not simply read `.value`.

---

## 6. Cross-cutting packages `SOURCE`

| Package | Contents | Notes |
|---|---|---|
| `modifiers/` | `shimmer`, `scaleOnPress`, `clip(percentage, direction)`, `visibilityGone`, `foreground`, `scrollbar`, `shake`, `atomClickable`, `sushiShadow`, `dashedBorder`, `ifTrue`/`ifNonNull`, `invisibleIf` | Behaviour that is not a component |
| `shapes/` | `squircle/`, `ticket/`, `tooltip/` | Custom `Shape` implementations |
| `markdown/` | `MarkdownParser` + 9 processors | Inline styled-text engine |
| `gestures/` | `HorizontalDragGestureDetector`, `TapGestureDetector` | Low-level gesture helpers |
| `layout/` | `PassThroughBox` | A `Box` that forwards constraints unchanged instead of loosening them |
| `animation/` | `spring()` | The one shared motion primitive |
| `accessibility/` | `Modifier.contentDescription` | **Actually a test hook** — see [foundations/accessibility.md §4](foundations/accessibility.md) |
| `utils/` | `ColorUtils`, `UnitConvertors` (`toPx`, `toSp`), `takeIfSpecified` | |
| `internal/` | `SushiPreview`, `@SushiPreview` | Preview scaffolding |
| `toast/` | `ToastController` (expect/actual) | Platform-native toast; **not** part of the visual language |
| `atoms/internal/` | `SushiComponentBase` → `PassThroughBox` | Every atom's root |

---

## 7. Multiplatform structure `SOURCE`

Source sets: `commonMain`, `androidMain`, `nonAndroidMain`, `desktopMain`, `iosMain`, `nativeMain`, `jsMain`, `wasmJsMain`, plus `screenshotTestXX`.

Only **eight concerns** have `expect`/`actual` implementations:

| Concern | Why it must be platform-specific |
|---|---|
| `Type.kt` — `OkraFontFamily`, `WasabiFontFamily`, `MaterialTypography` | Android uses `R.font`; others load bytes from Compose resources through a `FontLoader` cache |
| `SushiAnimation` + `PlatformLottieComposition` | Different Lottie runtimes per platform |
| `LocalToast` / `ToastController` | Native toast APIs |
| `RawRes` | An Android annotation; a no-op elsewhere |
| `RegexUtil` (markdown) | Regex engine differences |
| Calendar `Extensions` / `Utils` | Date/locale APIs |

**Every visual token, layout rule and colour lives in `commonMain`.** `INFERRED` — the rule is: *platform code only for what the platform must own*. Nothing about the design language forks.

`nonAndroidMain` exists purely to hold the shared Compose-resources font loading for the five non-Android targets.

---

## 8. Extension points, ranked `SOURCE`

| # | Extension point | Reach | How |
|---|---|---|---|
| 1 | **`themeColorScheme`** | ~15 semantic roles across 8 groups, plus text selection | `SushiTheme(colorScheme = sushiTealLightColorScheme())` |
| 2 | **Whole colour scheme** | every colour | `sushiLightColorScheme(textColorScheme = …, surfaceColorScheme = …, …)` |
| 3 | **`fontFamily`** | all 60 type tokens | `sushiTypography(fontFamily = MyFont)` |
| 4 | **Individual type tokens** | one style | `sushiTypography(bold900 = myStyle)` |
| 5 | **`dimens.spacing`** | global density | `sushiDimension(spacing = SushiDimension.Spacing(base = 16.dp))` |
| 6 | **`iconFontFamily` + `defaultIconSet`** | swap the entire icon font and remap the codepoints Sushi's own components use | `SushiTheme(iconFontFamily = …, defaultIconSet = SushiDefaultIconSet(clearField = …))` |
| 7 | **`colorTokenMapper`** | resolve external/server colour tokens | `SushiTheme(colorTokenMapper = { myResolver(it) })` |
| 8 | **`fontSizeMultiplier`** | app-level text scaling | `SushiTheme(fontSizeMultiplier = { it * 1.15f })` |
| 9 | **`content` slot** | replace a component's internal layout, keep its container and interaction | `SushiButton(props) { /* custom */ }` |
| 10 | **Per-call props** | one instance | any `Props` field |
| 11 | **`MarkdownParser.Builder`** | add inline-markup processors | `.processor(EmojiProcessor())` |
| 12 | **`ThemedPropsProvider`** | supply different props per colour scheme | `SushiGradientColorSpec(themedPropsList = …)` |

`INFERRED` — the ranking is itself the design. Point 1 is one line and re-skins the product; point 10 is one line and changes one instance. There is a continuous gradient between them with no cliff, which is what "customization" in the stated principles actually means.

**What is NOT extensible:** component geometry (button heights, stepper dimensions, tag padding, per-size icon lookups) and shapes (there is no shape scale to override).

---

## 9. Documentation and tooling architecture `SOURCE`

```
Fontello-style config.json
        │
        ▼
dev-tools/wasabi (Kotlin CLI)
        ├──▶ SushiIconCodes.kt        "// Generated file. DO NOT EDIT."
        └──▶ icon-browser.md           the searchable docs page
                                              │
mkdocs-website/docs/*.md ─── mkdocs ──────────┴──▶ docs/   (site_dir: ../docs)
                                                            served by GitHub Pages

website/          Compose-for-WASM live component browser
app/              27 showcase screens (Android + iOS), 20 theme variants toggleable
screenshotTestXX/ 9 atom screenshot tests
@SushiPreview     both-mode previews on nearly every component
```

`INFERRED` — the mature part of this is the **icon pipeline**: one source of truth generates both the code and the documentation, so they cannot drift. The immature part is that the *component* documentation is hand-written and, as this knowledge base records throughout, **has drifted** from the implementation. See [workflows/design-workflow.md](workflows/design-workflow.md).

---

## 10. Why the architecture works `INFERRED`

Five properties, each of which a port should preserve:

1. **Single source of truth per concern.** Colour lives in one place, type in one, spacing in one. `SushiTheme` is the only public read path. There is no second way to get a colour.
2. **Uniform shape, so knowledge transfers.** Learn `SushiButton` and you can use `SushiTag` without reading its source: same `Props`, same `Defaults`, same `content` slot, same null-means-default rule.
3. **Layers that only point downwards.** Components → atoms → foundation → core. No cycles, and `sushi-core` has no Compose dependency at all. Nothing in the library depends on the sample app.
4. **The extension gradient (§8).** Every level of customisation costs roughly one line, and the reach of each is predictable.
5. **Deferred resolution.** Because specs resolve at *read* time, a props object is portable across themes, serialisable, and cacheable. This is what makes server-driven UI work.

### The honest weaknesses

| Weakness | Consequence |
|---|---|
| Everything nullable | invalid combinations compile; failures are silent (a bad icon code renders nothing) |
| No shape scale | radii are scattered across `*Defaults`; `dimens.cornerRadius` is nearly unused |
| No motion tokens | durations reinvented per component |
| Accessibility is not architectural | it was not designed in, so it cannot be retrofitted at the theme layer |
| Placeholder colour groups shipped publicly | `shimmer`, `slider`, `filter` and `button.tertiary*` are `White` stubs in the public API |
| Material coupling | a Material upgrade can shift Sushi's appearance; `ButtonImpl` and `SwitchImpl` are forks that must be maintained |
| Documentation drift | the hand-written component docs disagree with the code in several places |

A Flutter port has the opportunity to fix every one of these without touching the parts that work. See [flutter/recommended-flutter-architecture.md](flutter/recommended-flutter-architecture.md).
