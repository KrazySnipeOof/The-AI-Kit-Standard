# Layer map template

Copy this into an app's own repo as `MAP.md` and fill it in. It borrows the idea
behind the OSI network model: each layer only talks to the ones next to it, so
you can find a problem by working through them in order.

Rules for filling it in:

- Mark a line `[fact]` when you confirmed it in the code. Leave guesses unmarked.
- Name real files, not general ideas.
- If the app doesn't have a layer, write "none" and say why.

---

# APP NAME

What it does, in one sentence.

Last checked against commit: `abc1234`

```
┌──────────────────────────────────────────┐
│ 7  Interface     what people see and use │
├──────────────────────────────────────────┤
│ 6  Entry points  routes, commands, jobs  │
├──────────────────────────────────────────┤
│ 5  Core logic    the rules of the app    │
├──────────────────────────────────────────┤
│ 4  Integrations  outside services        │
├──────────────────────────────────────────┤
│ 3  Data          files, databases, cache │
├──────────────────────────────────────────┤
│ 2  Runtime       language, containers    │
├──────────────────────────────────────────┤
│ 1  Machine       hardware and network    │
└──────────────────────────────────────────┘
```

| Layer | What's here | Files | How it breaks | How to check it |
|---|---|---|---|---|
| 7 Interface | | | | |
| 6 Entry points | | | | |
| 5 Core logic | | | | |
| 4 Integrations | | | | |
| 3 Data | | | | |
| 2 Runtime | | | | |
| 1 Machine | | | | |

## One request, top to bottom

Follow one real action through the layers, and name the file at each step.

1.
2.
3.

## Where it's safe to change things

- **Safe:**
- **Careful:**
- **Don't touch without asking:**
