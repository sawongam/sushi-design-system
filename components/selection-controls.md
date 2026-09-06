# Selection Controls — SushiCheckBox, SushiRadioButton, SushiSwitch

> [← Component matrix](component-matrix.md) · Evidence: `SOURCE` unless noted.

The three share an almost identical structure, so they are documented together with the differences called out.

---

## Shared anatomy

```
direction = Start (default)              direction = End
┌──────────────────────────────┐        ┌──────────────────────────────┐
│ ▣   text                     │        │   text                    ▣  │
│  ↕  subText                  │        │   subText                    │
└──────────────────────────────┘        └──────────────────────────────┘
  ↑ padding on the label-facing side only
```

- The **whole `Row` is the interactive element** — control, label and sub-text. This is a genuinely good pattern that mitigates the small control size.
- `verticalAlignment` defaults to **`Alignment.Top`** on all three, so the control aligns with the *first line* of a multi-line label rather than centring on the block.
- Text block padding is shared: primary `mini` 6 dp top + `mini` 6 dp bottom; sub-text `nano` 2 dp top + `mini` 6 dp bottom. The tighter top gap on sub-text is what binds it to the primary line.
- All three accept an `infoContent` slot to replace the label block entirely.
- All three take an `id: String?` — a caller handle for group management, since Sushi ships no group container.

---

# SushiCheckBox

| | |
|---|---|
| **Purpose** | Independent boolean selection. |
| **Source** | `atoms/checkbox/` — `SushiCheckBox.kt`, `SushiCheckBoxProps.kt`, `SushiCheckBoxDefaults.kt`, `SushiCheckboxSize.kt`, `CheckBoxDirection.kt` |
| **Typical use** | Multi-select filters ("Pure veg", "Offers"), terms acceptance, add-on selection |
| **Anti-use** | Exclusive choice (use `SushiRadioButton`) · an immediately-applied setting (use `SushiSwitch`) |
| **Underlying** | Material 3 `Checkbox` with `onCheckedChange = null` |

### Sizes

| Size | Scale | Base | Drawn | Label |
|---|---|---|---|---|
| **Default** | 0.90 | 21 dp | **18.9 dp** | `Regular300` (14 sp) |
| Mini | 0.75 | 21 dp | **15.75 dp** | `Regular100` (12 sp) |

Implementation detail: `Modifier.scale(scale).size(21.dp * scale)` — the factor is applied to both the draw and the layout size.

### States

`unchecked` (default) · `checked` · `disabled-checked` · `disabled-unchecked`.

**No indeterminate state.** `props.checked` is a plain `Boolean?`; there is no tri-state.

### Tokens

| Slot | Token |
|---|---|
| checked box + border | `props.color ?: SushiTheme.colors.base.theme.v600` — note **`base.theme`**, the raw brand ramp, so the checked colour does not flip with the scheme |
| checkmark | `colors.white` |
| unchecked box fill | `surface.primary` |
| unchecked border | same as the checked colour |
| disabled | `grey.v500` |
| gap | `spacing.macro` (8 dp) |

### Accessibility

`clickable(role = Role.Checkbox)` on the row.

**Critical gap: the checked state is NOT announced.** It uses `clickable`, not `toggleable`. A screen reader says *"Pure veg, checkbox"* and never *"checked"*.

`LocalMinimumInteractiveComponentSize` is set to `0.dp`.

---

# SushiRadioButton

| | |
|---|---|
| **Purpose** | Mutually exclusive selection within a group. |
| **Source** | `atoms/radio/` |
| **Typical use** | Sort order, payment method, delivery slot, address selection |
| **Underlying** | Material 3 `RadioButton` with `onClick = null` |

### Sizes

Single size: **21 dp**. Label `Regular300` (14 sp). Gap `spacing.macro` (8 dp).

### States

`unselected` (default) · `selected` · `disabled`.

### Tokens

| Slot | Token |
|---|---|
| selected | `props.selectedColor ?: colors.base.theme.v500` |
| unselected | `props.unselectedColor ?: colors.base.theme.v500` |
| disabled (both) | `grey.v500` |

Note both selected and unselected default to the **same** colour — the visual difference is the filled inner dot, drawn by Material, not a colour change.

### Accessibility — the good one

`selectable(selected = isSelected, role = Role.RadioButton)` on the row.

**`selectable(selected = …)` carries the state**, so radio buttons announce correctly — the only one of the three that does.

**Gap:** no `Modifier.selectableGroup()` wrapper, and **Sushi ships no `RadioGroup`**. Exclusivity is entirely the caller's job, and screen readers do not announce "x of n".

`RECOMMENDED` — a port should add a group container. It is a small amount of code and it fixes both the semantics and the state-management footgun.

---

# SushiSwitch

| | |
|---|---|
| **Purpose** | Immediate on/off toggle for a setting. |
| **Source** | `atoms/switch/` — `SushiSwitch.kt`, `SwitchImpl.kt`, `SushiSwitchProps.kt`, `SushiSwitchDefaults.kt`, `SwitchDirection.kt` |
| **Typical use** | "Veg only", notification preferences, "Use wallet balance" |
| **Anti-use** | Anything requiring a Save step (use `SushiCheckBox`) |
| **Underlying** | **A fork** of Material's `Switch`, not a wrapper |

### Geometry

| Constant | Value |
|---|---|
| Track | **34 × 14 dp stroke**, round caps |
| Thumb | **20 dp** circle |
| Thumb travel | 14 dp |
| Internal padding | 2 dp |
| Thumb ripple radius | 24 dp |
| Thumb elevation | 1 dp resting / 6 dp pressed |
| Positional threshold | 0.7 |
| Velocity threshold | 125 dp |

`SushiSwitchDefaults.switchSize` (21 dp) is **declared but unused by the drawing code**. Treat 34 × 20 as the real geometry.

### States

`unchecked` · `checked` · `disabled-checked` · `disabled-unchecked` · `dragging`.

### Tokens

| Slot | Token |
|---|---|
| checked thumb | `props.color ?: colors.base.theme.v500` |
| checked track | `colors.base.theme.v300` |
| unchecked thumb | `colors.grey.v200` |
| unchecked track | `colors.grey.v500` |
| disabled thumb (both) | `colors.grey.v400` |
| disabled track (both) | `colors.grey.v200` |
| gap | `spacing.extra` (**16 dp** — wider than checkbox/radio) |
| label | `Regular300` |

### Behaviour

- **The thumb is genuinely draggable** (`AnchoredDraggableState`), not tap-only.
- `TweenSpec(100 ms)` for the offset; `animateColorAsState` for the thumb colour.
- The track is drawn with `drawLine(..., StrokeCap.Round)`, which is why Sushi forked Material rather than theming it.

### Accessibility — two bugs

1. The row uses `clickable(role = Role.Checkbox)`. **The announced role is Checkbox, not Switch.** `SwitchImpl` itself correctly uses `Role.Switch` when it owns the callback — but `SushiSwitch` passes `onCheckedChange = null` into it, so that branch never runs.
2. **State is not announced** (`clickable`, not `toggleable`).

---

## Comparison

| | CheckBox | RadioButton | Switch |
|---|---|---|---|
| Size | 18.9 / 15.75 dp | 21 dp | 34 × 20 dp |
| Sizes offered | 2 | 1 | 1 |
| Gap to label | 8 dp | 8 dp | **16 dp** |
| Label style | `Regular300` / `Regular100` | `Regular300` | `Regular300` |
| Brand token | `base.theme.v600` | `base.theme.v500` | `base.theme.v500` (thumb) + `v300` (track) |
| Disabled | `grey.v500` | `grey.v500` | `grey.v400` / `grey.v200` |
| Draggable | no | no | **yes** |
| Announced role | Checkbox ✓ | RadioButton ✓ | **Checkbox ✗** |
| Announced state | **✗** | **✓** | **✗** |
| Group container | none | none | none |

All three use **`base.theme`** (the raw, scheme-invariant brand ramp) rather than `theme`. `INFERRED` — a control's "on" colour should be recognisably the same hue in light and dark; a user toggling dark mode should not see their switches change colour.

---

## Flutter translation

```
Row-wide interaction ─────▶ InkWell/GestureDetector wrapping the whole Row.  KEEP THIS.
Material Checkbox/Radio ──▶ custom painted controls; Flutter's defaults are 18/20 dp with
                            their own ripple radius and will not match 18.9 / 21 / 34×20
verticalAlignment = Top ──▶ CrossAxisAlignment.start
state announcement ───────▶ Semantics(checked: …) / Semantics(toggled: …)   ← FIX Sushi here
switch role ──────────────▶ Semantics(toggled:), not (checked:)              ← FIX Sushi here
AnchoredDraggableState ───▶ GestureDetector(onHorizontalDragUpdate) + AnimationController;
                            keep the 0.7 positional threshold
base.theme ───────────────▶ the scheme-invariant brand ramp — do not substitute the
                            adaptive one, or controls will change hue in dark mode
```

**Add what Sushi lacks:** a `SushiRadioGroup` / `SushiCheckboxGroup` that owns exclusivity, emits `selectableGroup`-equivalent semantics, and guarantees a 48 dp row height.
