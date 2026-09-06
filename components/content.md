# Content — SushiText, SushiIcon, SushiTag, SushiRatingBar, SushiViewFlipper

> [← Component matrix](component-matrix.md) · Evidence: `SOURCE` unless noted.

---

# SushiText

## Overview

| | |
|---|---|
| **Purpose** | Every string in the system. The most-used component by a wide margin. |
| **Source** | `atoms/text/` — `SushiText.kt` (782 lines), `SushiTextProps.kt`, `SushiTextDefaults.kt`, `SushiTextType.kt`, `SushiTextDecorationImpl.kt`, `ContinuousIconProps.kt`, `TextTypeSpecTransformer.kt` |
| **Related** | `SushiIcon`, `MarkdownParser`, `TextTypeSpec` |

## Anatomy

```
[prefixIcon] [continuousPrefixIcon] text body [continuousSuffixIcon] [suffixIcon]
     ↑ prefixSpacing 4dp                              suffixSpacing 4dp ↑

…and on the last visible line when truncated:
    "…the quick brown fox jum… Read More"
                                 ↑ overflowText, tappable
```

`prefixIcon` / `suffixIcon` sit **outside** the text in a `Row`. `continuousPrefixIcon` / `continuousSuffixIcon` are rendered **inline with the text flow**, so they wrap with it — the difference matters for multi-line strings.

## Variants

plain · markdown · with prefix/suffix icon · with continuous inline icon · underline · line-through · expandable read-more · auto-sizing

## Sizes

60 combinations via `TextTypeSpec`. Default **`SushiTextType.Regular100` (12 sp / w400)**.

## States

`default` · `truncated` · `expanded` (read-more toggled). No hover, pressed or disabled state — colour is the caller's choice.

## Visual tokens

| Slot | Default |
|---|---|
| Colour | `SushiTheme.colors.text.default` (`Black #1C1C1C` light / `Slate050` dark) |
| Type | `SushiTextType.Regular100` |
| Icon gaps | `spacing.micro` (4 dp) both sides |
| `maxLines` | `Int.MAX_VALUE` |
| `overflow` | `TextOverflow.Ellipsis` |
| `minLines` | 1 |
| `softWrap` | true |

## Behavioural rules

1. **Read-more.** When `overflowText` is non-empty, the component measures the layout, locates the last visible line, and places `" …<overflowText>"` inside it. Tapping toggles `maxLines` to `Int.MAX_VALUE`. The affordance can be coloured separately via `overflowTextColor`.
2. **Markdown** is parsed by `MarkdownParser.Default` and memoised on `(text, props, processor cache keys)`. Nine processors — see [../patterns/markdown-text.md](../patterns/markdown-text.md).
3. **Decorations are custom-drawn**, not Compose's `TextDecoration`. That is why `dotSize`, `gapSize`, `strokeWidth` and `color` are all configurable on `Underline` and `LineThrough`.
4. **Font scaling.** `SushiTheme.fontSizeMultiplier` applies unless `disableLinearFontScaling == true`.
5. **`autoSize`** (`TextAutoSize`) picks the largest font that fits the constraints and **takes precedence over the size in `type`**.
6. **`horizontalArrangement` derives from `textAlign`** when not set — `SushiTextDefaults.horizontalArrangementFromAlignment` maps `Center` → `Arrangement.Center`, `End`/`Right` → `Arrangement.End`, everything else → `Arrangement.Start`. Necessary because the icons live in a `Row` that has to align with the text.

## Accessibility

Inherits Compose `Text` semantics.

**Gap:** the read-more affordance is a tappable region with **no label and no role**.

## Flutter translation

```
SushiTextProps ─────────▶ named parameters or a props class; either is fine here
TextTypeSpec ───────────▶ enum -> TextStyle from a ThemeExtension
prefix/suffix icons ────▶ Row
continuous icons ───────▶ WidgetSpan inside a TextSpan   ← the distinction matters
read-more ──────────────▶ TextPainter to measure, then a TextSpan with a
                          TapGestureRecognizer on the last line
dotted underline ───────▶ CustomPainter — Flutter's TextDecoration has no dash control
autoSize ───────────────▶ FittedBox, or the auto_size_text package
```

---

# SushiIcon

## Overview

| | |
|---|---|
| **Purpose** | Render a Wasabi icon-font glyph as coloured, scalable text. |
| **Source** | `atoms/icon/` |
| **Full treatment** | [../foundations/iconography.md](../foundations/iconography.md) |

## Anatomy

A single glyph, optionally with a `BorderSpec` around it. That is the whole component.

## Variants / Sizes / States

| | |
|---|---|
| Variants | static · clickable (`onClick`) · bordered (`border`) |
| Sizes | `Size50` 10 sp … `Size900` 28 sp; default **`Size100`** (12 sp) |
| States | default · pressed (only with `onClick`; indication off by default) |

## Visual tokens

| Slot | Default |
|---|---|
| Colour | `SushiTheme.colors.icon.primary` |
| Font | `SushiTheme.iconTypography` (`WasabiFontFamily`) |
| Size | `SushiIconSize.Size100` |

## Behavioural rules

1. **Silent no-op on a bad code.** If `props.parsedIcon` is `null` — empty string, or one starting with `"&#x"` — `SushiIcon` renders **nothing**. No placeholder, no log.
2. `LineHeightStyle(alignment = Center, trim = Both)` is forced, so the glyph box has no leading and baselines with adjacent text.
3. `fontSizeMultiplier` is **always** applied — icons grow with the user's text-size preference.
4. Parents override colour and size: a `SushiIconProps` passed to a button or tag has its `size` and `color` filled in from the parent unless explicitly set.

## Accessibility

**None.** No `contentDescription`, no `Role`, no semantics. A clickable icon is an unlabelled tap target.

## Flutter translation

See [iconography.md §9](../foundations/iconography.md). Key point: **Flutter's `Icon` does not scale with `MediaQuery.textScaler`** — multiply the size yourself, or you lose Sushi's best accessibility property.

---

# SushiTag

## Overview

| | |
|---|---|
| **Purpose** | Compact label for categories, attributes, status and offers. |
| **Source** | `atoms/tag/` — `SushiTag.kt`, `SushiTagProps.kt`, `SushiTagDefaults.kt`, `SushiTagType.kt`, `SushiTagSize.kt`, `SushiTagUtils.kt` |
| **Typical use** | "Bestseller", "Pure Veg", "50% OFF", "New", cuisine labels, filter chips |
| **Anti-use** | A primary action (use `SushiButton`) · long text (a tag is one short phrase) |
| **Related** | `SushiText`, `SushiIcon`, `SushiCard` |

## Anatomy

```
┌───────────────────────────────┐
│ [pfx]  text  [sfx]            │
└───────────────────────────────┘
  contentPadding · shape · optional border
```

## Variants

| Type | Corner | Border |
|---|---|---|
| **Rounded** (default) | 3 dp (4 dp at Nano) | none |
| Capsule | 30 dp | none |
| RoundedOutline | 3 dp | solid |
| CapsuleOutline | 30 dp | solid |
| RoundedDashed | 3 dp | dashed 4/4 |
| CapsuleDashed | 30 dp | dashed 4/4 |

`INFERRED` — dashed reads as *"placeholder / add / optional"* in this system (an empty slot, an "add address" affordance); solid reads as *"real"*.

## Sizes

| Size | Text | Icon | Padding | Corner |
|---|---|---|---|---|
| Nano | `semiBold050` 10 sp | 10 sp | 0 v / 2 h | 4 dp |
| Tiny | `semiBold100` 12 sp | 12 sp | 0 v / 2 h | 3 dp |
| Small | `semiBold200` 13 sp | 13 sp | 4 all | 3 dp |
| **Medium** (default) | `semiBold300` 14 sp | 14 sp | 6 all | 3 dp |
| Large | `semiBold400` 16 sp | 16 sp | 8 all | 3 dp |
| ExtraLarge | `semiBold400` 16 sp | 16 sp | 12 v / 16 h | 3 dp |

Large and ExtraLarge share a text style — only the padding differs.

Capsule variants multiply **horizontal** padding by **1.5**.

## States

`default` · `pressed` (ripple, only when `onClick` is supplied).

## Visual tokens

| Slot | Default |
|---|---|
| Background | `SushiTheme.colors.theme.accentColor` |
| Label | `SushiTheme.colors.button.primaryLabel` (white in both schemes) |
| Palette | `SushiTheme.colors.tag.*` — **9 solid** (`primaryBlack/Grey/Green/Purple/Teal/Pink/Yellow/Orange/Blue`) and **8 tint** (`secondary*`) hues |
| Typography | always **SemiBold** |
| Icon gap | `iconSpacing ?: the tag's own left content padding` |

The tag palette does **not** reuse the family ramps directly — it picks specific steps per hue, and "grey" maps to **Charcoal**, not Grey. Solid hues pair with white text; tint hues pair with dark text.

## Behavioural rules

1. Icons inherit the resolved text colour unless they set their own.
2. `width(IntrinsicSize.Max).height(IntrinsicSize.Max)` — the tag hugs its content.
3. Dashed types get `BorderType.DashedBorderType(4.dp, 4.dp)` automatically unless the caller supplies a `borderType`.
4. `props.text` is a full `SushiTextProps`, so a tag label can itself carry markdown and icons.

## Accessibility

**None.** A clickable tag gets no `Role.Button`. Nano and Tiny have zero vertical padding, so they can be under 16 dp tall.

## Composition

- **Filter chip row** = `LazyRow` of `SushiTag(type = CapsuleOutline, onClick = …)` — Sushi has no filter-chip component.
- **Offer badge** overlaid on a `SushiImage` via a `Box`.
- **Dietary marker** inline in a dish row.
- **Badge** = `SushiTag(size = Nano)` positioned by the caller.

## Flutter translation

```
SushiTagType × SushiTagSize ──▶ two enums driving const lookup tables
capsule 30dp ────────────────▶ StadiumBorder (note the behaviour change for tall tags)
dashed border ───────────────▶ CustomPainter — Flutter has no dashed Border
IntrinsicSize.Max ───────────▶ IntrinsicWidth, or just let the Row hug
add Semantics(button: true) when onClick != null   ← FIX Sushi here
```

---

# SushiRatingBar

## Overview

| | |
|---|---|
| **Purpose** | Star rating, input or display. |
| **Source** | `components/ratingbar/` |
| **Related** | `colors.rating.*`, `colors.res.*`, `colors.dish.*` — none of which this component uses |

## Anatomy

A `Row` of N stars, each an outline layer with a filled layer clipped to the fill fraction.

**Assets** (vector drawables, **not** icon-font glyphs):
- `composeResources/drawable/sushi_rating_star.xml`
- `composeResources/drawable/sushi_rating_star_outline.xml`
- Intrinsic 20 × 19.13 dp (viewport 23 × 22)
- **`fillColor` and `strokeColor` are hard-coded `#F9CB2F`** inside the vector. That value is not a Sushi colour token and does not appear in `SushiRawColorTokens`.

## Sizes

Star **20 dp**, gap **10 dp**, count **5**.

## States

`empty` · `partially filled` · `filled` · `pressed` (a scale animation).

## Behavioural rules

1. **Fractional fill.** For star `i`: `1f` when `i < floor(rating)`; `rating - floor(rating)` when `i == floor(rating)`; `0f` otherwise. Partial fill is a width clip on the filled drawable.
2. Half the gap is applied on each side of a star, suppressed on the leading edge of the first and the trailing edge of the last.
3. `props.tintColor` overrides the baked `#F9CB2F`.

## Accessibility

Each star sets `contentDescription = props.ratingDescription?.invoke(i + 1f) ?: ""` — one of only two components that generate their own labels.

**Gap:** `ratingDescription` is optional, and there is no aggregate value announcement for the bar as a whole.

## Note on the two rating colour systems

`SushiRatingBar` uses neither of them. See [../foundations/colors.md §7](../foundations/colors.md):

- `colors.rating.one…five` — a red → yellow → lime ramp for **score badges**
- `colors.res.background50…background00` — a **restaurant-rating** badge ramp banded by score
- `colors.dish.*` — a yellow **dish-rating** chip

## Flutter translation

```
Row of stars + ShaderMask/ClipRect for the fractional star
Semantics(value: ratingDescription(rating)) on the ROW, plus per-star labels
Extract #F9CB2F into a token; do not bake it into an asset
```

---

# SushiViewFlipper

## Overview

| | |
|---|---|
| **Purpose** | Auto-cycling single-slot content rotator. |
| **Source** | `components/viewflipper/` |
| **Typical use** | Rotating search-bar hints ("Search 'biryani'" → "Search 'pizza'"), announcement strips, rotating offer copy |
| **Anti-use** | Anything the user must read completely, or must be able to return to |

## Variants

| Direction | Behaviour |
|---|---|
| `FlipToTop` | new content enters from the bottom, old exits to the top |
| `FlipToBottom` | the inverse |

## Tokens

| Slot | Value |
|---|---|
| `flipInterval` | **3000 ms** dwell |
| `animationDuration` | **600 ms** |
| `count` | 1 |
| `isPlaying` | true |

## States

`playing` · `paused` (`isPlaying = false`).

## Accessibility

**A WCAG 2.2.2 (Pause, Stop, Hide) failure.** Content auto-advances every 3 s with no pause affordance, and there is no reduced-motion handling.

`RECOMMENDED` — in a port: pause on accessibility focus, pause when `MediaQuery.disableAnimations` is set, and expose a pause control.

## Flutter translation

```
AnimatedSwitcher(duration: 600ms, transitionBuilder: slide + fade)
+ Timer.periodic(3s)
Cancel the timer in dispose() AND when the route is not current (ModalRoute.of(context)!.isCurrent)
```
