# Design Principles — Sushi Design System

> Evidence labels: `SOURCE` · `DOCUMENTED` · `INFERRED` · `RECOMMENDED`
>
> **This document is split deliberately.** Part A is what Zomato explicitly states. Part B is what the implementation demonstrates. They are not the same, and the second is considerably more useful. Nothing in Part B is presented as official Zomato guidance.

---

# Part A — Explicitly documented principles `DOCUMENTED`

The repository states its principles in exactly one place: `mkdocs-website/docs/introduction.md`.

> Sushi UI is built with the following principles in mind:
> 1. **Consistency** — All components follow the same design language and API patterns
> 2. **Customization** — Every aspect of the components can be customized to fit your needs
> 3. **Accessibility** — Components are designed to be usable by everyone
> 4. **Performance** — Components are optimized for performance and minimal recompositions
> 5. **Developer Experience** — APIs are intuitive and easy to use

The blog (`blog/SUSHI_DESIGN_SYSTEM_BLOG.md`) adds four framing claims:

- **Multiplatform first** — "Write once, run everywhere Compose runs."
- **Production proven** — "powers Zomato, serving millions of users daily (currently being used on Android)."
- **Composable & extensible** — "Built on Jetpack Compose idioms, with a focus on flexibility and customizability at its core."
- **Beautiful by default** — "Carefully crafted color schemes, typography, and components."

It also names the four problems Sushi was built to solve: device fragmentation, platform quirks, the consistency-versus-flexibility tension, and performance ("visual flourishes… until they start affecting performance on low-end devices or browsers").

### How well the code supports each claim

| Claim | Verdict | Evidence |
|---|---|---|
| **Consistency** | **Strongly supported.** The `Props` + `Defaults` + `TypeSpec` pattern is applied with almost no deviation across 31 components. | §B1 |
| **Customization** | **Strongly supported**, with a caveat. Theme-level customisation is deep (colour, type, dimens, icon font, icon set, token mapper); component-level geometry is not themeable. | §B7, [dimensions.md §1](../foundations/dimensions.md) |
| **Accessibility** | **Not supported.** Seven accessibility touch-points across 31 components; no state announcement on checkbox or switch; no live regions; touch-target minimums actively disabled. | [accessibility.md](../foundations/accessibility.md) |
| **Performance** | **Strongly supported.** `@Immutable` on every props class, `@JvmInline value class` for specs, a bit-packed colour spec, `staticCompositionLocalOf`, `@ReadOnlyComposable` accessors, memoised markdown, `PassThroughBox` to avoid extra layout passes. | §B9 |
| **Developer Experience** | **Mostly supported.** One uniform API shape; but null-everywhere props defer errors to runtime, and `SushiCard` breaks the pattern entirely. | §B1 |
| **Multiplatform** | **Supported structurally**, with an explicit caveat in the blog: *"Sushi is stable and production-ready for Android. Support for iOS, Desktop, and Web is coming soon."* | — |

---

# Part B — Principles inferred from the implementation `INFERRED`

Each of these is a pattern applied consistently enough across the codebase to count as a decision rather than an accident. The evidence is cited so you can check it.

---

## B1. One API shape, applied everywhere

Every component follows the same contract:

```kotlin
@Composable
fun SushiX(
    props: SushiXProps,                       // immutable, EVERY field nullable
    modifier: Modifier = Modifier,
    onEvent: (() -> Unit)? = null,
    content: (@Composable Scope.() -> Unit)? = null   // optional full override
)
```

with a companion `object SushiXDefaults` holding the resolution rules and `internal val SushiXProps.fooOrDefault` extension properties.

**Why "every field nullable" matters.** `null` unambiguously means *"resolve from the theme"*, so there is never an "unset versus explicitly-set-to-the-default" ambiguity, and a props object can be serialised from a partial JSON payload without inventing values. It is a direct consequence of the backend-driven-UI requirement (§B2).

**The cost:** validity is not expressible in the type system. `SushiButtonProps()` with no text and no icons compiles and renders an empty button. `SushiIconProps(code = SushiIconCode("nonsense"))` renders nothing, silently.

**The one exception:** `SushiCard` takes named parameters directly with no `Props` object. It is the only public component that breaks the pattern.

*Evidence:* every file under `atoms/` and `components/`.

---

## B2. The system is designed to be driven by a server

This is the thesis that explains most of the other decisions, and it is nowhere in the documentation.

| Mechanism | What it enables |
|---|---|
| `SushiColorData(ColorName.Red, ColorVariation.Variation500, alpha)` with lowercase string ids and int variations | `{"color": "red", "tint": 500}` from JSON |
| `SushiFontWeight.fromLabel("semibold")` | `{"font": "semibold"}` |
| `SushiIconSize.fromSize(300)` | `{"size": 300}` |
| `SushiIconCode("e801")` — a hex string, not a compile-time symbol | `{"icon": "e801"}` |
| `SushiColorToken` + `SushiColorTokenMapper` | fully external, host-resolved colour tokens |
| The **markdown engine** with inline colour and weight syntax | `"Order in <bold-400|{green-600|22 mins}>"` from a single server string |
| `SushiMediaProps` as a sealed Image-or-Animation | the server decides whether a slot is a photo or a Lottie |
| Nullable-everything props | partial payloads deserialise cleanly |
| A 60-token type matrix with **no named roles** | a server cannot ask for "headlineMedium"; it can ask for weight + size |

Read together, these are not seven independent features. They are one architecture: **the design system is a rendering target for a remote layout description.**

`RECOMMENDED` — if your Flutter app is *not* server-driven, you can drop `SushiColorData`, the token mapper and the markdown colour syntax, and you should then **add** the named semantic roles Sushi omits. If it *is* server-driven, this is the most valuable thing in the repository.

*Evidence:* `atoms/color/SushiColorData.kt`, `atoms/color/ColorName.kt`, `atoms/icon/SushiIconCode.kt`, `markdown/*`, `foundation/Theme.kt`.

---

## B3. Density over comfort

Sushi is tuned for screens that show *many* items, not few.

| Decision | Value | Comfortable-default equivalent |
|---|---|---|
| Default body text | **12 sp** (`Regular100`) | 14–16 sp |
| Line height | **1.2 em** on all 60 styles | 1.4–1.5 |
| Letter spacing | **0** everywhere | small positive tracking on small text |
| Page margin | **12 dp** | 16 dp |
| Min button height | **25 / 32 / 48 dp** | 40 / 48 / 56 |
| Material's 48 dp minimum target | **explicitly disabled** | enforced |
| Tag padding at Tiny/Nano | **0 dp vertical** | ≥ 4 dp |
| Smallest tag text | **10 sp** | 11–12 sp |
| Type scale below 16 sp | 10 / 12 / 13 / 14 — four steps in 4 sp | 2 steps |

The fine gradation at the small end is the tell. A system that only needed one caption size would not distinguish 12 from 13 from 14 sp. Sushi does, because a restaurant card carries a name, a cuisine list, a rating, a delivery time, a price-for-two and two offer tags — and each needs a distinguishable weight in a 90 dp-tall row.

**This is a coherent choice for food commerce and a bad default for a reading app.** A port should keep the ramp and *raise the defaults*: [flutter-porting-guide.md](../flutter/flutter-porting-guide.md) recommends 14 sp body and a 48 dp target floor while keeping every Sushi token available.

*Evidence:* [typography.md](../foundations/typography.md), [spacing.md](../foundations/spacing.md), [dimensions.md §7](../foundations/dimensions.md).

---

## B4. Hierarchy comes from colour and size, not from weight or elevation

Three ramps do nearly all the hierarchy work:

```
text.primary → secondary → tertiary → quaternary → disabled      (contrast ramp)
050 … 900                                                        (size ramp)
surface.backgroundPrimary → primary → secondary → inset          (ground ramp)
```

What is *not* used:

- **Weight.** `Regular` (400) is the default for prose *and* controls. `SemiBold` (600) appears only on compact chrome (tags, steppers). Bold and ExtraBold are never a component default.
- **Elevation.** The entire vocabulary is `0` and `3` dp. `SushiCard` defaults to **zero** elevation. See [elevation.md](../foundations/elevation.md).
- **Shadow in dark mode.** `Modifier.sushiShadow` is a no-op when dark.

Instead, separation is expressed as:

| Mode | Mechanism |
|---|---|
| Light | 1 dp `border.subtle` / `border.moderate` hairlines on same-colour (White) surfaces, plus recessed `surface.inset` wells |
| Dark | a luminance ladder: `Slate900` ground → `Slate800` surface → `Slate700` nested |

Sushi's spatial vocabulary is **"inset"** — pushed *in* — not "elevated" — pushed *out*. That is why a list of ten cards accumulates no visual noise.

*Evidence:* [colors.md §5](../foundations/colors.md), [elevation.md §3](../foundations/elevation.md).

---

## B5. Semantic colour is decoupled from brand — deliberately

Red is the brand. Red therefore **cannot** also mean "error", or every primary button would read as a warning. Sushi resolves the collision by moving error to **Orange**:

| Role | Colour |
|---|---|
| brand | `theme.v500` (Red by default) |
| `error` | **Orange600** `#CC511C` |
| `warning` | Yellow500 |
| `success` | Green500 |
| `offer` | **Blue500** — a *fourth* status colour Material has no equivalent for |

`offer` is the interesting one. In a commerce system, "there is a deal here" is a first-class semantic state alongside success/warning/error, and it gets its own token in every group (`text.offer`, `icon.offer`, `surface.offer`).

Three further consequences of taking brand-neutrality seriously:

1. **A single brandable slot.** `ThemeColorScheme` is the *only* thing you swap; ~15 roles across 8 groups point at it by reference. Twenty pre-built variants ship.
2. **`base.theme` versus `theme`.** When a brand colour sits on a surface that itself inverts (a snackbar), it is pinned with `base.theme` so it does not double-invert. When it sits on a normal surface, it adapts. See [colors.md §6](../foundations/colors.md).
3. **`brandOnlyLight`.** Brand hue in light mode, neutral in dark, for cases where the brand would fail contrast.

**This is the single most portable idea in Sushi.** A design system that is genuinely re-skinnable in one line is rare, and the mechanism is simple enough to reproduce exactly.

*Evidence:* `foundation/colorscheme/*.kt`, [colors.md §6](../foundations/colors.md).

---

## B6. Feedback is immediate; transition is animated

| Interaction | Treatment |
|---|---|
| Button press → colour | **instant swap**, zero duration, via a raw `pointerInput` loop and `*Pressed` tokens |
| Switch thumb travel | 100 ms tween |
| Scroll-linked indicators | no duration — driven by `currentPageOffsetFraction`, tracks the finger |
| Content substitution (view flipper) | 600 ms |
| Ambient loading | ~1000 ms linear loop |
| Shared spring | damping ratio ≈ **0.994** — critically damped, no bounce |

`Modifier.scaleOnPress` targets **0.95**, a 5 % shrink — perceptible, not theatrical.

Ripple follows a clean rule: **only where the touch is visually contained.** `SushiTheme` sets `LocalIndication = noIndication()` globally, then Solid buttons, Outline buttons and clickable Tags re-enable `ripple()`. Text buttons and icons get colour feedback instead.

`INFERRED` — for a food app where "add to cart" fires dozens of times per session, restraint is correct. Motion that delights once irritates on the thirtieth repetition.

*Evidence:* [motion.md](../foundations/motion.md).

---

## B7. Deep theme customisation, shallow component customisation

`SushiTheme` exposes seven axes: `colorScheme`, `typography`, `dimens`, `fontSizeMultiplier`, `colorTokenMapper`, `iconFontFamily`, `defaultIconSet`. Every one of them is a real extension point — including the ability to **swap the entire icon font** and remap the codepoints Sushi's own components use (`SushiDefaultIconSet`).

But `SushiDimension` carries only a spacing ramp and one corner radius. Button heights, stepper dimensions, tag padding and icon-size lookups are all compiled into `*Defaults` objects.

`INFERRED` — the boundary is: **tokens are themeable; geometry is component behaviour.** It keeps the theme small and components predictable. The cost is that a "compact mode" is impossible without forking. That is a defensible trade and worth keeping; a port should just be explicit about it.

The escape hatch is the **`content` slot**: nearly every component accepts an optional lambda that replaces the internal layout while keeping the container, shape, colours and interaction. `SushiButtonContentScope` even exposes `isTapped: State<Boolean>` so custom content can react to press.

*Evidence:* `foundation/Theme.kt`, `foundation/SushiDimension.kt`, `atoms/button/SushiButtonContentScope.kt`.

---

## B8. Composition over proliferation

Sushi ships **31 components** — a small library. It notably does **not** ship:

top app bar · bottom navigation · tabs · FAB · avatar · badge · banner/inline alert · accordion · search bar · list/list-item · determinate progress · empty state · carousel · breadcrumbs · image loading

`INFERRED` — the position is that these are **compositions**, not components:

| Wanted | Composed from |
|---|---|
| search bar | `SushiTextField` + `leadingIcon` + `SushiViewFlipper` for a rotating hint |
| carousel | `SushiHorizontalPager` + `SushiIndicator` |
| filter chip row | `LazyRow` of `SushiTag(type = CapsuleOutline, onClick = …)` |
| empty state | `SushiAnimation` + `SushiText` + `SushiButton` |
| list row | `Row` + `SushiImage` + `SushiText` + `SushiTag` + `SushiDivider` |
| loading button | `SushiButton(content = { SushiLoader(...) })` |
| skeleton list | `Modifier.shimmer` on the real row layout |
| badge | `SushiTag(size = Nano)` positioned by the caller |

The last one is important: **Sushi's shimmer is applied to the real layout**, not to a separate hand-built skeleton. That guarantees the skeleton and the content always have the same shape.

`RECOMMENDED` — port the primitives, then build your product's compositions as *app-level* widgets. Do not add them to the design-system layer, or you will end up with a `RestaurantCard` in your design system and no way to change it.

*Evidence:* the component list; [../patterns/food-commerce.md](../patterns/food-commerce.md).

---

## B9. Performance is a design constraint, not an afterthought

| Technique | Where |
|---|---|
| `@Immutable` on every props class | all `*Props.kt` |
| `@JvmInline value class` for specs | `SushiIconCode`, `TextStyleTextType`, `DpIconSizeSpec`, `ColorSchemeTypeAdaptedColorSpec`, `SquircleCornerSmoothing`, `LottieAssetSource`… |
| Two colours packed into one `ULong` | `ColorSchemeTypeAdaptedColorSpec` — zero-allocation theme-aware colour |
| `staticCompositionLocalOf` for all theme locals | `foundation/Theme.kt` — no invalidation on read |
| `@ReadOnlyComposable` on every `SushiTheme` accessor | `foundation/Theme.kt` |
| Memoised markdown parsing keyed on text + props + processor keys | `markdown/MarkdownParser.kt` |
| `PassThroughBox` instead of `Box` | forwards constraints unchanged, avoiding a loosening pass |
| `ButtonImpl` forked from Material to strip min-size and min-width/height | `atoms/button/ButtonImpl.kt` |
| `kotlinx.collections.immutable` `PersistentList` in props | gradient stops, dropdown items |

This is a real, sustained discipline. `INFERRED` — it is motivated by the blog's stated concern about "low-end devices or browsers", and by the fact that a Zomato feed renders dozens of these components per scroll.

`RECOMMENDED` — the Flutter equivalents are: `const` constructors everywhere, `@immutable` value classes with correct `==`/`hashCode`, `InheritedModel` (not plain `InheritedWidget`) so a widget rebuilds only for the token slice it reads, and `RepaintBoundary` around shimmer and loader.

---

## B10. Restraint over expressiveness

Counting what Sushi *does not* have is as informative as counting what it does:

- No elevation ramp — two values.
- No shape scale — one themeable radius that components mostly ignore.
- No motion tokens — durations declared per component.
- No letter-spacing variation — zero everywhere.
- No named type roles — a bare 6 × 10 matrix.
- No gradient in any component default — gradients are supported everywhere but used nowhere by default.
- Ripple **off** by default.
- Card elevation **zero** by default.
- One expressive shape (`Squircle`) that no shipped component uses by default.

`INFERRED` — the aesthetic is **quiet chrome, loud content.** In a food app the photography, the price and the offer badge are the interface; everything Sushi draws is a frame around them. The one place Sushi permits itself decoration — `TicketShape` — is for a *coupon*, i.e. a moment where the decoration carries the meaning.

**This is the hardest principle to preserve in a port**, because every individual "improvement" (a nicer shadow ramp, a bouncier spring, a gradient button) is defensible in isolation and collectively destroys the character.

---

## B11. Multiplatform is a structural commitment, not a claim

- Six source sets: `commonMain`, `androidMain`, `iosMain`, `desktopMain`, `jsMain`, `wasmJsMain`, plus `nativeMain` and `nonAndroidMain`.
- Only **eight** files are platform-specific, and every one is a genuine platform boundary: font loading, Lottie, toast, `@RawRes`, regex, calendar date utilities.
- Every visual decision lives in `commonMain`.
- `SushiPreview` renders both light and dark, and `@SushiPreview` is a Compose Multiplatform `@Preview` (with commented-out Android multi-preview awaiting CMP support).
- Screenshot tests exist for nine atoms (`screenshotTestXX/`).

`INFERRED` — the discipline is: **platform code is only for what the platform must own.** No visual token, no layout rule, no colour ever forks per platform. A Flutter port inherits this for free and should keep the rule.

---

## B12. Where the system is honest about being unfinished

Worth stating as a principle because it affects how you read the source:

- `// ctodo: Fix with actual values, after defaults are merged in View sushi.` marks ~40 roles stubbed to White across `shimmer`, `slider`, `filter`, `button.tertiary*` and scattered accent roles.
- `SliderColorScheme`, `FilterColorScheme` and `AerobarColorScheme` exist with **no matching composables** — the colour layer was ported from Zomato's older View-based Sushi ahead of the components.
- `SushiDividerType.ZigZag`'s own KDoc says *"This style should be moved to a project-specific implementation."*
- The calendar package is undocumented, absent from the nav and the sample app, and its API closely mirrors the open-source `kizitonwose/Calendar` library — treat it as vendored.

`RECOMMENDED` — a port should carry the *finished* parts and explicitly decline the rest. See [../AI_DESIGN_SYSTEM_GUIDE.md](../AI_DESIGN_SYSTEM_GUIDE.md) for the do-not-port list.

---

## Summary: the ten sentences that matter

1. Every component is `Props` (all-nullable) + `Defaults` + an optional `content` slot.
2. The system is architected as a **rendering target for server-described UI**.
3. It is **dense**: 12 sp body, 1.2 line height, 12 dp margins, sub-48 dp targets.
4. Hierarchy comes from a **contrast ramp and a size ramp**, not from weight or shadow.
5. Light mode separates with **hairlines**; dark mode separates with **luminance**; shadows are off in dark.
6. Brand is **one swappable slot**; `error` is orange precisely so brand can be red.
7. `offer` is a **first-class semantic state** alongside success/warning/error.
8. Press feedback is **instant**; the shared spring is **critically damped**.
9. The library is **small by design** — everything else is a composition.
10. **Restraint is the aesthetic.** Resist improving it.
