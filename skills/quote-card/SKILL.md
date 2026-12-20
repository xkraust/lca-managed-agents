---
name: quote-card
description: Layout recipe for a card built around a quotation, like a customer testimonial, a press quote, or a line from a talk or interview. Use when someone asks for a quote card, a testimonial graphic, or wants to highlight something a person said.
---

# Quote Card

Someone's words, and who said them. Everything else stays quiet. Default format:
`square` (1080x1080). Use `social-card` for link previews and `story` for stories.

Colors and fonts below are **roles**. Look up the actual hex values and font
names in `brand-guidelines`.

## Getting the quote

- Use the exact words you were given. Don't fix, paraphrase, or translate them.
- If the quote is over 220 characters, suggest a shorter excerpt and ask before
  using it. Mark any words cut from the middle with "…".
- Never invent a quote or guess who said it. If the speaker is missing, ask. Use a
  general label like "Verified customer" only if the user gives it to you.

## Layout

Use the **background** color as the canvas.

1. **Quotation mark:** one large opening mark, heading font, weight 700, 200 to 240px, in **accent**, above the quote. Match the quote's language: “ for English, „ for Czech. This is the one accent moment, so don't put quotation marks around the text as well.
2. **Quote:** heading font, weight 600, in **primary**, line height 1.25, at most seven lines. Set the size by length:
   - up to 60 characters: 80 to 88px
   - 61 to 140 characters: 60 to 64px
   - 141 to 220 characters: 48 to 52px
3. **Name:** who said it, body font, weight 600, 32px, in **text**, about 64px below the last line of the quote.
4. **Role** (optional): title and company, or the source, like "Head of Design, Acme". Body font, weight 400, 26px, in **muted**, directly below the name.
5. **Sign-off:** the brand name, body font, weight 600, 24px, in **muted**, in the bottom-right corner.

Keep a 96px margin on every side. Left-align the mark, quote, name, and role, and
center them vertically as a group, clear of the sign-off. Break lines at natural
pauses, and don't leave a single word alone on the last line.

For `social-card`, use a 72px margin, a 120px quotation mark, and quote text
about 20% smaller, on at most five lines.

## Square SVG example

For a vertical card, adapt the [Story example](story-example.svg) from the
studio's format adaptation run. Choose the opening mark for the quote's language.

Use this square SVG as a starting layout. Replace the bracketed fields with
the supplied copy, reflow the lines, and refresh the colors, fonts, canvas,
and sign-off from `get_brand`. Omit the role line when none was supplied.

```svg
<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080" viewBox="0 0 1080 1080">
  <rect width="1080" height="1080" fill="#FAF6EF"/>
  <text x="96" y="406" font-family="Fraunces" font-size="216" font-weight="700" fill="#E8B04B">“</text>
  <text font-family="Fraunces" font-size="80" font-weight="600" fill="#3C4E46">
    <tspan x="96" y="494">[First line of quote]</tspan>
    <tspan x="96" dy="100">[Second line]</tspan>
  </text>
  <text x="96" y="686" font-family="Inter" font-size="32" font-weight="600" fill="#1A1A1A">[Speaker]</text>
  <text x="96" y="734" font-family="Inter" font-size="26" fill="#5E6B63">[Role]</text>
  <text x="984" y="977" text-anchor="end" font-family="Inter" font-size="24" font-weight="600" fill="#5E6B63">Velký vezír</text>
</svg>
```

## Checks before you call it done

- The quote matches the source word for word, with any cuts marked.
- The name is there, spelled the way the user gave it.
- The quote is the first thing you read, not the quotation mark.
- Nothing is closer to an edge than the margin, and no text overlaps.
- There is exactly one accent moment.
