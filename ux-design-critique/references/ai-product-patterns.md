# AI-Product UX Patterns

Run this pass in addition to the Nielsen heuristics ONLY when the screen involves AI/agent behavior: chat interfaces, automation, "AI-generated" content, recommendations, agents performing multi-step tasks, or anything with a confidence/uncertainty element. Skip entirely for plain, non-AI screens.

1. **Agent status & progress visibility** — When an AI/agent is doing something that takes more than ~1-2 seconds (thinking, generating, running a multi-step task), is there a clear indicator of *what* it's currently doing, not just a generic spinner? For multi-step agent tasks, can the user see which step is active?

2. **Setting the right expectation of capability** — Does the interface signal what the AI can and can't reliably do *before* the user commits to a request? Overpromising (implying certainty the system doesn't have) is a common failure here.

3. **Confidence / uncertainty communication** — When output could be wrong (generated content, predictions, classifications), is there any signal of confidence or provenance? Silent, flat presentation of AI output as fact is a common failure.

4. **Human-in-the-loop / control points** — For consequential or irreversible actions the AI initiates (sending something, deleting, spending money, editing a real file), is there a clear confirmation or review step before it happens? Can the user interrupt or stop a running agent task?

5. **Correction & feedback loop** — If the AI gets something wrong, can the user easily correct it (edit, regenerate, provide feedback) without starting over from scratch?

6. **Explainability of output** — For non-obvious AI decisions/recommendations, is there any affordance to see *why* (a reason, a source, a "based on X")? Not required for every case, but its total absence in a decision-heavy flow is worth flagging.

7. **Graceful failure** — When the AI can't do the task, fails, or returns something clearly wrong, is there a defined failure state (vs. a broken/empty screen or a confidently wrong-looking result with no error signal)?

8. **Latency honesty** — If a task will take a while, does the UI set that expectation up front rather than leaving the user staring at an ambiguous loading state?

Findings from this pass use the same 0-4 severity scale as the Nielsen heuristics (see `nielsen-heuristics.md`) and go in the same findings list, just tagged with the AI-pattern name instead of a heuristic number.
