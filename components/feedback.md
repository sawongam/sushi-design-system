# Feedback — SushiSnackbar, SushiLoader, SushiShimmer, SushiIndicator, ToastController

> [← Component matrix](component-matrix.md) · Evidence: `SOURCE` unless noted.

---

# SushiSnackbar

## Overview

| | |
|---|---|
| **Purpose** | Transient, non-blocking confirmation or error with an optional action. |
| **Source** | `atoms/snackbar/` — `SushiSnackbar.kt`, `SushiSnackbarProps.kt`, `host/SushiSnackbarHostState.kt`, `host/SushiBaseSnackbarHostState.kt` |
| **Typical use** | "Item added to cart", "Address saved", "Something went wrong" + Retry |
| **Anti-use** | Anything requiring a decision (use `SushiAlertDialog`) · persistent status (Sushi has no banner; see the Aerobar note below) |

## Anatomy

```
┌──────────────────────────────────────────────────┐
│  message                              ACTION     │
└──────────────────────────────────────────────────┘
   surface.inverse · r10 · padding 6dp
```

## Variants

message only · message + action.

## Durations

| Token | ms |
|---|---|
| `Short` | **1500** |
| `Long` | **3500** |
| `Indefinite` | until dismissed |

## Visual tokens

| Slot | Token |
|---|---|
| Container | `surface.inverse` — `Black` light / `Slate050` dark |
| Content | `text.inverse` |
| Action | **`colors.base.theme.v600`** — the *raw* brand ramp |
| Shape | `RoundedCornerShape(spacing.large = 10.dp)` |
| Content padding | `spacing.mini` (6 dp) |

`INFERRED` — the action uses `base.theme` rather than `theme` because the snackbar's own surface already inverts. Using the adaptive brand ramp on top of an inverting surface would double-invert and produce the wrong contrast.

## Behavioural rules

`SushiSnackbarHostState.showSnackbar(data, defaultDuration)` suspends for the duration and then hides. The host state is **generic over `SnackbarHostData`**, so a product can define its own payload type (with a severity, an icon, an analytics id) and still use the same host.

## Accessibility

**The single most impactful gap in the library.** No `liveRegion`, no announcement. A snackbar is by definition a message the user needs to receive, and a screen-reader user receives nothing.

`RECOMMENDED` (priority 1 in [../foundations/accessibility.md §11](../foundations/accessibility.md)):

```dart
Semantics(liveRegion: true, child: snackbarBody)
// and on show:
SemanticsService.announce(message, Directionality.of(context));
```

## Composition

Anchored by a host at the bottom of a `SushiScaffold`.

## Flutter translation

Build a **custom overlay + controller** mirroring `SushiSnackbarHostState`. Do **not** use `ScaffoldMessenger.showSnackBar` — it brings Material's shape, elevation, margin and duration constants, none of which are Sushi's.

Keep the generic payload type: `class SushiSnackbarController<T extends SnackbarData>`.

---

# SushiLoader

## Overview

| | |
|---|---|
| **Purpose** | Indeterminate progress. |
| **Source** | `atoms/loader/` |
| **Typical use** | Full-screen blocking load, inline load in a button `content` slot, pull-to-refresh |
| **Anti-use** | List/card loading — use `SushiShimmer` instead |

## Anatomy

Two concentric arcs on a `Canvas`:

```
      ╭─────────╮        outer: 310° sweep, rotating 0→360
     │   ╭───╮   │       inner: 90° sweep, rotating in the OPPOSITE direction
     │  │     │  │       inner radius = 0.71 × outer
     │   ╰───╯   │       stroke = min(w, h) / 13, round caps
      ╰───────╯
```

## Sizes

`SushiLoaderDefaults.minSize = 50.dp`. Everything else scales from `min(width, height)`.

## States

`animating` — always. **There is no determinate mode anywhere in Sushi**; no component in the library takes a progress value for a loader.

## Visual tokens

| Slot | Default |
|---|---|
| Inner colour | `theme.v500` |
| Outer colour | `theme.v500` |
| Duration | **1000 ms**, `LinearEasing`, infinite |
| Speed | `animationSpeedMultiplier` divides the duration |
| `innerAngleOffset` | 0 |

## Behavioural rules

`innerStartAngle = 360f - outerStartAngle - innerAngleOffset` — the counter-rotation is the brand signature. Both arcs default to the same colour, so the visual is a single hue with two rotating gaps.

## Accessibility

None. No semantics, no live region, no reduced-motion opt-out.

## Flutter translation

```dart
CustomPaint(painter: SushiLoaderPainter(progress: controller.value, ...))
// AnimationController(duration: 1000ms)..repeat();  curve: Curves.linear
```

**Do not substitute `CircularProgressIndicator`** — the two-arc counter-rotation is the recognisable element.

`RECOMMENDED` — add `Semantics(liveRegion: true, label: 'Loading')` and honour `MediaQuery.disableAnimations`.

---

# SushiShimmer

## Overview

| | |
|---|---|
| **Purpose** | Skeleton / placeholder loading. **The canonical loading state in Sushi.** |
| **Source** | `atoms/shimmer/` + `modifiers/shimmer/Shimmer.kt` |
| **Typical use** | Restaurant list, dish grid, card content, image placeholders |

## Two APIs

| API | Use |
|---|---|
| `SushiShimmer(props)` | a standalone shimmering block |
| **`Modifier.shimmer(enabled, ...)`** | overlays shimmer on **any** composable, with an optional cross-fade to the real content |

The modifier is the important one. `INFERRED` — because you apply it to the **real layout**, the skeleton and the content are guaranteed to have the same shape. There is no separate hand-built skeleton to drift out of sync. This is a genuinely good idea and easy to miss.

## Variants

| Type | Behaviour |
|---|---|
| `SushiShimmerType.Overlay(color, shape)` | shimmer painted **over** existing content |
| `SushiShimmerType.Shape(shape = RoundedCornerShape(20.dp), shapeColor, color)` | shimmer **fills a shape**, hiding content |
| `SushiShimmerProgress.Auto(duration = 1000)` | self-animating |
| `SushiShimmerProgress` (manual) | externally driven |

## States

`enabled` (shimmering) · `disabled` (real content) · `transitioning` (alpha cross-fade).

## Visual tokens

| Slot | Value |
|---|---|
| Base | `SushiTheme.colors.surface.shimmer` — `Grey200` light / `Slate700` dark |
| Highlight | `SushiTheme.colors.surface.primary` |
| Band width | **500 px** (float, not dp) |
| Angle offset | 270° |
| Duration | **1000 ms**, `RepeatMode.Restart` |
| Inter-cycle delay | 50 ms |

> **Trap.** `SushiTheme.colors.shimmer.start` / `.end` exist but are **placeholder `White` values** (`// ctodo:`). `SushiShimmerDefaults` correctly ignores them and uses `surface.shimmer` / `surface.primary`. Follow the component, not the token group.

## Behavioural rules

**The cross-fade ordering matters and is easy to get wrong.** `enableTransition` animates `shimmerAlpha`:

- **Fade in** (`false → true`): draws the real content underneath at `1 - alpha`, so the two cross-dissolve.
- **Fade out** (`true → false`): animates alpha to 0 **and only then cancels** the progress animation.

If you cancel the progress animation first, the skeleton snaps away. Reproduce the ordering exactly.

## Accessibility

None. Content behind the shimmer remains in the tree during a cross-fade, so a screen reader may read content the user cannot see.

## Flutter translation

```dart
ShaderMask(
  shaderCallback: (rect) => LinearGradient(
    colors: [base, highlight, base],
    stops: [p - 0.3, p, p + 0.3],     // p from a 1000ms repeating controller
    begin: …, end: …,                 // 270° offset
  ).createShader(rect),
  child: realLayout,                  // ← the REAL layout, not a skeleton
)
```
Wrap in a `RepaintBoundary`. Reproduce the fade-out-then-cancel ordering with a `Future` chain or an `AnimationStatusListener`.

---

# SushiIndicator

## Overview

| | |
|---|---|
| **Purpose** | Page-position indicator for pagers and carousels. |
| **Source** | `atoms/indicators/` — `SushiIndicator.kt`, `Dot.kt`, `model/DotGraphic.kt`, `type/{Balloon,Colored,Shift,Spring}Indicator.kt` |
| **Related** | `SushiHorizontalPager`, `SushiVerticalPager` |

## Variants

| Type | Active treatment | Defaults |
|---|---|---|
| **Balloon** | active dot scales up | dot 12 dp, `balloonSizeFactor = 1.5` |
| **Shift** | active dot widens into a pill; optional `currentFillProgressProvider` + `fillProgressColor` turn it into a story-style progress pill | `shiftSizeFactor = 3.0` |
| **Spring** | a separate selector dot travels between fixed background dots | `selectorDotGraphic = DotGraphic(color = Black)` |
| **Colored** | active dot changes colour only | dot 12 dp, `selectedColor` required |

## Tokens

`DotGraphic(size = 16.dp, color = Unspecified, shape = CircleShape, borderWidth = null, borderColor = White)`; dot spacing defaults to `SushiTheme.dimens.spacing.base` (12 dp).

Note the `DotGraphic` default size is **16 dp**, but Balloon and Colored override it to **12 dp**.

## Behavioural rules

1. **Scroll-linked, not event-driven.** Driven by `pagerState.currentPage` + `currentPageOffsetFraction`, so the indicator tracks the finger mid-swipe rather than jumping on page change.
2. Tapping a dot calls `pagerState.animateScrollToPage(index)`.
3. A second overload takes `currentPage` and a `currentPageOffsetFraction` lambda directly, for custom paging or previews.

## Accessibility

None. Page position is not conveyed.

## Flutter translation

```dart
AnimatedBuilder(
  animation: pageController,
  builder: (_, __) {
    final page = pageController.page ?? 0;   // fractional — NOT onPageChanged
    ...
  },
)
```

Using `onPageChanged` instead of `PageController.page` loses the Balloon and Shift scrub feel entirely.

---

# ToastController

| | |
|---|---|
| **Purpose** | Platform-native transient message. |
| **Source** | `toast/LocalToast.kt` + five `actual` implementations |
| **API** | `rememberToastController().show(message, ToastDuration.Short \| Long)` |
| **Tokens** | **None** — rendering is delegated to the platform. |

`INFERRED` — Toast is explicitly **not** part of Sushi's visual language. It exists as a platform escape hatch. Ironically its accessibility on Android is better than `SushiSnackbar`'s, because the OS announces it.

**Flutter:** prefer the Sushi snackbar. Reach for a platform channel only where a genuinely OS-level toast is wanted.

---

## What is missing from Feedback `SOURCE`

| Missing | Note |
|---|---|
| **Determinate progress** | No progress bar or determinate spinner anywhere in Sushi. |
| **Banner / inline alert** | No component — but `colors.aerobar.*` defines a complete **five-state status vocabulary** (`default` / `success` / `error` / `warning` / `discover`, each with a solid and an `accent` tint) with **real values**, clearly intended for a persistent status strip. See [../patterns/food-commerce.md](../patterns/food-commerce.md). |
| **Empty state** | Compose from `SushiAnimation` + `SushiText` + `SushiButton`. |
| **Skeleton presets** | By design — `Modifier.shimmer` on the real layout replaces them. |
