# Accessibility — Sushi Design System

> Evidence labels: `SOURCE` · `DOCUMENTED` · `INFERRED` · `RECOMMENDED`
>
> **This document is an audit, not a set of guidelines.** It records exactly what the implementation does. Where Sushi falls short, the gap is stated plainly and a `RECOMMENDED` fix is given for a port. Only claims backed by source are marked `SOURCE`.

---

## 1. The headline finding `SOURCE`

The documentation claims:

> *"Accessibility features are built into every component… Components follow WCAG guidelines and support TalkBack on Android."* — `mkdocs-website/docs/introduction.md`

**The implementation does not support that claim.** A complete grep of `commonMain` for `semantics`, `Role.`, `contentDescription`, `toggleable`, `selectable`, `liveRegion`, `stateDescription` and `selectableGroup` returns accessibility work in exactly **seven** places across a 31-component library:

| Component | What it does |
|---|---|
| `SushiButton` (all variants) | `semantics { role = Role.Button }` |
| `SushiCheckBox` | `clickable(role = Role.Checkbox)` on the whole row |
| `SushiRadioButton` | `selectable(selected = …, role = Role.RadioButton)` on the whole row |
| `SushiSwitch` | `clickable(role = Role.Checkbox)` on the whole row |
| `SushiOTPTextField` | per-cell `contentDescription = "OTP Digit N of M"` |
| `SushiRatingBar` | per-star `contentDescription = ratingDescription(i + 1f)` |
| `SushiImage` / `SushiAnimation` | pass a caller-supplied `contentDescription` through |

Everything else — tags, tooltips, snackbars, dropdowns, steppers, loaders, shimmers, indicators, dividers, cards, icons — has **no semantics at all**.

`DOCUMENTED` vs `SOURCE` conflict: **prefer the implementation.** Do not carry the documentation's claim into a port's own docs.

---

## 2. Roles `SOURCE`

| Component | Role announced | Correct? |
|---|---|---|
| `SushiButton` Solid / Outline (`ButtonImpl`) | `Role.Button` | yes |
| `SushiButton` Text / Underline (`SushiTextButton`) | `Role.Button` | yes |
| `SushiCheckBox` | `Role.Checkbox` | yes |
| `SushiRadioButton` | `Role.RadioButton` | yes |
| `SushiSwitch` | **`Role.Checkbox`** | **no — should be `Role.Switch`** |
| `SushiTag` (clickable) | none | no |
| `SushiIcon` (clickable) | none (`atomClickable` defaults `role = null`) | no |
| `SushiStepper` +/− | none | no |
| `SushiDropDown` items | none | no |
| Everything else | none | — |

### The switch role bug `SOURCE`

`SwitchImpl` — the forked Material switch — correctly uses `Role.Switch` when it owns the toggle callback:

```kotlin
// SwitchImpl.kt
Modifier.toggleable(value = checked, role = Role.Switch, …)
```

But `SushiSwitch` passes `onCheckedChange = null` into `SwitchImpl` (so that branch is never taken) and wires the interaction on the outer `Row` instead:

```kotlin
// SushiSwitch.kt
.clickable(…, role = Role.Checkbox, onClick = { onCheckedChange.invoke(!isChecked) })
```

Net result: a screen reader announces a **checkbox**. Do not replicate.

---

## 3. State announcement — the biggest gap `SOURCE`

Compose distinguishes `clickable` (an action, no state) from `toggleable`/`selectable` (an action **plus** an announced state).

| Component | Modifier used | State announced? |
|---|---|---|
| `SushiRadioButton` | `selectable(selected = isSelected, …)` | **yes** |
| `SushiCheckBox` | `clickable(…)` | **no** |
| `SushiSwitch` | `clickable(…)` | **no** |

The inner Material controls all receive `onCheckedChange = null` / `onClick = null`, which by Compose convention means "the parent owns the interaction and the semantics." The radio button's parent honours that contract; the checkbox's and switch's do not.

**Practical effect:** with TalkBack or VoiceOver, a Sushi checkbox reads as *"Vegetarian only, checkbox"* — never *"checked"* or *"not checked"*. The user cannot tell the state.

`RECOMMENDED` — in a port, wrap with the state-carrying primitive:

```dart
Semantics(
  checked: isChecked,          // NOT just button: true
  onTap: () => onChanged(!isChecked),
  child: …,
)
// and for a switch:
Semantics(toggled: isChecked, …)
```

---

## 4. Labels `SOURCE`

### What exists

| Mechanism | Where |
|---|---|
| `SushiImageProps.contentDescription` | passed to Compose `Image` |
| `SushiAnimationProps.contentDescription` | passed through |
| `SushiRatingBarProps.ratingDescription: ((Float) -> String)?` | invoked per star |
| `SushiOTPTextField` | generates `"OTP Digit N of M"` internally |
| `Modifier.contentDescription(String)` | Sushi's own `SemanticsPropertyKey`, in `accessibility/AccessibilityModifier.kt` |

`SushiRatingBar` and `SushiOTPTextField` are the **only two components that generate their own labels.**

### `Modifier.contentDescription` is not what it looks like `SOURCE`

```kotlin
val ContentDescription = SemanticsPropertyKey<String>("ContentDescription")
var SemanticsPropertyReceiver.contentDescription by ContentDescription
fun Modifier.contentDescription(s: String) = semantics { this.contentDescription = s }
```

This defines a **custom, Sushi-owned semantics key** — it is *not* Compose's `SemanticsProperties.ContentDescription`. Assistive technology **will not read it.** The KDoc gives the game away:

> *"If your composable works with E2E or UI tests, you can use this property to set a unique identifier for the composable."*

It is a **test hook**, despite living in a package called `accessibility` and being named `contentDescription`. There is a matching `Modifier.getContentDescription()` reader for tests. `RECOMMENDED` — rename it in a port (`testIdentifier`) and provide a *separate*, real semantic-label API.

### What is missing

- No `onClickLabel` is plumbed through any `Props` object. `atomClickable` accepts one, but no component exposes it.
- `SushiIcon` takes no label at all. A standalone icon button is unlabelled.
- `SushiTag`, `SushiStepper` and `SushiDropDown` items take no label.
- **No `liveRegion` anywhere.** `SushiSnackbar` messages are not announced. This is the most impactful single gap: a snackbar is *by definition* a message the user needs to hear.

---

## 5. Touch targets `SOURCE`

Sushi **actively disables** Material's minimum interactive size:

```kotlin
CompositionLocalProvider(LocalMinimumInteractiveComponentSize provides 0.dp) { … }
```

Present in `ButtonImpl` and `SushiCheckBox`.

| Element | Effective size | vs 48 dp |
|---|---|---|
| Button Large | 48 dp | ok |
| Button Medium | 32 dp | **fail** |
| Button Small | 25 dp | **fail** |
| Stepper Large | 48 dp | ok |
| Stepper Normal | 40 dp | **fail** |
| Stepper Small | 26 dp | **fail** |
| Checkbox Default | ~18.9 dp drawn (row is taller) | **fail** for the box alone |
| Checkbox Mini | ~15.75 dp drawn | **fail** |
| Switch | 34 × 20 dp | **fail** |
| Clickable `SushiIcon` at `Size100` | ~12 dp | **fail** |

**Two mitigations exist in the implementation:**

1. **Checkbox, radio and switch make the entire row clickable** — control *plus* label *plus* sub-text. In a list-row context that is a large target even though the box itself is tiny. This is a genuinely good pattern; port it.
2. Buttons have vertical padding (6–8 dp) inside the min-height, so the visual and the target coincide.

`INFERRED` — the rationale is density. Sushi renders restaurant listings, dish rows and filter strips where a 48 dp floor on every chip and stepper would break the layout. Sushi's position is that hit-area expansion is the **caller's** responsibility.

`RECOMMENDED` — **a port must make this explicit rather than inheriting it silently.** Options, in order of preference:
1. Expand the *gesture* area without changing the *visual* — put the visual in a `SizedBox` inside a larger `GestureDetector`/`InkWell`.
2. Ship a `SushiTouchTarget` wrapper and require it around small interactive primitives.
3. At minimum, document per component that the caller must expand the target.

Silently shipping a 25 dp button is an accessibility regression.

---

## 6. Focus and keyboard `SOURCE`

**Sushi implements almost no focus management.** The exceptions are the two input components:

| Component | Focus work |
|---|---|
| `SushiOTPTextField` | Owns a `FocusRequester`; `SushiOTPState` calls `focusManager.moveFocus(Next)` on digit entry and `moveFocus(Previous)` on delete. Per-cell focus colour via `collectIsFocusedAsState()`. |
| `SushiTextField` | Reads `collectIsFocusedAsState()` to drive the focused colour set and the two-tier prefix/suffix visibility. |

Everywhere else there is **no `focusable()` call, no focus-order declaration, no focus restoration on dialog dismissal, and no visible focus indicator.**

What is inherited from Compose:

| | |
|---|---|
| `clickable` / `selectable` / `toggleable` | make an element focusable and Enter/Space-activatable |
| `OutlinedTextField` (inside `SushiTextField`) | full keyboard text editing, `KeyboardOptions`, `KeyboardActions` |
| `Dialog` (inside `SushiAlertDialog`) | focus trapping and back-dismiss |
| `ModalBottomSheet` | focus trapping |
| Pagers | keyboard scroll |

**Visible focus:** `SushiTheme` sets `LocalIndication = noIndication()` globally. Because Compose's default indication is also what draws hover/focus affordances for many components, **a keyboard user gets no visible focus ring on most Sushi surfaces.** Solid/outline buttons and tags re-enable `ripple()`, which restores some of it; text buttons, icons and tags-without-onClick get nothing.

This matters more than it looks: Sushi is a **Compose Multiplatform** library targeting desktop and web, where keyboard navigation is the primary input method.

`RECOMMENDED` — a port should:
- Define a **focus-ring token** (`border.inverse` at 2 dp is the natural choice — Sushi already uses it for text-field focus, see §7).
- Apply it via `Focus`/`FocusableActionDetector` on every interactive primitive.
- Set explicit focus order in dialogs and bottom sheets, and restore focus on dismiss.

---

## 7. What Sushi does well `SOURCE`

Not everything is a gap. Four things are genuinely strong and must survive a port.

### 7.1 Icons scale with text
`SushiIcon` applies `SushiTheme.fontSizeMultiplier` **unconditionally**. Because icons are font glyphs, they grow with the user's text-size preference. Most icon systems — including Flutter's `Icon` — do not do this. See [iconography.md §9](iconography.md).

### 7.2 An app-level font-size multiplier
```kotlin
SushiTheme(fontSizeMultiplier = { it * 1.15f }) { … }
```
Layered *on top of* the platform's own scaling, so an app can offer its own text-size control. `SushiTextProps.disableLinearFontScaling` opts a specific string out (for a fixed-width numeric badge, say).

### 7.3 Relative line height
Every one of the 60 type tokens uses `lineHeight = 1.2.em`, not a fixed sp. Text blocks therefore grow correctly at large accessibility text sizes instead of clipping. See [typography.md §4](typography.md).

### 7.4 A neutral, high-contrast focus colour for text fields
`SushiTextField` uses `border.inverse` for the focused indicator — near-black in light mode, near-white in dark. Not the brand colour. It is guaranteed high-contrast in both schemes and stays distinct from selection (brand) and error (orange).

---

## 8. Contrast `INFERRED`

No contrast tooling, assertions or tests exist in the repository. Ratios computed for this knowledge base (full table in [colors.md §9](colors.md)):

| Token on white | Ratio | Body text (4.5:1) |
|---|---|---|
| `text.primary` `#293142` | 13.03 | pass |
| `text.secondary` `#596378` | 6.03 | pass |
| `text.tertiary` `#767C8F` | 4.16 | **fail** |
| `text.quaternary` `#9197A6` | 2.92 | **fail** |
| `text.disabled` `#AFB4C0` | 2.08 | **fail** |
| `text.success` `Green500` | 3.66 | **fail** |
| `text.warning` `Yellow500` | 2.25 | **fail** |
| White on `Red500` (Solid button) | 3.53 | **fail** (passes AA-large only) |

Conclusions:
- **`text.tertiary` and below are not body-text colours.** Treat them as large-text / non-essential metadata.
- **`text.warning` must never be text on a light surface.** It is a fill colour.
- **The default Solid button barely clears AA-large.** Its labels are 13–16 sp, so only the Large size (16 sp) is compliant.

`RECOMMENDED` — add a contrast unit test over the semantic colour map in a port. It is cheap and it is the kind of regression that ships silently.

---

## 9. Motion and reduced motion `SOURCE`

No reduced-motion handling exists. `SushiLoader`, `SushiShimmer` and `SushiViewFlipper` animate infinitely and unconditionally. `SushiViewFlipper` auto-advances content every 3000 ms with **no pause affordance** — a WCAG 2.2.2 (Pause, Stop, Hide) failure for anyone who reads slowly.

`RECOMMENDED` — gate on `MediaQuery.disableAnimationsOf(context)`; pause auto-advancing content on accessibility focus. See [motion.md §8](motion.md).

---

## 10. Screen-reader behaviour, component by component `SOURCE`

| Component | What a screen reader gets today |
|---|---|
| `SushiText` | the text (Compose `Text` semantics) |
| `SushiText` read-more affordance | tappable, **unlabelled** |
| `SushiIcon` | nothing, or the raw private-use codepoint |
| `SushiButton` | label text + "button". No disabled announcement beyond `clickable(enabled = false)` |
| `SushiTag` | the label text only; no role even when clickable |
| `SushiCheckBox` | label + "checkbox", **no state** |
| `SushiRadioButton` | label + "radio button" + **state** ✓ |
| `SushiSwitch` | label + **"checkbox"**, no state |
| `SushiTextField` | full Material text-field semantics; error text is read as supporting text but **not announced as an error** |
| `SushiOTPTextField` | "OTP Digit N of M" per cell ✓ |
| `SushiStepper` | nothing — no role, no value, no increase/decrease action |
| `SushiRatingBar` | per-star description if `ratingDescription` is supplied ✓, else nothing |
| `SushiSnackbar` | **nothing — not announced** |
| `SushiTooltip` | nothing |
| `SushiDropDown` | item text; no menu/menuitem role |
| `SushiIndicator` | nothing — page position not conveyed |
| `SushiLoader` / `SushiShimmer` | nothing — loading state not conveyed |
| `SushiAlertDialog` | Compose `Dialog` focus trapping; no title/description wiring |
| `SushiBottomSheet` | Material 3 sheet semantics |
| `SushiCard` / `SushiDivider` | nothing (correct for a divider) |

---

## 11. Priority fix list for a port `RECOMMENDED`

Ordered by user impact:

| # | Fix | Why |
|---|---|---|
| 1 | **Announce snackbar messages** (`liveRegion` + `SemanticsService.announce`) | A message no one hears is not a message. |
| 2 | **Announce checkbox and switch state** (`Semantics(checked:)` / `(toggled:)`) | The user currently cannot tell whether a filter is on. |
| 3 | **Fix the switch role** to `Role.Switch` / `toggled:` | Wrong role, trivially fixed. |
| 4 | **Guarantee 48 dp touch targets** without changing the visuals | Affects every small button, chip and stepper. |
| 5 | **Add semantics to `SushiStepper`** (`value`, `increasedValue`, `decreasedValue`, `onIncrease`, `onDecrease`) | The core commerce control is invisible to assistive tech. |
| 6 | **Require a `semanticLabel` on standalone/clickable icons** | Unlabelled icon buttons are the classic a11y failure. |
| 7 | **Announce text-field errors** (`liveRegion` on the error text) | |
| 8 | **Add a visible focus ring** (`border.inverse`, 2 dp) | Sushi targets desktop and web, where keyboard is primary. |
| 9 | **Add reduced-motion support** | |
| 10 | **Announce loading state** on loader and shimmer | |
| 11 | **Rename `Modifier.contentDescription`** to something honest, and add a real label API | It looks like accessibility and is not. |
| 12 | **Add contrast tests**; treat `text.tertiary` and below as non-body colours | |

None of these conflict with Sushi's design language. They are additions, not changes — the density-first decisions (§5) can be preserved while still guaranteeing a target size, because the target and the visual are separable.
