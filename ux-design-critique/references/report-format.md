# Report JSON schema

This is the exact structure `scripts/generate_report.py` expects. Write it to a file and pass that file's path as the script's first argument.

```json
{
  "title": "UX Critique — Onboarding Flow",
  "summary": "Overall the flow is clean and follows platform conventions, but two screens have real recoverability problems and the AI-suggestion screen doesn't communicate confidence at all. Fixing the two severity-3 issues should be the priority before anything cosmetic.",
  "screens": [
    {
      "name": "Screen 1 — Sign up",
      "findings": [
        {
          "heuristic": "Error prevention",
          "severity": 3,
          "element": "Password field",
          "problem": "Password requirements (8+ chars, 1 number) are only shown after a failed submit, not before typing.",
          "fix": "Show the requirements as helper text under the field before the user types, and update it live (checkmarks) as each condition is met."
        },
        {
          "heuristic": "Aesthetic and minimalist design",
          "severity": 1,
          "element": "Legal disclaimer block",
          "problem": "Full terms-of-service text is inlined on the signup screen instead of linked.",
          "fix": "Replace the inline block with a single line and a 'Terms of Service' link that opens it separately."
        }
      ]
    },
    {
      "name": "Screen 2 — AI suggestion panel",
      "findings": [
        {
          "heuristic": "Confidence / uncertainty communication",
          "severity": 3,
          "element": "Suggested category label",
          "problem": "The AI-assigned category is shown in the same visual weight as user-entered fields, with no indication it's a guess that might be wrong.",
          "fix": "Style AI-suggested values distinctly (e.g. a subtle badge or icon) and add a one-tap way to accept/change it."
        }
      ],
      "redesign": {
        "svg": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 375 200'>...full mockup...</svg>",
        "palette": [
          {"name": "Background", "hex": "#0F172A", "usage": "Screen background"},
          {"name": "Surface", "hex": "#1E293B", "usage": "Cards, input fields"},
          {"name": "Primary", "hex": "#F97316", "usage": "Primary CTA, kept from original"},
          {"name": "AI-suggestion badge", "hex": "#38BDF8", "usage": "New — distinguishes AI-suggested values per the finding above"}
        ],
        "notes": "Added a badge + accept/change control on the AI-suggested category to fix the confidence-communication finding. Everything else matches the original layout and palette."
      }
    }
  ]
}
```

## Field notes

- `heuristic`: either one of the 10 Nielsen heuristic names, or one of the AI-pattern names from `ai-product-patterns.md` — use the name as written in those files, don't invent new ones.
- `severity`: integer 0-4, per the scale in `nielsen-heuristics.md`. Findings with severity 0 shouldn't be included at all (they mean "not a problem").
- `element`: short, specific — the exact thing on screen. This becomes a bolded label in the PDF.
- `problem`: 1-2 sentences, plain language, no jargon the user shared wouldn't recognize.
- `fix`: 1-2 sentences, concrete and actionable. Mention a tradeoff inline if relevant ("...though this adds a step for returning users").
- A screen with zero real findings can still be included with an empty `findings` array — the script will print "No issues found" for it, which is a legitimate and useful result. Omit `redesign` entirely for such a screen.
- `redesign` (optional per screen — include only when there are findings to fix):
  - `svg`: the full raw SVG markup as a single string. Write it via `json.dumps` in a Python snippet rather than hand-escaping quotes if it's long.
  - `palette`: 4-6 swatches, each with `name`, `hex`, and `usage`. Include existing colors that were kept, not just new ones, so the palette is a complete reference someone could hand to a developer.
  - `notes`: 1-2 sentences tying the visible changes back to the findings above.
- Keep `summary` to 2-4 sentences — it renders on the report's first page above everything else.
