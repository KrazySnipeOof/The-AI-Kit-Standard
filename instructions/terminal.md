# Working in the terminal

## Before you run a command

- Know which folder you're in and which machine you're on. Commands differ between Linux and Windows.
- Look before you delete. List exactly what would be removed first.
- Prefer commands that can be undone. Move a file aside instead of deleting it when you can.
- Don't use `sudo` unless you were asked to.

## While you run it

- Use flags that avoid prompts (`--yes`, `--no-pager`), because a hidden prompt hangs the session.
- Set a time limit on anything that could run forever.
- Run servers and watchers in the background, and stop the ones you started when you're done.
- Only stop processes you started yourself.

## Showing progress

Show a progress bar and a step list for any request that uses a tool.
Skip it if you can answer without tools, or if nobody is watching, such
as a scheduled job.

**Start**

- Show the list before the first tool call, including for read-only work.
- Use 1 to 8 steps, in the order you'll do them.
- Name the result, not the tool: "Find the login bug", not "Run grep".
- Include a step for checking the work if you're changing anything.

**While working**

- Keep exactly one step in progress until the work ends or is blocked.
- Update when a step starts, finishes or fails, not after every command.
- If the plan changes, change the list. Don't quietly drop a step.
- Before a command that may take over a minute, say what you're waiting for.

**Be honest**

- Count finished steps only. Don't guess a percentage or a time left.
- Mark a step done only once you've checked it.
- If a step fails or is blocked, mark it and give the reason in a few words.

**Finish**

- Show the true final state before your answer. Leave unfinished steps open.
- Say in the answer what is unfinished. Don't rely on the list to say it.

**How to show it**

- Use the harness's progress tool if it has one. Don't print a second copy.
- If that tool has no failed or blocked state, leave the step open and put
  the reason in its title.
- Otherwise print plain text, using words as well as symbols:

```
[##--] 2 of 4 done
  done     Find the login bug
  done     Fix the login bug
  working  Run the tests
  waiting  Update the changelog
```

## Installing things

- Use the project's own package manager and lock file.
- Install Python packages in a virtual environment, not system-wide.
- Ask before adding a new dependency, and say what it's for.

## Showing output

- Show the lines that matter, not the whole log.
- Keep error messages word for word.
- Don't rely on color or formatting to carry meaning. Output may be read as plain text.
- Keep lines under 80 characters so diagrams and tables survive a narrow window.
