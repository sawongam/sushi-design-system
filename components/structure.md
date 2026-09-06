# Structure & Navigation — SushiCard, SushiDivider, SushiScaffold, Pagers, layout helpers

> [← Component matrix](component-matrix.md) · Evidence: `SOURCE` unless noted.

---

# SushiCard

## Overview

| | |
|---|---|
| **Purpose** | Contained surface for grouping related content. |
| **Source** | `atoms/card/SushiCard.kt` |
| **Typical use** | Restaurant row, dish card, offer card, order summary |
| **Underlying** | Material 3 `Card` |

## The API anomaly `SOURCE`

`SushiCard` is the **only public component in Sushi without a `Props` object**:

```kotlin
@Composable
fun SushiCard(
    modifier: Modifier = Modifier,
    border: BorderSpec? = null,
    shape: Shape = RoundedCornerShape(SushiTheme.dimens.spacing.base),
    containerColor: ColorSpec = SushiTheme.colors.surface.primary,
    elevation: Dp = SushiTheme.dimens.spacing.femto,      // 0.dp
    content: @Composable ColumnScope.() -> Unit
)
```

Named parameters, a `ColumnScope` content slot, no `SushiCardProps`, no `SushiCardDefaults`. `INFERRED` — it was written by a different author (the KDoc credits Nitin Kumar; most atoms credit gupta.anirudh) and never harmonised. A port should decide one way and be consistent.

## Variants

filled (default) · outlined (`border`) · elevated (`elevation > 0`) · dashed-border · ticket-shaped (`TicketShape`).

## Visual tokens

| Slot | Default |
|---|---|
| Shape | `RoundedCornerShape(spacing.base)` = **12 dp** |
| Container | `surface.primary` — `White` light / `Slate800` dark |
| Elevation | **`spacing.femto` = 0 dp** |

**The default card is flat.** Elevation is opt-in per call site. See [../foundations/elevation.md](../foundations/elevation.md).

## Behavioural rules

The border is applied by `Modifier.border(BorderSpec)` **outside** the Material `Card`, not by Material's `BorderStroke`. That is what gives cards gradient, dashed and per-side borders.

For a non-rectangular card (Ticket, Squircle) the caller must pass the **same shape instance** to both `shape` and `border.shape`, or the outline and the fill diverge. The ticket preview in the source does exactly this.

## Flutter translation

```dart
Container(
  decoration: BoxDecoration(
    color: tokens.surfacePrimary,
    borderRadius: BorderRadius.circular(12),
    border: …,                                  // or a CustomPaint for dashed/gradient
    boxShadow: sushiShadow(context, elevation), // null in dark mode
  ),
  child: …,
)
```

**Do not use Flutter's `Card`** — it defaults to `elevation: 1` and a `margin`, neither of which Sushi has, and under Material 3 it applies a surface tint Sushi explicitly opts out of.

---

# SushiDivider

## Overview

| | |
|---|---|
| **Purpose** | Visual separation, with decorative variants. |
| **Source** | `atoms/separator/` |

## Variants and thickness

| Type | Thickness | Pattern |
|---|---|---|
| **Straight** (default) | 1 dp | solid |
| **StraightThick** | **8 dp** | solid — reads as a filled section band, not a line |
| Dashed | 1 dp | 3 dp on / 2.5 dp off |
| DashedMedium | 1 dp | — |
| Dotted | 3 dp | 0.2 dp on / 4.5 dp off, round cap |
| DottedSpaced | 0.8 dp | 0.4 dp on / 4 dp off |
| Vertical | 1 dp | solid |
| VerticalDotted | 3 dp | 0.2 / 4.5, round cap |
| ZigZag | `height ?: 24 dp` | radius 4 dp, width 12 dp |

For the dotted variants the "thickness" is the **stroke width of a round-capped dashed line**, so it reads as dot diameter rather than line weight.

## Visual tokens

Default colour `SushiTheme.colors.grey.v300`.

Note: bottom sheets and dialogs do **not** use `SushiDivider` — they use Material's `HorizontalDivider` at **0.5 dp** with `border.moderate`. Two divider systems coexist.

## Notes

`SushiDividerType.ZigZag`'s own KDoc says *"This style should be moved to a project-specific implementation."* Treat it as non-core.

## Flutter translation

`CustomPaint` with a dashed path — Flutter's `Divider` cannot do dashes, dots or zigzags. Only `Straight` maps to `Divider`.

---

# SushiScaffold

## Overview

| | |
|---|---|
| **Purpose** | Screen skeleton. |
| **Source** | `components/scaffold/SushiScaffold.kt` |
| **Underlying** | Material 3 `Scaffold` |

```kotlin
SushiScaffold(
    modifier, topBar = {}, bottomBar = {},
    containerColor = SushiTheme.colors.surface.backgroundPrimary.value,
    contentColor = contentColorFor(containerColor),
    contentWindowInsets = ScaffoldDefaults.contentWindowInsets,
    content = { padding -> … }
)
```

**Sushi ships no top app bar, no bottom navigation bar and no FAB.** Those slots exist; filling them is the product's job. The sample app builds its own `AppTopBar`.

The key token choice: `surface.backgroundPrimary`, **not** `surface.primary`. They are both `White` in light mode but diverge in dark (`Slate900` vs `Slate800`). Getting this wrong makes every card invisible in dark mode.

## Flutter translation

`Scaffold(backgroundColor: tokens.surfaceBackgroundPrimary, ...)`. Build your own app bar from `SushiText` + `SushiIcon` rather than using `AppBar`.

---

# SushiHorizontalPager / SushiVerticalPager

## Overview

| | |
|---|---|
| **Purpose** | Swipeable pages / carousels. |
| **Source** | `components/pager/` — `SushiHorizontalPager.kt`, `SushiVerticalPager.kt`, `SushiPagerScope.kt`, `Extensions.kt` |
| **Underlying** | Compose Foundation `HorizontalPager` / `VerticalPager` |

## Variants

full-bleed (`PageSize.Fill`) · peeking (`contentPadding` + `PageSize.Fixed`).

## Tokens and defaults

| Parameter | Default |
|---|---|
| `contentPadding` | 0 dp |
| `pageSpacing` | 0 dp |
| `verticalAlignment` (horizontal pager) | `CenterVertically` |
| `horizontalAlignment` (vertical pager) | `CenterHorizontally` |
| **`snapPosition`** | **`SnapPosition.Start`** |
| `beyondViewportPageCount` | `PagerDefaults.BeyondViewportPageCount` |
| `flingBehavior` | `PagerDefaults.flingBehavior(state)` |

`SnapPosition.Start` (not `Center`) is the notable default — pages align to the leading edge, which is exactly what a peeking carousel needs.

## `SushiPagerScope` — the reason these wrappers exist `SOURCE`

Sushi's only real addition over the Foundation pagers is a scope provided through a `CompositionLocal`:

```kotlin
pageContent: @Composable SushiPagerScope.(page: Int) -> Unit
```

Page content can read **its own offset and position**, which is what enables parallax, scale-on-scroll and cross-fade effects inside a page without threading the pager state manually.

## Flutter translation

```dart
PageView.builder(
  controller: PageController(viewportFraction: 0.9),   // peeking
  ...
)
// Expose page offset to children via an InheritedWidget, mirroring SushiPagerScope:
class SushiPagerScope extends InheritedWidget { final double pageOffset; final int page; … }
```

Pair with `SushiIndicator`, and drive it from `PageController.page` (fractional), not `onPageChanged`.

---

# Layout helpers

## `PassThroughBox`

| | |
|---|---|
| **Source** | `layout/PassThroughBox.kt` |
| **Purpose** | A `Box` that **forwards incoming constraints unchanged** to all children. |

Compose's `Box` resets `minWidth`/`minHeight` to 0 before measuring children. `PassThroughBox` does not. Every Sushi atom's root is `SushiComponentBase` → `PassThroughBox`, so a `Modifier.fillMaxWidth()` on the caller side reaches the component's internals intact.

`RECOMMENDED` — the Flutter equivalent is a `SingleChildRenderObjectWidget` that passes its `BoxConstraints` through, or simply avoiding the `Align`/`Center` wrappers that loosen constraints. If your ported components behave oddly with `Expanded` or `SizedBox.expand`, this is why.

## `Modifier.visibilityGone(enabled)` / `invisible()` / `invisibleIf(b)`

| Modifier | Android View analogue | Flutter |
|---|---|---|
| `visibilityGone(true)` | `View.GONE` — collapses to zero size | `Visibility(visible: false)` or `SizedBox.shrink()` |
| `invisible()` / `invisibleIf(true)` | `View.INVISIBLE` — keeps space, skips drawing | `Visibility(visible: false, maintainSize: true, maintainAnimation: true, maintainState: true)` or `Opacity(opacity: 0)` |

`INFERRED` — these exist because Sushi's authors came from the Android View system and the distinction is genuinely useful for server-driven layouts, where a slot must hold its space even when empty.

## `Modifier.drawVerticalScrollbar` / `drawHorizontalScrollbar`

4 dp thick, 250 ms fade, overlaid on `ScrollState`, `LazyListState` or a grid. Not themed — the bar colour is a private constant.

`RECOMMENDED` — Flutter's `Scrollbar` covers this; theme it with a Sushi colour rather than porting the painter.

## `Modifier.clip(percentage, ClipDirection)`

Partial reveal from `Start` / `End` / `Top` / `Bottom`. Flutter: `ClipRect` with a computed `Rect`, or `Align` + `FractionallySizedBox`.
