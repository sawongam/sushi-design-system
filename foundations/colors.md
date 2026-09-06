# Colour — Sushi Design System

> Machine-readable companion: [`../data/colors.json`](../data/colors.json)
> Evidence labels: `SOURCE` · `DOCUMENTED` · `INFERRED` · `RECOMMENDED`

---

## 1. The four-layer colour architecture `SOURCE`

Sushi's colour system is four distinct layers. Understanding the boundaries between them is the single most important thing to carry into a port, because each layer answers a different question.

```
┌──────────────────────────────────────────────────────────────────────┐
│ 4. EXTERNAL TOKENS   SushiColorToken("color.primary")                │
│    Opaque strings resolved by a host-supplied SushiColorTokenMapper. │
│    Escape hatch for server-driven / white-label colour.              │
└───────────────────────────────┬──────────────────────────────────────┘
                                │ mapper
┌───────────────────────────────▼──────────────────────────────────────┐
│ 3. SEMANTIC ROLES    colors.text.primary, colors.surface.inset,      │
│                      colors.button.primaryBackgroundPressed …        │
│    "What is this colour FOR." ~270 named roles in 15 groups.         │
└───────────────────────────────┬──────────────────────────────────────┘
                                │ binds directly to raw tokens,
                                │ with a DIFFERENT binding per scheme
┌───────────────────────────────▼──────────────────────────────────────┐
│ 2. THEME-AWARE PALETTE   Grey050 … Lemon900, Rating1 … Rating5       │
│    A ColorSpec that resolves light-vs-dark at read time.             │
│    Exposed as colors.<family>.v<step>.                               │
└───────────────────────────────┬──────────────────────────────────────┘
                                │ wraps pairs of
┌───────────────────────────────▼──────────────────────────────────────┐
│ 1. RAW TOKENS   SushiRawColorTokens.Grey050 = Color(0xFFF8F9FC)      │
│    Literal ARGB. KDoc: "Direct usage of these colors is not          │
│    recommended."  Exposed (read-only) as colors.base.<family>.v<step>│
└──────────────────────────────────────────────────────────────────────┘
```

Sources:
- `sushi/sushi-compose/src/commonMain/kotlin/com/zomato/sushi/compose/foundation/SushiRawColorTokens.kt` — `SushiRawColorTokens`
- `sushi/sushi-compose/src/commonMain/kotlin/com/zomato/sushi/compose/foundation/Color.kt` — top-level `ColorSpec` vals
- `sushi/sushi-compose/src/commonMain/kotlin/com/zomato/sushi/compose/foundation/SushiColorScheme.kt` — `SushiColorScheme` shape
- `sushi/sushi-compose/src/commonMain/kotlin/com/zomato/sushi/compose/foundation/colorscheme/SushiColorScheme.kt` — `sushiLightColorScheme()` / `sushiDarkColorScheme()`
- `sushi/sushi-core/src/commonMain/kotlin/com/zomato/sushi/core/SushiColorToken.kt` — `SushiColorToken`

### The subtlety that matters most `SOURCE`

Layers 2 and 3 are **parallel, not stacked**. Semantic roles do *not* read the theme-aware palette — they bind straight to `SushiRawColorTokens`, and light/dark divergence is expressed by supplying a *different raw token* in `sushiLightColorScheme()` versus `sushiDarkColorScheme()`.

```kotlin
// light                                    // dark
primary   = SushiRawColorTokens.Grey900     primary   = SushiRawColorTokens.Slate100
secondary = SushiRawColorTokens.Grey700     secondary = SushiRawColorTokens.Slate300
```

Only the brand slot (`themeColorScheme.*`) is passed by reference and therefore shared.

**Consequence for a port:** you need *two* colour maps, one per scheme, keyed by semantic role. You do **not** need to reproduce `ColorSchemeTypeAdaptedColorSpec` unless you also expose the raw family ramps to product code.

---

## 2. `ColorSpec` — the colour abstraction `SOURCE`

Every colour in a Sushi API is a `ColorSpec`, a sealed interface with one composable member: `val value: Color`. Because resolution is deferred to read time, a `ColorSpec` can depend on the theme.

| Implementation | Carries | Notes |
|---|---|---|
| `ComposeColorSpec` | a `Color` | `Color.Red.asColorSpec()` |
| `IntColorSpec` | ARGB `Int`/`Long` | `0xFFFF0000.asIntColorSpec()` |
| `HexColorSpec` | `"#RRGGBB"` string | `"#00FF00".asHexColorSpec()` |
| `ProviderColorSpec` | a lambda | lazily computed |
| `ColorSchemeTypeAdaptedColorSpec` | a light+dark pair | `internal`; see below |
| `SushiColorData` | a token, **or** `ColorName` + `ColorVariation` + alpha | the data-driven entry point |
| `SushiGradientColorSpec` | a list of `ColorSpec` + a gradient type | also a `BrushSpec` |
| `ComposeBrushSpec` | a `Brush` | also a `BrushSpec` |

Transformers: `ColorSpec.withAlpha(alpha)` and `ColorSpec.transform { color -> … }`. Both preserve `Color.Transparent` unchanged rather than making it a translucent black — a small but load-bearing detail.

### `ColorSchemeTypeAdaptedColorSpec` — the packing trick `SOURCE`

Light and dark values are packed into a **single `ULong`** and unpacked by `SushiTheme.colorSchemeType`:

```kotlin
mask(light, dark) = (light.value and 0xFFFFFFFF00000000u) or (dark.value shr 32)
```

This is a `@JvmInline value class`, so a theme-aware colour costs zero allocations. The KDoc is explicit that it only works for sRGB colours (where `Color::value` uses 32 bits) and that adding a third `SushiColorSchemeType` would force a fallback to a normal data class.

`RECOMMENDED` — do not port this optimisation to Flutter. Dart has no inline value classes over `int` that carry the same benefit, and a plain `({Color light, Color dark})` record or a `SushiColor` class is clearer. Port the *idea* (resolve at read time, one object holds both), not the bit-twiddling.

### `SushiColorData` — the data-driven path `SOURCE`

```kotlin
SushiColorData(ColorName.Red, ColorVariation.Variation500, alpha = 0.5)
SushiColorData.fromToken(SushiColorToken("color.primary"))
```

`ColorName` has 29 entries (`black`, `white`, `red`, `green`, `blue`, `grey`, `yellow`, `purple`, `lime`, `indigo`, `cider`, `teal`, `orange`, `brown`, `pink`, `corn`, `avacado`, `gold`, `theme`, `accent`, `onion`, `charcoal`, `honey`, `tangerine`, `slate`, `transparent`, `theme_green`, `theme_corn`, `brand_color`) each with a lowercase string id, and `ColorVariation` has the ten steps as plain ints. Together they let a **JSON payload** name a design-system colour: `{"color": "red", "tint": 500}`. This is the mechanism behind Zomato's server-driven UI, and it is a genuinely reusable idea.

---

## 3. Colour families and the step scale `SOURCE`

Twenty-two families, each with ten steps `050 … 900`. **050 is the lightest tint, 900 the darkest shade, 500 the canonical hue.**

Values below are the **raw** (light-mode) hexes from `SushiRawColorTokens`. Alpha is `FF` throughout and has been stripped for readability.

| Family | 050 | 100 | 200 | 300 | 400 | 500 | 600 | 700 | 800 | 900 | Dark-mode behaviour |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Grey** | #F8F9FC | #F2F4F7 | #E6E9EF | #D0D4DC | #AFB4C0 | #9197A6 | #767C8F | #596378 | #414A5D | #293142 | inverted |
| **Slate** | #FAFAFA | #F4F4F5 | #EAEAEB | #CACACE | #95959D | #62626A | #43434C | #2F2F37 | #202027 | #17171C | inverted |
| **Red** | #FFF6F7 | #FFEDEF | #FFDBE0 | #FFB1C0 | #FF7E8B | #EF4F5F | #CF4A57 | #AF3D49 | #71282F | #2E191B | inverted |
| **Green** | #EDFAF1 | #D8F5DF | #B1EAC2 | #7FD99A | #0CB667 | #009A51 | #108145 | #1D653C | #12522E | #15281D | inverted |
| **Blue** | #EFF4FE | #DEE9FE | #CDDEFF | #A9C9FF | #6DAAFB | #256FEF | #1656C6 | #1649A1 | #14346B | #122340 | inverted |
| **Yellow** | #FFF9E5 | #FAECBD | #F9E190 | #F7D35F | #E4B925 | #D6A600 | #A5820A | #846910 | #5F4D11 | #393218 | inverted |
| **Orange** | #FEFCF9 | #FFF1E6 | #F9D0A9 | #F4A266 | #ED8449 | #E86C37 | #CC511C | #A9411E | #813318 | #491908 | inverted |
| **Tangerine** | #FFF0E9 | #FEE2D4 | #FFD3BC | #FFB48C | #FC823A | #E65300 | #C54600 | #A33B04 | #823006 | #461A00 | inverted |
| **Purple** | #FBF8FE | #F2ECFF | #DFD2F9 | #B99FEE | #9271D6 | #6F4AB9 | #5C4095 | #4D357C | #3C2C5F | #2B2140 | inverted |
| **Indigo** | #F4F6FB | #E8EAF5 | #B3BADA | #717DBA | #3C4886 | #2C3875 | #242F64 | #1A2456 | #192045 | #060B23 | inverted |
| **Pink** | #FFF7FA | #FFEDF3 | #FFD8E5 | #FFADC9 | #FF6E9E | #EB447C | #D92662 | #C2134E | #770229 | #4E041D | inverted |
| **Teal** | #F6FCFC | #E5F3F3 | #B6DEE0 | #7ACDCD | #12A2AB | #119199 | #0A757C | #0A6166 | #034F50 | #003331 | inverted |
| **Brown** | #FAF5F3 | #EBD9D2 | #C49C8E | #B57962 | #A45C41 | #864129 | #64311E | #41251B | #341B12 | #29120A | inverted |
| **Cider** | #FFFBF7 | #FDF5E9 | #F5D7A7 | #E4B96E | #D1A44D | #B48535 | #9F6E1A | #80540F | #68440F | #2E210D | inverted |
| **Lime** | #F7FEEA | #EFFADC | #DFF5BA | #CCEB96 | #B6E06C | #97C24E | #759937 | #5E7A2C | #3D5224 | #2A331B | inverted |
| **Honey** | #FDF2DC | #FBE5B6 | #FFD688 | #F6BC2F | #D79900 | #B97502 | #9F6402 | #845201 | #6B4100 | #392300 | inverted |
| **Corn** | #FFFCEB | #FFF6C2 | #FFF3AB | #FFF099 | #FFEC89 | #FFEA7A | #FFE767 | #F8CB46 | #DDBC09 | #8D7800 | **fixed** |
| **Avacado** | #ECFFEC | #C5F8B9 | #A0E388 | #78D470 | #3AC050 | #20B038 | #129E29 | #0C831F | #116D1F | #064711 | **fixed** |
| **Gold** | #FFFEFC | #FEF3E0 | #FFEAC4 | #E9C789 | #E5C384 | #E6B966 | #B58E48 | #996F25 | #976D23 | #8C6115 | **fixed** |
| **Onion** | #FCF7FC | #F8ECF7 | #E7B1E1 | #D57BCC | #C954BD | #B82EA5 | #9E1A8C | #7D1269 | #670F56 | #400B36 | inverted |
| **Charcoal** | #F0F0F0 | #E8E8E8 | #DDDDDD | #BBBBBB | #A6A6A6 | #868686 | #727272 | #5E5E5E | #4B4B4B | #2E2E2E | inverted |
| **Lemon** | #FEFDF2 | #FCFAD4 | #F8F4C0 | #F9F29C | #F7EE7B | #F5EA5A | #DBCE3B | #C3B513 | #4E490E | #2F2D1E | **fixed** |
Notes on the table:
- **Grey vs Slate** — two neutral ramps that are *not* interchangeable. Grey is warm-blue-tinted (`#9197A6`); Slate is neutral-cool (`#62626A`). Grey is the light-mode neutral, Slate is the dark-mode neutral. See §4.
- **Charcoal** is a third, purely achromatic neutral (`#868686` at 500) used for tags and the Aerobar surface.
- **"fixed"** families (Corn, Avacado, Gold, Lemon) render the *same* hex in both schemes. They exist for brand illustrations and loyalty surfaces where the hue must not shift.
- **Lemon** ships only `v500` on the `base` scheme (`BaseColorScheme.lemon = LemonColorScheme(v500 = Lemon500)`), even though all ten raw steps exist. `SushiColorScheme` itself has **no top-level `lemon` property** — it is reachable only via `colors.base.lemon.v500`.
- `Lime` doubles as the **rating** ramp (see §7) and as a "fresh/veg" accent.

Additional non-family raw values:

| Token | Hex | Note |
|---|---|---|
| `PureBlack` | `#000000` | true black |
| `Black` | `#1C1C1C` | the *default* black — a soft black, used for `text.default` in light mode |
| `White` | `#FFFFFF` | |
| `Transparent` | `#00000000` | |

`INFERRED` — Sushi deliberately avoids pure black for text. `text.default` is `#1C1C1C`, and `text.primary` is `Grey900` (`#293142`), a desaturated navy. Body text in Sushi is never neutral black; it carries a slight cool cast that matches the Grey ramp.

---

## 4. Dark mode `SOURCE`

Dark mode is **not** a single inversion. Three distinct mechanisms operate at once.

### 4.1 The palette flips its step index

`Color.kt` pairs each family step with its mirror:

| Light token | resolves to (light) | resolves to (dark) | dark raw token |
|---|---|---|---|
| `Grey050` | #F8F9FC | #17171C | `Slate900` |
| `Grey100` | #F2F4F7 | #202027 | `Slate800` |
| `Grey200` | #E6E9EF | #2F2F37 | `Slate700` |
| `Grey300` | #D0D4DC | #43434C | `Slate600` |
| `Grey400` | #AFB4C0 | #62626A | `Slate500` |
| `Grey500` | #9197A6 | #95959D | `Slate400` |
| `Grey600` | #767C8F | #CACACE | `Slate300` |
| `Grey700` | #596378 | #EAEAEB | `Slate200` |
| `Grey800` | #414A5D | #F4F4F5 | `Slate100` |
| `Grey900` | #293142 | #FAFAFA | `Slate050` |
| `Red050` | #FFF6F7 | #2E191B | `Red900` |
| `Red100` | #FFEDEF | #71282F | `Red800` |
| `Red200` | #FFDBE0 | #AF3D49 | `Red700` |
| `Red400` | #FF7E8B | #EF4F5F | `Red500` |
| `Red500` | #EF4F5F | #EF4F5F | `Red500` |
| `Red600` | #CF4A57 | #FFB1C0 | `Red300` |
| `Red700` | #AF3D49 | #FFDBE0 | `Red200` |
| `Red800` | #71282F | #FFEDEF | `Red100` |
Read that carefully:

- **Grey does not mirror onto itself — it maps onto Slate.** `Grey050` becomes `Slate900`, `Grey900` becomes `Slate050`. There is no dark "grey"; there is dark Slate. Any port that mirrors Grey onto Grey will produce a dark theme with the wrong neutral temperature.
- The mirror is exact at the ends (`050↔900`, `100↔800`, `200↔700`, `300↔600`) but **compressed in the middle**. For Red: `400→500`, `500→500`, `600→300`. Two adjacent light steps collapse onto the same dark value, and the mid-tones shift up rather than mirroring. This keeps saturated hues from becoming eye-searing on a dark ground.
- Four literal exceptions are hard-coded rather than pointing at a token: `Red300`→`#D04D5A`, `Red900`→`#FFF5F6`, `Purple900`→`#FAF8FE`, `Cider050`→`#492E06`.
- Corn, Avacado, Gold and Lemon are pinned — each step maps to itself.

### 4.2 Surfaces get *lighter*, not just inverted

| Role | Light | Dark |
|---|---|---|
| `surface.backgroundPrimary` | `White` | `Slate900` `#17171C` |
| `surface.primary` | `White` | `Slate800` `#202027` |
| `surface.secondary` | `White` | `Slate700` `#2F2F37` |
| `surface.elevated` | `Grey100` `#F2F4F7` | `Slate700` `#2F2F37` |
| `surface.inset` | `Grey050` `#F8F9FC` | `Slate800` `#202027` |
| `surface.insetIntense` | `Grey100` | `Slate700` |

In **light** mode `backgroundPrimary`, `primary` and `secondary` are *all* White — depth comes from borders and shadow. In **dark** mode they separate into three distinct greys — depth comes from luminance. This is the single most important structural difference between the two schemes, and it drives the elevation model (see [elevation.md](elevation.md)).

### 4.3 Shadows are switched off entirely

`Modifier.sushiShadow` returns the receiver unchanged when `SushiTheme.isDarkMode`. The KDoc states the reason plainly: *"Shadows often appear visually noisy or washed out in dark themes."*

### 4.4 Accent surfaces collapse

In light mode each accent surface has a distinct pair (`accentGreen` = `Green050`, `accentGreenIntense` = `Green100`). In dark mode **both collapse to the same `Xxx900`**. The "intense" distinction simply does not exist in dark mode for surfaces. Do not fabricate one.

---

## 5. Semantic roles

Roles are grouped by *what they colour*, not by hue. Every group is a nested `@Immutable data class` on `SushiColorScheme`.

| Group | Property | Roles | Purpose |
|---|---|---|---|
| Text | `colors.text` | 37 | foreground type |
| Icon | `colors.icon` | 25 | glyph colour |
| Surface | `colors.surface` | 59 | fills and grounds |
| Border | `colors.border` | 29 | strokes |
| Button | `colors.button` | 40 | button variant × slot × state |
| Stepper | `colors.stepper` | 17 | quantity control |
| Tag | `colors.tag` | 17 | tag palette |
| Rating | `colors.rating` | 6 | 1–5 rating ramp |
| Res | `colors.res` | 13 | restaurant-rating badge ramp |
| Dish | `colors.dish` | 3 | dish-rating chip |
| Crystal | `colors.crystal` | 4 | live order-tracking map |
| Aerobar | `colors.aerobar` | 10 | persistent status bar |
| Shimmer | `colors.shimmer` | 2 | **placeholder — see §8** |
| Slider | `colors.slider` | 10 | **placeholder — see §8** |
| Filter | `colors.filter` | 8 | **placeholder — see §8** |

### 5.1 Text

| Role | Light | Dark |
|---|---|---|
| `default` | `Black` #1C1C1C | `Slate050` #FAFAFA |
| `primary` | `Grey900` #293142 | `Slate100` #F4F4F5 |
| `secondary` | `Grey700` #596378 | `Slate300` #CACACE |
| `tertiary` | `Grey600` #767C8F | `Slate400` #95959D |
| `quaternary` | `Grey500` #9197A6 | `Slate500` #62626A |
| `disabled` | `Grey400` #AFB4C0 | `Slate600` #43434C |
| `inverse` | `White` #FFFFFF | `Slate900` #17171C |
| `brand` | → `themeColorScheme.v500` | → `themeColorScheme.v500` |
| `brandOnlyLight` | → `themeColorScheme.v500` | `Slate100` #F4F4F5 |
| `offer` | `Blue500` #256FEF | `Blue300` #A9C9FF |
| `success` | `Green500` #009A51 | `Green300` #7FD99A |
| `warning` | `Yellow500` #D6A600 | `Yellow300` #F7D35F |
| `error` | `Orange600` #CC511C | `Orange300` #F4A266 |
| `accentRed` | `Red500` #EF4F5F | `Red200` #FFDBE0 |
| `accentRedIntense` | `Red700` #AF3D49 | `Red100` #FFEDEF |
| `accentOrange` | `Orange500` #E86C37 | `Orange200` #F9D0A9 |
| `accentOrangeIntense` | `Orange800` #813318 | `Orange100` #FFF1E6 |
| `accentGreen` | `Green500` #009A51 | `Green200` #B1EAC2 |
| `accentGreenIntense` | `Green800` #12522E | `Green100` #D8F5DF |
| `accentBlue` | `Blue500` #256FEF | `Blue200` #CDDEFF |
| `accentBlueIntense` | `Blue800` #14346B | `Blue100` #DEE9FE |
| `accentPurple` | `Purple500` #6F4AB9 | `Purple200` #DFD2F9 |
| `accentPurpleIntense` | `Purple800` #3C2C5F | `Purple100` #F2ECFF |
| `accentYellow` | `Yellow600` #A5820A | `Yellow100` #FAECBD |
| `accentYellowIntense` | `Yellow800` #5F4D11 | `Yellow050` #FFF9E5 |
| `accentTeal` | `Teal500` #119199 | `Teal200` #B6DEE0 |
| `accentTealIntense` | `Teal700` #0A6166 | `Teal100` #E5F3F3 |
| `accentCider` | `Cider500` #B48535 | `Cider200` #F5D7A7 |
| `accentCiderIntense` | `Cider700` #80540F | `Cider100` #FDF5E9 |
| `accentBrown` | `Brown500` #864129 | `Brown200` #C49C8E |
| `accentBrownIntense` | `Brown700` #41251B | `Brown100` #EBD9D2 |
| `light` | `White` #FFFFFF | `White` #FFFFFF |
| `accentPink` | `White` #FFFFFF | `White` #FFFFFF |
| `discover` | `White` #FFFFFF | `White` #FFFFFF |
| `accentHoney` | `Honey600` #9F6402 | `Honey700` #845201 |
| `accentLime` | `Lime700` #5E7A2C | `Lime200` #DFF5BA |
| `accentLimeIntense` | `Lime800` #3D5224 | `Lime100` #EFFADC |
The **text hierarchy ramp** is the workhorse: `default` → `primary` → `secondary` → `tertiary` → `quaternary` → `disabled`. Six levels, monotonically decreasing contrast. `INFERRED` — this ramp, not weight, is how Sushi expresses reading priority.

Note `error` is **Orange600**, not red. Red is the brand colour, so it cannot also mean "error". Sushi resolves the conflict by moving error to orange. `warning` is Yellow500 and `success` is Green500. `offer` is Blue500 — a *fourth* status colour with no equivalent in Material.

`brandOnlyLight` is a distinctive pattern: brand hue in light mode, but `Slate100` (i.e. plain primary text) in dark mode. Use it where a brand tint would fail contrast on a dark ground.

### 5.2 Icon

| Role | Light | Dark |
|---|---|---|
| `default` | `Black` #1C1C1C | `Slate050` #FAFAFA |
| `primary` | `Grey900` #293142 | `Slate100` #F4F4F5 |
| `secondary` | `Grey700` #596378 | `Slate300` #CACACE |
| `tertiary` | `Grey600` #767C8F | `Slate400` #95959D |
| `quaternary` | `Grey500` #9197A6 | `Slate500` #62626A |
| `offer` | `Blue500` #256FEF | `Blue300` #A9C9FF |
| `warning` | `Yellow500` #D6A600 | `Yellow300` #F7D35F |
| `error` | `Orange600` #CC511C | `Orange300` #F4A266 |
| `success` | `Green500` #009A51 | `Green700` #1D653C |
| `inverse` | `White` #FFFFFF | `Slate900` #17171C |
| `brand` | → `themeColorScheme.v500` | → `themeColorScheme.v500` |
| `disabled` | `Grey400` #AFB4C0 | `Slate600` #43434C |
| `brandOnlyLight` | → `themeColorScheme.v500` | `Slate100` #F4F4F5 |
| `accentOrange` | `Orange500` #E86C37 | `Orange400` #ED8449 |
| `accentRed` | `Red500` #EF4F5F | `Red400` #FF7E8B |
| `accentGreen` | `Green500` #009A51 | `Green400` #0CB667 |
| `accentBlue` | `Blue500` #256FEF | `Blue400` #6DAAFB |
| `accentPurple` | `Purple500` #6F4AB9 | `Purple400` #9271D6 |
| `accentYellow` | `Yellow400` #E4B925 | `Yellow300` #F7D35F |
| `light` | `White` #FFFFFF | `White` #FFFFFF |
| `enable` | `White` #FFFFFF | `White` #FFFFFF |
| `accentPink` | `White` #FFFFFF | `White` #FFFFFF |
| `accentTeal` | `White` #FFFFFF | `White` #FFFFFF |
| `discover` | `White` #FFFFFF | `White` #FFFFFF |
| `accentLime` | `Lime600` #759937 | `Lime400` #B6E06C |
Icon roles mirror text roles one-for-one for the hierarchy ramp (`primary`/`secondary`/`tertiary`/`quaternary`/`disabled`) — an icon sitting next to text at the same level uses the matching icon token, not the text token. `INFERRED` from the identical raw bindings.

One inconsistency worth noting: `icon.success` is `Green500` in light but **`Green700`** in dark — darker on a dark ground, which is the opposite of every other status role. Likely a bug; flag it rather than replicating it.

### 5.3 Surface (abridged — full list in `colors.json`)

| Role | Light | Dark | Use |
|---|---|---|---|
| `backgroundPrimary` | `White` | `Slate900` | the page ground |
| `backgroundSecondary` | `Indigo050` `#F4F6FB` | `Slate900` | alternate page ground |
| `primary` | `White` | `Slate800` | cards, sheets, dialogs |
| `secondary` | `White` | `Slate700` | a nested surface on `primary` |
| `elevated` | `Grey100` | `Slate700` | raised chrome |
| `inset` | `Grey050` | `Slate800` | recessed wells |
| `insetIntense` | `Grey100` | `Slate700` | deeper wells |
| `inverse` | `Black` | `Slate050` | snackbars, tooltips |
| `disabled` | `Grey500` | `Slate600` | disabled fills |
| `selection` / `backgroundSelection` | `themeColorScheme.v050` | `themeColorScheme.v050` | selected rows |
| `brand` | `themeColorScheme.v500` | `themeColorScheme.v500` | brand fills |
| `shimmer` | `Grey200` | `Slate700` | skeleton base |
| `success` / `warning` / `error` / `offer` | `Green500` / `Yellow500` / `Orange600` / `Blue500` | `Green500` / `Yellow800` / `Orange800` / `Blue500` | status fills |
| `accent<Hue>` | `Xxx050` | `Xxx900` | tinted status wells |
| `accent<Hue>Intense` | `Xxx100` | `Xxx900` | stronger tint (collapses in dark) |
| `darkIntense` | `Black` | `Black` | fixed dark scrim in both schemes |

`backgroundPrimary` vs `primary` is a real distinction even though both are White in light mode — they diverge in dark mode (`Slate900` vs `Slate800`). Always pick by intent, not by observed value.

### 5.4 Border

| Role | Light | Dark |
|---|---|---|
| `subtle` | `Grey100` #F2F4F7 | `Slate800` #202027 |
| `moderate` | `Grey200` #E6E9EF | `Slate700` #2F2F37 |
| `intense` | `Grey200` #E6E9EF | `Slate600` #43434C |
| `inverse` | `Slate600` #43434C | `Slate200` #EAEAEB |
| `selection` | → `themeColorScheme.v500` | → `themeColorScheme.v100` |
| `brand` | → `themeColorScheme.v500` | → `themeColorScheme.v300` |
| `success` | `Green500` #009A51 | `Green300` #7FD99A |
| `warning` | `Yellow500` #D6A600 | `Yellow300` #F7D35F |
| `error` | `Orange600` #CC511C | `Orange300` #F4A266 |
| `accentRed` | `Red100` #FFEDEF | `Red800` #71282F |
| `accentRedIntense` | `Red200` #FFDBE0 | `Red700` #AF3D49 |
| `accentYellow` | `Yellow100` #FAECBD | `Yellow800` #5F4D11 |
| `accentYellowIntense` | `Yellow200` #F9E190 | `Yellow700` #846910 |
| `accentCider` | `Cider100` #FDF5E9 | `Cider800` #68440F |
| `accentCiderIntense` | `Cider200` #F5D7A7 | `Cider700` #80540F |
| `accentPurple` | `Purple100` #F2ECFF | `Purple800` #3C2C5F |
| `accentPink` | `Pink100` #FFEDF3 | `Pink800` #770229 |
| `accentPurpleIntense` | `Purple200` #DFD2F9 | `Purple700` #4D357C |
| `accentGreen` | `Green100` #D8F5DF | `Green800` #12522E |
| `accentGreenIntense` | `Green200` #B1EAC2 | `Green700` #1D653C |
| `accentOrange` | `Orange100` #FFF1E6 | `Orange800` #813318 |
| `accentOrangeIntense` | `Orange200` #F9D0A9 | `Orange700` #A9411E |
| `accentBlue` | `Blue100` #DEE9FE | `Blue800` #14346B |
| `accentBlueIntense` | `Blue200` #CDDEFF | `Blue700` #1649A1 |
| `dark` | `White` #FFFFFF | `White` #FFFFFF |
| `accentWhite` | `White` #FFFFFF | `White` #FFFFFF |
| `accentHoney` | `Honey600` #9F6402 | `Honey300` #F6BC2F |
| `accentLime` | `Lime200` #DFF5BA | `Lime800` #3D5224 |
| `accentLimeIntense` | `Lime300` #CCEB96 | `Lime700` #5E7A2C |
The neutral border ramp is three steps: `subtle` → `moderate` → `intense`. In light mode `moderate` and `intense` are **the same value** (`Grey200`), so the light theme effectively has only two neutral border weights. Dark mode separates all three (`Slate800`/`Slate700`/`Slate600`).

Accent borders follow `Xxx100` (light) / `Xxx800` (dark) for the base and `Xxx200` / `Xxx700` for `Intense`. This is a consistent, mechanical rule — a port can generate it.

### 5.5 Button

Forty roles, structured as **variant × slot × state**:

- variants: `primary` (Solid), `secondary` (Outline), `ghost` (Text), `tertiary` (unimplemented)
- slots: `Background`, `Label`, `Icon`, plus `Border`/`Stroke` where applicable
- states: base, `Pressed`, `Disabled`

| Role | Light | Dark |
|---|---|---|
| `primaryBackground` | → `themeColorScheme.v500` | → `themeColorScheme.v500` |
| `primaryBackgroundPressed` | → `themeColorScheme.v600` | → `themeColorScheme.v200` |
| `primaryBackgroundDisabled` | `Grey400` #AFB4C0 | `Slate600` #43434C |
| `backgroundDisabled` | `Grey400` #AFB4C0 | `Slate600` #43434C |
| `primaryLabel` | `White` #FFFFFF | `White` #FFFFFF |
| `primaryLabelPressed` | `White` #FFFFFF | `White` #FFFFFF |
| `primaryLabelDisabled` | `White` #FFFFFF | `White` #FFFFFF |
| `primaryIcon` | `White` #FFFFFF | `White` #FFFFFF |
| `primaryIconPressed` | `White` #FFFFFF | `White` #FFFFFF |
| `primaryIconDisabled` | `White` #FFFFFF | `White` #FFFFFF |
| `secondaryBackground` | `Transparent` #00000000 | `Transparent` #00000000 |
| `secondaryBackgroundPressed` | `Transparent` #00000000 | → `themeColorScheme.v200` |
| `secondaryLabel` | → `themeColorScheme.v500` | → `themeColorScheme.v500` |
| `secondaryLabelPressed` | → `themeColorScheme.v600` | → `themeColorScheme.v200` |
| `secondaryLabelDisabled` | `Grey400` #AFB4C0 | `Slate600` #43434C |
| `secondaryIcon` | → `themeColorScheme.v500` | → `themeColorScheme.v500` |
| `secondaryIconPressed` | → `themeColorScheme.v600` | → `themeColorScheme.v200` |
| `secondaryIconDisabled` | → `iconColorScheme.disabled` | `Slate600` #43434C |
| `ghostBackground` | `Transparent` #00000000 | `Transparent` #00000000 |
| `ghostBackgroundPressed` | `Transparent` #00000000 | `Transparent` #00000000 |
| `ghostLabel` | → `themeColorScheme.v500` | → `themeColorScheme.v500` |
| `ghostLabelPressed` | → `themeColorScheme.v600` | → `themeColorScheme.v200` |
| `ghostLabelDisabled` | → `textColorScheme.disabled` | `Slate600` #43434C |
| `ghostIcon` | → `themeColorScheme.v500` | → `themeColorScheme.v500` |
| `ghostIconPressed` | → `themeColorScheme.v600` | → `themeColorScheme.v200` |
| `ghostIconDisabled` | → `iconColorScheme.disabled` | `Slate600` #43434C |
| `secondaryBorder` | → `themeColorScheme.v500` | → `themeColorScheme.v500` |
| `secondaryBorderPressed` | → `themeColorScheme.v600` | → `themeColorScheme.v200` |
| `secondaryBorderDisabled` | `Grey400` #AFB4C0 | `Slate600` #43434C |
| `tertiaryBackground` | `White` #FFFFFF | `White` #FFFFFF |
| `tertiaryBackgroundPressed` | `White` #FFFFFF | `White` #FFFFFF |
| `tertiaryLabel` | `White` #FFFFFF | `White` #FFFFFF |
| `tertiaryLabelPressed` | `White` #FFFFFF | `White` #FFFFFF |
| `tertiaryLabelDisabled` | `White` #FFFFFF | `White` #FFFFFF |
| `tertiaryIcon` | `White` #FFFFFF | `White` #FFFFFF |
| `tertiaryIconPressed` | `White` #FFFFFF | `White` #FFFFFF |
| `tertiaryIconDisabled` | `White` #FFFFFF | `White` #FFFFFF |
| `tertiaryStroke` | `White` #FFFFFF | `White` #FFFFFF |
| `tertiaryStrokePressed` | `White` #FFFFFF | `White` #FFFFFF |
| `tertiaryStrokeDisabled` | `White` #FFFFFF | `White` #FFFFFF |
Key reads:
- Solid buttons keep **White** label/icon in every state including disabled — the disabled cue is the grey *background*, never the label.
- Outline and Ghost have `Transparent` backgrounds. Source comments (`// ctodo: revert to themeColorScheme.v500 ?`) show this was a deliberate temporary change; the intended design had a tinted secondary fill.
- The whole `tertiary*` block (11 roles) is stubbed to White. Do not port it.
- Pressed in light mode goes **darker** (`v500` → `v600`); pressed in dark mode goes **lighter** (`v500` → `v200`). Correct, and worth preserving.

### 5.6 Stepper

| Role | Light | Dark |
|---|---|---|
| `primaryBackground` | → `themeColorScheme.v500` | → `themeColorScheme.v500` |
| `primaryBackgroundDisabled` | `Grey400` #AFB4C0 | `Slate600` #43434C |
| `primaryIcon` | `White` #FFFFFF | `White` #FFFFFF |
| `primaryIconDisabled` | `White` #FFFFFF | `White` #FFFFFF |
| `primaryLabel` | `White` #FFFFFF | `White` #FFFFFF |
| `primaryLabelDisabled` | `White` #FFFFFF | `White` #FFFFFF |
| `primaryLabelCustomisable` | → `textColorScheme.quaternary` | → `textColorScheme.quaternary` |
| `secondaryBackground` | → `themeColorScheme.v050` | → `themeColorScheme.v050` |
| `secondaryBackgroundDisabled` | `Grey100` #F2F4F7 | `Slate700` #2F2F37 |
| `secondaryIcon` | → `themeColorScheme.v500` | → `themeColorScheme.v500` |
| `secondaryIconDisabled` | `Grey400` #AFB4C0 | `Slate500` #62626A |
| `secondaryLabelNumber` | → `textColorScheme.primary` | → `textColorScheme.primary` |
| `secondaryLabel` | → `themeColorScheme.v500` | → `themeColorScheme.v500` |
| `secondaryLabelDisabled` | `Grey400` #AFB4C0 | `Slate500` #62626A |
| `secondaryLabelCustomisable` | → `textColorScheme.quaternary` | → `textColorScheme.quaternary` |
| `secondaryBorder` | → `themeColorScheme.v500` | → `themeColorScheme.v100` |
| `secondaryBorderDisabled` | `Grey400` #AFB4C0 | `Slate600` #43434C |
### 5.7 Tag

Nine `primary*` (solid fills, used with white text) and eight `secondary*` (tints, used with dark text). Note the palette does **not** use the family ramps directly — it picks specific steps per hue, and grey maps to **Charcoal**, not Grey.

| Role | Light | Dark |
|---|---|---|
| `primaryBlack` | `Black` #1C1C1C | `Charcoal100` #E8E8E8 |
| `primaryGrey` | `Charcoal700` #5E5E5E | `Charcoal300` #BBBBBB |
| `primaryGreen` | `Green600` #108145 | `Green600` #108145 |
| `primaryPurple` | `Purple600` #5C4095 | `Purple400` #9271D6 |
| `primaryTeal` | `Teal600` #0A757C | `Teal400` #12A2AB |
| `primaryPink` | `Pink700` #C2134E | `Pink400` #FF6E9E |
| `primaryYellow` | `Honey300` #F6BC2F | `Honey200` #FFD688 |
| `primaryOrange` | `Tangerine600` #C54600 | `Tangerine400` #FC823A |
| `primaryBlue` | `Blue600` #1656C6 | `Blue500` #256FEF |
| `secondaryGrey` | `Charcoal100` #E8E8E8 | `Charcoal800` #4B4B4B |
| `secondaryGreen` | `Green100` #D8F5DF | `Green800` #12522E |
| `secondaryPurple` | `Purple100` #F2ECFF | `Purple800` #3C2C5F |
| `secondaryTeal` | `Teal100` #E5F3F3 | `Teal800` #034F50 |
| `secondaryPink` | `Pink100` #FFEDF3 | `Pink800` #770229 |
| `secondaryYellow` | `Honey050` #FDF2DC | `Honey800` #6B4100 |
| `secondaryOrange` | `Tangerine100` #FEE2D4 | `Tangerine800` #823006 |
| `secondaryBlue` | `Blue050` #EFF4FE | `Blue800` #14346B |
---

## 6. Brand theming — the `theme` slot `SOURCE`

`ThemeColorScheme` is the **single brandable slot**. It carries ten steps plus `accentColor`, and every "brand" role in every other group points at it by reference:

```
text.brand            → themeColorScheme.v500
icon.brand            → themeColorScheme.v500
surface.brand         → themeColorScheme.v500
surface.selection     → themeColorScheme.v050
border.brand          → themeColorScheme.v500 (light) / v300 (dark)
border.selection      → themeColorScheme.v500 (light) / v100 (dark)
button.primaryBackground        → themeColorScheme.v500
button.primaryBackgroundPressed → themeColorScheme.v600 (light) / v200 (dark)
stepper.primaryBackground       → themeColorScheme.v500
stepper.secondaryBackground     → themeColorScheme.v050
SushiTag default background     → colors.theme.accentColor
Text selection handle/highlight → theme.v500 / theme.v200
```

Swap `themeColorScheme` and the entire product re-skins. **This is the extension point.** Twenty pre-built variants ship:

`Avacado · Blue · Brown · Charcoal · Cider · Gold · Green · Grey · Honey · Indigo · Lime · Onion · Orange · Pink · Purple · Red · Slate · Tangerine · Teal · Yellow`

Each is a pair of functions, e.g. `sushiTealLightColorScheme()` / `sushiTealDarkColorScheme()`, in `foundation/colorscheme/Sushi<Name>ColorScheme.kt`.

**Red is the default** — `sushiDefaultLightColorScheme() = sushiRedLightColorScheme()`.

### Red's dark-mode substitution `SOURCE`

The Red scheme is the only one whose dark variant re-points a step:

| | light | dark |
|---|---|---|
| `theme.v500` | `Red500` (theme-aware ColorSpec) | **`Red600` raw** `#CF4A57` |
| `theme.accentColor` | `Red500` | **`Red600` raw** `#CF4A57` |

`INFERRED` — `#EF4F5F` at full saturation on a `#17171C` ground is uncomfortably hot; `#CF4A57` is the calibrated substitute. Any port that re-derives dark brand values mechanically will get this wrong.

### `theme` vs `base.theme` `SOURCE`

`colors.theme.*` returns theme-aware `ColorSpec`s. `colors.base.theme.*` returns **raw, scheme-invariant** ones. Components use both, and the choice is meaningful:

| Component | Uses | Effect |
|---|---|---|
| `SushiCheckBox` checked box | `colors.base.theme.v600` | the *same* hue in light and dark |
| `SushiSwitch` checked thumb | `colors.base.theme.v500` | same hue in both |
| `SushiSwitch` checked track | `colors.base.theme.v300` | same hue in both |
| `SushiSnackbar` action | `colors.base.theme.v600` | same hue in both (on an inverse surface, which already flips) |
| `SushiButton` background | `colors.button.primaryBackground` → `theme.v500` | flips with the scheme |

`INFERRED` — the rule is: **when a brand colour sits on a surface that itself inverts (a snackbar, a control against an inverting ground), pin it with `base.theme`; when it sits on a normal surface, let it adapt via `theme`.**

---

## 7. Rating colour systems — there are two `SOURCE`

This trips people up. Sushi has **two unrelated rating colour ramps**.

### 7.1 `colors.rating.*` — the 1-to-5 star ramp

`RatingColorScheme` is **never overridden** by `sushiLightColorScheme()` / `sushiDarkColorScheme()`. It always uses the theme-aware defaults from `Color.kt`:

| Role | Light | Dark |
|---|---|---|
| `one` | `Red600` `#CF4A57` | `Red300` `#FFB1C0` |
| `two` | `Yellow500` `#D6A600` | `Yellow200` `#F9E190` |
| `three` | `Lime500` `#97C24E` | `Lime400` `#B6E06C` |
| `four` | `Lime700` `#5E7A2C` | `Lime200` `#DFF5BA` |
| `five` | `Lime900` `#2A331B` | `Lime050` `#F7FEEA` |
| `unchecked` | `Grey500` `#9197A6` | `Slate400` `#95959D` |

The ramp runs **red → yellow → lime → progressively darker lime**. Note the top of the scale gets *darker*, not brighter — 5★ is near-black-green. `INFERRED` — this reads as "authoritative/premium" rather than "loud", and it means a 5★ badge has enough contrast for white text.

`SushiRatingBar` does **not** consume this palette (it uses vector drawables with a baked-in `#F9CB2F`). The ramp is for badges and score chips.

### 7.2 `colors.res.*` — the restaurant-rating badge ramp

A *different* ramp, banded by score:

| Role | Light | Dark |
|---|---|---|
| `background50` | `Green800` #12522E | `Green800` #12522E |
| `background45` | `Green700` #1D653C | `Green700` #1D653C |
| `background40` | `Green600` #108145 | `Green600` #108145 |
| `background35` | `Green500` #009A51 | `Green500` #009A51 |
| `background30` | `Yellow400` #E4B925 | `Yellow500` #D6A600 |
| `background25` | `Orange400` #ED8449 | `Orange400` #ED8449 |
| `background20` | `Orange400` #ED8449 | `Orange400` #ED8449 |
| `background15` | `Orange400` #ED8449 | `Orange400` #ED8449 |
| `background00` | `Grey500` #9197A6 | `Slate500` #62626A |
| `backgroundNew` | `Green100` #D8F5DF | `Green800` #12522E |
| `borderNew` | `Green300` #7FD99A | `Green600` #108145 |
| `label` | `White` #FFFFFF | `Slate100` #F4F4F5 |
| `labelNew` | `Green600` #108145 | `Green200` #B1EAC2 |
Read `background50` as "rating 5.0", `background45` as "4.5", down to `background00` ("unrated"). Green above 3.5, Yellow at 3.0, Orange at 2.5 and below, Grey for unrated. `backgroundNew` / `borderNew` / `labelNew` are the "New on the platform" variant — a light green chip with a green label instead of a solid badge with a white label.

This is a **genuinely reusable food-commerce pattern**; see [../patterns/food-commerce.md](../patterns/food-commerce.md).

### 7.3 `colors.dish.*` — the dish-rating chip

| Role | Light | Dark |
|---|---|---|
| `background` | `Yellow050` #FFF9E5 | → `surfaceColorScheme.secondary` |
| `border` | `Yellow200` #F9E190 | → `borderColorScheme.intense` |
| `icon` | `Yellow400` #E4B925 | `Yellow200` #F9E190 |
A yellow-tinted chip (background/border/icon) for dish-level ratings, distinct from restaurant ratings. In dark mode it degrades to the generic secondary surface with an intense border rather than staying yellow.

### 7.4 `colors.crystal.*` and `colors.aerobar.*` — live order tracking

| Role | Light | Dark |
|---|---|---|
| `ontime` | `Green600` #108145 | `Green800` #12522E |
| `delay` | `White` #FFFFFF | `Slate800` #202027 |
| `rain` | `Indigo500` #2C3875 | `Indigo800` #192045 |
| `polylineAerialCurved` | `Black` #1C1C1C | `Slate200` #EAEAEB |
"Crystal" is Zomato's live-order-tracking map surface: `ontime` (green), `delay`, `rain` (indigo — a weather-delay state), `polylineAerialCurved` (the route line).

| Role | Light | Dark |
|---|---|---|
| `default` | `Charcoal900` #2E2E2E | `Charcoal900` #2E2E2E |
| `success` | `Green600` #108145 | `Green600` #108145 |
| `error` | `Tangerine600` #C54600 | `Tangerine600` #C54600 |
| `warning` | `Honey300` #F6BC2F | `Honey300` #F6BC2F |
| `discover` | `Blue500` #256FEF | `Blue500` #256FEF |
| `accentDefault` | `Charcoal050` #F0F0F0 | `Charcoal800` #4B4B4B |
| `accentSuccess` | `Green100` #D8F5DF | `Green800` #12522E |
| `accentWarning` | `Honey100` #FBE5B6 | `Honey800` #6B4100 |
| `accentError` | `Tangerine100` #FEE2D4 | `Tangerine800` #823006 |
| `accentDiscover` | `Blue100` #DEE9FE | `Blue900` #122340 |
"Aerobar" is the persistent order-status strip. It defines a **five-state status vocabulary** — `default` / `success` / `error` / `warning` / `discover` — each with a solid colour and an `accent*` tint. Note `error` here is **Tangerine600**, `warning` is **Honey300** and `default` is **Charcoal900** — a different palette from the generic `text.error`/`surface.warning` roles. `INFERRED` — a persistent strip needs colours that survive being tiled edge-to-edge across a screen, so it uses more muted, less alarming hues than an inline error.

No `Aerobar` or `Crystal` composable ships in this repository. These are colour-only.

---

## 8. Placeholder values — DO NOT USE `SOURCE`

Several roles are stubbed to `White` in **both** schemes and carry the source comment:

> `// ctodo: Fix with actual values, after defaults are merged in View sushi.`

**Fully stubbed groups:** `colors.shimmer` (start/end), `colors.slider` (all 10), `colors.filter` (all 8).

**Stubbed individual roles:**

| Group | Roles |
|---|---|
| `text` | `light`, `accentPink`, `discover` |
| `icon` | `light`, `enable`, `accentPink`, `accentTeal`, `discover` |
| `surface` | `backgroundDark`, `default`, `deepened`, `errorDark`, `brandOnlyLight`, `successDark`, `accentGrey`, `accentTangerine`, `discover` |
| `border` | `dark`, `accentWhite` |
| `button` | all 11 `tertiary*` roles |

Two things follow:

1. **These are not design decisions.** A port must not treat "white" as the intended value. Either omit the role or derive a sensible value and mark it `RECOMMENDED`.
2. **`colors.shimmer` is a trap.** `SushiShimmerDefaults` correctly ignores it and uses `surface.shimmer` (`Grey200`/`Slate700`) and `surface.primary` instead. Follow the component, not the token group.

`INFERRED` — the presence of populated `SliderColorScheme`, `FilterColorScheme` and `AerobarColorScheme` shapes with no matching composables indicates the colour layer was ported ahead of the components from Zomato's older View-based Sushi. Treat those groups as a roadmap.

---

## 9. Contrast `INFERRED`

The repository contains **no contrast tooling, no WCAG assertions and no contrast tests**. The ratios below were computed from the extracted hexes for this knowledge base (`INFERRED`, not `SOURCE` — Sushi never states them).

Foreground on **`White`** (light mode):

| Token | Hex | Ratio | WCAG AA body (4.5:1) | AA large (3:1) |
|---|---|---|---|---|
| `text.default` | `#1C1C1C` | 17.04 | pass | pass |
| `text.primary` | `#293142` | 13.03 | pass | pass |
| `text.secondary` | `#596378` | 6.03 | pass | pass |
| `text.tertiary` | `#767C8F` | 4.16 | **fail** | pass |
| `text.quaternary` | `#9197A6` | 2.92 | **fail** | **fail** |
| `text.disabled` | `#AFB4C0` | 2.08 | **fail** | **fail** |
| `text.error` `Orange600` | `#CC511C` | 4.41 | borderline | pass |
| `text.offer` `Blue500` | `#256FEF` | 4.57 | pass | pass |
| `text.success` `Green500` | `#009A51` | 3.66 | **fail** | pass |
| `text.warning` `Yellow500` | `#D6A600` | 2.25 | **fail** | **fail** |

Label on a filled brand button (default Red scheme):

| Pair | Ratio | Verdict |
|---|---|---|
| `White` on `Red500` `#EF4F5F` (light) | 3.53 | passes AA-large only. Button labels are 13–16 sp, so **only the Large size (16 sp) clears it**. |
| `White` on `Red600` `#CF4A57` (dark) | 4.40 | borderline AA |

Dark mode: `text.primary` `#F4F4F5` on `surface.primary` `#202027` = **14.73:1** — comfortable.

Conclusions to carry into a port:

- **`text.tertiary`, `text.quaternary` and `text.disabled` are not body-text colours.** Treat them as metadata/large-text only.
- **`text.warning` (`Yellow500`, 2.25:1) fails badly on white.** Never use it for text on a light surface; it is a fill colour. Use `text.accentYellow` (`Yellow600`) or darker if you need warning *text*.
- The brand button barely clears AA-large. Sushi ships it anyway; a port should either darken the brand or enlarge the minimum button label.

`RECOMMENDED` — a Flutter port should add a contrast unit test over the semantic map and treat `text.quaternary` and `text.disabled` as non-content colours.

---

## 10. Naming conventions `SOURCE`

| Pattern | Example | Meaning |
|---|---|---|
| `<Family><Step>` | `Red500`, `Grey050` | raw token; step zero-padded to **three** digits |
| `colors.<family>.v<Step>` | `colors.red.v500` | theme-aware palette |
| `colors.base.<family>.v<Step>` | `colors.base.theme.v600` | raw, scheme-invariant |
| `colors.<group>.<role>` | `colors.text.primary` | semantic |
| `…Intense` | `surface.accentGreenIntense` | the stronger sibling of an accent |
| `…Inverse` | `text.inverse`, `surface.inverse` | intended for the opposite ground |
| `…OnlyLight` | `text.brandOnlyLight` | brand hue in light, neutral in dark |
| `…Pressed` / `…Disabled` | `button.ghostLabelPressed` | interaction state |
| `accent<Hue>` | `border.accentBlue` | hue-tinted, non-semantic |
| `ColorVariation.Variation500` | | public enum uses **un-padded** ints (50, 100 … 900) |

**Padding inconsistency to watch:** raw tokens and theme properties use `050`; `ColorVariation`, `SushiIconSize.Size50` and `SushiTextType.Regular50` use `50`. Pick one in a port and stick to it.

---

## 11. Porting checklist `RECOMMENDED`

1. Port the **raw family ramps** verbatim from `colors.json` — 22 families × 10 steps.
2. Port the **two semantic maps** (light, dark) as separate constant maps keyed by role. Do not try to derive dark from light.
3. Port the **brand slot** as a parameter, not a constant, and ship at least the Red default.
4. Reproduce **`base.theme` vs `theme`** — i.e. keep both a scheme-invariant and a scheme-aware handle on the brand ramp.
5. Reproduce **`SushiColorData`'s name+tint addressing** if you have any server-driven UI.
6. **Skip** the placeholder groups (`shimmer`, `slider`, `filter`, `button.tertiary*` and the individually stubbed roles).
7. **Skip** `ColorSchemeTypeAdaptedColorSpec`'s bit packing.
8. **Add** what Sushi lacks: contrast tests, and an explicit decision on `text.quaternary`.

See [../flutter/flutter-porting-guide.md](../flutter/flutter-porting-guide.md) §Colours for the concrete shape.

---

## 12. Discrepancies between docs and implementation

| Documentation says | Implementation | Prefer |
|---|---|---|
| `mkdocs-website/docs/foundations/theme.md`: `SushiTheme.colors.background.primary` | There is no `colors.background` group. The correct path is `colors.surface.backgroundPrimary`. | implementation |
| `mkdocs-website/docs/foundations/theme.md`: `SushiTheme(colorScheme = …, typography = …, shapes = …)` | `SushiTheme` has **no `shapes` parameter**. Its parameters are `colorScheme`, `typography`, `dimens`, `fontSizeMultiplier`, `colorTokenMapper`, `iconFontFamily`, `defaultIconSet`. | implementation |
| `mkdocs-website/docs/foundations/theme.md`: `import com.zomato.sushi.compose.theme.SushiTheme` | The package is `com.zomato.sushi.compose.foundation`. | implementation |
| `foundations/color-scheme.md` lists "primary, secondary, error, background, surface" as the palette roles | The real groups are text / icon / surface / border / button / stepper / tag / rating / res / dish / crystal / aerobar / shimmer / slider / filter. The doc describes a Material-shaped system that Sushi does not have. | implementation |
| Blog lists the built-in schemes and omits Slate | 20 schemes ship, including Slate. | implementation |
