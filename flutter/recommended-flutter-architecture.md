# Recommended Flutter Architecture

> Evidence: `RECOMMENDED` throughout, derived from the Sushi findings in [../architecture.md](../architecture.md).
> Concept translation: [flutter-porting-guide.md](flutter-porting-guide.md).
>
> This is a proposal grounded in what Sushi's architecture demonstrably gets right, plus fixes for what it demonstrably gets wrong. It is **not** a description of Sushi.

---

## 1. What the structure has to satisfy

Six requirements fall directly out of the extraction:

| # | Requirement | Comes from |
|---|---|---|
| 1 | **A non-UI token layer.** Domain and networking code must be able to name a colour without importing Flutter. | `sushi-core` has no Compose dependency ([architecture.md §2](../architecture.md)) |
| 2 | **Exactly one read path for tokens.** No second way to get a colour. | `SushiTheme` is the only public accessor; the locals are `internal` |
| 3 | **A continuous extension gradient** — brand swap → scheme override → per-token → per-call. Every step costs about one line. | [architecture.md §8](../architecture.md) |
| 4 | **Components hold no business state.** | every Sushi props field is caller-supplied |
| 5 | **Patterns are app-level, not design-system-level.** | Sushi ships 31 primitives and no `RestaurantCard` ([design-principles.md §B8](../principles/design-principles.md)) |
| 6 | **The gaps must be filled, not inherited**: accessibility, layout/breakpoints, motion tokens, a shape scale, named type roles. | [accessibility.md](../foundations/accessibility.md), [layout.md](../patterns/layout.md), [motion.md](../foundations/motion.md), [shapes.md](../foundations/shapes.md), [typography.md](../foundations/typography.md) |

---

## 2. Package structure

Three packages, because requirement 1 needs a hard boundary:

```
packages/
├── sushi_tokens/          ← pure Dart. NO flutter dependency.
├── sushi_ui/              ← Flutter. depends on sushi_tokens.
└── sushi_patterns/        ← optional. app-level compositions. depends on sushi_ui.
```

If three packages is too much ceremony, collapse to **two** (`sushi_tokens` + `sushi_ui`) and keep patterns in the app. Do **not** collapse to one — the pure-Dart boundary is the point.

---

## 3. `sushi_tokens` — pure Dart

```
sushi_tokens/lib/
├── sushi_tokens.dart                  // barrel
└── src/
    ├── color/
    │   ├── raw_colors.dart            // GENERATED from data/colors.json
    │   ├── color_family.dart          // ColorFamily + Step enum (050…900)
    │   ├── color_name.dart            // 29 lowercase ids — the server-driven vocabulary
    │   └── color_token.dart           // SushiColorToken — the sushi-core analogue
    ├── typography/
    │   ├── font_weight.dart           // light…extraBold + label strings
    │   └── size_scale.dart            // 10,12,13,14,16,18,20,22,25,28
    ├── space/spacing_scale.dart
    ├── shape/radius_scale.dart
    ├── motion/motion_scale.dart
    └── icon/icon_codes.dart           // GENERATED from data/icons.json
```

**Rules**
- No `import 'package:flutter/…'` anywhere. Colours are plain `int` ARGB here; `sushi_ui` wraps them in `Color`.
- `raw_colors.dart` and `icon_codes.dart` are **generated**. Commit them, but never hand-edit — mirror Sushi's `// Generated file. DO NOT EDIT.` header.
- This is where a networking layer or a server-driven-UI payload model depends.

---

## 4. `sushi_ui` — the design system

```
sushi_ui/lib/
├── sushi_ui.dart
└── src/
    ├── theme/
    │   ├── sushi_theme.dart           // the SushiTheme.of facade + SushiThemeScope
    │   ├── sushi_theme_data.dart      // bundles every extension
    │   └── material_bridge.dart       // neutralises Material (splash, tint, card, selection)
    │
    ├── foundation/                    // ← one ThemeExtension per concern
    │   ├── colors/
    │   │   ├── sushi_colors.dart              // the extension
    │   │   ├── groups/                        // text/icon/surface/border/button/stepper/tag/
    │   │   │                                  //   rating/res/dish/crystal/aerobar
    │   │   ├── schemes/light_scheme.dart      // the complete LIGHT semantic map
    │   │   ├── schemes/dark_scheme.dart       // the complete DARK semantic map
    │   │   └── brands/                        // red.dart, teal.dart, … one per brand ramp
    │   ├── typography/sushi_typography.dart   // 60 primitives + named roles
    │   ├── spacing/sushi_spacing.dart
    │   ├── shapes/sushi_shapes.dart           // ← a real scale. Sushi has none.
    │   ├── elevation/sushi_elevation.dart     // ← named tiers + the dark-mode no-op
    │   ├── motion/sushi_motion.dart           // ← real tokens. Sushi has none.
    │   └── breakpoints/sushi_breakpoints.dart // ← Sushi has none.
    │
    ├── state/
    │   ├── interaction_state.dart     // the enum
    │   └── state_colors.dart          // the resolver (patterns/states.md §9)
    │
    ├── a11y/
    │   ├── touch_target.dart          // SushiTouchTarget — 48dp gesture, unchanged visual
    │   ├── focus_ring.dart            // border.inverse @ 2dp
    │   └── announce.dart              // liveRegion helpers
    │
    ├── util/
    │   ├── shimmer.dart · scale_on_press.dart · shake.dart
    │   ├── sushi_shadow.dart          // null in dark mode
    │   ├── gradient_border.dart · dashed_border.dart
    │   └── grayscale.dart
    │
    ├── shapes/
    │   ├── squircle_border.dart · ticket_border.dart · tooltip_border.dart
    │   └── corner_config.dart         // the additive per-corner helper — worth porting
    │
    ├── markdown/                      // only if server-driven
    │   ├── parser.dart
    │   └── processors/                // KEEP THE ORDER: gradient, bold, italic, strike,
    │                                  //   weight, color, background, link, underline
    │
    ├── icons/sushi_icons.dart         // re-export + SushiIconSize + textScaler helper
    │
    └── components/
        ├── text/ · icon/              // ← build these FIRST
        ├── button/ · stepper/
        ├── card/ · tag/ · divider/
        ├── checkbox/ · radio/ · switch/
        ├── text_field/ · otp_field/
        ├── image/ · animation/ · media/
        ├── loader/ · shimmer/ · snackbar/ · indicator/
        ├── dialog/ · bottom_sheet/ · dropdown/ · tooltip/
        ├── pager/ · view_flipper/ · rating_bar/
        └── scaffold/
```

### Why each layer exists

| Layer | Why |
|---|---|
| `theme/` | requirement 2 — the single read path, plus the Material neutralisation that Sushi does inside `SushiTheme()` |
| `foundation/` | the token bundles; one `ThemeExtension` per concern so `InheritedModel` can rebuild narrowly |
| `state/` | the abstraction Sushi lacks; every component resolves through it |
| `a11y/` | the fixes Sushi needs, in one place so they are consistently applied |
| `util/` | Sushi's `modifiers/` — behaviour that is not a component |
| `shapes/` | custom `ShapeBorder`s |
| `components/` | the primitives. **Never** a `RestaurantCard`. |

---

## 5. `sushi_patterns` — where product compositions live

```
sushi_patterns/lib/src/
├── commerce/    restaurant_card · dish_row · rating_badge · price_row · coupon_card
├── lists/       divider_list · card_list · list_row
├── nav/         app_bar · bottom_nav · tab_bar
├── feedback/    empty_state · error_state · skeleton_list
└── layout/      page_scaffold · section · responsive_grid
```

**This separation is the single most important structural decision.** Sushi does not ship a restaurant card, and that is why it is reusable. If a `RestaurantCard` lives in your design system, you cannot change it without a design-system release. Keep patterns in a package that depends on the design system, never the reverse.

---

## 6. Token flow

```
sushi_tokens/raw_colors.dart          Color(0xFFEF4F5F)
        │
        ▼
foundation/colors/schemes/*.dart      SushiTextColors(primary: raw.grey900, …)
        │                             TWO complete maps. Dark is NOT derived.
        ▼
theme/sushi_theme_data.dart           ThemeData(extensions: [SushiColors(...), …])
        │
        ▼
SushiTheme.colorsOf(context).text.primary
        │
        ▼
state/state_colors.dart               resolve({pressed, disabled, …})
        │
        ▼
components/button/sushi_button.dart
```

**Never duplicated:**

| Thing | Lives exactly once |
|---|---|
| a raw ARGB literal | `sushi_tokens/raw_colors.dart` |
| a semantic role → raw mapping | `schemes/light_scheme.dart` and `schemes/dark_scheme.dart` |
| a per-size lookup table | that component's `_defaults.dart` |
| the state precedence rule | `state/state_colors.dart` |
| the shadow-in-light-only rule | `util/sushi_shadow.dart` |
| the 48 dp target rule | `a11y/touch_target.dart` |
| an icon codepoint | `sushi_tokens/icon_codes.dart` (generated) |

If any of these appears twice, the port has already started to drift.

---

## 7. Semantic tokens — the two-layer rule

Sushi has raw tokens and semantic roles, but **no named type roles** and **no named shape scale**. Fix both, without removing the primitives.

```dart
class SushiTypography extends ThemeExtension<SushiTypography> {
  // Layer 1 — primitives (60). The server-driven path.
  final TextStyle regular050, regular100, …, extraBold900;

  // Layer 2 — named roles. RECOMMENDED addition; hand-written UI uses these.
  TextStyle get displayL => bold900;    TextStyle get titleL  => semiBold500;
  TextStyle get titleM   => semiBold400; TextStyle get bodyL  => regular400;
  TextStyle get bodyM    => regular300;  TextStyle get bodyS  => regular200;
  TextStyle get labelM   => regular300;  TextStyle get caption=> regular100;
}
```

**Rule for callers:** app code uses layer 2. Only the server-driven resolver touches layer 1.

Same for shapes:

```dart
class SushiShapes extends ThemeExtension<SushiShapes> {
  final double inline = 4, control = 8, surface = 12, overlay = 28;
  ShapeBorder get pill => const StadiumBorder();
}
```

---

## 8. Light and dark

Follow Sushi exactly on the mechanics, because they are right:

```dart
final light = SushiThemeData.light(brand: SushiBrand.red);
final dark  = SushiThemeData.dark (brand: SushiBrand.red);

MaterialApp(theme: light.toThemeData(), darkTheme: dark.toThemeData());
```

| Rule | Why |
|---|---|
| **Two complete semantic maps.** Never derive dark from light. | Sushi's dark scheme is not an inversion — Grey becomes Slate, mid-tones compress, surfaces get *lighter* |
| **`isDark` is a field on the token bundle**, not `Theme.of(context).brightness` | so a dark-on-light island (a snackbar, a tooltip) can carry its own scheme |
| **Shadows null in dark mode** | `Modifier.sushiShadow` |
| **Light separates with hairlines; dark separates with luminance** | [elevation.md §3](../foundations/elevation.md) |
| **Brand is a parameter, not a constant** | one swappable slot re-skins everything |
| **Keep `base.<family>` alongside the adaptive palette** | controls on inverting surfaces need the scheme-invariant hue |

---

## 9. Brand theming

```dart
@immutable
class SushiBrand {
  final Color v050, v100, v200, v300, v400, v500, v600, v700, v800, v900, accent;
  const SushiBrand({...});
  static const red  = SushiBrand(v500: Color(0xFFEF4F5F), …);
  static const teal = SushiBrand(v500: Color(0xFF119199), …);
}
```

Everything brand-coloured references `brand.vNNN` — never a raw literal:

```
text.brand · icon.brand · surface.brand · surface.selection(v050)
border.brand · border.selection · button.primaryBackground
button.primaryBackgroundPressed(v600 light / v200 dark)
stepper.primaryBackground · stepper.secondaryBackground(v050)
tag default background · text-selection handle/highlight
```

Reproduce **Red's dark substitution** (`v500 → Red600 #CF4A57`) as a per-brand override hook. Brands are not mechanically derivable; each needs a hand-tuned dark ramp.

---

## 10. How components consume tokens

```dart
class SushiButton extends StatefulWidget {
  final String? text;
  final SushiButtonType type;
  final SushiButtonSize size;
  final VoidCallback? onPressed;
  final Widget Function(BuildContext, bool isPressed)? contentBuilder;
  const SushiButton({super.key, this.text, this.type = SushiButtonType.solid,
                     this.size = SushiButtonSize.medium, this.onPressed, this.contentBuilder});
}

class _SushiButtonState extends State<SushiButton> {
  bool _pressed = false;

  @override
  Widget build(BuildContext context) {
    final c  = SushiTheme.colorsOf(context);
    final t  = SushiTheme.typeOf(context);
    final sp = SushiTheme.spacingOf(context);
    final spec = _buttonSpec[widget.size]!;                 // the *Defaults lookup table

    final states = <SushiInteractionState>{
      if (widget.onPressed == null) SushiInteractionState.disabled,
      if (_pressed) SushiInteractionState.pressed,
    };

    return SushiTouchTarget(                                // ← the a11y fix Sushi lacks
      minSize: 48,
      child: Semantics(
        button: true, enabled: widget.onPressed != null, label: widget.text,
        child: Listener(
          onPointerDown:   (_) => setState(() => _pressed = true),
          onPointerUp:     (_) => setState(() => _pressed = false),
          onPointerCancel: (_) => setState(() => _pressed = false),
          child: DecoratedBox(
            decoration: BoxDecoration(
              color: c.button.background(widget.type).resolve(states),
              borderRadius: BorderRadius.circular(SushiTheme.shapesOf(context).control),
              border: …,
            ),
            child: …,
          ),
        ),
      ),
    );
  }
}
```

Five invariants:
1. Read tokens from `context`, never from a global.
2. Resolve state through the shared resolver, never ad hoc.
3. Per-size values come from a `const` lookup table (Sushi's `*Defaults`).
4. Every interactive component goes through `SushiTouchTarget` and `Semantics`.
5. **No animation on state colour.**

---

## 11. How feature code consumes the design system

```dart
// ✅ tokens from the theme, primitives from sushi_ui, composition in the app
Widget build(BuildContext context) {
  final c = SushiTheme.colorsOf(context);
  final t = SushiTheme.typeOf(context);
  final sp = SushiTheme.spacingOf(context);
  return Padding(
    padding: EdgeInsets.all(sp.base),
    child: SushiText(restaurant.name, style: t.titleM, color: c.text.primary),
  );
}

// ❌ never
Text(name, style: TextStyle(fontSize: 14, color: Color(0xFF293142)))
```

**Lint this.** A custom analyzer rule (or a CI grep) banning `Color(0x` and bare `TextStyle(fontSize:` outside `sushi_tokens` is the cheapest way to stop drift.

---

## 12. Testing

| Test | Guards |
|---|---|
| **Golden tests**, every component × {light, dark} × {default, pressed, disabled} | Sushi has screenshot tests for only 9 of 31 components |
| **Contrast tests** over the semantic map | Sushi has none; `text.tertiary` and below already fail AA |
| **Semantics tests** (`meetsGuideline(textContrastGuideline)`, `androidTapTargetGuideline`) | the whole §11 fix list |
| **Token-generation tests** — regenerate from `data/*.json` and diff | prevents hand-editing generated files |
| **Text-scale tests** at 2.0× | Sushi's relative line height makes this pass; a fixed height would not |

---

## 13. Code generation

Generate, do not hand-write. [`tools/gen_flutter.py`](../tools/gen_flutter.py) implements this table (`--out` to target your package, `--check` for CI):

| Output | Input |
|---|---|
| `sushi_tokens/src/color/raw_colors.dart` | `data/colors.json → families` |
| `foundation/colors/schemes/{light,dark}_scheme.dart` | `data/colors.json → semantic` |
| `sushi_tokens/src/icon/icon_codes.dart` | `data/icons.json` (1,179 entries) |
| `foundation/typography/sushi_typography.dart` (the 60 primitives) | `data/typography.json` |
| `foundation/space/spacing_scale.dart` | `data/spacing.json` |

Mirror Sushi's icon pipeline: **one source of truth generating both code and docs.** That pipeline is the mature part of Sushi's tooling; the hand-written component docs are the part that drifted.

---

## 14. Migration order

Mirrors [flutter-porting-guide.md §15](flutter-porting-guide.md), expressed as milestones:

| Milestone | Contents | Done when |
|---|---|---|
| **M1 Tokens** | `sushi_tokens` + all `ThemeExtension`s + the Material bridge | a screen can be built with hard-coded widgets but themed colours |
| **M2 Primitives** | `SushiText`, `SushiIcon`, the state resolver, `SushiTouchTarget`, the focus ring | text and icons scale correctly at 2.0× text size |
| **M3 Core** | Button, Card, Tag, Divider, Shimmer, Loader | a static list screen renders end to end |
| **M4 Inputs** | TextField, OTP, CheckBox, Radio, Switch — with the a11y fixes | a form screen passes semantics tests |
| **M5 Commerce** | Stepper, RatingBar, the `res`/`dish`/`aerobar` palettes | a dish row with add-to-cart works |
| **M6 Overlays** | Dialog, BottomSheet, DropDown, Tooltip, Snackbar (**live region**) | a full flow is navigable by screen reader |
| **M7 Layout** | breakpoints, max content width, section spacing, app bar, bottom nav | the app is usable on a tablet |
| **M8 Patterns** | `sushi_patterns` compositions | feature teams stop writing raw `Container`s |
| **M9 Optional** | markdown engine, server-driven colour/icon resolution | only if needed |

---

## 15. Summary — what changes from Sushi

| Keep | Change | Add |
|---|---|---|
| 4-layer colour architecture | 4 button impls → 1 widget + enum | named type roles |
| two complete light/dark maps | `SushiCard`'s odd API → harmonised | a named shape scale |
| single brandable slot | props-only API → named params + a props factory | motion tokens |
| `base.theme` vs `theme` | spacing names → ordered | breakpoints + max content width |
| the irregular sp ladder | `Modifier.contentDescription` → `testIdentifier` | a shared state resolver with `hovered` |
| 1.2 relative line height | | 48 dp touch targets |
| zero letter spacing | | a visible focus ring |
| the spacing ramp and density | | live regions for snackbar and errors |
| disabled = token, never opacity | | stepper semantics |
| instant press feedback | | reduced-motion support |
| critically damped spring | | contrast tests + golden tests |
| shadows off in dark mode | | a layout layer |
| ripple only on contained surfaces | | required icon `semanticLabel` |
| icons scaling with text | | a debug fallback for bad icon codes |
| shimmer on the real layout | | |
| `offer` and `discover` as semantic states | | |
| a small library + app-level patterns | | |
| the pure-Dart token package | | |
