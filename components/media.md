# Media — SushiImage, SushiAnimation, SushiMedia

> [← Component matrix](component-matrix.md) · Evidence: `SOURCE` unless noted.

---

## The media model `INFERRED`

Three components, one idea:

```
SushiMedia (sealed)
   ├── SushiMediaProps.Image(SushiImageProps)      ──▶ SushiImage
   └── SushiMediaProps.Animation(SushiAnimationProps) ──▶ SushiAnimation
```

**Why it exists:** in a server-driven UI the same slot on a card might carry a photo or a Lottie animation depending on the campaign. `SushiMedia` makes that a *data* decision rather than a *layout* decision — product code never branches on media type.

Both leaf components share the same framing vocabulary: `width`, `height`, `aspectRatio`, `scaleFactor`, `shape`, `bgColor`, `alpha`, `contentDescription`, `contentScale`.

---

# SushiImage

## Overview

| | |
|---|---|
| **Purpose** | Display a `Painter`-backed image with design-system shape, border, filter and scaling. |
| **Source** | `atoms/image/` — `SushiImage.kt`, `SushiImageProps.kt`, `SushiImageDefaults.kt`, `ColorFilters.kt` |
| **Typical use** | Dish photo, restaurant hero, brand logo, category thumbnail |

## Anatomy

```
┌──────────────────────┐
│  bgColor             │
│    ┌──────────────┐  │
│    │    image     │  │  ← clipped to `shape`, scaled by `contentScale`
│    └──────────────┘  │
└──────────────────────┘  ← optional BorderSpec
```

## Variants

plain · shaped · bordered · colour-filtered · rotated.

## Sizes

Caller-driven: `width`, `height`, `aspectRatio`, `scaleFactor`. **Sushi defines no standard media sizes** — no avatar sizes, no thumbnail sizes, no hero aspect ratios. That is a product decision.

## States

`default` only.

**No loading state, no error state, no placeholder.** `props.painter` is supplied by the caller — Sushi ships **no image-loading layer** (no Coil, no network stack).

`INFERRED` — this is deliberate and correct for a design system. Image loading is an app concern (cache policy, auth headers, CDN transforms). The loading state is expected to be composed with `SushiShimmer`:

```kotlin
Box(Modifier.shimmer(enabled = painter == null)) {
    SushiImage(SushiImageProps(painter = painter, shape = …))
}
```

## Visual tokens

| Slot | Default |
|---|---|
| `contentScale` | `ContentScale.Fit` |
| `alignment` | `Alignment.Center` |
| `alpha` | 1.0 |
| `colorFilter` | `null` |

Note the default is **`Fit`, not `Crop`**. For food photography you almost always want `Crop`; be explicit.

## Behavioural rules

**`ColorFilter.grayscale(percentage: Int = 100)`** — a Sushi extension that blends saturation from full colour (0) to fully grey (100) via a `ColorMatrix`:

```kotlin
val saturation = (100 - percentage.coerceIn(0, 100)) / 100f
ColorFilter.colorMatrix(ColorMatrix().apply { setToSaturation(saturation) })
```

`INFERRED` — this is the **out-of-stock / unavailable** treatment. A partially-desaturated dish photo says "closed" or "sold out" without an overlay. A genuinely useful commerce idiom; port it.

`props.rotation` rotates about the centre, clockwise, negative values supported.

## Accessibility

`props.contentDescription` passes through to Compose `Image`. Nullable — an unlabelled image is silently allowed.

## Flutter translation

```dart
ClipRRect(
  borderRadius: …,
  child: ColorFiltered(
    colorFilter: grayscale(pct),          // ColorFilter.matrix(saturationMatrix)
    child: Image(image: provider, fit: BoxFit.cover, ...),
  ),
)
```

Keep image *loading* out of the design-system widget, exactly as Sushi does. Accept an `ImageProvider` (or a `Widget` slot) and let the app choose `cached_network_image` or whatever it needs.

---

# SushiAnimation

## Overview

| | |
|---|---|
| **Purpose** | Render a Lottie animation with design-system framing and playback control. |
| **Source** | `atoms/animation/` — `SushiAnimation.kt` + `.android/.ios/.desktop/.js/.wasmJs`, `SushiAnimationProps.kt`, `SushiAnimationPlayback.kt`, `SushiAnimationSource.kt`, `SushiAnimationConstants.kt`, `SushiAnimationDefaults.kt`, `PlatformLottieComposition.kt` |
| **Typical use** | Empty states, success confirmations, order-tracking illustrations, onboarding |

## Source variants

A sealed hierarchy: `SushiAnimationSource` → `LottieSource` → `LottieResourceSource`:

| Source | Payload |
|---|---|
| `LottieAssetSource(assetName)` | a bundled asset path |
| `LottieFileSource(filePath)` | a file-system path |
| `LottieJsonSource(jsonString)` | raw JSON — **the server-driven path** |
| `LottieResourceIdSource(@RawRes resId)` | an Android resource id |
| `LottieUrlSource(url)` | a remote URL |
| `LottieCompositionSource(composition)` | a pre-loaded composition |

## Playback variants

| Playback | Parameters |
|---|---|
| **`AutoPlay`** (default) | `isPlaying: MutableState<Boolean> = true`, `restartOnPlay = true`, `reverseOnRepeat = false`, `speed = 1f`, `iterations = 1` |
| **`Progress`** | `valueProvider: () -> Float` (0..1) — externally scrubbed |

`SushiAnimationConstants.IterateForever = Int.MAX_VALUE` for infinite looping.

`INFERRED` — the default is `iterations = 1`, i.e. **play once and stop**. Looping is opt-in. Consistent with the restraint principle.

The `Progress` mode is what makes scroll-driven and gesture-driven animation possible (a pull-to-refresh whose Lottie tracks the drag).

## Visual tokens

`width`, `height`, `aspectRatio`, `shape`, `bgColor`, `alpha`, `scaleFactor`, `contentScale`, `contentDescription` — the same framing vocabulary as `SushiImage`.

## Behavioural rules

Platform-specific via `expect`/`actual` behind `PlatformLottieComposition`. One of only eight platform-forked concerns in the library.

## Accessibility

`props.contentDescription`. **No reduced-motion handling** — a looping animation runs regardless.

## Flutter translation

```dart
Lottie.asset/network/memory(
  controller: controller,
  onLoaded: (c) => controller.duration = c.duration,
)
// AutoPlay(iterations: n)   -> controller.repeat(count: n) / .forward()
// AutoPlay(reverseOnRepeat) -> controller.repeat(reverse: true)
// Progress(valueProvider)   -> controller.value = provider()
// IterateForever            -> controller.repeat()
```

`RECOMMENDED` — gate looping on `MediaQuery.disableAnimationsOf(context)` and fall back to the animation's final frame. Sushi does not; a port should.

---

# SushiMedia

## Overview

| | |
|---|---|
| **Purpose** | One call site that renders either an image or an animation. |
| **Source** | `components/media/SushiMedia.kt`, `SushiMediaProps.kt` |

```kotlin
sealed class SushiMediaProps {
    data class Image(val props: SushiImageProps) : SushiMediaProps()
    data class Animation(val props: SushiAnimationProps) : SushiMediaProps()
}
```

Everything — sizes, states, tokens, accessibility — is inherited from whichever leaf is selected.

## Why it matters

`INFERRED` — this is a small component with an outsized architectural point: **the design system absorbs a data-shape variation so product code does not have to branch.** The same pattern would apply to any slot whose content type is server-determined.

## Flutter translation

```dart
sealed class SushiMediaProps {}
final class SushiImageMedia extends SushiMediaProps { final SushiImageProps props; … }
final class SushiAnimationMedia extends SushiMediaProps { final SushiAnimationProps props; … }

Widget build(...) => switch (props) {
  SushiImageMedia(:final props)     => SushiImage(props),
  SushiAnimationMedia(:final props) => SushiAnimation(props),
};
```

Dart 3 sealed classes with exhaustive switch expressions map onto this one-for-one.

---

## What is missing from Media `SOURCE`

| Missing | Note |
|---|---|
| **Image loading** | By design — the caller supplies the `Painter`. |
| **Placeholder / error state** | Compose with `SushiShimmer`. |
| **Avatar** | No component, no size scale. |
| **Thumbnail sizes** | No standard sizes at all. |
| **Video** | Not supported. |
| **Media aspect-ratio tokens** | None. A food app must define its own (16:9 hero, 1:1 dish thumb, 4:3 category tile). See [../patterns/food-commerce.md](../patterns/food-commerce.md). |
