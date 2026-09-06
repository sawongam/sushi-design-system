# AI Design System Guide — How to use this knowledge base

> **Read this first.** It is the instruction document for an AI coding agent building UI from the extracted Sushi design system.
> Machine-readable entry point: [`design-system.json`](design-system.json)

---

## 0. What this knowledge base is, in one paragraph

Sushi is Zomato's Compose Multiplatform design system. This knowledge base is a **complete extraction of its mechanics** — 22 colour families, ~280 semantic colour roles, a 60-token type matrix, an 11-step spacing ramp, 31 components, 1,179 icons — with every value traced to a source file, and every gap and bug recorded. It exists so you can implement a **Sushi-inspired design system in Flutter** without reading the Kotlin repository.

It is **not** a licence to clone Zomato. See §9.

---

## 1. The evidence labels — obey them

Every claim in this knowledge base carries one of four labels. **Treat them as different kinds of truth.**

| Label | Means | Your obligation |
|---|---|---|
| **`SOURCE`** | read directly from the Kotlin implementation | Use it as fact. Do not second-guess a number labelled `SOURCE`. |
| **`DOCUMENTED`** | stated in Zomato's repository documentation | Use it for *intent*. Where it conflicts with `SOURCE`, **`SOURCE` wins** — the docs have measurably drifted. |
| **`INFERRED`** | a conclusion drawn from repeated implementation patterns | Reasonable, but **never present it as official Zomato guidance.** Say "the implementation suggests…", not "Sushi's principle is…". |
| **`RECOMMENDED`** | a proposal for a Flutter port, not present in Sushi | Clearly a design decision *you* are making. Flag it as such to the user. |

**Never blur these in your output.** If a user asks "what is Sushi's section spacing?", the honest answer is: *Sushi does not define one; 12 dp is the observed value for section gaps (`INFERRED`), and 24 dp is a recommendation (`RECOMMENDED`)*.

---

## 2. Hard rules

### R1 — Read foundations before writing any UI
Before generating a single widget, load the relevant foundation document. In order of how often you will need them:

1. [`foundations/colors.md`](foundations/colors.md) — the four-layer architecture and the semantic role map
2. [`foundations/typography.md`](foundations/typography.md) — the 60-token matrix and why there are no named roles
3. [`foundations/spacing.md`](foundations/spacing.md) — the non-grid ramp
4. [`patterns/states.md`](patterns/states.md) — the state model
5. [`components/component-matrix.md`](components/component-matrix.md) — what exists

### R2 — Never invent a value when a token exists
```
❌  Color(0xFF2A3142)          ✅  colors.text.primary
❌  fontSize: 15               ✅  typography.regular300   (14sp — 15 is not on the scale)
❌  padding: 14                ✅  spacing.base (12) or spacing.extra (16)
❌  borderRadius: 10           ✅  shapes.control (8) or shapes.surface (12)
❌  Duration(milliseconds: 300)✅  motion.medium (600) or motion.short (250)
```
If a value you want is not on a scale, **the correct move is to pick the nearest scale value**, not to add a step. The scales are deliberately irregular; adding "the missing 15 sp" destroys the tuning.

### R3 — Prefer semantic tokens to raw tokens
```
❌  colors.grey.v900           ✅  colors.text.primary
❌  colors.red.v500            ✅  colors.button.primaryBackground   (or brand.v500)
❌  colors.grey.v200           ✅  colors.border.moderate
```
Semantic tokens carry light/dark divergence and brand-swap behaviour. Raw tokens do not. Reach for a raw token only when no semantic role exists — and then note it.

**Exception worth knowing:** `colors.base.<family>` is the deliberately *scheme-invariant* handle. Selection controls use `base.theme` so a checkbox does not change hue when the user switches to dark mode. That is intentional, not a mistake.

### R4 — Prefer an existing component to a new one
Sushi ships **31 primitives** and no product components. Before creating anything, check whether it is a composition:

| Wanted | Compose from |
|---|---|
| search bar | `SushiTextField(leadingIcon)` + optionally `SushiViewFlipper` for the rotating hint |
| carousel | `SushiHorizontalPager` + `SushiIndicator` |
| filter chip | `SushiTag(type = CapsuleOutline/Capsule, onClick)` + selection tokens |
| loading button | `SushiButton(content = { SushiLoader(...) })` |
| skeleton list | `Modifier.shimmer` on the **real** row layout |
| empty state | `SushiAnimation` + `SushiText` + `SushiButton` |
| badge | `SushiTag(size = Nano)` positioned by the caller |
| list row | `Row` + `SushiImage` + `SushiText` + `SushiTag` + `SushiDivider` |
| rating badge | `SushiTag` + `colors.res.*` |
| coupon | `SushiCard(shape = TicketShape, dashed border)` |
| timeline | `SushiIcon` + `SushiDivider(Vertical / VerticalDotted)` |

### R5 — Respect the state model
- **Disabled is a colour token, never opacity.** Sushi never once uses `alpha` for disabled. Using `Opacity(0.38)` is the single fastest way to make a port stop looking like Sushi.
- **Press is instant.** No colour tween. Do not wrap it in an `AnimatedContainer`.
- **Precedence is `error > focused > disabled > unfocused`.**
- **Focus is `border.inverse`** (near-black / near-white), not the brand colour.
- Sushi has **no hover and no focus ring outside text inputs.** If you add them (you should, for desktop and web), label the addition `RECOMMENDED`.

### R6 — Preserve hierarchy mechanics
Hierarchy comes from, in order:
1. the **contrast ramp** — `text.primary → secondary → tertiary → quaternary → disabled`
2. the **size ramp** — 10 … 28 sp
3. weight, sparingly — `Regular` for prose and controls, `SemiBold` for compact chrome

**Not** from elevation (two values: 0 and 3) and **not** from shadow (off entirely in dark mode). In light mode, separate surfaces with a 1 dp hairline; in dark mode, with a luminance step.

### R7 — Respect the density
Sushi's defaults are 12 sp body, 1.2 line height, 12 dp margins, 25/32/48 dp buttons. That is a deliberate choice for dense commerce listings.

**Keep every token. Consider raising the defaults.** If you raise body text to 14 sp or enforce 48 dp targets, that is a `RECOMMENDED` deviation — say so.

### R8 — Do not add components to the design-system layer
A `RestaurantCard` belongs in your app or a `sushi_patterns` package, never in `sushi_ui`. Sushi's reusability comes precisely from not shipping one.

### R9 — Do not port the known bugs
Listed in [`design-system.json → known_issues_in_source`](design-system.json) and §7 below.

### R10 — When information is missing, prefer the project's own conventions
If this knowledge base says a thing is "not defined" — section spacing, breakpoints, avatar sizes, hover states — **do not invent a Sushi answer.** Use the target project's existing conventions, or make a clearly-labelled `RECOMMENDED` decision. Never say "Sushi uses X" about something Sushi does not define.

---

## 3. Reading order by task

| Task | Read, in order |
|---|---|
| **Build one screen** | `foundations/colors.md` §5 → `foundations/typography.md` §6 → `patterns/layout.md` → `components/component-matrix.md` |
| **Implement a component** | `components/component-matrix.md` → the relevant `components/*.md` → `patterns/states.md` → `data/components.json` for that entry |
| **Set up the theme** | `architecture.md` §3 → `flutter/recommended-flutter-architecture.md` §§3–4 → `data/colors.json` |
| **Get colours right** | `foundations/colors.md` in full → `data/colors.json` |
| **Get type right** | `foundations/typography.md` → `data/typography.json` |
| **Build a food-commerce UI** | `patterns/food-commerce.md` → `foundations/colors.md` §7 → `components/actions.md` (Stepper) |
| **Fix accessibility** | `foundations/accessibility.md` §11 (the priority list) |
| **Add animation** | `foundations/motion.md` → `data/motion.json` |
| **Add icons** | `foundations/iconography.md` → `data/icons.json` |
| **Plan the whole port** | `flutter/flutter-porting-guide.md` §15 → `flutter/recommended-flutter-architecture.md` §14 |

---

## 4. Token lookup — the fast path

```
A colour       → data/colors.json → semantic.<Group>.{light,dark}.<role>
A raw hex      → data/colors.json → families.<family>.steps.<step>.raw_hex
A text style   → data/typography.json → style_matrix / semantic_roles
A spacing dp   → data/spacing.json → scale
A component dp → data/dimensions.json → control_heights
A radius       → data/shapes.json → observed_radius_scale
A duration     → data/motion.json → durations_ms
An icon        → data/icons.json → icons[] (name + codepoint)
A component    → data/components.json → components[]
Everything     → design-system.json
```

---

## 5. The ten facts most likely to be got wrong

1. **Grey does not mirror onto itself in dark mode — it maps onto Slate.** `Grey050` → `Slate900`, `Grey900` → `Slate050`. There is no dark "grey".
2. **`error` is Orange, not Red.** Red is the brand, so error moved to `Orange600`. `warning` is Yellow, `success` Green, and **`offer` is Blue** — a fourth first-class status state.
3. **Card elevation defaults to 0**, and shadows are switched off entirely in dark mode.
4. **Default body text is 12 sp**, and line height is `1.2 em` on every one of the 60 styles.
5. **There is no 4pt or 8pt grid.** The ramp is `0,1,2,4,6,8,10,12,16,24,32`, and `macro`(8) < `large`(10) < `base`(12).
6. **Minimum touch targets are actively disabled** (`LocalMinimumInteractiveComponentSize = 0.dp`). Nothing in Sushi guarantees 48 dp.
7. **Ripple is off by default** and re-enabled only on Solid buttons, Outline buttons and clickable Tags.
8. **Icons are font glyphs sized in `sp`**, so they scale with the user's text-size preference. Flutter's `Icon` does not — you must scale it yourself.
9. **Disabled is never opacity.** Always a distinct colour token.
10. **`SushiStepper` acts as an "ADD" button at count 0** — tapping the *decrement* slot calls `onIncrement`.

---

## 6. Things Sushi does NOT have — do not fabricate them

| Missing | If asked |
|---|---|
| named type roles (display/heading/body) | say so; offer the `INFERRED` role map in `typography.md` §6 |
| a shape scale | one 8 dp token that components mostly ignore; offer the observed ladder |
| motion tokens | per-component constants; offer the three `INFERRED` bands |
| breakpoints, max content width, responsive anything | **nothing at all**; this is a phone-first system |
| an app bar, bottom nav, tabs, FAB | not shipped |
| a list / list-item component | not shipped |
| an avatar, badge, banner, accordion | not shipped |
| determinate progress | **nothing** — no progress value on any component |
| an empty-state component | not shipped |
| a slider or filter-chip component | the *colour groups* exist but are stubbed to White |
| hover states | **nowhere in the library** |
| tri-state / indeterminate checkbox | not supported |
| image loading | deliberately out of scope |
| a Figma file or token export | **none exists anywhere in the repository** |
| reduced-motion handling | none |

---

## 7. Do not port these

| Item | Why |
|---|---|
| `colors.shimmer`, `colors.slider`, `colors.filter`, `button.tertiary*` and the roles in `colors.json → known_placeholders` | stubbed to `White` with a `// ctodo` comment — not design values |
| `SushiSwitch`'s `Role.Checkbox` | a bug; it should be `Role.Switch` |
| `SushiCheckBox` / `SushiSwitch` using `clickable` instead of `toggleable` | state is never announced |
| `SushiDropDown`'s `shadowElevation = props.tonalElevation ?: 3.dp` | reads the wrong prop |
| `Modifier.contentDescription` as accessibility | it uses a **custom** `SemanticsPropertyKey`; assistive technology does not read it. It is a test hook. |
| `SushiSwitchDefaults.switchSize` | dead — the real geometry is 34 × 20 |
| The calendar package | vendored third-party code with no Sushi design language |
| `SushiDividerType.ZigZag` | its own KDoc says it should be project-specific |
| `ColorSchemeTypeAdaptedColorSpec` bit-packing | a Kotlin-specific optimisation |
| Four separate button implementations | one widget with a type enum |
| Okra, Wasabicons, `IconM*`/`IconWb*`/`IconDist*`/`IconMx*` | proprietary brand assets (~27 % of the icon catalogue) |

---

## 8. Always add these

Sushi's gaps are additions, not conflicts — none of these changes the design language.

| Priority | Add |
|---|---|
| 1 | **Live regions** — snackbar and text-field errors are silent to screen readers |
| 2 | **State announcement** on checkbox (`checked:`) and switch (`toggled:`) |
| 3 | **48 dp touch targets** — expand the *gesture* area without changing the *visual* |
| 4 | **Semantics on `SushiStepper`** (`value`, `increasedValue`, `decreasedValue`, `onIncrease`, `onDecrease`) |
| 5 | **A required `semanticLabel`** on standalone/clickable icons |
| 6 | **A visible focus ring** — `border.inverse` at 2 dp |
| 7 | **Reduced-motion support** and a pause affordance for auto-advancing content |
| 8 | **Named type roles** and a **named shape scale** |
| 9 | **Motion tokens** |
| 10 | **Breakpoints, a max content width and a section-spacing scale** |
| 11 | **A `hovered` state** |
| 12 | **Contrast tests** — `text.tertiary` and below already fail AA for body text |

---

## 9. The brand boundary — read before generating anything visual

**Sushi's design language is reusable. Zomato's brand identity is not.**

| Reusable mechanics | Zomato brand — do not clone |
|---|---|
| the four-layer colour architecture | Red `#EF4F5F` as *your* brand colour |
| the family-ramp palette *structure* (22 × 10) | the Okra typeface |
| the 6 × 10 type matrix, 1.2 line height, zero tracking | Wasabicons artwork |
| the spacing ramp and the density philosophy | the Zomato / Eternal name and logo |
| `offer` and `discover` as semantic states | product-namespaced icons (`IconDist*`, `IconMx*`, …) |
| the rating-ramp *concept* (darker = better) | Zomato's exact rating thresholds and copy |
| `TicketShape`, the stepper interaction, grayscale-for-unavailable | Zomato marketing imagery |
| the single-brandable-slot architecture | |

Sushi's own architecture makes the separation easy: **swap the `themeColorScheme` slot and the brand is gone.** Ship your own ramp there.

If a user asks you to "make it look like Zomato", build the *mechanics* and use *their* brand colours. Say plainly that you are doing that and why.

---

## 10. Output conventions

When you generate code from this knowledge base:

1. **Cite the token, not the value.** `colors.text.primary`, not `#293142`.
2. **When you use a raw value, say why.** ("No semantic role exists for a scrim; using `surface.darkIntense`.")
3. **Label deviations.** "`RECOMMENDED`: raising body text from Sushi's 12 sp to 14 sp for readability."
4. **Flag what Sushi lacks** rather than silently inventing it.
5. **Cite the source file** for anything surprising. Every document here carries paths.
6. **Do not claim Sushi does something it does not.** The documentation already over-claims on accessibility; do not compound it.

---

## 11. Self-check before you finish

- [ ] Every colour comes from a semantic role (or a raw token with a stated reason).
- [ ] Every font size is on the 10/12/13/14/16/18/20/22/25/28 ladder.
- [ ] Line height is a `1.2` **multiplier**, not a fixed value.
- [ ] Every spacing value is on the `0,1,2,4,6,8,10,12,16,24,32` ramp.
- [ ] Disabled uses a colour token, **not** opacity.
- [ ] Press feedback is instant, with no colour tween.
- [ ] Shadows are absent in dark mode.
- [ ] Cards default to zero elevation.
- [ ] Interactive elements have a ≥ 48 dp gesture area and real semantics.
- [ ] Icons scale with the text scaler.
- [ ] Loading uses shimmer on the **real** layout, not a hand-built skeleton.
- [ ] Nothing labelled `INFERRED` is presented as official Zomato guidance.
- [ ] Nothing from the do-not-port list (§7) has been carried across.
- [ ] The brand boundary (§9) is respected.
