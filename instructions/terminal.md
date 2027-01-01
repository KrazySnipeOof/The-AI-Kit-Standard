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

## Installing things

- Use the project's own package manager and lock file.
- Install Python packages in a virtual environment, not system-wide.
- Ask before adding a new dependency, and say what it's for.

## Showing output

- Show the lines that matter, not the whole log.
- Keep error messages word for word.
- Don't rely on color or formatting to carry meaning. Output may be read as plain text.
- Keep lines under 80 characters so diagrams and tables survive a narrow window.
