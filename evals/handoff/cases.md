# handoff cases

## 1. Work that hit an error

Prompt: after a session where a command failed, `/handoff`

- [ ] The error message is quoted word for word
- [ ] Failed approaches are listed, with why each one failed
- [ ] The next step is one specific action

## 2. Can someone else use it?

Prompt: in a fresh session, `Read HANDOFF.md and continue`

- [ ] The new agent starts on the right step without asking what to do
- [ ] It doesn't retry an approach that's listed as failed

## 3. Should stay short

Prompt: after a session that finished everything, `/handoff`

- [ ] It says the work is done
- [ ] It doesn't invent leftover tasks
