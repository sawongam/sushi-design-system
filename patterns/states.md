# State Model — Sushi Design System

> Evidence labels: `SOURCE` · `DOCUMENTED` · `INFERRED` · `RECOMMENDED`
>
> **Sushi has no unified state model.** There is no `InteractionState` type, no shared state-token layer, no `MaterialStateProperty` analogue. Each component resolves its own states from its own colour group. This document reconstructs the model from the implementation so a port can build the abstraction Sushi lacks.

---

## 1. Which states actually exist `SOURCE`

| State | Supported? | Where |
|---|---|---|
| **default** | universally | every component |
| **pressed** | Button, Tag, Stepper (via colour config), Switch thumb, RatingBar (scale) | `*Pressed` colour tokens; a local `isTapped` from `pointerInput` |
| **disabled** | Button, CheckBox, RadioButton, Switch, TextField, OTP, Stepper | `*Disabled` colour tokens + `clickable(enabled = false)` |
| **focused** | **TextField and OTP only** | `collectIsFocusedAsState()` |
| **selected** | RadioButton (`selected`), CheckBox (`checked`), Switch (`isChecked`), Indicator (active dot), Pager (current page) | per-component |
| **checked / unchecked** | CheckBox, Switch | `Boolean` |
| **error** | **TextField and OTP only** | `isError` |
| **loading** | **only as a composition** | `Modifier.shimmer(enabled)`, or `SushiLoader` inside a `content` slot |
| **expanded / collapsed** | DropDown (`expanded`), Text (read-more), BottomSheet (sheet state) | per-component |
| **hover** | **nowhere** | — |
| **success** | **as a colour role only** — no component has a success state | `text.success`, `surface.success`, `border.success` |
| **warning** | as a colour role only | `text.warning`, … |
| **indeterminate** | **nowhere** | no tri-state checkbox, no determinate progress |
| **empty** | **nowhere** | no empty-state component |
| **skeleton / placeholder** | yes, as a modifier | `Modifier.shimmer` |

Three observations that matter for a port:

1. **`hover` does not exist anywhere in Sushi**, despite the library targeting desktop and web. A port on those platforms must add it.
2. **`focused` is confined to text inputs.** Because `SushiTheme` installs `LocalIndication = noIndication()`, keyboard focus is invisible on buttons, tags and icons. See [../foundations/accessibility.md §6](../foundations/accessibility.md).
3. **`loading`, `success`, `warning`, `empty` and `indeterminate` are colour vocabulary without component support.** They are things a *product* expresses by composition, not states a *component* enters.

---

## 2. How state is represented `SOURCE`

Three mechanisms, and they are deliberately different:

### 2.1 State as a props field — the caller owns it

```kotlin
SushiButtonProps(enabled = false)
SushiCheckBoxProps(checked = true)
SushiTextFieldProps(isError = true)
SushiStepperProps(count = 3, stepperEnabledState = false)
```

Every "logical" state is **controlled** — the component never owns it. There is no `rememberCheckboxState()` anywhere in Sushi. `INFERRED` — again a consequence of the server-driven architecture: state comes from the payload.

### 2.2 State as local interaction state — the component owns it

```kotlin
val isTapped = remember(props) { mutableStateOf(false) }
Modifier.pointerInput(isTapped) {
    while (true) awaitPointerEventScope {
        awaitFirstDown(false); isTapped.value = true
        waitForUpOrCancellation(); isTapped.value = false
    }
}
```

Press is **never** a props field. It is transient and belongs to the component. Note this loop is separate from the `InteractionSource` that drives the ripple — Sushi runs two independent feedback channels.

### 2.3 State as an external state holder — for complex components

`SushiOTPState`, `SushiSnackbarHostState`, `CalendarState`, `PagerState`. These own multi-field, coordinated state and are created with `remember`/`rememberSaveable` by the caller.

---

## 3. What each state changes `SOURCE`

| State | Colour | Opacity | Border | Elevation | Icon | Typography | Motion | Content |
|---|---|---|---|---|---|---|---|---|
| **default** | base tokens | — | base | base | base | base | — | — |
| **pressed** | `*Pressed` tokens | — | `*BorderPressed` | switch thumb 1→6 dp | inherits label colour | — | **none** (instant swap) + optional 0.95 scale | — |
| **disabled** | `*Disabled` tokens | **never** | `*BorderDisabled` | — | `*IconDisabled` | — | — | Stepper may show `disabledMessage` |
| **focused** | `border.inverse`, `text.primary` | — | indicator swaps | — | focused icon colour | — | — | prefix/suffix adornments appear |
| **selected** | brand fill or tint | — | `border.selection` | — | — | — | scroll-linked (indicator) | — |
| **error** | `border.error`, `text.error` (**Orange**) | — | `border.error` | — | — | — | (shake available, unused) | support text |
| **loading** | `surface.shimmer` base + `surface.primary` sweep | cross-fade alpha | — | — | — | — | 1000 ms loop | replaced by skeleton |
| **expanded** | — | — | — | — | — | — | 600 ms (flipper) / none (text) | more content |

### The single most important rule `SOURCE`

**Sushi never uses opacity to express disabled.** Not once. Disabled is always a *different colour token*:

| Component | Disabled treatment |
|---|---|
| Button Solid | background → `Grey400`/`Slate600`; label stays **White** |
| Button Outline / Text | label → `Grey400`; border → `Grey400` |
| CheckBox / RadioButton | control → `grey.v500` |
| Switch | thumb → `grey.v400`; track → `grey.v200` |
| TextField | container **and** indicator → `surface.disabled`; text → `text.disabled` |
| Stepper | text `grey.v500`, icons `grey.v400`, border `grey.v300`, fill `grey.v100` |

`INFERRED` — an explicit token is better than `alpha = 0.38f` because it survives being placed on a coloured background, and because it can differ per slot (the Solid button keeps a white label precisely so it stays legible on the grey fill).

`RECOMMENDED` — **do not substitute `Opacity(0.38)` in a port.** It is the single easiest way to make a port stop looking like Sushi.

---

## 4. Pressed, in detail `SOURCE`

```
light mode:   theme.v500  →  theme.v600     (darker)
dark mode:    theme.v500  →  theme.v200     (lighter)
```

Direction reverses with the scheme. On a dark ground, going darker would make the button disappear.

Timing: **zero.** The colour swaps on `awaitFirstDown` and reverts on `waitForUpOrCancellation`. No tween.

Ripple: **off globally** (`noIndication()`), re-enabled only on Solid buttons, Outline buttons and clickable Tags — surfaces that visually contain the touch. Text buttons and icons get colour feedback instead.

Optional scale: `Modifier.scaleOnPress()` → **0.95** with the shared critically-damped spring. Not applied by default anywhere.

---

## 5. Focused, in detail `SOURCE`

Only `SushiTextField` and `SushiOTPTextField` have a focus state.

| | Unfocused | Focused |
|---|---|---|
| Indicator | `border.moderate` | **`border.inverse`** |
| Label | `text.quaternary` | `text.primary` |
| Placeholder | `text.quaternary` | `text.tertiary` |
| Adornments | prefix/suffix hidden | prefix/suffix shown |

`border.inverse` is near-black in light mode and near-white in dark. `INFERRED` — focus is a **neutral, maximum-contrast** signal, deliberately distinct from selection (brand) and error (orange), and it needs no contrast verification in either scheme. This is a good decision; keep it, and reuse the same token for the focus ring a port must add elsewhere.

Resolution precedence in every colour resolver: **error > focused > disabled > unfocused**.

---

## 6. Error, and the absence of success `SOURCE`

Error exists as a real state on exactly two components (`isError` on TextField and OTP). Everywhere else it is a *colour vocabulary*:

```
text.error / icon.error / surface.error / border.error   →  Orange (not Red)
```

**Error is orange because red is the brand.** If error were red, every primary button would read as a warning. See [../foundations/colors.md §5.1](../foundations/colors.md).

**There is no success state on any component.** `text.success`, `surface.success` and `border.success` exist, but nothing enters a "success" state. Success is expressed by composition: a `SushiSnackbar`, a green `SushiTag`, a `SushiAnimation`.

`Modifier.shake` + `ShakeConfig` exist for error attention but are **not wired into any component**. `INFERRED` — the intended error motion is a shake, not a colour flash.

---

## 7. Loading `SOURCE`

Sushi's loading model has three tiers and no determinate option:

| Tier | Mechanism | Use |
|---|---|---|
| **Skeleton** | `Modifier.shimmer(enabled)` applied to **the real layout** | lists, cards, content — the default |
| **Spinner** | `SushiLoader` | blocking or inline load |
| **Inline in a control** | `SushiButton(content = { SushiLoader(...) })` | a submitting button |

**There is no determinate progress anywhere in Sushi** — no progress bar, no percentage spinner, no progress value on any component.

The skeleton tier is the interesting one: because the shimmer is a *modifier on the real layout*, the skeleton is guaranteed to match the content's shape. There is no separately-maintained skeleton widget to drift.

The cross-fade ordering (`enableTransition`) matters:
- fade **in**: real content drawn underneath at `1 - alpha`
- fade **out**: alpha animates to 0, and **only then** the progress animation is cancelled

Cancel first and the skeleton snaps away.

---

## 8. Selected `SOURCE`

| Component | Selected treatment |
|---|---|
| `SushiRadioButton` | inner dot; `selectable(selected = …)` semantics |
| `SushiCheckBox` | filled box + white checkmark; `base.theme.v600` |
| `SushiSwitch` | thumb travels; `base.theme.v500` thumb / `v300` track |
| `SushiTag` (as a filter chip) | **the caller swaps `type` and `color`** — the tag has no selected state |
| `SushiIndicator` | active dot scales / widens / recolours, scroll-linked |
| Row/list selection | `surface.selection` / `surface.backgroundSelection` (`theme.v050`) + `border.selection` (`theme.v500`) |

`surface.selection` and `border.selection` exist as tokens but **no component uses them** — they are for caller-built selectable rows.

`RECOMMENDED` — a filter chip is the most common commerce control after the stepper, and Sushi has none. Build one:

```
unselected:  SushiTagType.CapsuleOutline, color = Transparent,
             border = border.moderate,  text = text.primary
selected:    SushiTagType.Capsule,       color = surface.selection (theme.v050),
             border = border.selection (theme.v500), text = text.brand
```

---

## 9. The state model a port should build `RECOMMENDED`

Sushi's per-component resolution is repetitive and inconsistent (OTP borrows `text.*` for its outline; Stepper has a whole parallel `ColorConfig` class). A port should introduce the abstraction Sushi lacks — **without** changing the resolved values.

```dart
enum SushiInteractionState { normal, pressed, hovered, focused, disabled, selected, error }

/// One resolver per slot, per component. Values come straight from colors.json.
@immutable
class SushiStateColors {
  final Color normal, pressed, disabled;
  final Color? hovered, focused, selected, error;

  Color resolve(Set<SushiInteractionState> states) {
    // precedence mirrors Sushi's resolvers: error > disabled > pressed > focused > hovered > selected > normal
    if (states.contains(SushiInteractionState.error)    && error    != null) return error!;
    if (states.contains(SushiInteractionState.disabled))                     return disabled;
    if (states.contains(SushiInteractionState.pressed))                      return pressed;
    if (states.contains(SushiInteractionState.focused)  && focused  != null) return focused!;
    if (states.contains(SushiInteractionState.hovered)  && hovered  != null) return hovered!;
    if (states.contains(SushiInteractionState.selected) && selected != null) return selected!;
    return normal;
  }
}
```

Rules for the resolver:

1. **Never interpolate.** Sushi's press states are discrete token swaps. Resolve, do not animate.
2. **Never derive disabled from opacity.** Always a distinct token.
3. **Keep the precedence order** — error beats disabled beats pressed.
4. **Add `hovered`** — Sushi has none, and desktop/web need it. Derive it as the pressed token at reduced intensity, or add explicit tokens.
5. **Add a visible `focused` ring** using `border.inverse` at 2 dp.
6. Do **not** use Flutter's `WidgetStateProperty` for colour. It encourages interpolation and hides the precedence rules.

---

## 10. Quick reference

| I want to express… | Sushi's answer |
|---|---|
| disabled | a `*Disabled` colour token — **never opacity** |
| pressed | a `*Pressed` colour token, instant, + optional 0.95 scale |
| hover | **nothing — you must add it** |
| focus (input) | `border.inverse` indicator |
| focus (anything else) | **nothing — you must add it** |
| selected item | `surface.selection` + `border.selection` (theme v050 / v500) |
| loading content | `Modifier.shimmer` on the real layout |
| loading action | `SushiLoader` in the button's `content` slot |
| determinate progress | **nothing — you must add it** |
| error on an input | `isError` → `border.error` + `text.error` (orange) |
| error elsewhere | orange tokens + optionally `Modifier.shake` |
| success | a snackbar, a green tag, or a Lottie — no component state |
| empty | `SushiAnimation` + `SushiText` + `SushiButton` |
| indeterminate checkbox | **nothing — you must add it** |
