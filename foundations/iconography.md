# Iconography — Sushi Design System

> Machine-readable catalogue: [`../data/icons.json`](../data/icons.json) — all **1,179** icons with names, codepoints and inferred categories.
> Evidence labels: `SOURCE` · `DOCUMENTED` · `INFERRED` · `RECOMMENDED`

---

## 1. Icons are text `SOURCE`

Sushi's entire icon system rests on one decision: **icons are glyphs in a custom font, rendered through a `Text` composable.**

```kotlin
Text(
    text = parsedIcon,                    // a single Char
    style = baseTextStyle.copy(
        fontSize = fontSizeMultiplier(size),
        lineHeightStyle = LineHeightStyle(alignment = Center, trim = Both),
        fontFamily = iconFontFamily        // Wasabicons
    ),
    color = color.value,
    maxLines = 1
)
```

Source: `sushi/sushi-compose/src/commonMain/kotlin/com/zomato/sushi/compose/atoms/icon/SushiIcon.kt`

Everything that follows is a consequence of that choice:

| Consequence | Detail |
|---|---|
| **Icons scale with text size** | `fontSizeMultiplier` is applied *unconditionally* to every icon. Turn up the OS text size and icons grow with the type. This is a real accessibility win that most icon systems do not get for free. |
| **Icon sizes are in `sp`, not `dp`** | `IconSizeSpec.size` returns a `TextUnit`. `Dp.asIconSizeSpec()` converts at composition time via `toSp()`. |
| **One asset, 1,179 icons** | A single ~TTF instead of 1,179 vector drawables. Small binary, no per-icon build step. |
| **Colour is free** | `color` is just text colour; tinting costs nothing. |
| **Optical alignment is free** | `LineHeightStyle(trim = Both)` strips the leading, so an icon and text at the same size share a baseline box. |
| **No multicolour icons** | A font glyph is monochrome. Sushi has no two-tone icon capability. |
| **No per-icon accessibility label** | A glyph carries no semantics. See §7. |

---

## 2. The icon font `SOURCE`

| | |
|---|---|
| Family | **Wasabicons** |
| Symbol | `WasabiFontFamily` (`expect val` in `foundation/Type.kt`) |
| Asset | `sushi/sushi-compose/src/commonMain/composeResources/font/wasabicons.ttf` (also `androidMain/res/font/wasabicons.ttf`) |
| Provided via | `SushiTheme.iconTypography` ← `LocalSushiIconFontFamily`, default `WasabiFontFamily` |
| Overridable | Yes — `SushiTheme(iconFontFamily = MyIconFont)` |

> **Brand boundary.** Wasabicons is Zomato's proprietary icon font. It is **not** part of the reusable design language. A port supplies its own icon set. What *is* reusable is the architecture: font-backed icons, a size ladder shared with type, a codepoint indirection layer, and a remappable default icon set.

---

## 3. Codes and the codepoint layer `SOURCE`

```kotlin
@JvmInline
value class SushiIconCode(val value: String) {
    val parsedValue: String?
        get() = value.takeIf { it.isNotEmpty() && !it.startsWith("&#x") }
            ?.runCatching { toIntOrNull(16)?.toChar().toString() }?.getOrNull()
}
```

- `value` is a **hex string** — `"e800"`, `"f4d4"`.
- `parsedValue` converts it to the actual `Char`.
- Strings already in HTML-entity form (`"&#x…"`) are **rejected**, returning `null`.
- **A `SushiIcon` whose `parsedIcon` is `null` renders nothing at all** — no placeholder, no error. Silent no-op.

That last point matters: a bad code from a server payload produces an invisible icon, not a visible failure. `RECOMMENDED` — a port should render a visible fallback glyph in debug builds.

### Catalogue facts

| | |
|---|---|
| Total icons | **1,179** |
| Distinct codepoints | **1,179** (no duplicates) |
| Codepoint range | `U+E800` – `U+F4D4` |
| All within BMP Private Use Area (`U+E000`–`U+F8FF`) | yes, 1,179 / 1,179 |
| Declared in | `atoms/icon/SushiIconCodes.kt` — **2,374 lines, header says `// Generated file. DO NOT EDIT.`** |

The count matches the documentation: `mkdocs-website/docs/icon-browser.md` says "Browse and search all **1179** Wasabi icons".

### Generation pipeline `SOURCE`

`dev-tools/wasabi` is a small Kotlin CLI that reads a **Fontello-style `config.json`** (`{glyphs: [{code, css, selected}]}`) and emits two artefacts:

```
config.json  ──▶  wasabi CLI  ──┬──▶  SushiIconCodes.kt   (the Kotlin object)
                                └──▶  icon-browser.md      (the mkdocs page)
```

Flags: `--config`, `--objectName` (default `SushiIconCodes`), `--package` (default `com.zomato.sushi.compose.atoms.icon`). Only glyphs with `selected: true` are emitted.

`INFERRED` — the icon set is curated in a font-authoring tool (Fontello or IcoMoon), and both the code and the documentation are generated from the same source of truth. **This is the workflow to replicate**, not the specific tool. See [../workflows/design-workflow.md](../workflows/design-workflow.md).

---

## 4. Naming conventions `SOURCE`

Property names are `Icon` + PascalCase description: `IconDelivery`, `IconChevronRightLarge`, `IconCrossCircleFill`.

### Style suffixes

| Suffix | Count | Meaning |
|---|---|---|
| *(none)* | 963 | the default/only form |
| `Fill` | 86 | filled variant |
| `Line` | 50 | outlined/stroked variant |
| `Circle` | 42 | glyph enclosed in a circle |
| `Outline` | 21 | outlined variant (a second, redundant spelling of `Line`) |
| `Thick` | 16 | heavier stroke |
| `Sharp` | 1 | sharp-cornered variant |

Where a base name **and** a suffixed variant both exist, the pair is a real fill/stroke set: 43 `Fill` pairs, 13 `Line`, 12 `Circle`, 9 `Thick`, 5 `Outline`, 1 `Thin`.

`INFERRED` — the convention is inconsistent (`Line` vs `Outline`, `Thick` vs `Thin` vs `Sharp`) and only ~20% of icons participate in a variant system at all. A port should normalise to one axis, e.g. `<name>_outlined` / `<name>_filled`.

### Product namespaces

Four prefixes carve out product-line sub-sets:

| Prefix | Count | `INFERRED` meaning |
|---|---|---|
| `IconM*` | 201 | a mobile/merchant app set (`IconMWarning01`, `IconMTicksuccess01`, `IconMGigs`, `IconMRupee1`) |
| `IconWb*` | 58 | a web/ordering set (`IconWbSearch`, `IconWbCake`, `IconWbAddMoney`) |
| `IconDist*` | 47 | the **District** app (Zomato's going-out product) — `IconDistCrown`, `IconDistTicket`, `IconDistMovies` |
| `IconMx*` | 21 | merchant-experience (`IconMxCustomerComplaintsLine`, `IconMxPayoutsLined`) |

These are **product-specific, not design-system-general**. Roughly 27% of the catalogue is namespaced to a Zomato product. A port should not carry them across.

Note the namespaces also carry inconsistent suffixes: `IconMxHomeFilled` / `IconMxHomeLined` versus the general `Fill` / `Line`.

---

## 5. Categories `INFERRED`

**The repository ships no icon taxonomy.** There is no category metadata in `SushiIconCodes.kt`, in the wasabi config schema, or in the icon-browser page — that page offers free-text search only.

The categories in `icons.json` were **derived for this knowledge base** by keyword-matching the name tokens. Treat them as a navigation aid, not as Sushi doctrine.

| Inferred category | Count |
|---|---|
| *uncategorised* | 281 |
| navigation & chevrons | 144 |
| commerce & payments | 138 |
| status & feedback | 121 |
| social & communication | 121 |
| delivery & logistics | 87 |
| layout & UI | 74 |
| food & dining | 71 |
| rating & emotion | 66 |
| media & files | 45 |
| user & account | 31 |

`INFERRED` — the distribution is itself informative. The three largest identifiable groups are **commerce/payments (138)**, **status/feedback (121)** and **delivery/logistics (87)**. Food-specific icons (71) are *fewer* than payment icons. This is a **transactional** icon set with a food veneer, not a food-illustration set.

Examples worth knowing for a food-commerce port:

```
Food & dining     IconFoodBowl, IconFoodBag, IconBurger, IconForkSpoon, IconSpoonForkLine,
                  IconFoodPlatter(Fill), IconDiningTable, IconContactlessDining, IconGroceryLine,
                  IconFoodMenuLine, IconOrderDiningLine
Delivery          IconDelivery(Line), IconScooterSharp, IconLocation(Fill/Pin),
                  IconPreciseLocation, IconCurrentLocationArrow, IconDirection(Line),
                  IconHomeLine, IconOfficeBag, IconOfficeBuilding
Commerce          IconPayRupee, IconPayDollar, IconEuro(Line/Fill), IconPound(Line/Fill),
                  IconWallet, IconCash, IconShowCard, IconGoldTag, IconCollectionCard,
                  IconProIcon(Fill/Line/Thick), IconPriceTag, IconTickets
Rating            IconStar(Half/Add), IconHeart(Empty), IconThumb*, IconTrophy,
                  IconSmileyVeryHappy(Fill), IconSmileySad, IconEmo* (7 emoji faces)
Status            IconOk, IconDoubleTick, IconSingleTick, IconInfoLine, IconExclamation*,
                  IconCrossCircleFill, IconLockLine
```

---

## 6. Sizing `SOURCE`

```kotlin
enum class SushiIconSize : IconSizeSpec { Size50, Size100, …, Size900 }
```

| Token | sp | Matching text step |
|---|---|---|
| `Size50` | 10 | `SushiTextSize050` |
| `Size100` (**default**) | 12 | `SushiTextSize100` |
| `Size200` | 13 | `SushiTextSize200` |
| `Size300` | 14 | `SushiTextSize300` |
| `Size400` | 16 | `SushiTextSize400` |
| `Size500` | 18 | `SushiTextSize500` |
| `Size600` | 20 | `SushiTextSize600` |
| `Size700` | 22 | `SushiTextSize700` |
| `Size800` | 25 | `SushiTextSize800` |
| `Size900` | 28 | `SushiTextSize900` |

**The icon ladder is the text ladder.** That is the design: an icon at `Size300` next to text at `Regular300` occupies the same optical box.

`SushiIconSize.fromSize(300)` resolves from an int — the server-driven path again.

### Contextual sizing

| Context | Icon size |
|---|---|
| Button Small / Medium / Large | 13 / 14 / **18** sp |
| Button with explicit `fontType` | inherits that style's `fontSize` |
| Tag Nano → ExtraLarge | 10 / 12 / 13 / 14 / 16 / 16 sp |
| Stepper Small, SmallV2, Medium | `Size100` (12 sp) |
| Stepper Normal | `Size300` (14 sp) |
| Stepper Large | `Size500` (18 sp) |

Note the **Large button pairs an 18 sp icon with a 16 sp label** — icons need slightly more optical weight than type. Tags do not do this (16/16 at Large); an inconsistency worth resolving in a port.

---

## 7. Colour, alignment and spacing `SOURCE`

### Default colour
`SushiTheme.colors.icon.primary` — `Grey900` in light, `Slate100` in dark.

The full icon role set mirrors the text roles one-for-one (`primary` / `secondary` / `tertiary` / `quaternary` / `disabled`, plus `brand`, `inverse`, `success`, `warning`, `error`, `offer` and the accent hues). See [colors.md §5.2](colors.md).

### Inheritance
Icons embedded in a parent **inherit the parent's resolved content colour** unless they set their own:

```kotlin
val prefixIcon = props.prefixIcon?.copy(
    size  = props.prefixIcon.size ?: defaultIconSize.asIconSizeSpec(),
    color = props.prefixIcon.color?.takeIfSpecified() ?: appliedFontColor
)
```

This pattern is identical in `SushiButton` and `SushiTag`. A button's icon turns white on a solid button, brand-coloured on an outline button, and grey when disabled — with no caller involvement. **Replicate this.**

### Alignment
`LineHeightStyle(alignment = Center, trim = Both)` — no leading above or below the glyph, so it centres in its box and baselines with adjacent text.

### Spacing
| Parent | Icon gap |
|---|---|
| `SushiText` prefix/suffix | `spacing.micro` = 4 dp |
| `SushiButton` Small / Medium / Large | 1 / 2 / 4 dp |
| `SushiTag` | the tag's own left content padding (4 dp Small, 6 dp Medium, 8 dp Large…) |

### Containers and borders
`SushiIconProps.border: BorderSpec?` lets an icon carry its own border — the mechanism for bordered icon badges. There is no dedicated icon-button or icon-container component; you compose one.

### `SushiDefaultIconSet` — the remap layer `SOURCE`

```kotlin
data class SushiDefaultIconSet(
    val clearField: SushiIconCode = SushiIconCodes.IconCrossCircleFill
)
```

Provided through `SushiTheme(defaultIconSet = …)`. Its purpose, per the KDoc: *"Override via SushiTheme to remap icons when using a custom icon font whose codepoints differ from Wasabi."*

Today it has exactly **one** slot (`clearField`, used by `SushiTextField`'s reset button) — because that is the only place a Sushi component picks an icon on the caller's behalf. The pattern is the right one and should be extended, not abandoned: **any icon a component chooses internally must go through a remappable semantic slot**, or swapping icon fonts breaks the library.

---

## 8. Accessibility `SOURCE`

**`SushiIcon` adds no semantics whatsoever.** No `contentDescription`, no `Role`, no `semantics {}` block.

| | |
|---|---|
| Bare `SushiIcon` | an unlabelled glyph; a screen reader may read the raw PUA character or nothing |
| Clickable `SushiIcon` | `Modifier.atomClickable(onClick)` with `role = null` and `onClickLabel = null` by default |
| Icons inside a labelled parent | fine — the parent's text carries the meaning |
| `Modifier.contentDescription(String)` | Sushi's own semantics key exists (`accessibility/AccessibilityModifier.kt`) but no component applies it |

The one positive: because icons are text, they **honour the user's text-size preference**, which most icon systems do not.

`RECOMMENDED` — in a port:
- Make a `semanticLabel` a **required** parameter on a standalone/clickable icon, and allow `null` only for explicitly decorative use (`ExcludeSemantics`).
- Give clickable icons `Role.Button` and an `onClickLabel`.
- Keep the text-scaling behaviour.

---

## 9. Porting to Flutter `RECOMMENDED`

### Two viable strategies

**A. Keep the icon font (closest to Sushi).**

```dart
Text(
  String.fromCharCode(int.parse(code, radix: 16)),
  style: TextStyle(
    fontFamily: 'Wasabicons',
    fontSize: size,                 // in logical px
    color: color,
    height: 1.0,
  ),
)
```
Register the TTF in `pubspec.yaml`. This preserves the single-asset benefit but keeps the "icons are text" weirdness.

**B. Generate an `IconData` catalogue (more idiomatic).**

```dart
class SushiIcons {
  static const _f = 'Wasabicons';
  static const delivery = IconData(0xe801, fontFamily: _f);
  static const bellFill = IconData(0xe802, fontFamily: _f);
  // … generated from knowledge/data/icons.json
}
```
Then use `Icon(SushiIcons.delivery, size: …, color: …)`. **Generate this file from `icons.json`** — do not hand-write 1,179 constants, and do not hand-copy codepoints.

**Recommendation: B**, with one critical caveat.

### The caveat: Flutter's `Icon` does not scale with text

Flutter's `Icon` sizes in **logical pixels** and ignores `MediaQuery.textScaler`. Sushi's icons scale with the user's text-size preference. To preserve that behaviour:

```dart
double sushiIconSize(BuildContext context, SushiIconSize token) =>
    MediaQuery.textScalerOf(context).scale(token.sp);
```

If you skip this, you silently lose Sushi's best accessibility property.

### Also port

- **The size ladder shared with type** (10/12/13/14/16/18/20/22/25/28) — this is the reusable part.
- **Colour inheritance from the parent's content colour** (§7).
- **`SushiDefaultIconSet` as a theme-level semantic-slot map**, so component-chosen icons are remappable.
- **A visible debug fallback** for an unresolvable code (§3).

### Do not port

- The Wasabicons asset itself, or any `IconM*` / `IconWb*` / `IconDist*` / `IconMx*` product icon (≈27% of the catalogue).
- The `Line` vs `Outline` naming split — normalise it.
