# Elevation and Shadows — Sushi Design System

> Evidence labels: `SOURCE` · `DOCUMENTED` · `INFERRED` · `RECOMMENDED`

---

## 1. Sushi barely uses elevation — and that is the point `SOURCE`

The complete set of elevation values in the library:

| Component | Elevation |
|---|---|
| `SushiCard` default | **0 dp** (`spacing.femto`) |
| `SushiTooltip` container | **3 dp** (`ContainerElevation`) |
| `SushiDropDown` shadow | **3 dp** |
| `SushiDropDown` tonal | 0 dp |
| `SushiBottomSheet` tonal | 0 dp |
| `SushiAlertDialog` | not set (Compose `Dialog` default) |
| `SushiSnackbar` | not set |
| `SushiSwitch` thumb | 1 dp resting / 6 dp pressed (inherited from the forked Material `SwitchImpl`) |

**Two values: 0 and 3.** There is no elevation scale, no `SushiElevation` object, no elevation field on `SushiTheme`, and no shadow-colour, blur, spread or offset tokens anywhere in the repository.

Most strikingly, **`SushiCard`'s default elevation is zero.** The primary surface component in the system is flat by default. Elevation is opt-in per call site.

---

## 2. Shadows are switched off in dark mode `SOURCE`

```kotlin
@Composable
fun Modifier.sushiShadow(
    elevation: Dp, shape: Shape = RectangleShape, clip: Boolean = elevation > 0.dp,
    ambientColor: Color = DefaultShadowColor, spotColor: Color = DefaultShadowColor
): Modifier = if (SushiTheme.isDarkMode) {
    this                                    // no-op — no extra layer at all
} else {
    this.shadow(elevation, shape, clip, ambientColor, spotColor)
}
```

Source: `sushi/sushi-compose/src/commonMain/kotlin/com/zomato/sushi/compose/modifiers/ModifierUtils.kt`

The KDoc states the reasoning explicitly:

> *"Shadows often appear visually noisy or washed out in dark themes. This modifier preserves elevation cues for light mode while skipping the shadow draw entirely in dark mode, keeping dark surfaces clean."*

Note it returns the original modifier chain untouched rather than drawing a zero-elevation shadow — so it costs nothing in dark mode.

Shadow colour is `DefaultShadowColor` (Compose's black) in both `ambientColor` and `spotColor`. Sushi never customises it.

---

## 3. How Sushi actually expresses hierarchy `INFERRED`

This is the substantive finding. Sushi separates surfaces by **three mechanisms in priority order**, and shadow is the last resort.

### 3.1 Light mode — borders and hairlines

In light mode the three primary surface tokens are **all `White`**:

```
surface.backgroundPrimary = White
surface.primary           = White
surface.secondary         = White
```

A card on a page is white on white. Separation comes from:

1. **`border.subtle` / `border.moderate`** — a 1 dp `Grey100`/`Grey200` hairline. This is the default separator.
2. **`surface.inset` (`Grey050`) and `surface.insetIntense` (`Grey100`)** — for *recessed* regions. Sushi's vocabulary is "inset", i.e. pushed *in*, not "elevated", i.e. pushed *out*.
3. **`SushiDivider`** — including `StraightThick` (8 dp), which functions as a filled section band.
4. **Shadow** — only where an element genuinely floats above the page: tooltips and dropdowns, at 3 dp.

### 3.2 Dark mode — luminance

In dark mode the three surfaces separate into a **luminance ladder**:

```
surface.backgroundPrimary = Slate900  #17171C   ← the page ground
surface.primary           = Slate800  #202027   ← cards, sheets, dialogs
surface.secondary         = Slate700  #2F2F37   ← a surface nested on a card
surface.elevated          = Slate700  #2F2F37   ← raised chrome
```

Lighter = closer. This is the standard dark-mode elevation convention and Sushi follows it exactly — which is precisely why shadows can be dropped: the job is already done by colour.

### 3.3 The resulting model

| | Light | Dark |
|---|---|---|
| Page ground | `White` | `Slate900` |
| Resting surface | `White` + `border.subtle`/`moderate` | `Slate800` |
| Nested surface | `White` + hairline | `Slate700` |
| Recessed well | `Grey050` / `Grey100` | `Slate800` / `Slate700` |
| Floating overlay | `White` + **3 dp shadow** | `Slate800`, **no shadow** |
| Inverse overlay (snackbar, tooltip) | `Black` | `Slate050` |

`INFERRED` — read as a design principle: **Sushi treats depth as a property of the surface, not of the space between surfaces.** Light mode says "this is a distinct plane" with an outline; dark mode says it with brightness. Neither leans on a shadow ramp. The practical benefit is that dense, list-heavy screens do not accumulate visual noise — a five-item list of cards has no stacked shadows.

---

## 4. Elevation vocabulary, such as it is `INFERRED`

Naming the three tiers the implementation actually uses:

| Tier | dp | Light treatment | Dark treatment | Components |
|---|---|---|---|---|
| **Flat** | 0 | same colour as ground + optional hairline | `Slate800` | `SushiCard` (default), `SushiBottomSheet`, `SushiScaffold` content |
| **Raised** | 0 (colour only) | `surface.elevated` = `Grey100` | `Slate700` | raised chrome; no component uses it by default |
| **Floating** | 3 | `White` + 3 dp shadow | `Slate800`, no shadow | `SushiTooltip`, `SushiDropDown` |

**Modal overlays** (`SushiAlertDialog`, `SushiBottomSheet`) rely on the platform **scrim** rather than on elevation. That is the fourth mechanism, and it is the only one Sushi uses for true modality.

---

## 5. What is missing `SOURCE`

- No elevation token set / scale.
- No shadow colour, blur, spread or offset tokens.
- No `elevation` field on `SushiTheme`.
- No tonal-elevation usage — both `SushiDropDown` and `SushiBottomSheet` explicitly set tonal elevation to `0.dp`, opting out of Material 3's surface-tint model entirely.
- No pressed/hover elevation change on any component except the Material-inherited switch thumb.

`INFERRED` — Sushi has deliberately opted **out** of Material 3's elevation system (which uses surface tint rather than shadows) without opting in to a shadow-based one. It substitutes a colour-and-border model.

---

## 6. Porting to Flutter `RECOMMENDED`

### Do this

```dart
// A single helper mirroring Modifier.sushiShadow
List<BoxShadow>? sushiShadow(BuildContext context, double elevation) {
  if (SushiTheme.of(context).isDark) return null;   // dark mode: no shadow, at all
  if (elevation <= 0) return null;
  return [BoxShadow(
    color: Colors.black.withOpacity(0.12),          // RECOMMENDED — Sushi uses the
    blurRadius: elevation * 2,                      // platform DefaultShadowColor and
    offset: Offset(0, elevation / 2),               // does not specify these; tune to
  )];                                               // match Compose's shadow render
}
```

- Use `Container` + `BoxDecoration`, **not** Material `Card`. Flutter's `Card` defaults to `elevation: 1` and a `margin`, neither of which Sushi has.
- **Do not use Material 3 surface tint.** `Theme(useMaterial3: true)` will tint elevated surfaces; Sushi does not. Set `surfaceTintColor: Colors.transparent` on anything Material you keep.
- Port the **light/dark asymmetry** faithfully: hairline borders in light, luminance steps in dark.
- Encode the three tiers as named tokens (`elevationFlat`, `elevationRaised`, `elevationFloating`) even though Sushi does not — a two-value system with no names is hard to use consistently.

### Be aware

Compose's `Modifier.shadow` and Flutter's `BoxShadow` do not produce the same result for the same number. Compose derives ambient + spot shadows from an elevation in dp; Flutter takes an explicit blur/offset/colour. **3 dp of Compose elevation is not `blurRadius: 3`.** Calibrate visually against a reference screenshot rather than transcribing the number.

### Do not

- Do not invent a 0/1/2/3/4/6/8/12/16/24 elevation ramp. Sushi has two values, and its hierarchy comes from elsewhere. Adding a ramp will make a port look like Material, not like Sushi.
- Do not add shadows to cards by default.
