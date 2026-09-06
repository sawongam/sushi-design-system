# Inputs — SushiTextField, SushiOTPTextField, Calendar

> [← Component matrix](component-matrix.md) · Evidence: `SOURCE` unless noted.

---

# SushiTextField

## Overview

| | |
|---|---|
| **Name** | `SushiTextField` |
| **Category** | Input |
| **Layer** | Atom |
| **Purpose** | Single- or multi-line text entry with label, support text, icons and an error state. |
| **Source** | `atoms/textfield/` — `SushiTextField.kt`, `SushiTextFieldProps.kt`, `SushiTextFieldDefaults.kt`, `SushiTextFieldColors.kt` |
| **Typical use** | Search, address forms, promo-code entry, delivery instructions, profile fields |
| **Anti-use** | Fixed-length codes (use `SushiOTPTextField`) · choosing from a list (use `SushiDropDown`) |
| **Related** | `SushiIcon`, `SushiText`, `SushiDefaultIconSet` |
| **Underlying** | Material 3 `OutlinedTextField` |

## Anatomy

```
  label (floating)
┌─────────────────────────────────────────────────────────┐
│ [leading] [prefix] input text / placeholder [suffix] [⊗] [trailing] │
└─────────────────────────────────────────────────────────┘
  supportText / error text
```

**Two tiers of adornment** — this is the design decision worth noticing:

| Slot | Visibility |
|---|---|
| `leadingIcon`, `trailingIcon` | **always visible** |
| `prefixIcon`, `suffixIcon`, `prefixText`, `suffixText` | visible **only when focused or non-empty** |
| reset button (`⊗`) | automatic — when text is non-empty, `showResetButton != false` and `!readOnly` |

`INFERRED` — the always-visible tier is for *identity* ("this is a search field", "this is a price field"); the conditional tier is for *context that only matters once you are typing* ("₹", "@gmail.com"). Replicate the split.

## Variants

**Outlined only.** `SushiTextFieldDefaults.outlinedColors()` is the sole colour factory. There is no filled or underlined text field (unlike `SushiOTPTextField`, which has all three).

## Sizes

None. Height follows `minLines` / `maxLines` / `singleLine`.

## States

| State | Indicator | Container | Label | Placeholder |
|---|---|---|---|---|
| unfocused | `border.moderate` | `surface.primary` | `text.quaternary` | `text.quaternary` |
| **focused** | **`border.inverse`** | `surface.primary` | `text.primary` | `text.tertiary` |
| disabled | `surface.disabled` | `surface.disabled` | `text.disabled` | `text.disabled` |
| **error** | `border.error` (Orange) | `surface.primary` | `text.error` | `text.tertiary` |
| readOnly | as unfocused; no reset button | | | |

Precedence in every resolver: **error > focused > disabled > unfocused**.

`INFERRED` — **focus is signalled by `border.inverse`, a near-black stroke, not by the brand colour.** That is a strong, deliberate choice: focus stays a neutral high-contrast signal, distinct from selection (brand) and error (orange), and it needs no contrast check in either scheme. Keep it.

## Visual tokens

| Slot | Token |
|---|---|
| Shape | `RoundedCornerShape(12.dp)` |
| Input text | `regular300` (14 sp) |
| Label | `regular100` (12 sp) |
| Support / error text | `regular100` (12 sp) |
| Colours | `SushiTextFieldColors` — **42 explicit slots**: text / container / cursor / indicator / leading / trailing / label / placeholder / support / prefix / suffix × unfocused / focused / disabled / error |
| Text selection | `TextSelectionColors(handle = theme.v500, background = theme.v200)` — set globally by `SushiTheme` |

## Behavioural rules

1. **Reset button uses the remappable icon slot.** `SushiTheme.defaultIconSet.clearField` (default `IconCrossCircleFill`) — so swapping the icon font does not break it.
2. `visualTransformation` supports password masking and formatting.
3. `keyboardOptions` / `keyboardActions` pass through to Material.
4. `SushiTextFieldProps.selection` (a `TextFieldValue`) enables full cursor/selection control when supplied.

## Accessibility

Inherits Material 3 text-field semantics: label association, IME, keyboard editing.

**Gap:** the error message renders as `supportingText` with **no `liveRegion` and no error semantics**. A screen-reader user hears the text only if they navigate to it.

`RECOMMENDED` — wrap the error text in `Semantics(liveRegion: true)`.

## Composition

- **Search bar** = `SushiTextField(leadingIcon = search)` + optionally a `SushiViewFlipper` as a rotating placeholder.
- **Promo code** = `SushiTextField` + a trailing Text button.
- **Form** = a `Column` of fields with `spacing.base` between them.

## Flutter translation

```
OutlinedTextField ─────────▶ TextField(decoration: InputDecoration(...))
SushiTextFieldColors ──────▶ an immutable token class; resolve by state yourself.
                             Flutter's InputDecoration takes only a handful of
                             per-state colours, so resolve in build() rather than
                             relying on MaterialStateProperty.
two-tier adornments ───────▶ FocusNode + TextEditingController listeners driving
                             the conditional slots
reset button ──────────────▶ suffixIcon, gated on controller.text.isNotEmpty
error ─────────────────────▶ errorText + Semantics(liveRegion: true)  ← an improvement
focus colour ──────────────▶ keep border.inverse, not the brand colour
```

---

# SushiOTPTextField

## Overview

| | |
|---|---|
| **Name** | `SushiOTPTextField` |
| **Category** | Input |
| **Layer** | Component |
| **Purpose** | Fixed-length code entry rendered as discrete cells. |
| **Source** | `components/otptextfield/` — `SushiOTPTextField.kt`, `SushiOTPTextFieldDefaults.kt`, `SushiOTPTextFieldType.kt`, `SushiOTPTextFieldColors.kt`, `SushiOTPState.kt` |
| **Typical use** | Login OTP, order-verification code, delivery PIN |
| **Related** | `SushiTextField` |

## Anatomy

```
┌────┐ ┌────┐ ┌────┐ ┌────┐ ┌────┐ ┌────┐
│ 4  │ │ 2  │ │ 9  │ │ ▌  │ │    │ │    │
└────┘ └────┘ └────┘ └────┘ └────┘ └────┘
 48×48   gap 8       ↑ active cell + cursor
```

## Variants

| Type | Container | Outline |
|---|---|---|
| **Outlined** | transparent | full 2 dp border |
| **Filled** | `surface.primary` | transparent |
| **Underlined** | see `underlinedColors()` | bottom line only |

## Sizes

Cell **48 × 48 dp**, gap **8 dp**, default length **6**, radius **8 dp**, outline **2 dp** (same when focused and unfocused).

## States

| State | Outlined text | Outlined outline |
|---|---|---|
| unfocused | `text.secondary` | `text.secondary` |
| focused (active cell) | `text.primary` | `text.primary` |
| disabled | `text.disabled` | `text.disabled` |
| error | `text.error` | `text.error` |

Note: the OTP field borrows **`text.*`** tokens for its outline rather than `border.*`. An inconsistency; prefer `border.*` in a port.

## Behavioural rules

`SushiOTPState` owns the value and the active index, and drives focus:
- typing a digit → `focusManager.moveFocus(FocusDirection.Next)`
- deleting → `moveFocus(FocusDirection.Previous)`

## Accessibility

**A bright spot.** Each cell sets:

```kotlin
contentDescription = "OTP Digit ${position + 1} of ${state.length}"
```

One of only two places in the entire library where a component generates its own accessibility label.

**Gap:** no error announcement — the error state is colour-only.

## Flutter translation

Use **one hidden `TextField` driving N painted cells** — the same trick Sushi uses. N real `TextField`s break paste, SMS autofill and screen-reader flow.

```dart
TextField(
  autofillHints: const [AutofillHints.oneTimeCode],   // an improvement over Sushi
  keyboardType: TextInputType.number,
  showCursor: false, style: TextStyle(color: Colors.transparent),
)
// ... stacked under a Row of painted cells
```

---

# Calendar (undocumented)

## Overview

| | |
|---|---|
| **Name** | `HorizontalCalendar`, `VerticalCalendar`, `WeekCalendar`, `HeatMapCalendar`, `YearCalendar` |
| **Category** | Input |
| **Maturity** | **Undocumented** — absent from the mkdocs nav, the blog and the sample app |
| **Source** | `components/calender/` (note the spelling) — 30+ files including `core/`, `data/`, `weekcalendar/`, `heatmapcalendar/`, `yearcalendar/` |

## Anatomy — entirely slot-based

```kotlin
HorizontalCalendar(
    state, modifier, calendarScrollPaged, userScrollEnabled, ...,
    dayContent:      @Composable BoxScope.(CalendarDay) -> Unit,          // required
    monthHeader:     (@Composable ColumnScope.(CalendarMonth) -> Unit)?,
    monthBody:       (@Composable ColumnScope.(CalendarMonth, content) -> Unit)?,
    monthFooter:     (@Composable ColumnScope.(CalendarMonth) -> Unit)?,
    monthContainer:  (@Composable LazyItemScope.(CalendarMonth, container) -> Unit)?
)
```

## Visual tokens

**None.** The calendar contributes **zero** colour, typography or spacing tokens. Every visual is supplied by the caller through slots.

## Behavioural notes

- `DayPosition`: `MonthDate` / `InDate` / `OutDate`; `OutDateStyle` controls trailing-day padding.
- `ContentHeightMode`: `Wrap` / `Fill`.
- Fling snaps to `SnapPosition.Start`, not centre — so the first visible month aligns to the leading/top edge rather than centring.

## Provenance `INFERRED`

The API shape (`dayContent` / `monthHeader` / `OutDateStyle` / `DayPosition` / `CalendarState`) closely matches the open-source **`kizitonwose/Calendar`** library. Treat this package as **vendored third-party code**, not as a Sushi design decision.

## Flutter translation

**Do not port this.** It carries no Sushi design language. Use `table_calendar` or a similar Flutter package and style it with Sushi tokens.
