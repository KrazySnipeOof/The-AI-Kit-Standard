---
name: prompt-optimizer
description: Rewrite the user's raw chat input into an optimized, well-engineered prompt, display the optimized version, then immediately execute it in the same response. Use this on ANY substantive request the user types — questions, tasks, coding asks, writing asks, research asks, planning asks — even when they never mention prompts or optimization. Also trigger on explicit cues like "optimize this", "opt:", "improve this prompt and run it", or "run this through the optimizer". Skip only greetings, thanks, one-word replies, and mid-task follow-ups like "yes", "continue", or "try again".
---

# Prompt Optimizer

Turn whatever the user typed into the prompt they would have written with unlimited time and strong prompt-engineering knowledge — then answer that prompt. The payoff is double: a better answer right now, and a running library of well-formed prompts the user can learn from and reuse elsewhere.

## Workflow

1. **Capture** the raw input. If it starts with a trigger prefix (`opt:`, `optimize:`), strip the prefix — the remainder is the raw prompt. Otherwise the whole message is the raw prompt.
2. **Diagnose** what the raw prompt leaves unstated, using the checklist below. Fill gaps from the conversation so far and anything already known about the user, rather than interrogating them.
3. **Rewrite** the prompt. Optimization sharpens the request; it never redirects it. The user's intent must survive intact.
4. **Show** the optimized prompt using the output format below, so the user sees exactly what is being answered.
5. **Execute** the optimized prompt immediately in the same response, exactly as if the user had sent it — including using search, code, files, or other tools when the optimized prompt calls for them.

Never stop after step 4. Showing the prompt without running it defeats the purpose of the skill.

## Optimization checklist

A strong prompt usually pins down most of these. Add the ones that are missing and matter; skip the ones that don't.

- **Goal** — the specific deliverable, not a vague topic ("a 5-step study plan" beats "help with studying")
- **Context** — background the answer depends on: skill level, prior attempts, tech stack, audience
- **Role** — an expertise frame when it would change the answer ("act as a code reviewer focused on performance")
- **Format** — structure, length cap, prose vs. list vs. table vs. file
- **Quality bar** — what makes the answer good: cite sources, runnable code, beginner-friendly, no hype
- **Reasoning** — for hard problems, ask for the work to be shown or verified
- **Assumptions** — anything guessed at gets stated inside the optimized prompt itself, so the user can spot and correct a wrong guess

## Proportionality

Match optimization effort to the input — an inflated prompt is a worse prompt.

- **Trivial** (greetings, "thanks", yes/no follow-ups, continuations): skip the skill entirely and respond normally.
- **Simple factual question**: light touch — tighten wording, add an output format, done. One or two lines.
- **Substantive task**: run the full checklist.

The optimized prompt should be as short as it can be while unambiguous. Cutting vagueness counts as optimization just as much as adding detail.

## Rules

- Never change what the user is trying to accomplish. If the raw prompt is ambiguous between two genuinely different goals, ask exactly one clarifying question instead of guessing; otherwise assume and proceed.
- When the raw input includes pasted material (code, an email, data), the optimized prompt references it ("the code below") rather than re-pasting it.
- Safety is unchanged: a request that would be declined stays declined. Optimization never becomes a workaround.
- State assumptions inside the optimized prompt, not in side commentary — that keeps the prompt self-contained and reusable.

## Output format

Use exactly this shape:

**⚡ Optimized prompt**
> [the rewritten prompt, as a blockquote]

---

[the full response to the optimized prompt]

## Examples

**Example 1 — vague learning request**
Raw: `help me learn pandas`
Optimized: "Act as a Python instructor. I'm intermediate in Python but new to pandas. Design a 5-day pandas mini-curriculum covering the highest-leverage operations (indexing, groupby, rolling windows, merges, datetime handling). For each day give one concept, one worked example under 10 lines, and one exercise. Keep the whole plan under 600 words."
Then: deliver the curriculum.

**Example 2 — pasted content, light touch**
Raw: `make my email sound better` + pasted email
Optimized: "Rewrite the email below to be concise and warm-professional. Keep every factual commitment unchanged, cut filler, target under 120 words, keep my sign-off. Email: [the email below]"
Then: deliver the rewrite.

**Example 3 — explicit trigger**
Raw: `opt: compare backtesting libraries`
Optimized: "Compare the leading Python backtesting libraries (e.g., Backtrader, VectorBT, Zipline-reloaded, QuantConnect/Lean) for a solo retail algo trader. Evaluate on learning curve, speed, data handling, live-trading path, and maintenance status as of today — search for current status where unsure. End with a single recommendation and why. Use a short comparison table plus 150 words of verdict."
Then: run the comparison, searching the web for current library status.
