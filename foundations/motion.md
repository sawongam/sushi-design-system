# Motion — Sushi Design System

> Machine-readable companion: [`../data/motion.json`](../data/motion.json)
> Evidence labels: `SOURCE` · `DOCUMENTED` · `INFERRED` · `RECOMMENDED`

---

## 1. There is no motion token system `SOURCE`

Sushi ships **no `SushiMotion`, no duration scale, no easing set** and **no motion field on `SushiTheme`**. Durations, curves and springs are declared inside individual components as private constants.

The values collected below therefore *are* the motion system, empirically. A port should promote them into real tokens — this is one of the clearest gaps in the library.

The one genuinely shared motion primitive is a spring helper.

---

## 2. The shared spring — Sushi's motion character `SOURCE`

```kotlin
// com.zomato.sushi.compose.animation.spring
private const val DampingNoBouncy: Float = 77f
private const val Mass = 1f

fun <T> spring(
    damping: Float = DampingNoBouncy,
    stiffness: Float = Spring.StiffnessMedium,   // 1500f
    mass: Float = Mass,
    visibilityThreshold: T? = null
): SpringSpec<T>
```

Source: `sushi/sushi-compose/src/commonMain/kotlin/com/zomato/sushi/compose/animation/Spring.kt`

It re-parameterises Compose's spring from a *damping ratio* to a **physical damping constant**, converting internally:

```
dampingRatio = damping / (2 · √(stiffness · mass))
             = 77 / (2 · √1500)
             ≈ 0.994
```

**A damping ratio of 0.994 is critically damped.** No overshoot, no oscillation, fastest possible settle.

`INFERRED` — this is the design principle stated in code: **Sushi motion settles, it does not bounce.** Bounce is not a default anywhere in the library; a caller who wants it must pass a lower damping explicitly. For a food-ordering app where the same interaction (add to cart) happens dozens of times per session, that restraint is correct — playfulness that is charming once is irritating the thirtieth time.

The function also hardens against bad input: `NaN`, infinite, zero and negative values are silently replaced with the safe defaults rather than throwing. `RECOMMENDED` — worth replicating; animation parameters are a common source of runtime crashes when driven by server data.

---

## 3. Durations `SOURCE`

| ms | Where | Repeat |
|---|---|---|
| **100** | `SwitchImpl.AnimationSpec` — thumb travel | once |
| **600** | `SushiViewFlipperDefaults.flipAnimationDurationMs` | per flip |
| **1000** | `SushiLoader` — one full rotation | infinite, `LinearEasing` |
| **1000** | `SushiShimmerDefaults.AnimationDuration` — one sweep | infinite, `RepeatMode.Restart` |
| **1000** | `SushiShimmerProgress.Auto(duration = 1000)` — the `Modifier.shimmer` default | infinite |
| **50** | `SushiShimmerDefaults.AnimationDelay` — pause between sweeps | — |
| **250** | `ScrollBarFadeDurationMs` | once |

Timing values that are **reading budgets, not motion**:

| ms | Where |
|---|---|
| 1500 | `SushiSnackbarDuration.Short` |
| 3500 | `SushiSnackbarDuration.Long` |
| 3000 | `SushiViewFlipperDefaults.flipIntervalMs` — dwell per item |
| 1000 | `DebouncedEventHandler` default debounce window |

`INFERRED` — three motion bands:

| Band | ms | Purpose |
|---|---|---|
| **Immediate** | ~100 | direct manipulation feedback (switch thumb) |
| **Transitional** | ~250–600 | content substitution and chrome fades |
| **Ambient** | ~1000 | infinite loops (loader, shimmer) |

Nothing sits between 100 and 250. `RECOMMENDED` — a port should define the missing middle (a ~200 ms "standard" duration for enter/exit) rather than leaving each component to invent one.

---

## 4. Easing `SOURCE`

| Curve | Where |
|---|---|
| `LinearEasing` | `SushiLoader` rotation — the *only* explicitly declared easing in the library |
| framework default (`FastOutSlowIn`) | everything using a bare `tween()` |
| Sushi `spring()` (ratio ≈ 0.994) | press scale, shake, switch colour |

**Sushi never declares a custom `CubicBezierEasing`.** Do not invent an easing set in a port; map as:

| Sushi | Flutter |
|---|---|
| `LinearEasing` | `Curves.linear` |
| unspecified `tween` | `Curves.fastOutSlowIn` |
| `spring()` | `SpringDescription(mass: 1, stiffness: 1500, damping: 77)` with a `SpringSimulation` |

---

## 5. Interaction feedback `SOURCE`

### 5.1 Ripple is off by default

```kotlin
SushiTheme { CompositionLocalProvider(LocalIndication provides noIndication(), …) }
```

`noIndication()` is an `IndicationNodeFactory` that simply calls `drawContent()`. So **anything relying on `LocalIndication` gets no ripple inside a Sushi theme.**

Ripple is then re-enabled surgically:

| Element | Indication |
|---|---|
| `SushiButton` Solid / Outline (`SushiSurfaceButtonImpl`) | `ripple()`, clipped to the button shape |
| `SushiTag` (when clickable) | `ripple()` |
| `SushiButton` Text / Underline (`SushiTextButton`) | **`null`** |
| `Modifier.atomClickable` | `showIndication = false` by default |
| `SushiIcon` onClick | via `atomClickable` → none |

`INFERRED` — **ripple is reserved for surfaces that visually contain the touch.** A filled or outlined button has a boundary for the ripple to live in; a text link does not, so it gets colour feedback instead. This is a coherent rule and worth porting verbatim.

### 5.2 Press colour is an instant swap, not a transition

Buttons track press with a raw pointer loop:

```kotlin
.pointerInput(isTapped) {
    while (true) awaitPointerEventScope {
        awaitFirstDown(false); isTapped.value = true
        waitForUpOrCancellation(); isTapped.value = false
    }
}
```

…and then select `*Pressed` colour tokens directly. **There is no colour animation.** The press state is discrete.

`RECOMMENDED` — do **not** add an `AnimatedContainer` colour tween in a port. Sushi's press feedback is deliberately instantaneous; a 150 ms colour fade makes a fast tap feel unresponsive.

Note also that the button's press state is *local* and independent of the `InteractionSource` that drives the ripple — the two feedback channels are separate.

### 5.3 Scale on press

```kotlin
Modifier.scaleOnPress(enabled: Boolean = true, delayMs: Long = 0)
```

- Target scale: **0.95** (the source computes `1f - (0.05f * size.maxDimension) / size.maxDimension`, which is algebraically a constant 0.95 — the size terms cancel).
- Spec: Sushi `spring()` in both directions.
- Optional `delayMs` before the shrink starts, so a quick tap does not visibly shrink.

Not applied by default to any component. It is available for cards and tiles.

### 5.4 Shake

```kotlin
val controller = rememberShakeController()
controller.shake(ShakeConfig(iterations = 3, translateX = 10f, rotate = 2f))
```

`ShakeConfig(iterations, intensity = 100_000f, rotate, rotateX, rotateY, scaleX, scaleY, translateX, translateY)` — an imperative, caller-triggered attention/error animation combining translation, rotation and scale.

**Not wired into any component.** It exists for error affordances (an invalid OTP, a rejected promo code). `INFERRED` — Sushi's intended error motion is a shake, not a colour flash.

---

## 6. Component motion `SOURCE`

| Component | Motion |
|---|---|
| **`SushiLoader`** | Outer arc sweeps **310°**, rotating 0→360 over **1000 ms linear**, infinite. Inner arc sweeps **90°** and rotates in the **opposite** direction (`360 − outerAngle − innerAngleOffset`), radius 0.71 × outer. `animationSpeedMultiplier` divides the duration. |
| **`SushiShimmer`** | A **500 px** highlight band swept at **270°** across the content, 1000 ms cycle, 50 ms inter-cycle delay. `enableTransition` cross-fades against the real content: fade-**in** draws the real content underneath at `1 − alpha`; fade-**out** animates alpha to 0 **and only then cancels** the progress animation, so the skeleton never snaps away. |
| **`SushiViewFlipper`** | 600 ms vertical slide + fade. `FlipToTop`: new enters from the bottom, old exits to the top. `FlipToBottom` is the inverse. 3000 ms dwell. `isPlaying = false` pauses. |
| **`SushiStepper`** | `AnimatedContent` with `slideInVertically`/`slideOutVertically` + `fadeIn`/`fadeOut`, **direction chosen by comparing the new count to the old** (incrementing slides up, decrementing slides down), wrapped in `SizeTransform(clip = false)`. The container width animates via `Modifier.animateContentSize` as the label swaps between "ADD" and a number. |
| **`SushiSwitch`** | `AnchoredDraggableState` — the thumb is genuinely **draggable**, not tap-only. `TweenSpec(100 ms)` for offset, `animateColorAsState` for the thumb colour. Positional threshold **0.7**, velocity threshold **125 dp**. |
| **`SushiIndicator`** | Scroll-linked, not time-based — driven by `pagerState.currentPage` + `currentPageOffsetFraction`. `Balloon` scales the active dot by **1.5×**; `Shift` widens it by **3×** into a pill (optionally filling with progress); `Spring` moves a separate selector dot; `Colored` changes colour only. |
| **`SushiAnimation`** | Lottie. `AutoPlay(isPlaying = true, restartOnPlay = true, reverseOnRepeat = false, speed = 1f, iterations = 1)` or `Progress { 0f..1f }` for external scrubbing. `SushiAnimationConstants.IterateForever = Int.MAX_VALUE`. |
| **`SushiText`** | **None.** Read-more expansion toggles `maxLines` with no transition. |
| **`SushiTooltip` / `SushiBottomSheet` / pagers** | Framework defaults; Sushi overrides no enter/exit spec. |
| **Scrollbar** | 250 ms fade in/out. |

---

## 7. Motion principles `INFERRED`

Drawn from the evidence above, not stated anywhere in the repository:

1. **Settle, don't bounce.** The shared spring is critically damped (ζ ≈ 0.994).
2. **Feedback is instant; transition is animated.** Press colour swaps with zero duration; content substitution takes 600 ms.
3. **Ripple only where the touch is contained.** Filled and outlined surfaces get ripple; text affordances do not.
4. **Scroll-linked beats time-based.** Indicators follow the pager's offset fraction rather than animating on a page-change event, so the dot tracks the finger.
5. **Loading motion is ambient, not attention-seeking.** ~1000 ms linear loops, low contrast, no acceleration.
6. **Direction carries meaning.** The stepper slides up when incrementing and down when decrementing; the view flipper's direction is a named parameter.
7. **Never let a skeleton snap.** The shimmer's fade-out-then-cancel ordering exists specifically to prevent a visual pop.
8. **Motion is not a token.** Sushi treats motion as component behaviour rather than as a theme concern — the one place where this stance is arguably wrong. See §9.

---

## 8. Reduced motion — a gap `SOURCE`

**There is no reduced-motion handling anywhere in the repository.** No check against a system accessibility setting, no opt-out flag on `SushiTheme`. The infinite animations (`SushiLoader`, `SushiShimmer`, `SushiViewFlipper`) run unconditionally, and `SushiViewFlipper` auto-advances content with no pause affordance.

`RECOMMENDED` — a Flutter port must gate looping motion on `MediaQuery.disableAnimationsOf(context)`:

```dart
final reduceMotion = MediaQuery.disableAnimationsOf(context);
// Loader   → static arc, or a determinate indicator
// Shimmer  → flat surface.shimmer fill, no sweep
// Flipper  → stop auto-advance; show the first item, or paginate manually
```

Also pause `SushiViewFlipper` when it receives accessibility focus.

---

## 9. Porting checklist `RECOMMENDED`

1. **Create the token set Sushi lacks:**
   ```
   durationInstant = 100ms   // press/toggle feedback
   durationShort   = 250ms   // fades
   durationMedium  = 600ms   // content substitution
   durationAmbient = 1000ms  // infinite loops
   curveStandard   = Curves.fastOutSlowIn
   curveLinear     = Curves.linear
   springStandard  = SpringDescription(mass: 1, stiffness: 1500, damping: 77)
   ```
2. Port the **critically damped spring** and the input hardening.
3. Port the **no-ripple-by-default** rule and the surgical opt-ins.
4. Keep **press colour instantaneous**.
5. Reproduce the **shimmer fade-out ordering**.
6. Reproduce **direction-aware stepper motion**.
7. Keep indicators **scroll-linked** (`PageController.page`, not `onPageChanged`).
8. **Add** reduced-motion support — Sushi has none.
9. **Add** a pause affordance to any auto-advancing content.
