# Food & Commerce Patterns

> Evidence labels: `SOURCE` · `DOCUMENTED` · `INFERRED` · `RECOMMENDED`
>
> **Ground rule for this document:** nothing here invents a Sushi component. Every pattern is either (a) a colour group or shape that genuinely exists in the source and encodes a commerce concept, or (b) a **composition** of existing primitives, clearly marked as `RECOMMENDED`.

---

## 1. What Sushi actually encodes about food commerce `SOURCE`

Most of Sushi is domain-neutral. But five things in the source are unambiguously about ordering food, and they are the highest-value findings in this knowledge base for a food app.

| Artefact | What it encodes |
|---|---|
| **`SushiStepper`** | add-to-cart and quantity, including the "ADD → counter" transition |
| **`colors.res.*`** (13 roles) | a restaurant-rating badge ramp banded by score |
| **`colors.dish.*`** (3 roles) | a dish-rating chip, visually distinct from restaurant ratings |
| **`colors.crystal.*`** (4 roles) | live order-tracking map states, including a *weather-delay* state |
| **`colors.aerobar.*`** (10 roles) | a five-state persistent order-status strip |
| **`TicketShape`** | coupons and vouchers |
| **`text.offer` / `surface.offer` / `icon.offer`** | "there is a deal here" as a first-class semantic state |
| **1,179-icon catalogue** | 138 commerce/payment, 87 delivery/logistics, 71 food icons |

Note the ratio: **more payment icons than food icons.** Sushi is a transactional system with a food vocabulary layered on, not an illustration set.

---

## 2. Restaurant ratings — the `res` ramp `SOURCE`

`colors.res.*` is a score-banded badge palette. It exists, it has real values, and **there is no component that uses it** — you compose the badge yourself.

| Role | Light | Dark | Reads as |
|---|---|---|---|
| `background50` | `Green800` `#12522E` | `Green800` | 5.0 |
| `background45` | `Green700` `#1D653C` | `Green700` | 4.5 |
| `background40` | `Green600` `#108145` | `Green600` | 4.0 |
| `background35` | `Green500` `#009A51` | `Green500` | 3.5 |
| `background30` | `Yellow400` `#E4B925` | `Yellow500` | 3.0 |
| `background25` | `Orange400` `#ED8449` | `Orange400` | 2.5 |
| `background20` | `Orange400` | `Orange400` | 2.0 |
| `background15` | `Orange400` | `Orange400` | 1.5 |
| `background00` | `Grey500` `#9197A6` | `Slate500` | unrated |
| `backgroundNew` | `Green100` `#D8F5DF` | `Green800` | "New" |
| `borderNew` | `Green300` `#7FD99A` | `Green600` | |
| `label` | `White` | `Slate100` | badge text |
| `labelNew` | `Green600` | `Green200` | "New" text |

Three design decisions worth extracting:

1. **Higher rating = darker green, not brighter.** 5.0 is `Green800`, near-black. `INFERRED` — a dark badge reads as authoritative and guarantees white-label contrast. A bright-green 5★ badge would look cheap and fail contrast.
2. **Everything at 2.5 and below collapses to one Orange.** No gradation among bad ratings — the system does not rank degrees of bad.
3. **"New" is not a low rating.** It gets an inverted treatment: light green fill, green *border*, green label. A new restaurant is an opportunity, not a warning.

`RECOMMENDED` composition:

```
SushiTag(
  size  = Small,                 // semiBold200, 4dp padding, r3
  color = resBackgroundFor(rating),
  text  = SushiTextProps(text = "4.2", color = colors.res.label),
  suffixIcon = star glyph in colors.res.label
)
```

---

## 3. Dish ratings — a deliberately different treatment `SOURCE`

| Role | Light | Dark |
|---|---|---|
| `dish.background` | `Yellow050` `#FFF9E5` | `surface.secondary` |
| `dish.border` | `Yellow200` `#F9E190` | `border.intense` |
| `dish.icon` | `Yellow400` `#E4B925` | `Yellow200` |

A **yellow-tinted chip with a border**, not a solid badge. `INFERRED` — the visual grammar deliberately separates "the restaurant is rated 4.2" (a solid green authority badge) from "this dish is well-liked" (a soft yellow endorsement). Two rating systems on one screen would be confusing if they looked alike.

Note the dark-mode degradation: it stops being yellow and becomes the generic secondary surface with an intense border. Only the icon stays yellow.

---

## 4. Order tracking — `crystal` and `aerobar` `SOURCE`

### `crystal` — the live map

| Role | Light | Dark | Meaning |
|---|---|---|---|
| `ontime` | `Green600` | `Green800` | on schedule |
| `delay` | `White` | `Slate800` | running late |
| `rain` | `Indigo500` `#2C3875` | `Indigo800` | **weather delay** |
| `polylineAerialCurved` | `Black` | `Slate200` | the route line |

A dedicated colour for **rain delays** is the kind of detail that only exists because it shipped in a real product. `INFERRED` — a delivery app in monsoon markets needs to distinguish "we are late" from "it is raining and everyone is late", because the user's response differs.

### `aerobar` — the persistent status strip

A **five-state status vocabulary**, each with a solid colour and an `accent` tint:

| State | Solid (light) | Accent (light) | Accent (dark) |
|---|---|---|---|
| `default` | `Charcoal900` `#2E2E2E` | `Charcoal050` | `Charcoal800` |
| `success` | `Green600` | `Green100` | `Green800` |
| `warning` | `Honey300` `#F6BC2F` | `Honey100` | `Honey800` |
| `error` | `Tangerine600` `#C54600` | `Tangerine100` | `Tangerine800` |
| `discover` | `Blue500` | `Blue100` | `Blue900` |

**No `Aerobar` composable ships.** But the palette tells you exactly what it was: a strip pinned above the bottom nav showing live order status.

Two things to extract:

1. **It uses a *different* palette from the generic status roles** — Tangerine for error rather than Orange, Honey for warning rather than Yellow, Charcoal for neutral. `INFERRED` — a strip tiled edge-to-edge across the screen for minutes at a time needs more muted hues than an inline error that appears for two seconds.
2. **`discover` is a fifth state** beyond success/warning/error/neutral — "here is something new". Alongside `offer`, this is the second commerce-specific semantic state Sushi adds to the Material vocabulary.

`RECOMMENDED` composition:

```
Row(Modifier.background(aerobar.accent<State>).padding(spacing.base)) {
    SushiIcon(...)                                  // status glyph
    SushiText(props, Modifier.weight(1f))           // "Arriving in 12 mins"
    SushiButton(type = Text, text = "Track")
}
```

---

## 5. Offers and coupons `SOURCE`

### `offer` as a semantic state

`text.offer` / `icon.offer` / `surface.offer` = **Blue500** `#256FEF` (Blue300 for text in dark mode).

`INFERRED` — this is the most transferable idea in the whole commerce layer. Material has success/warning/error/info. Sushi adds **offer** as a peer, with a token in every group. In a commerce app "there is a deal here" is exactly as semantically load-bearing as "this failed", and it deserves the same treatment. Blue is chosen because green (success), yellow (warning), orange (error) and red (brand) are all taken.

### `TicketShape` — the coupon affordance

```kotlin
TicketShape(circleRadius: Float /* px */, offsetPercentFromTop: Float /* 0..1 */)
```

A rectangle with semi-circular notches cut from the left and right edges. **The only shape in Sushi that exists purely for a commerce concept.**

`RECOMMENDED` — the coupon card:

```kotlin
val shape = TicketShape(16.dp.toPx(), 0.7f)
SushiCard(
    shape = shape,
    containerColor = colors.surface.accentBlue,        // offer tint
    border = BorderSpec(
        width = 1.dp,
        color = colors.border.accentBlue.asSushiGradientColorSpec(),
        borderType = BorderType.DashedBorderType(4.dp, 4.dp),
        shape = shape                                   // MUST be the same shape instance
    )
) { … }
```

The notch line, at `offsetPercentFromTop = 0.7`, separates the offer from its terms — put a `SushiDivider(Dashed)` at the same height.

### Discount and strike-through price

`SushiTextDecoration.LineThrough(dotSize, gapSize, strokeWidth, color)` is a first-class decoration, not an afterthought. `RECOMMENDED`:

```
Row {
  SushiText(SushiTextProps("₹499", type = Regular200, color = text.tertiary,
                           textDecoration = SushiTextDecoration.LineThrough()))
  SushiText(SushiTextProps("₹299", type = SemiBold300, color = text.primary))
  SushiTag(size = Nano, color = colors.tag.secondaryGreen,
           text = SushiTextProps("40% OFF", color = colors.tag.primaryGreen))
}
```

---

## 6. The quantity control — `SushiStepper` in context `SOURCE`

This is the one place Sushi encodes a full commerce *interaction*, not just a colour.

```
count == 0          count > 0
┌──────────┐        ┌──────────┐
│   ADD    │   →    │ ⊖  1  ⊕  │
└──────────┘        └──────────┘
tinted fill         brand fill
brand text          white text
```

The behaviour to replicate exactly:

1. **At `count == 0`, tapping the decrement slot calls `onIncrement`.** The whole control is an ADD button until there is something to decrement.
2. Default label is literally `"ADD"`.
3. `onIncrementFail` fires at `maxCount` — the hook for "Only 3 left" messaging.
4. `onDisabledClick` fires only when `count != 0` — the hook for "Restaurant is closed".
5. `disabledMessage` replaces the count with text at `Regular100`.
6. **Direction-aware animation:** incrementing slides the number up, decrementing slides it down.

Placement conventions `INFERRED`: trailing edge of a dish row (Small/Medium), or overlaid on the bottom-right of a dish image (Small), or in a cart line (Normal).

---

## 7. Dietary and attribute markers `RECOMMENDED`

Sushi ships no veg/non-veg indicator, but the palette makes the intent clear: `tag.primaryGreen`/`secondaryGreen` and `tag.primaryOrange`/`secondaryOrange` (Tangerine) are the two hues a food app needs.

```
Veg      SushiTag(size = Nano, type = RoundedOutline,
                  border = green, prefixIcon = square/dot glyph in tag.primaryGreen)
Non-veg  the same in tag.primaryOrange (Tangerine600)
Egg      tag.primaryYellow (Honey300)
Spicy    a chilli glyph in text.error
Bestseller SushiTag(size = Tiny, color = tag.secondaryOrange, text in tag.primaryOrange)
```

The `tag` palette provides **9 solid + 8 tint** hues precisely so attribute markers can be colour-coded consistently. Use the tint background + solid text pairing for markers, and the solid background + white text pairing for badges.

---

## 8. Composed patterns `RECOMMENDED`

Each of these is a composition of real primitives. None is a Sushi component.

### 8.1 Restaurant card

```
SushiCard(shape = r12, containerColor = surface.primary, elevation = 0)
 └ Column
    ├ Box                                        ← media + overlays
    │   ├ SushiImage(aspectRatio = 16/9, contentScale = Crop, shape = top r12)
    │   ├ Modifier.foreground(verticalGradient(Transparent → Black))   ← legibility scrim
    │   ├ SushiTag(Nano, offer)      align = TopStart
    │   └ SushiIcon(heart)           align = TopEnd
    └ Column(padding = spacing.base)
       ├ Row: SushiText(name, Bold300, text.primary, weight 1f)
       │      + rating badge (§2)
       ├ SushiText(cuisines, Regular200, text.secondary, maxLines = 1)
       └ Row: SushiText("₹300 for two", Regular100, text.tertiary)
              + SushiDivider(Vertical)
              + SushiText("25 mins", Regular100, text.tertiary)
```

Notes: `contentScale = Crop` must be explicit (`Fit` is the default). The scrim is `Modifier.foreground`, which exists for exactly this.

### 8.2 Dish row

```
Row(padding = spacing.base)
 ├ Column(weight 1f)
 │   ├ dietary marker (§7)
 │   ├ SushiText(name, SemiBold300, text.primary)
 │   ├ Row: rating chip (dish colours, §3)
 │   ├ price row with strike-through (§5)
 │   └ SushiText(description, Regular100, text.tertiary, maxLines = 2,
 │               overflowText = "more")            ← read-more is built in
 └ Box
     ├ SushiImage(1:1, Crop, r8)
     └ SushiStepper(Small)  align = BottomCenter, offset y = +50%
SushiDivider(Straight, grey.v300)
```

`SushiText`'s `overflowText` gives you "more" on dish descriptions with no extra work — one of the few places Sushi solves a commerce problem directly.

### 8.3 Category rail

```
LazyRow(contentPadding = horizontal spacing.base,
        horizontalArrangement = spacedBy(spacing.base))
 └ Column(horizontalAlignment = CenterHorizontally)
     ├ SushiImage(1:1, r8 or CircleShape, size 64dp)
     └ SushiText(name, Regular100, text.secondary, maxLines = 1)
```

`contentPadding`, not outer padding — so items scroll under the screen edge.

### 8.4 Filter chip row

```
LazyRow(contentPadding = horizontal spacing.base, spacedBy(spacing.macro))
 └ SushiTag(
     type  = if (selected) Capsule else CapsuleOutline,
     size  = Small,
     color = if (selected) surface.selection (theme.v050) else Transparent,
     border= BorderSpec(1.dp, if (selected) border.selection else border.moderate),
     text  = SushiTextProps(label, color = if (selected) text.brand else text.primary),
     onClick = …
   )
```

Sushi has a `FilterColorScheme` but it is **entirely stubbed to White** — do not use it. Build the chip from tag + selection tokens as above.

### 8.5 Search bar

```
SushiTextField(
  leadingIcon = search glyph,
  placeholder = …,        // or a SushiViewFlipper cycling "Search 'biryani'" etc.
  shape = r12, singleLine = true
)
```

`SushiViewFlipper` (3000 ms dwell, 600 ms flip) exists for exactly this rotating-hint pattern. **Pause it on accessibility focus** — see [../foundations/accessibility.md §9](../foundations/accessibility.md).

### 8.6 Cart summary and checkout

```
SushiCard
 └ Column(padding = spacing.base)
    ├ line items: Row(name weight 1f, price)   Regular300 / text.primary
    ├ SushiDivider(Dashed)
    ├ fees:       Row(label + info icon → SushiTooltip, amount)  Regular200 / text.secondary
    ├ discount:   Row(label, "-₹120")   text.success or text.offer
    ├ SushiDivider(Straight)
    └ total:      Row(SemiBold400 / text.primary)
SushiScaffold(bottomBar = { SushiButton(Large, Solid, fillMaxWidth) })
```

The info-icon → tooltip pattern is why `SushiTooltip` exists: fee breakdowns are the canonical use.

### 8.7 Order status timeline

```
Column
 └ per step: Row
     ├ Column: SushiIcon(state glyph) + SushiDivider(Vertical / VerticalDotted)
     └ Column: SushiText(title, SemiBold300) + SushiText(time, Regular100, text.tertiary)
```

`SushiDividerType.Vertical` and `VerticalDotted` exist and are otherwise unused — `INFERRED`, a timeline connector is what they are for. Solid for completed steps, dotted for pending.

Status colours from `aerobar` (§4) if the timeline is persistent chrome, from the generic `success`/`warning`/`error` roles if it is inline content.

### 8.8 Empty and loading states

```
Empty:   Column(centered)
           ├ SushiAnimation(Lottie, size 160dp)
           ├ SushiText(title, SemiBold400, text.primary)
           ├ SushiText(body,  Regular200,  text.secondary, textAlign = Center)
           └ SushiButton(Medium, Solid, "Explore restaurants")

Loading: the SAME row/card layout with Modifier.shimmer(enabled = true)
```

The second one is the important one. **Do not build a separate skeleton widget.** Apply `Modifier.shimmer` to the real layout so the skeleton can never drift from the content.

---

## 9. Recommended aspect ratios `RECOMMENDED`

Sushi defines **no** media sizes. A food app must. These are not from the source:

| Slot | Ratio | Corner |
|---|---|---|
| Restaurant hero | 16:9 | top r12 |
| Restaurant card thumb | 4:3 | r8 |
| Dish thumbnail | 1:1 | r8 |
| Category tile | 1:1 | r8 or circle |
| Banner / promo | 2:1 or 16:9 | r12 |
| Avatar | 1:1 | circle |

Always `contentScale = Crop` for photography — Sushi's default is `Fit`.

---

## 10. Commerce checklist for a port

**Port from source:**
- [ ] `SushiStepper` including the zero-tap-increments behaviour
- [ ] `colors.res.*` rating ramp (darker = better)
- [ ] `colors.dish.*` chip, visually distinct from restaurant ratings
- [ ] `colors.aerobar.*` five-state status vocabulary (including `discover`)
- [ ] `colors.crystal.*` if you have live tracking (including the rain state)
- [ ] `offer` as a first-class semantic state in every colour group
- [ ] `TicketShape`
- [ ] `ColorFilter.grayscale` for unavailable items
- [ ] `SushiTextDecoration.LineThrough` for strike-through prices
- [ ] `SushiText.overflowText` for dish descriptions
- [ ] The `tag` 9-solid/8-tint palette for attribute markers
- [ ] `Modifier.shimmer` on real layouts as the loading state

**Build as compositions (app layer, not design-system layer):**
- [ ] restaurant card · dish row · category rail · filter chip · search bar
- [ ] cart summary · order timeline · empty state · coupon card
- [ ] rating badge · dietary marker · price row

**Add — Sushi has none:**
- [ ] a bottom action bar
- [ ] a cart FAB / persistent cart strip (the `aerobar` palette is the hint)
- [ ] media aspect-ratio tokens
- [ ] a determinate progress bar (delivery ETA)
- [ ] an inline banner component
- [ ] semantics on the stepper — the core commerce control is currently invisible to assistive technology
