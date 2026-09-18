# SVG Mockup Guidelines

The redesigned mockup is rendered by converting your SVG to a PNG via `svglib` + reportlab (not a browser). This backend supports a solid core of SVG but not the full spec — write mockups that stay inside what it renders reliably.

## Fidelity bar

"Polished hi-fi" means: looks like an actual screen, not a wireframe.
- Real copy, not "Lorem ipsum" or "Label" placeholders — write plausible text for the actual product context.
- Consistent spacing/alignment on an implied grid (pick a unit, e.g. 8px, and stick to multiples of it).
- Rounded corners, proper contrast, a real color palette (not just black/white/gray) unless the original screen genuinely was grayscale.
- Icons: keep simple (circles, simple paths) — don't attempt detailed icon sets, a plain geometric stand-in is fine and safer than a broken icon.

## Structure

- Always set an explicit `viewBox` matching a plausible screen/frame aspect ratio (e.g. `0 0 375 812` for mobile, `0 0 1440 900` for desktop) — infer which from the original screenshot's proportions.
- Background first (a full-bleed `<rect>`), then layer elements on top in the order they'd appear (back to front).
- Group related elements loosely by drawing them together in the source (a nav bar's rect + text together, a card's rect + its contents together) — this doesn't affect rendering but keeps the SVG easy to debug if something breaks.
- Set `font-family="Helvetica, Arial, sans-serif"` at the root `<svg>` tag once rather than repeating it on every `<text>` — the renderer falls back to a safe built-in font regardless, so don't rely on custom/brand fonts rendering correctly.

## What to avoid (renders poorly or not at all in this pipeline)

- **Gradients (`<linearGradient>`/`<radialGradient>`) — do not use.** This backend renders them unreliably: sometimes crashes the whole PNG conversion, sometimes silently renders as solid black instead of the gradient. If a screen's original background is a gradient/illustrated scene, fake the impression with 2-3 overlapping solid-color shapes (e.g. a base rect plus a semi-transparent triangle or rect in a second tone) rather than an actual gradient fill.
- `<foreignObject>` — not supported, don't use it.
- CSS `filter`, `backdrop-filter`, box-shadow via CSS classes — use plain SVG attributes instead (a subtle `<rect>` with low-opacity fill can fake a shadow if really needed, but usually skip shadows entirely).
- `<style>` blocks with class selectors — style elements with inline attributes (`fill=`, `stroke=`, `font-size=`) instead of CSS classes.
- Text wrapping is NOT automatic — SVG `<text>` doesn't wrap. For multi-line copy, use multiple `<text>` elements with manually incremented `y` values (e.g. 16-18px line height apart), and keep individual lines short enough to fit the width you've given them (estimate ~0.55–0.6× font-size per character for Helvetica-ish fonts).
- Very small font sizes (below ~10) get illegible once rasterized — keep body text at 11+ and labels at 9+.
- External images/fonts (`<image href="https://...">`) won't load — build everything from vector shapes only.

## Quick self-check before handing off the SVG

- Does the viewBox aspect ratio roughly match the original screen?
- Is every finding for this screen visibly addressed somewhere in the mockup?
- Any text likely to overflow its container at the given font-size/width?
- Any `<style>` blocks, `<foreignObject>`, or external `href`s snuck in? Remove them.
