# UX Design Critique: a Claude Skill

Share a screen with Claude and get back a proper design review as a PDF.

The skill checks your screen against Nielsen's 10 usability heuristics and against common AI-product UX patterns: agent status, trust, error and uncertainty states, and human-in-the-loop. Then it gives you:

- **Every real issue**, pinned to the exact element that causes it
- **A severity rating** (0–4), so you know what to fix first
- **A concrete fix** for each issue, not "make it clearer"
- **A redesigned mockup** of the whole screen with the fixes applied
- **A color palette** for the redesign, with hex codes
- **A PDF report** you can download, keep and share

I built it because I wanted honest, structured feedback on my own screens every day, not vague comments. I'm a product designer, and I use it on my own work before I share it.

![Before and after: what the skill suggested](Example/sample-report.png)
[See the full PDF report](Example/ux-critique-gemini-chat.pdf)

## Install

### With the skills CLI (quickest)

You need [Node.js](https://nodejs.org) installed. Then run:

```bash
npx skills add maniship05-eng/skills --skill ux-design-critique
```

### In Claude (claude.ai or the desktop app)

1. Download this repo (green **Code** button → **Download ZIP**).
2. Unzip it and find the `ux-design-critique` folder.
3. Zip just that folder.
4. In Claude, open your Skills settings and upload the zip.

### In Claude Code

Copy the `ux-design-critique` folder into `~/.claude/skills/`.

## How to use it

Share a screenshot or a few screens and ask something like:

- "Critique this screen"
- "What's wrong with this onboarding flow?"
- "Do a heuristic evaluation of my design"

That's it. You don't need to name the skill. It starts on its own when you ask for feedback on a screen.

**Tips**
- Use screenshots or exported PNGs. Figma links usually need a login, so Claude can't open them.
- For a flow, share the screens in order. The skill also checks what happens between screens.
- AI checks only run on screens with AI features (chat, agents, generated content). Plain screens get the Nielsen review only.

## What's inside

```
ux-design-critique/
├── SKILL.md                        # The steps Claude follows
├── references/
│   ├── nielsen-heuristics.md       # The 10 heuristics + severity scale
│   ├── ai-product-patterns.md      # AI-product UX checks
│   ├── svg-mockup-guidelines.md    # Rules for the redesigned mockup
│   └── report-format.md            # Report data format
└── scripts/
    └── generate_report.py          # Builds the PDF report
```

The PDF script uses Python with `reportlab`, `svglib` and `rlPyCairo`. Claude installs them if they're missing.

## Limits

- It reviews what it can see. It won't guess at parts of a screen that are cut off or unclear. It flags them instead.
- It's a fast first review, not a replacement for testing with real users.
- The mockup fixes the issues it found. It's not a full rebrand.

## About me

I'm Manishi Parmar, a product designer focused on AI product UX.

- Portfolio: [maniship.framer.website](https://maniship.framer.website)
- LinkedIn: [linkedin.com/in/manishiparmar](https://www.linkedin.com/in/manishiparmar)

Feedback and ideas are welcome. Open an issue or message me on LinkedIn.

## License

MIT. Free to use, change and share. See [LICENSE](LICENSE).
