# Flutter Porting Guide — Sushi → Flutter

> Evidence labels: `SOURCE` · `INFERRED` · `RECOMMENDED`
> Companion: [recommended-flutter-architecture.md](recommended-flutter-architecture.md) for the file/folder structure.
>
> **This document is about semantic translation, not syntax translation.** It explains what each Sushi concept *means* and what the Flutter-native expression of that meaning is. Where Sushi's approach should not be carried across, it says so.

---

## 0. The five decisions to make before writing code

| # | Decision | Recommendation |
|---|---|---|
| 1 | **Material or not?** | Use Flutter's Material *widgets* for plumbing (gestures, IME, overlays, focus) but **not** its theming. Sushi does exactly this — it wraps `MaterialTheme` but overrides indication, selection colours and all appearance. Set `useMaterial3: true`, then neutralise surface tint and elevation. |
| 2 | **`ThemeExtension` or plain `InheritedWidget`?** | `ThemeExtension` for the token bundles (so `Theme.of(context).extension<SushiColors>()` works and interoperates with Material), plus a thin `SushiTheme.of(context)` facade. See §1. |
| 3 | **Are you server-driven?** | If yes, port `SushiColorData`, `SushiColorToken`/mapper and the markdown engine — they are the most valuable thing in the repository. If no, **drop them** and add the named type roles Sushi omits. |
| 4 | **Density** | Sushi is 12 sp body / 12 dp margins / sub-48 dp targets. Keep the *tokens*, raise the *defaults* (see §11). |
| 5 | **What not to port** | Placeholder colour groups, the calendar, `Modifier.contentDescription`, the `SushiSwitch` role bug, the `SushiDropDown` elevation bug, and ~27 % of the icon catalogue. See §13. |

---

## 1. Theme

### What Sushi does `SOURCE`

Eight `staticCompositionLocalOf` values, seven of them `internal`, read through one public `object SushiTheme` with `@ReadOnlyComposable` accessors, wrapped around a `MaterialTheme`.

```kotlin
SushiTheme(
    colorScheme, typography, dimens,
    fontSizeMultiplier, colorTokenMapper,
    iconFontFamily, defaultIconSet
) { content }
```

### Flutter translation

| Compose | Flutter |
|---|---|
| `staticCompositionLocalOf` | `ThemeExtension` on `ThemeData` (participates in `Theme.of`, lerps, and hot reload) |
| `object SushiTheme { … }` accessors | a static facade: `SushiTheme.colorsOf(context)`, `SushiTheme.typeOf(context)` |
| `@ReadOnlyComposable` | not needed — `Theme.of` is already an `InheritedWidget` lookup |
| `CompositionLocalProvider` | nesting `Theme(data: …)` or a `SushiThemeScope` widget |
| `SushiTheme.isDarkMode` | a `bool isDark` on the token bundle, **not** `Theme.of(context).brightness` — keep it explicit so a dark-on-light island is possible |

```dart
@immutable
class SushiColors extends ThemeExtension<SushiColors> {
  final SushiTextColors text;
  final SushiSurfaceColors surface;
  final SushiBorderColors border;
  final SushiButtonColors button;
  // … one class per Sushi colour group
  final bool isDark;
  const SushiColors({...});
  @override SushiColors copyWith({...}) => …;
  @override SushiColors lerp(ThemeExtension<SushiColors>? other, double t) => …;
}
```

**Performance note.** A plain `InheritedWidget` rebuilds every dependent when *any* token changes. Sushi's `staticCompositionLocalOf` has the same behaviour and gets away with it because themes change rarely. If you want finer granularity, use `InheritedModel` keyed by token group so a widget reading only colours does not rebuild when typography changes.

### Neutralising Material

```dart
ThemeData(
  useMaterial3: true,
  splashFactory: NoSplash.splashFactory,        // ≈ LocalIndication = noIndication()
  cardTheme: const CardThemeData(elevation: 0, margin: EdgeInsets.zero,
                                 surfaceTintColor: Colors.transparent),
  textSelectionTheme: TextSelectionThemeData(   // ≈ Sushi's TextSelectionColors
    selectionHandleColor: brand.v500,
    selectionColor: brand.v200,
  ),
  extensions: [sushiColors, sushiTypography, sushiSpacing, sushiShapes, sushiMotion],
)
```

Then re-enable ink **surgically** on Solid/Outline buttons and clickable tags, exactly as Sushi does.

---

## 2. Colours

### The four layers `SOURCE`

```
raw tokens          →  theme-aware palette  →  semantic roles  →  external tokens
SushiRawColorTokens    Grey050…Lemon900        colors.text.*      SushiColorToken
```

**The critical structural fact:** layers 2 and 3 are *parallel*, not stacked. Semantic roles bind straight to raw tokens, and light/dark divergence is expressed by *different raw tokens per scheme* — not by an adaptive wrapper. See [../foundations/colors.md §1](../foundations/colors.md).

### Flutter translation

```dart
// Layer 1 — raw. Generated from knowledge/data/colors.json.
abstract final class SushiRaw {
  static const grey050 = Color(0xFFF8F9FC);
  static const grey900 = Color(0xFF293142);
  static const slate900 = Color(0xFF17171C);
  // … 22 families × 10 steps
}

// Layer 3 — two complete semantic maps. Do NOT derive dark from light.
const _lightText = SushiTextColors(
  primary: SushiRaw.grey900, secondary: SushiRaw.grey700, /* … */);
const _darkText  = SushiTextColors(
  primary: SushiRaw.slate100, secondary: SushiRaw.slate300, /* … */);
```

| Compose | Flutter |
|---|---|
| `ColorSpec` (deferred, composable `value`) | mostly unnecessary — resolve at build time from the context. Keep a spec type **only** if you are server-driven. |
| `ColorSchemeTypeAdaptedColorSpec` (ULong bit-packing) | **do not port.** Use two maps, or a tiny `({Color light, Color dark})` record. |
| `SushiColorData(ColorName, ColorVariation, alpha)` | port **only if server-driven**: `SushiColorData.fromName('red', 500, alpha: 0.5)` |
| `SushiColorToken` + mapper | a `Color Function(String token)?` on the theme |
| `BrushSpec : ColorSpec` | a `SushiPaint` sealed class: `SolidPaint(Color)` / `GradientPaint(Gradient)`. Preserve the property that **every colour slot accepts a gradient**. |
| `withAlpha` preserving `Transparent` | replicate: `c == Colors.transparent ? c : c.withValues(alpha: a)` |

### Things to get right

1. **Grey → Slate in dark mode.** The Grey family does *not* mirror onto itself; it maps to Slate. Mirroring Grey onto Grey gives the wrong neutral temperature.
2. **The mid-band is compressed, not mirrored.** `Red400→Red500`, `Red500→Red500`, `Red600→Red300`. Transcribe from `colors.json`; do not compute.
3. **Corn, Avacado, Gold, Lemon are theme-invariant.**
4. **`error` is Orange**, because Red is the brand.
5. **`offer` (Blue) is a first-class semantic state.** Keep it.
6. **`base.theme` vs `theme`.** Keep both handles on the brand ramp — controls that sit on inverting surfaces need the scheme-invariant one.
7. **Skip the placeholder groups** (`shimmer`, `slider`, `filter`, `button.tertiary*`, and the individually stubbed roles listed in `colors.json → known_placeholders`).
8. **Add contrast tests.** `text.tertiary` and below fail AA for body text; Sushi ships no test that would catch a regression.

---

## 3. Typography

### What Sushi does `SOURCE`

A bare **6 weights × 10 sizes = 60** `TextStyle` matrix. No named roles. Every style: `lineHeight = 1.2.em`, `letterSpacing = 0`.

### Flutter translation

```dart
@immutable
class SushiTypography extends ThemeExtension<SushiTypography> {
  // Layer 1 — the primitive matrix (server-driven path)
  final TextStyle regular050, regular100, …, extraBold900;   // 60

  // Layer 2 — named roles Sushi LACKS.  RECOMMENDED addition.
  TextStyle get bodyM  => regular300;
  TextStyle get bodyS  => regular200;
  TextStyle get titleM => semiBold400;
  TextStyle get labelM => regular300;
  // …
}
```

| Compose | Flutter |
|---|---|
| `lineHeight = 1.2.em` | **`height: 1.2`** on `TextStyle` — a multiplier, never a fixed value |
| `letterSpacing = 0.00.em` | `letterSpacing: 0` |
| `TextTypeSpec` | an enum `SushiTextStyleToken` + a resolver, or just pass `TextStyle` |
| `TextTypeSpec.transform { }` | `style.copyWith(...)` |
| `fontSizeMultiplier` | see §10 |
| `SushiTheme.typography.materialTypography` | a `TextTheme` with your typeface applied; do not remap Material's sizes, as Sushi does not |

### Things to get right

1. **`height: 1.2` as a multiplier.** A fixed `height` in logical pixels breaks at large text scales.
2. **Transcribe the sp ladder exactly**: 10, 12, 13, 14, 16, 18, 20, 22, 25, 28. It is deliberately irregular.
3. **The weight-file offset.** Sushi's `FontFamily` binds `W500 → regular`, `W600 → medium`, `W700 → semibold`, `W800 → bold`. If you map `SushiFontWeight` numerically onto a variable font you will render one step heavy. Decide, and document.
4. **`getSubtextTextStyle` is a 0.75 ratio**, not a fixed size. Port it as a ratio.
5. **Add the named roles.** This is the biggest gap in Sushi's typography.
6. **Okra is brand, not system.** Substitute your own typeface.

---

## 4. Dimensions and spacing

### What Sushi does `SOURCE`

A hand-picked ramp — `0, 1, 2, 4, 6, 8, 10, 12, 16, 24, 32` — under confusing names (`macro` 8 < `large` 10 < `base` 12). Component geometry lives in per-component `*Defaults`, not in the theme.

### Flutter translation

```dart
@immutable
class SushiSpacing extends ThemeExtension<SushiSpacing> {
  final double femto, pico, nano, micro, mini, macro, large, base, extra, loose, alone;
  // RECOMMENDED: ordered aliases so call sites read correctly
  double get s0 => femto;  double get s1 => pico;   double get s2 => nano;
  double get s4 => micro;  double get s6 => mini;   double get s8 => macro;
  double get s10 => large; double get s12 => base;  double get s16 => extra;
  double get s24 => loose; double get s32 => alone;
  double get pageSide => base;
}
```

| Compose | Flutter |
|---|---|
| `Dp` | `double` (logical pixels) |
| `SushiTheme.dimens.spacing.base` | `SushiTheme.spacingOf(context).base` |
| `PaddingValues(horizontal:, vertical:)` | `EdgeInsets.symmetric(horizontal:, vertical:)` |
| per-size lookup tables | `const Map<SizeEnum, T>` mirroring the `*Defaults` objects |
| `IntrinsicSize.Max` | `IntrinsicWidth`/`IntrinsicHeight`, or just let a `Row` hug |
| `PassThroughBox` | usually nothing — but see [../components/structure.md](../components/structure.md) if `Expanded` behaves oddly |

### Things to get right

1. **Do not regularise the ramp to 4pt.** The 1/2/6/10 steps are load-bearing.
2. **Rename to an ordered scheme** and keep a compatibility map. `macro < large < base` will cause bugs.
3. **Port the per-size lookup tables verbatim** (button min heights 25/32/48, stepper 72×26 … 104×48, tag padding, icon sizes).
4. **Add breakpoints and a max content width.** Sushi has neither and targets desktop and web. See [../patterns/layout.md §3](../patterns/layout.md).
5. **Normalise the 0.5/0.7 dp hairlines** to `1 / devicePixelRatio`.

---

## 5. Shapes

### What Sushi does `SOURCE`

No shape scale. One themeable radius (8 dp) that components mostly ignore. A de-facto ladder of 3/4/6/8/10/12/20/28/30 dp scattered across `*Defaults`. Three custom shapes: `SquircleShape`, `TicketShape`, `TooltipShape`.

### Flutter translation

| Compose | Flutter |
|---|---|
| `RoundedCornerShape(8.dp)` | `BorderRadius.circular(8)` |
| `RoundedCornerShape(topStart = …)` | **`BorderRadiusDirectional.only(topStart: …)`** — Compose's start/end is RTL-aware; `BorderRadius.only` is not |
| `RoundedCornerShape(30.dp)` (capsule) | `StadiumBorder` — note this diverges for elements taller than 60 dp |
| `CircleShape` | `BoxShape.circle` / `CircleBorder` |
| `CornerConfig` + `plus` operators | a small value class with `+`; **worth porting** — it keeps nested surfaces concentric |
| `SquircleShape` | a custom `ShapeBorder`. **Do not substitute `ContinuousRectangleBorder`** — different curvature function. |
| `TicketShape` | a custom `ShapeBorder` with `Path.combine(PathOperation.difference, …)` |
| `TooltipShape` | a custom `ShapeBorder` emitting container + caret as **one** `Path` |
| `Modifier.clip(pct, direction)` | `ClipRect` with a computed `Rect` |

**Add** the named shape scale Sushi lacks:

```
shapeInline  4    // tags, chips
shapeControl 8    // buttons, inputs, steppers
shapeSurface 12   // cards, sheets, dialogs, tooltips
shapeOverlay 28   // bottom sheets
shapePill    StadiumBorder
```

---

## 6. Elevation

### What Sushi does `SOURCE`

**Two values: 0 and 3 dp.** `SushiCard` defaults to 0. Shadows are **switched off entirely in dark mode** (`Modifier.sushiShadow` is a no-op). Hierarchy comes from hairline borders (light) and a luminance ladder (dark).

### Flutter translation

```dart
List<BoxShadow>? sushiShadow(BuildContext context, double elevation) {
  if (SushiTheme.colorsOf(context).isDark) return null;   // ← the whole point
  if (elevation <= 0) return null;
  return [BoxShadow(
    color: Colors.black.withValues(alpha: 0.12),   // RECOMMENDED; Sushi uses the platform default
    blurRadius: elevation * 2,
    offset: Offset(0, elevation / 2),
  )];
}
```

### Things to get right

1. **Do not invent a 0/1/2/4/8/16 elevation ramp.** Adding one makes a port look like Material, not like Sushi.
2. **Cards are flat by default.**
3. **Disable Material 3 surface tint** — `surfaceTintColor: Colors.transparent` everywhere.
4. **Compose dp ≠ Flutter blurRadius.** 3 dp of Compose elevation is not `blurRadius: 3`. Calibrate against a screenshot.
5. **Port the light/dark asymmetry**: hairlines in light, luminance steps in dark.

---

## 7. Components

### The API shape `SOURCE`

`Props` (every field nullable) + `Defaults` + an optional `content` slot.

### Flutter translation

Two viable shapes:

```dart
// A — closest to Sushi. Good if server-driven.
class SushiButtonProps {
  final String? text; final SushiButtonType? type; final SushiButtonSize? size; …
  const SushiButtonProps({this.text, this.type, this.size, …});
}
SushiButton(props: props, onPressed: …, contentBuilder: …)

// B — idiomatic Flutter.
SushiButton(text: 'Add', type: SushiButtonType.solid, size: SushiButtonSize.medium, onPressed: …)
```

`RECOMMENDED` — **B for hand-written UI, A behind it for server-driven UI.** Make B the public constructor and A a named `.fromProps()` factory. Do not force every call site through a props object; Dart's named parameters already give you "null means default" with far less ceremony.

| Compose | Flutter |
|---|---|
| four internal composables for one button | **one widget with a type switch.** Do not create four classes. |
| `content: @Composable Scope.() -> Unit` | `Widget Function(BuildContext, bool isPressed)?` |
| `SushiButtonContentScope.isTapped` | pass `isPressed` into the builder |
| `Modifier` chain | widget composition — `Padding` → `DecoratedBox` → `InkWell` → child |
| `takeIfSpecified()` | just use `null` |
| `@Immutable` data class | `@immutable` class with `const` constructor + `==`/`hashCode` |
| `PersistentList` props | `List` + `const`, or `built_collection` if you need value equality |

### Per-component notes

Detailed translation notes live with each component:
[actions](../components/actions.md) · [inputs](../components/inputs.md) · [selection](../components/selection-controls.md) · [content](../components/content.md) · [feedback](../components/feedback.md) · [overlays](../components/overlays.md) · [structure](../components/structure.md) · [media](../components/media.md)

The five that need the most care:

| Component | Why |
|---|---|
| **SushiStepper** | the zero-tap-increments behaviour and the direction-aware animation are the product logic |
| **SushiShimmer** | apply to the *real* layout; reproduce the fade-out-then-cancel ordering |
| **SushiIndicator** | must be driven by `PageController.page` (fractional), not `onPageChanged` |
| **SushiTooltip** | container + caret must be one `ShapeBorder` path |
| **SushiOTPTextField** | one hidden field driving N painted cells, not N fields |

---

## 8. States

### What Sushi does `SOURCE`

No unified state model. Per-component resolution from per-component colour groups. Press is **instant**, disabled is **never opacity**.

### Flutter translation

Build the abstraction Sushi lacks, without changing the values — see [../patterns/states.md §9](../patterns/states.md) for the resolver.

| Compose | Flutter |
|---|---|
| `props.enabled == false` | `onPressed: null` **and** disabled token colours |
| local `isTapped` via `pointerInput` | `StatefulWidget` + `Listener(onPointerDown/Up/Cancel)` |
| `collectIsFocusedAsState()` | `FocusNode` listener, or `FocusableActionDetector` |
| `MutableInteractionSource` | `WidgetStatesController` — but **do not** use `WidgetStateProperty` for colour |
| `remember { mutableStateOf() }` | `State` field, or a `ValueNotifier` |
| external state holders (`SushiOTPState`) | `ChangeNotifier` / `ValueNotifier`, created by the caller |

**Do not** use `WidgetStateProperty.resolveWith` for colours. It invites interpolation, and Sushi's press states are discrete swaps. Resolve explicitly in `build`.

**Add:** `hovered` (Sushi has none, and Flutter runs on desktop and web) and a visible focus ring (`border.inverse`, 2 dp).

---

## 9. Icons

### What Sushi does `SOURCE`

1,179 glyphs in a font, rendered as `Text`, sized in **sp**, scaling with the user's text-size preference.

### Flutter translation

Generate an `IconData` catalogue from [`../data/icons.json`](../data/icons.json):

```dart
abstract final class SushiIcons {
  static const _f = 'Wasabicons';
  static const delivery = IconData(0xe801, fontFamily: _f);
  // … generated
}
```

**The one thing you must not lose:** Flutter's `Icon` sizes in logical pixels and **ignores `MediaQuery.textScaler`**. Sushi's icons grow with text. Preserve it:

```dart
double sushiIconSize(BuildContext context, SushiIconSize token) =>
    MediaQuery.textScalerOf(context).scale(token.sp);
```

Also port:
- the size ladder shared with type (10/12/13/14/16/18/20/22/25/28)
- **colour inheritance from the parent's content colour** — a button's icon should turn white on a Solid button with no caller involvement
- `SushiDefaultIconSet` as a theme-level semantic-slot map, so component-chosen icons are remappable

Also **add**: a visible debug fallback for an unresolvable code (Sushi renders nothing, silently), and a required `semanticLabel` on standalone icons.

Do **not** port the Wasabicons asset or the ~27 % of the catalogue namespaced to Zomato products (`IconM*`, `IconWb*`, `IconDist*`, `IconMx*`).

---

## 10. Motion

### What Sushi does `SOURCE`

No motion tokens. A shared **critically damped** spring (ζ ≈ 0.994). Press is instant. Ripple off by default.

### Flutter translation

```dart
@immutable
class SushiMotion extends ThemeExtension<SushiMotion> {
  final Duration instant  = const Duration(milliseconds: 100);   // toggle feedback
  final Duration short    = const Duration(milliseconds: 250);   // fades
  final Duration medium   = const Duration(milliseconds: 600);   // content substitution
  final Duration ambient  = const Duration(milliseconds: 1000);  // infinite loops
  final Curve standard    = Curves.fastOutSlowIn;
  final Curve linear      = Curves.linear;
  static const spring = SpringDescription(mass: 1, stiffness: 1500, damping: 77);
}
```

| Compose | Flutter |
|---|---|
| `spring(damping = 77, stiffness = 1500)` | `SpringSimulation(SushiMotion.spring, …)` driven by an `AnimationController` |
| `tween(durationMillis = 600)` | `AnimationController(duration: …)` + `CurvedAnimation` |
| `LinearEasing` | `Curves.linear` |
| `infiniteRepeatable` | `controller.repeat()` |
| `AnimatedContent` | `AnimatedSwitcher` |
| `animateContentSize()` | `AnimatedSize` |
| `animateColorAsState` | `ColorTween` + `AnimatedBuilder` (but see below) |
| `rememberInfiniteTransition` | a repeating `AnimationController` |

### Things to get right

1. **Press colour is not animated.** Do not reach for `AnimatedContainer`.
2. **Ripple off by default** (`NoSplash.splashFactory`), re-enabled surgically.
3. **Indicators are scroll-linked.** Drive from `PageController.page`.
4. **Add reduced-motion support** — Sushi has none:
   ```dart
   if (MediaQuery.disableAnimationsOf(context)) { /* static fallback */ }
   ```
5. **Add a pause affordance** to auto-advancing content.

---

## 11. Accessibility

Sushi's accessibility is weak (see [../foundations/accessibility.md](../foundations/accessibility.md)). **Do not port the gaps.** The fixes are additions, not changes — none of them conflicts with the design language.

| Sushi | Flutter port |
|---|---|
| `Role.Button` | `Semantics(button: true, label: …, onTap: …)` |
| `Role.Checkbox` **without state** | `Semantics(checked: isChecked)` ← **fix** |
| `Role.Checkbox` on a **switch** | `Semantics(toggled: isChecked)` ← **fix** |
| `selectable(selected =)` on radio | `Semantics(inMutuallyExclusiveGroup: true, selected: …)` |
| snackbar with **no announcement** | `Semantics(liveRegion: true)` + `SemanticsService.announce` ← **fix, priority 1** |
| stepper with **no semantics** | `Semantics(value:, increasedValue:, decreasedValue:, onIncrease:, onDecrease:)` ← **fix** |
| icon with **no label** | require `semanticLabel`, or `ExcludeSemantics` for decorative |
| text-field error not announced | `Semantics(liveRegion: true)` on the error text |
| `LocalMinimumInteractiveComponentSize = 0.dp` | expand the **gesture** area to 48 dp without changing the **visual** |
| no focus ring | `FocusableActionDetector` + a `border.inverse` 2 dp ring |
| no reduced motion | `MediaQuery.disableAnimationsOf` |
| `Modifier.contentDescription` (a **test hook**) | rename to `testIdentifier`; add a real `semanticLabel` API |

**Keep** Sushi's genuine strengths: icons scaling with text, the app-level `fontSizeMultiplier`, relative line height, and the whole-row tap target on selection controls.

---

## 12. Server-driven UI

Port this **only if you need it**. If you do, it is the highest-value part of the repository.

| Sushi | Flutter |
|---|---|
| `SushiColorData(ColorName, ColorVariation, alpha)` | `SushiColorData.fromName('red', 500, alpha: .5)` resolving against the theme |
| `ColorName` (29 lowercase ids) | a `const Map<String, SushiColorFamily>` |
| `ColorVariation` (un-padded ints) | an `int` → step lookup |
| `SushiColorToken` + `SushiColorTokenMapper` | `Color? Function(String)` on the theme |
| `SushiIconCode("e801")` | `IconData(int.parse(code, radix: 16), fontFamily: 'Wasabicons')` |
| `SushiFontWeight.fromLabel("semibold")` | a `const Map<String, FontWeight>` |
| `SushiIconSize.fromSize(300)` | an `int` → size lookup |
| `SushiMediaProps` sealed | a Dart `sealed class` + exhaustive `switch` |
| `MarkdownParser` pipeline | keep the **same processor order**; see [../patterns/markdown-text.md §7](../patterns/markdown-text.md) |
| nullable-everything props | Dart named optional parameters give you this for free |
| `sushi-core` (no Compose dep) | a plain-Dart `sushi_tokens` package with **no Flutter dependency** |

That last row is worth doing even if you are not server-driven: it lets a networking or domain package produce tokens without importing Flutter.

---

## 13. Do not port

| Item | Why |
|---|---|
| `colors.shimmer`, `colors.slider`, `colors.filter`, `button.tertiary*`, and the roles listed in `colors.json → known_placeholders` | stubbed to `White` with a `// ctodo` comment; not design values |
| `ColorSchemeTypeAdaptedColorSpec` bit-packing | a Kotlin-specific optimisation with no Dart analogue |
| The calendar package | vendored third-party code carrying no Sushi design language |
| `SushiDividerType.ZigZag` | its own KDoc says it should be project-specific |
| `SushiSwitchDefaults.switchSize` | declared but unused |
| `Modifier.contentDescription` as accessibility | it is a test hook |
| The `SushiSwitch` `Role.Checkbox` binding | a bug |
| `SushiDropDown`'s `shadowElevation = props.tonalElevation ?: 3.dp` | a bug |
| `IconM*` / `IconWb*` / `IconDist*` / `IconMx*` | ~27 % of the catalogue, namespaced to Zomato products |
| Okra and Wasabicons | proprietary brand assets |
| Four separate button implementations | one widget with a type switch |
| `SushiCard`'s parameter-based API | harmonise it with the rest |

---

## 14. Do not clone the brand

Separate **Sushi's design language** from **Zomato's brand identity**:

| Sushi design language — reusable | Zomato brand identity — do not clone |
|---|---|
| the 4-layer colour architecture | the specific Red `#EF4F5F` as *your* brand |
| the 22 family ramps as a *palette structure* | Okra typeface |
| the 6 × 10 type matrix, 1.2 line height, zero tracking | Wasabicons artwork |
| the spacing ramp and density philosophy | the Zomato name, logo, "Eternal" |
| `offer` and `discover` as semantic states | product-namespaced icons (`IconDist*`, `IconMx*`) |
| the rating-ramp *concept* (darker = better) | Zomato's exact rating thresholds |
| `TicketShape`, the stepper interaction, grayscale-for-unavailable | Zomato-specific copy and imagery |
| the single-brandable-slot architecture | — |

Sushi's own architecture makes this easy: **swap `themeColorScheme` and the brand is gone.** Ship your own brand ramp in that slot.

---

## 15. Porting order `RECOMMENDED`

1. **Tokens** — colours (both schemes), typography (60 + named roles), spacing, shapes, motion. Generate from `knowledge/data/*.json`.
2. **Theme plumbing** — `ThemeExtension`s + the `SushiTheme.of` facade + Material neutralisation.
3. **`SushiText` and `SushiIcon`** — everything else composes them. Get text scaling and icon colour inheritance right here.
4. **The state resolver** ([../patterns/states.md §9](../patterns/states.md)) and the 48 dp touch-target wrapper.
5. **`SushiButton`** — the first real component; validates the whole stack.
6. **Selection controls** — with the accessibility fixes.
7. **`SushiCard`, `SushiTag`, `SushiDivider`** — cheap, high-use.
8. **`SushiShimmer` + `SushiLoader`** — unblocks every loading state.
9. **`SushiTextField`, `SushiOTPTextField`.**
10. **`SushiStepper`** — the commerce control.
11. **Overlays** — dialog, bottom sheet, dropdown, tooltip, snackbar (with the live region).
12. **Pagers + indicator, media, view flipper.**
13. **Layout layer** — breakpoints, max width, section spacing. Sushi has none.
14. **Markdown engine** — only if server-driven.
