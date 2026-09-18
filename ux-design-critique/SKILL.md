---
name: ux-design-critique
description: Critiques UI/UX screens shared as images or Figma links against Nielsen's 10 usability heuristics and AI-product UX patterns (agent status, trust, error/uncertainty, human-in-the-loop). Identifies the specific element or flow causing each problem, rates severity, gives a concrete fix, generates a polished hi-fi redesigned mockup of the whole screen with a recommended color palette, and compiles everything into a downloadable PDF report the user can save. ALWAYS use this skill whenever the user shares a screen, mockup, wireframe, prototype, or Figma link and asks for a critique, review, feedback, UX audit, heuristic evaluation, redesign, or "what's wrong with this screen" — even if they don't say the word "skill" or name Nielsen explicitly.
---

# UX Design Critique

Turns a screen (or a set of screens) into a structured, professional critique report: what's wrong, why it's wrong (which heuristic/pattern it violates), how bad it is, exactly how to fix it, and a redesigned hi-fi mockup showing the fixed screen — then packages it as a PDF the user can download and keep.

## One-time setup

This skill renders mockups by converting SVG to PNG via `svglib` + reportlab's `rlPyCairo` backend. Before Step 4, check these are importable (`python3 -c "import svglib, rlPyCairo"`); if not, install with `pip install svglib rlPyCairo --break-system-packages` once per session.

## When this triggers

Any of: "critique this," "review my design," "what's wrong with this screen," "heuristic evaluation," "does this flow make sense," "feedback on my Figma," pasting a screenshot of a UI and asking for thoughts, or sharing a Figma link alongside a design question.

## Step 1 — Get the screens

- **Images**: if the user has already attached/pasted images, use them directly — view each one closely before writing anything.
- **Figma links**: try `web_fetch` on the link first. Figma links usually require login and will fail or return nothing useful — when that happens, tell the user plainly ("I can't open Figma links directly — could you export these frames as PNGs or paste screenshots instead?") rather than guessing at content you can't see. Never invent findings for a screen you have not actually seen.
- If the user shares more than ~6 screens in one go, it's fine — just number them clearly (Screen 1, Screen 2...) and keep findings grouped by screen in the output.
- If it's a flow (multiple screens meant to be used in sequence), look at transitions between screens too, not just each screen in isolation (e.g., does state persist, is there a jarring layout shift, does the back button behavior make sense).

## Step 2 — Evaluate

Read `references/nielsen-heuristics.md` and `references/ai-product-patterns.md` before evaluating — don't rely on memory for the exact heuristic definitions or severity scale, they need to be applied precisely and consistently.

For each screen:
1. Go through all 10 Nielsen heuristics and check each one against what's actually visible in the screen. Most screens won't have a problem on every heuristic — that's fine, only write up real findings, don't manufacture one per heuristic to look thorough.
2. If the screen involves any AI/agent-driven behavior (chat, automation, agent status, recommendations, generated content, "AI" anything) — also run it against `references/ai-product-patterns.md`. Skip this pass entirely for plain, non-AI screens.
3. For every real finding, pin it to the *exact* element or area — "the primary CTA button" not "the button area," "the loading state after hitting Send" not "the interaction." A finding that can't be pointed at a specific spot on the screen isn't specific enough yet — sharpen it before writing it down.
4. Rate severity using the Nielsen 0–4 scale (in the reference file). Be honest — not everything is a 4, and inflating severity across the board makes the report useless for prioritization.
5. Write a concrete fix for each finding — a specific change ("increase contrast of the placeholder text to at least 4.5:1" not "improve readability"; "add a text label under the icon" not "make it clearer"). If there are 2 reasonable ways to fix it, mention the tradeoff in one line rather than picking silently.

## Step 3 — Design the redesigned mockup

For each screen, produce ONE hi-fi redesigned mockup as raw SVG that resolves every finding written up for that screen. Read `references/svg-mockup-guidelines.md` before drawing — it covers layout structure, text handling, and the fidelity bar to hit.

Ground rules:
- **Stay close to the original's style** — same general layout, same brand feel, same dark/light mode. This is a fix, not a rebrand. Only change what a finding requires (spacing, contrast, hierarchy, added state, label, etc.) — don't redesign elements that had no finding against them.
- Pull an actual color palette from what's visible in the original screen (or infer sensibly if a color needs to change for a contrast/accessibility finding), and list it explicitly — 4-6 swatches with hex values and what each is used for. If a color changed from the original because a finding required it (e.g. contrast), say so in one line.
- The mockup is for the whole screen, not just the fixed elements — someone should be able to look at it without the original and understand the full screen.
- If a screen had zero findings, skip the redesign for it — there's nothing to fix, note that plainly instead of generating a needless duplicate.

## Step 4 — Build the report data

Assemble findings + redesigns into the JSON shape `scripts/generate_report.py` expects (see `references/report-format.md` for the exact schema and a worked example). Write this JSON to a temp working file in the current working directory. Write each screen's SVG as its own string value in the JSON (escape it properly — it's easy to break JSON with raw quotes inside SVG attributes, use `json.dumps` in a small Python snippet rather than hand-typing the JSON file if the SVGs are long).

Keep the top-level summary honest and short: overall impression in 2-3 sentences, plus a count of findings by severity — don't pad it.

## Step 5 — Generate and deliver the PDF

Confirm the setup step (svglib/rlPyCairo) succeeded, then run:
```bash
python3 ux-design-critique/scripts/generate_report.py <input.json> ux-critique-<slug>.pdf
```
(adjust the path to `scripts/generate_report.py` to wherever this skill is actually installed — e.g. `.claude/skills/ux-design-critique/scripts/generate_report.py` for a Claude Code project install). Then deliver the resulting PDF to the user however your environment surfaces output files — never just print the critique as chat text only, the point of this skill is the saved artifact. It's fine to also summarize the top 2-3 highest-severity findings in the chat reply itself so the user gets the headline without opening the file.

If `generate_report.py` errors:
- A JSON schema mismatch → read the error, fix the JSON structure against `references/report-format.md`, retry.
- An SVG-to-PNG rendering error → the SVG likely has malformed markup or an unsupported feature (see the "what to avoid" list in `references/svg-mockup-guidelines.md`); simplify that screen's SVG and retry rather than dropping the redesign silently.
- Never fall back to manually building the PDF from scratch.

## Notes

- Never fabricate what a screen looks like. If something is ambiguous or cut off, say so as a finding ("can't tell if this input has an error state — worth checking") rather than guessing.
- The redesign mockup should be traceable to the findings — every visible change should map to a finding written up for that screen. Don't sneak in unrelated stylistic opinions.
- If the user asks for critique on the same screen twice (before/after a revision), it's worth noting improvements/regressions vs. the last round if that context is available in the conversation.
