# Markdown & Styled Text

> Evidence labels: `SOURCE` · `DOCUMENTED` · `INFERRED` · `RECOMMENDED`
> Source: `sushi/sushi-compose/src/commonMain/kotlin/com/zomato/sushi/compose/markdown/`

---

## 1. Why this exists `INFERRED`

Sushi's markdown engine is not a document renderer. There are no headings, lists, blockquotes, code blocks or tables. It handles **inline styling only**, and its syntax reaches directly into the design system's colour and weight tokens:

```
"Delivering in <bold-400|{green-600|22 mins}>"
```

That is the whole point: **a server can send one string and control emphasis and semantic colour inside it.** Read alongside `SushiColorData`, `SushiIconCode` and `SushiMediaProps`, it completes the server-driven-UI architecture described in [../principles/design-principles.md §B2](../principles/design-principles.md).

Enabled per call site:

```kotlin
SushiText(SushiTextProps(text = "…", markdown = true))
SushiButton(SushiButtonProps(text = "…", markdown = true))
```

---

## 2. The processor pipeline `SOURCE`

`MarkdownParser.Default` runs nine processors **in this order**:

| # | Processor | Syntax |
|---|---|---|
| 1 | `GradientTextColorProcessor` | `{gradient(<spec>)\|text}` |
| 2 | `BoldProcessor` | `**text**` |
| 3 | `ItalicProcessor` | `_text_` |
| 4 | `StrikethroughProcessor` | `~~text~~` |
| 5 | `FontWeightProcessor` | `<weight-size\|text>` |
| 6 | `TextColorProcessor` | `{color\|text}` |
| 7 | `BackgroundColorProcessor` | `==color\|text==` |
| 8 | `LinkProcessor` | `[label](url)` |
| 9 | `UnderlineAnnotaterProcessor` | `<u>text<u>` |

**Order is load-bearing.** Gradient runs first so its `{gradient(...)|...}` braces are consumed before `TextColorProcessor` sees a bare `{...|...}`. Reordering will break nested markup.

Results are **memoised** on `(text, props, and each processor's `cacheKeys`)`, so re-composition does not re-parse.

---

## 3. Syntax reference `SOURCE`

### Emphasis

| Syntax | Regex | Effect |
|---|---|---|
| `**text**` | `\*\*(.*?)\*\*` | bold |
| `_text_` | `_(.*?)_` | italic |
| `~~text~~` | `~~(.*?)~~` | strikethrough |
| `<u>text<u>` | `<u>(.*?)<u>` | underline — **note the closing tag is `<u>`, not `</u>`** |

### Colour — `{color|text}`

`TextColorProcessor`, regex `(\{)(.+?)(\|)((.|\n)+?)(\})`. The colour string is resolved by `parseColor()` in `MarkdownUtil.kt`, which supports **four forms**:

| Form | Example | Resolves to |
|---|---|---|
| name only | `{red\|text}` | that family at **Variation500** |
| name-tint | `{red-700\|text}` | `ColorName.Red` + `ColorVariation.Variation700` |
| name-tint-alpha | `{red-700-0.5\|text}` | the above, with `withAlpha(0.5f)` |
| external token | `{color.primary\|text}` | routed through `SushiTheme.colorTokenMapper` |

The `color.` prefix triggers the token path. That is how a server-supplied theme token reaches inline text.

Valid names are the 29 `ColorName` entries (`red`, `green`, `blue`, `grey`, `yellow`, `purple`, `lime`, `indigo`, `cider`, `teal`, `orange`, `brown`, `pink`, `corn`, `avacado`, `gold`, `theme`, `accent`, `onion`, `charcoal`, `honey`, `tangerine`, `slate`, `black`, `white`, `transparent`, `theme_green`, `theme_corn`, `brand_color`). Valid tints are `50, 100, 200 … 900` — **un-padded**, unlike the Kotlin token names.

### Background colour — `==color|text==`

`BackgroundColorProcessor`, regex `(==)(.+?)(\|)((.|\n)+?)(==)`. Same colour grammar.

### Font weight and size — `<weight-size|text>`

`FontWeightProcessor`, regex `(\<)(.+?)(\|)((.|\n)+?)(\>)`, split on `-`:

- **weight**: `light` · `regular` · `medium` · `semibold` · `bold` · `extrabold` (the `SushiFontWeight.label` values)
- **size**: `50` … `900` (the size-step numbers)

```
<bold-700|Big and bold>
<semibold-300|A tag label>
```

> **Collision warning.** `FontWeightProcessor` matches *any* `<…|…>` and `UnderlineAnnotaterProcessor` matches `<u>…<u>`. Both use angle brackets. Literal `<` and `>` in user content will be misparsed. There is no escaping mechanism.

### Links — `[label](url)`

`LinkProcessor`, regex `(\[)((.|\n)+?)(]\()(.+?)(\))`. Produces a clickable annotated region.

### Gradient text — `{gradient(<spec>)|text}`

`GradientTextColorProcessor`, regex `(\{gradient\()(.+?)(\)\|)((.|\n)+?)(\})`. Applies a `SushiGradientColorSpec` brush to the enclosed run.

---

## 4. Extending the parser `SOURCE` / `DOCUMENTED`

```kotlin
val customParser = remember {
    MarkdownParser.Builder()
        .processor(EmojiMarkdownProcessor())
        .build()
}
SushiText(SushiTextProps(text = customParser.parse("I love sushi! :sushi:")))
```

The `Processor` interface:

```kotlin
interface Processor {
    @get:Composable val cacheKeys: List<Any>
    @Composable fun process(props: MarkdownParserProps, src: AnnotatedString): AnnotatedString
}
```

`cacheKeys` participates in the memoisation key, so a processor whose output depends on the theme (as the colour processors do) must declare that dependency or it will serve stale results.

**A custom parser replaces the default pipeline entirely** — `Builder()` starts empty. To extend rather than replace, re-add the nine defaults.

Note: `MarkdownParser.process` runs `@Composable` invocations inside a `runCatching`; the source comments explain that a per-processor try/catch is deliberately avoided so failures propagate rather than being silently skipped. **Processors must not throw.**

---

## 5. Text decorations — separate from markdown `SOURCE`

`SushiTextProps.textDecoration` is **not** markdown. It is a first-class prop:

```kotlin
sealed interface SushiTextDecoration {
    data class Underline(dotSize: Dp?, gapSize: Dp?, strokeWidth: Dp?, color: ColorSpec?)
    data class LineThrough(dotSize: Dp?, gapSize: Dp?, strokeWidth: Dp?, color: ColorSpec?)
}
```

Custom-drawn by `SushiTextDecorationImpl`, **not** Compose's `TextDecoration` — which is why dot size, gap, stroke width and colour are all configurable. That gives you dotted underlines (a "tap for more info" affordance) and independently-coloured strike-through (a struck-out original price in `text.tertiary` while the new price is `text.primary`).

`SushiButtonType.Underline(dotSize, gapSize, strokeWidth, color)` forwards straight into `SushiTextDecoration.Underline`.

---

## 6. Continuous icons `SOURCE`

`SushiTextProps` distinguishes two icon placements:

| Prop | Placement |
|---|---|
| `prefixIcon` / `suffixIcon` (`SushiIconProps`) | **outside** the text, in a `Row` — does not wrap with the text |
| `continuousPrefixIcon` / `continuousSuffixIcon` (`ContinuousIconProps`) | **inline in the text flow** — wraps with it |

The distinction matters for multi-line strings: a continuous suffix icon stays glued to the last word, while a suffix icon sits at the end of the whole block.

---

## 7. Flutter translation `RECOMMENDED`

```dart
abstract class SushiMarkdownProcessor {
  List<Object> get cacheKeys;
  List<InlineSpan> process(BuildContext context, List<InlineSpan> src);
}

class SushiMarkdownParser {
  final List<SushiMarkdownProcessor> processors;   // keep the SAME order
  List<InlineSpan> parse(BuildContext context, String text) { … }
}

// render:
Text.rich(TextSpan(children: parser.parse(context, source)))
```

Notes for a port:

1. **Keep the pipeline order.** Gradient must precede the bare-brace colour processor.
2. **Memoise.** Parsing on every build is expensive; key the cache on the text plus each processor's cache keys, as Sushi does.
3. **Resolve colours against the live theme**, not at parse time, or dark mode will not follow.
4. `TapGestureRecognizer` for links — and remember to `dispose()` it.
5. Gradient text needs a `ShaderMask`, which cannot apply to a sub-span of a `Text.rich`. Either render the gradient run as a separate `WidgetSpan` wrapping its own `ShaderMask`, or split the paragraph.
6. **Add an escaping mechanism.** Sushi has none, and the angle-bracket collision (§3) is a real hazard with user-generated content.
7. Dotted underline and configurable strike-through need a `CustomPainter` — Flutter's `TextDecoration` has no dash control.

---

## 8. Discrepancies

| Documentation says | Implementation | Prefer |
|---|---|---|
| `markdown/overview.md` shows `"Hi <bold-700\|{red-700\|Kotlin User}>"` | Correct, and a good illustration of nesting the weight and colour processors. | agree |
| `markdown/overview.md` does not document `==bg==`, `{gradient(...)\|}` or `<u>…<u>` | Three of the nine processors are undocumented. | implementation |
| No documentation mentions that `<u>`'s closing tag is `<u>` | It is. | implementation |
| No documentation mentions the `color.` token path in `parseColor` | It exists and is the server-driven hook. | implementation |
