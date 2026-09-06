# Spacing — Sushi Design System

> Machine-readable companion: [`../data/spacing.json`](../data/spacing.json)
> Related: [dimensions.md](dimensions.md) for component sizes.
> Evidence labels: `SOURCE` · `DOCUMENTED` · `INFERRED` · `RECOMMENDED`

---

## 1. There is no base unit `SOURCE`

**Sushi does not use a 4pt or 8pt grid.** The scale is a hand-picked, named ramp:

```
0 · 1 · 2 · 4 · 6 · 8 · 10 · 12 · 16 · 24 · 32
```

`1`, `2`, `6` and `10` are not products of a strict grid, and they are load-bearing:

- **1 dp** — hairline borders (`BorderSpec` width on outline buttons), and the icon↔text gap in Small buttons.
- **2 dp** — the icon↔text gap in Medium buttons, tag padding at Tiny/Nano, sub-text top padding.
- **6 dp** — Medium tag padding, Small button vertical padding, snackbar content padding.
- **10 dp** — snackbar corner radius, rating-star gap, dropdown item padding.

> **Rule for porting:** transcribe the ramp. Do not "clean it up." A 4pt grid would erase the 1/2/6/10 steps and Sushi's compact chrome would lose its proportions.

Source: `sushi/sushi-compose/src/commonMain/kotlin/com/zomato/sushi/compose/foundation/Dimen.kt`

---

## 2. The scale `SOURCE`

| Token | Symbol | dp | KDoc |
|---|---|---|---|
| `femto` | `SushiSpacingFemto` | **0** | No spacing |
| `pico` | `SushiSpacingPico` | **1** | Minimal spacing |
| `nano` | `SushiSpacingNano` | **2** | Very small spacing |
| `micro` | `SushiSpacingMicro` | **4** | Small spacing |
| `mini` | `SushiSpacingMini` | **6** | Medium-small spacing |
| `macro` | `SushiSpacingMacro` | **8** | Medium spacing |
| `large` | `SushiSpacingLarge` | **10** | Medium-large spacing |
| `base` | `SushiSpacingBase` | **12** | Standard spacing |
| `extra` | `SushiSpacingExtra` | **16** | Large spacing |
| `loose` | `SushiSpacingLoose` | **24** | Extra-large spacing |
| `alone` | `SushiSpacingAlone` | **32** | Maximum spacing |

Accessed as `SushiTheme.dimens.spacing.<name>`.

### The naming is a trap `SOURCE`

The names do **not** sort intuitively:

```
femto < pico < nano < micro < mini < macro < large < base < extra < loose < alone
  0      1      2      4      6      8       10      12     16     24      32
```

- `macro` (8) is **smaller** than `large` (10), which is **smaller** than `base` (12).
- `base` is **not** the base unit — it is the page-side default and the most-used general value.
- The prefix ramp (femto/pico/nano/micro) borrows SI ordering, then the scale switches to descriptive names mid-way and the two systems do not interlock.

`RECOMMENDED` — port the *numbers* under an ordered naming scheme (`space0 … space10`, or `xxs/xs/sm/md/lg/xl/xxl`) and keep a compatibility map to the Sushi names in comments. See [../flutter/recommended-flutter-architecture.md](../flutter/recommended-flutter-architecture.md).

---

## 3. Semantic aliases `SOURCE`

Four aliases carry intent rather than magnitude:

| Alias | dp | Aliases | Purpose |
|---|---|---|---|
| `pageSide` | 12 | `base` | Standard screen horizontal margin |
| `between` | 4 | `micro` | Standard gap between sibling items |
| `betweenLarge` | 6 | `mini` | Larger sibling gap |
| `betweenSmall` | 2 | `nano` | Tighter sibling gap |

`INFERRED` — this is the beginning of a semantic spacing layer, but it stops at four entries and no shipped component reads `pageSide`, `between`, `betweenLarge` or `betweenSmall`. They exist for **consumer app code**, and the sample app uses `spacing.base` directly rather than `spacing.pageSide`. A port should either finish the semantic layer or drop it — half of one is worse than either.

---

## 4. Where each token is actually used `SOURCE`

### Screen level
| Context | Token | dp |
|---|---|---|
| Screen horizontal margin | `pageSide` / `base` | 12 |
| Sample-app grid gap (both axes) | `base` | 12 |

### Buttons — `SushiSurfaceButtonImpl`, `SushiButtonDefaults`
| Size | Content padding (h × v) | Icon↔text gap | Min height |
|---|---|---|---|
| Small | `extra` 16 × `mini` 6 | `pico` 1 | 25 |
| Medium | `extra` 16 × `macro` 8 | `nano` 2 | 32 |
| Large | `extra` 16 × `macro` 8 | `micro` 4 | 48 |

Note: **horizontal padding is a constant 16 dp across all three sizes.** Only the vertical padding and minimum height change. `INFERRED` — buttons scale in height, not in width; a Small and a Large button with the same label are the same width. That keeps button rows aligned when sizes are mixed.

### Tags — `getTagPaddingForSize()`
| Size | Padding |
|---|---|
| ExtraLarge | `base` 12 v / `extra` 16 h |
| Large | `macro` 8 all |
| Medium | `mini` 6 all |
| Small | `micro` 4 all |
| Tiny, Nano | `femto` 0 v / `nano` 2 h |

Capsule variants multiply the **horizontal** padding by **1.5** so the pill reads as a pill rather than a squashed rectangle. Tiny and Nano have **zero vertical padding** — their height comes entirely from the line box.

Icon↔text gap in a tag defaults to **the tag's own left content padding**, not to a fixed token — so a Medium tag has a 6 dp icon gap and a Small tag 4 dp.

### Text — `SushiTextDefaults`
| Slot | Token | dp |
|---|---|---|
| prefix icon gap | `micro` | 4 |
| suffix icon gap | `micro` | 4 |

### Selection controls
| Control | Control↔label gap |
|---|---|
| `SushiCheckBox` | `macro` 8 |
| `SushiRadioButton` | `macro` 8 |
| `SushiSwitch` | `extra` 16 |

Label text block padding is shared: primary text `mini` 6 top + `mini` 6 bottom; sub-text `nano` 2 top + `mini` 6 bottom. The tighter top gap on sub-text is what visually binds it to the primary line.

### Overlays and feedback
| Context | Token | dp |
|---|---|---|
| Bottom-sheet section gap | `base` | 12 |
| Bottom-sheet grabber height | `base` | 12 |
| Snackbar content padding | `mini` | 6 |
| Snackbar corner radius | `large` | 10 |
| Indicator dot spacing | `base` | 12 |
| Tooltip↔anchor gap | — | 4 (hard-coded) |
| Tooltip content padding | — | 4 (hard-coded) |
| Dropdown item horizontal padding | — | 10 (hard-coded) |
| Rating star gap | — | 10 (hard-coded) |
| OTP cell spacing | — | 8 (hard-coded) |
| Stepper horizontal content padding | `micro` | 4 |

---

## 5. Vertical rhythm `INFERRED`

Sushi has **no explicit vertical rhythm system** — no baseline grid, no section-spacing constant. What can be observed:

- The `1.2 em` line height (see [typography.md](typography.md)) means vertical text rhythm is a pure function of font size, not of a grid.
- The `base` (12 dp) token does most of the section-separating work: bottom-sheet sections, indicator spacing, page margins, sample-app grid gaps.
- `loose` (24) and `alone` (32) exist but **no shipped component uses them** — they are reserved for consumer-app section breaks.
- `SushiDividerType.StraightThick` (8 dp) functions as a *visual* section break rather than a spacing one — a filled band, not whitespace.

`RECOMMENDED` — a port should define the section rhythm the design system leaves open. A defensible reading of the evidence: **4 within a component, 8–12 between components, 24 between sections, 32 between major regions.**

---

## 6. Hard-coded values that bypass the theme `SOURCE`

These use literal `dp` rather than `SushiTheme.dimens`:

| Value | Where |
|---|---|
| 10 dp | `SushiRatingBarDefaults.betweenSpacing` |
| 8 dp | `SushiOTPTextFieldDefaults.itemSpacing` |
| 4 dp | tooltip anchor gap and content padding |
| 10 dp | dropdown item horizontal padding |
| 0.7 dp | stepper border width |
| 0.5 dp | bottom-sheet internal divider thickness |
| 2 dp | `SwitchImpl.DefaultSwitchPadding` |

A port should decide per case whether to promote these into tokens. `0.7` and `0.5` in particular are sub-pixel values that will render differently across densities and are probably worth normalising to `1 / devicePixelRatio` hairlines.

---

## 7. Customisation `SOURCE`

```kotlin
SushiTheme(
    dimens = sushiDimension(
        spacing = SushiDimension.Spacing(base = 16.dp, pageSide = 16.dp),
        cornerRadius = 12.dp
    )
) { … }
```

`SushiDimension.Spacing` is a data class with a default for every field, so partial overrides are cheap. What this **does not** cover: the hard-coded values in §6, and the per-size lookup tables (button min heights, stepper dimensions, tag padding). Those are compiled in.

`INFERRED` — the themeable surface is deliberately small. Sushi's position is that *spacing* is a theme concern but *component geometry* is a component concern. That is a defensible boundary and worth keeping.
