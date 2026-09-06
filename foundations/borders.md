# Borders — Sushi Design System

> Colour values: [colors.md §5.4](colors.md) and [`../data/colors.json`](../data/colors.json)
> Evidence labels: `SOURCE` · `DOCUMENTED` · `INFERRED` · `RECOMMENDED`

---

## 1. `BorderSpec` — one type for every border in the system `SOURCE`

```kotlin
data class BorderSpec(
    val width: Dp? = null,
    val color: SushiGradientColorSpec? = null,
    val borderType: BorderType? = null,        // Solid | DashedBorderType
    val borderSides: BorderSides? = null,      // left/top/right/bottom booleans
    val shape: Shape? = null
)
```

Source: `sushi/sushi-compose/src/commonMain/kotlin/com/zomato/sushi/compose/atoms/border/BorderSpec.kt`

Applied via `Modifier.border(border: BorderSpec?)`. Passing `null` is a no-op, which is what makes `BorderSpec?` usable as an optional prop everywhere.

Four capabilities Compose's built-in `Modifier.border` does not have:

1. **Gradient borders** — `color` is a `SushiGradientColorSpec`, converted to a `Brush`. Every border can be a gradient.
2. **Per-side rendering** — `BorderSides(left, top, right, bottom)` draws only the requested edges. This is how you get a bottom-only underline on a card or a leading accent bar on a list row.
3. **Dashed borders** — with configurable dash and gap.
4. **Shape-aware partial borders** — when sides are partial and the shape is a `RoundedCornerShape`, Sushi draws the straight edges with `drawLine` and the corner arcs with `drawArc`, skipping any arc whose two adjacent sides are not both enabled. So a "top + left only" border on a rounded rect draws the top-left arc but not the other three.

`BorderSpec.withDefaults(...)` merges: each null field falls back to the supplied default. This is the standard Sushi resolution idiom.

---

## 2. Border widths `SOURCE`

Sushi has **no border-width token**. Observed values:

| Width | Where |
|---|---|
| **1 dp** | `SushiOutlineButton` (`borderStrokeWidth = 1.dp`) |
| **0 dp** | `SushiSolidButton` — the border is present in the colour resolution but its width is 0, so `BorderStroke` is never constructed |
| **0.7 dp** | `SushiStepper` container |
| **0.5 dp** | Bottom-sheet internal dividers (Material `HorizontalDivider`, not `BorderSpec`) |
| **2 dp** | `SushiOTPTextField` cell outline, focused and unfocused alike |
| **`spacing.pico` (1 dp)** | `SushiCard` outlined preview |
| **2 dp** | `SushiCard` dashed preview |

`INFERRED` — the effective vocabulary is **1 dp for a normal outline and 2 dp where the border *is* the control** (OTP cells, whose entire visual identity is the box). The 0.7 dp stepper border is a deliberate sub-hairline to keep a small control from looking heavy; it will render inconsistently across densities and is worth normalising in a port.

---

## 3. Border colours `SOURCE`

Full table in [colors.md §5.4](colors.md#54-border). The structure:

### Neutral ramp
| Role | Light | Dark |
|---|---|---|
| `border.subtle` | `Grey100` `#F2F4F7` | `Slate800` `#202027` |
| `border.moderate` | `Grey200` `#E6E9EF` | `Slate700` `#2F2F37` |
| `border.intense` | `Grey200` `#E6E9EF` | `Slate600` `#43434C` |
| `border.inverse` | `Slate600` `#43434C` | `Slate200` `#EAEAEB` |

**In light mode `moderate` and `intense` are the same value.** The light theme effectively has two neutral border weights, not three. Dark mode separates all three. `INFERRED` — this is likely an oversight rather than intent; a port should either give light-mode `intense` a distinct value (`Grey300` `#D0D4DC` is the obvious candidate) or collapse the token and document it.

### State borders
| Role | Light | Dark |
|---|---|---|
| `border.selection` | `themeColorScheme.v500` | `themeColorScheme.v100` |
| `border.brand` | `themeColorScheme.v500` | `themeColorScheme.v300` |
| `border.success` | `Green500` | `Green300` |
| `border.warning` | `Yellow500` | `Yellow300` |
| `border.error` | `Orange600` | `Orange300` |

Note **`border.error` is Orange, not Red** — Red is the brand colour and cannot also mean error. Consistent with `text.error` and `surface.error`. See [colors.md §5.1](colors.md).

### Accent borders — a mechanical rule
| | Light | Dark |
|---|---|---|
| `border.accent<Hue>` | `Xxx100` | `Xxx800` |
| `border.accent<Hue>Intense` | `Xxx200` | `Xxx700` |

Holds for Red, Yellow, Cider, Purple, Green, Orange, Blue and Lime. `accentPink` ships only the base step. `accentHoney` breaks the rule (`Honey600` light / `Honey300` dark) because it is a solid accent, not a tint.

Because the rule is mechanical, a port can **generate** the accent border map from the family ramps rather than transcribing it.

### Placeholders
`border.dark` and `border.accentWhite` are stubbed to `White` in both schemes. Do not use.

---

## 4. Border by state `SOURCE`

Sushi does not model border state generically. Each component resolves its own:

### Button (`SushiOutlineButton`)
| State | Token |
|---|---|
| default | `button.secondaryBorder` → `theme.v500` |
| pressed | `button.secondaryBorderPressed` → `theme.v600` (light) / `theme.v200` (dark) |
| disabled | `button.secondaryBorderDisabled` → `Grey400` (light) / `Slate600` (dark) |

Solid buttons resolve the same three tokens but with `borderStrokeWidth = 0.dp`, so nothing is drawn. `INFERRED` — the resolution is kept for symmetry so a caller can supply `borderColor` to a Solid button and get a visible outline.

### Text field (`SushiTextFieldDefaults.outlinedColors`)
| State | Token |
|---|---|
| unfocused | `border.moderate` |
| **focused** | **`border.inverse`** |
| disabled | `surface.disabled` |
| error | `border.error` |

Focus is signalled by `border.inverse` — a **near-black** stroke in light mode, near-white in dark. Not the brand colour. `INFERRED` — this is a strong, deliberate choice: focus is a neutral, high-contrast signal, kept distinct from selection (brand) and error (orange). It also means focus reads correctly in both schemes without a contrast check.

Precedence in every resolver: **error > focused > disabled > unfocused**.

### OTP field
| Variant | Unfocused | Focused | Disabled | Error |
|---|---|---|---|---|
| Outlined | `text.secondary` | `text.primary` | `text.disabled` | `text.error` |
| Filled | transparent | transparent | transparent | transparent |
| Underlined | see `underlinedColors()` | | | |

Note the OTP field borrows **`text.*`** tokens for its outline rather than `border.*`. An inconsistency; prefer `border.*` in a port.

### Stepper
| State | Token |
|---|---|
| zero / enabled | `stepper.primaryBackground` → `theme.v500` |
| non-zero | `stepper.primaryBackground` (border == fill) |
| disabled | `grey.v300` |

---

## 5. Dashed and dotted borders `SOURCE`

```kotlin
BorderType.DashedBorderType(dashWidth: Dp = 4.dp, dashGap: Dp = 4.dp)
```

Default pattern is **4 on / 4 off**. `SushiTag`'s dashed variants supply `spacing.micro` for both, which is also 4/4.

There is a second, simpler helper on the modifier utilities:

```kotlin
Modifier.dashedBorder(strokeWidth, color, cornerRadiusDp, dashOnWidth = 10f, dashOffWidth = 10f)
```

Note this one takes raw **float pixels** for the dash pattern, not `Dp`, and defaults to 10/10. Two dashed-border mechanisms with different defaults and different units is an API wart; a port should unify on one.

**Dotted borders** as such do not exist. What Sushi calls dotted is a *divider* type, not a border — a dashed path with round caps and a tiny "on" length (`SushiDividerType.Dotted` = 0.2 dp on / 4.5 dp off, 3 dp stroke). See [dimensions.md §4](dimensions.md).

`SushiTagType.RoundedDashed` and `CapsuleDashed` are the only components with dashed borders by default. `INFERRED` — dashed reads as "placeholder / add / optional" in this system (an empty slot, an "add address" affordance), while solid reads as "real".

---

## 6. Special border patterns `SOURCE`

| Pattern | Mechanism |
|---|---|
| **Gradient border** | `BorderSpec(color = someGradient.asSushiGradientColorSpec())` — supported everywhere `BorderSpec` is accepted |
| **Per-side border** | `BorderSpec(borderSides = BorderSides(left = true, top = false, right = false, bottom = true))` |
| **Border around a non-rect shape** | Pass the **same** `Shape` instance to both the surface and the `BorderSpec` (see [shapes.md §6](shapes.md)) |
| **Border around a tooltip including its caret** | `TooltipShape` emits container + pointer as one `Path`, so a single stroke wraps both |
| **Border on an icon** | `SushiIconProps.border` — an icon can carry its own `BorderSpec`, which is how bordered icon-badges are built |

---

## 7. Porting notes `RECOMMENDED`

| Sushi | Flutter |
|---|---|
| `BorderSpec(width, color, Solid, all sides, shape)` | `BoxDecoration(border: Border.all(...), borderRadius: ...)` |
| `BorderSides` partial | `Border(top: BorderSide(...), left: BorderSide.none, ...)` — Flutter supports this natively, **but** it silently ignores `borderRadius` when sides differ. To match Sushi's arc-aware behaviour you need a `CustomPainter`. |
| Gradient border | **Not supported** by `Border`. Requires a `CustomPainter`, or the two-container trick (gradient container + inset solid container). |
| `DashedBorderType` | `CustomPainter` with `PathMetric` + `extractPath` to build the dash pattern; Flutter has no dashed `Border`. |
| `border.inverse` for focus | Keep it. A near-black focus ring is more robust than a brand-coloured one. |
| 0.5 / 0.7 dp hairlines | Normalise to `1 / MediaQuery.devicePixelRatioOf(context)`. |

**A port should add:** a border-width token set. Recommended from the observed values:

```
borderHairline = 1    // outlines, dividers
borderStrong   = 2    // where the border IS the control (OTP cells, focus rings)
```
