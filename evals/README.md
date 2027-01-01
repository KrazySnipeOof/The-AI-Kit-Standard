# Evals

A few test prompts per skill, so you can tell when an edit made one worse. Each
folder matches a folder in `skills/`.

## Run one

1. Before you edit a skill, run each prompt in its `cases.md` in a fresh session and save the answers.
2. Make the edit.
3. Run the same prompts again in a fresh session.
4. Mark each check pass or fail. If anything that used to pass now fails, fix it or undo the edit.

Use fresh sessions, because an agent that has seen the earlier answers will copy them.

## Write a good case

- Use prompts you'd really type, rough wording included.
- Write checks that are clearly pass or fail. "Under 200 words" works. "Good answer" doesn't.
- Include one case where the skill should do nothing.
- When a skill lets you down, add that prompt here.
