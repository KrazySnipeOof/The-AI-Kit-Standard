---
name: app-network-map
description: Map any application onto the machines and network that run it — the app's own diagram (GitDiagram-style numbered components in Client/Presentation/Business/Integration/Data outlines) inside the 7 Application band, above Transport, Network and Link & physical bands for every machine, with labelled arrows, click-to-trace and a checklist. Inventories every machine and the code, and refuses to build while anything found is neither drawn nor left out with a reason. Use when the user asks for a network diagram, "the app inside the network", an architecture/infra map, "what runs where", or a security look at how an app is exposed.
agentos:
  default_agent: claude
  schedule: ""
---
# app-network-map

One dark, interactive HTML page per application: the app diagram split across the machines it runs on, with the network layers that carry it underneath.

## Before you start (loop preamble)
1. You are in the AgentOS vault. Read `index.md` if you have not this session.
2. Open `runs/index.md`, read the `## Lessons` of the last 3 runs of this skill, and apply them.
3. When done, write a run note (`skills/run-logger`). If a lesson is durable, edit this file.

## Files
- `scripts/inventory_linux.sh`: run as root on each Linux box, `... 'bash -s' < inventory_linux.sh > <name>.tsv`. Lists services, timers, cron, containers, listening ports (with scope: all / tailnet / loopback), ufw, sshd settings, failed SSH logins, cards, addresses, route, DNS, tailscale serve, and outbound peers by process.
- `scripts/inventory_windows.ps1`: `powershell -NoProfile -ExecutionPolicy Bypass -File inventory_windows.ps1 > pc.tsv`. Lists scheduled tasks, non-Windows services, startup items, listening ports, inbound firewall rules, RDP and sshd, cards, addresses, DNS, Tailscale, WSL, Docker, and outbound peers by process.
- `scripts/inventory_code.py <repo> > code.tsv`: entry points, deploy units, outside hosts, ports, data stores, and the NAMES of secrets (never their values). Test files are skipped.
- `scripts/build.py spec.json out.html --inv <name>=<file.tsv> ... [--png out.png]`: checks the spec, then builds the page from `template/template.html`. Layout and arrow routing are automatic.

## Steps
1. **Scope.** Name the app, its repo(s), and every machine it touches: servers, PCs, phones, and the outside services. Ask the user only if a machine can't be found from memory notes, deploy files or the repo.
2. **Inventory every machine and the code.** Run the three scripts. Put the `.tsv` files in the scratchpad, not the vault: they hold IP addresses. Skipping a machine is a gap; say so in the page.
3. **Get the app diagram.** If the user has one (a GitDiagram artifact, a `/understand` map), keep its numbers, names and layer for every component. Otherwise make one: entry points, screens, business logic, integrations, data stores, numbered by section (1.x people and triggers, 2.x interfaces, 3.x...).
4. **Write the spec** (`<app>.json`, kept out of public repos because it describes your network). Fields:
   - `places`: columns, left to right, each with `kind` set to `people`, `machine` or `outside`. Use `cols` (boxes per row) and `boxW` to shape them.
   - `nodes`: `id` (numbers show on the box), `label`, `place` (an array of two places for a `between` box), `band` (`app`, `transport`, `network`, `link` or `between`), `layer` (app band only: `client`, `presentation`, `business`, `integration` or `data`), `state`, `details` (HTML: what it is, the file, how it was checked) and `covers`.
     - `state` sets the colour. `running` is orange, `ondemand` and `off` are dashed, `infra` is blue, `problem` is red, and `store` is a database icon; add `icon: folder` or `icon: browser` for other shapes.
     - `covers` lists the inventory keys the box accounts for, as `<inv>/<key>` globs.
   - `edges`: `from` and `to` (a box id, a list of ids, or `group:<place>:<layer>` for a whole outline), `kind` and `label`.
     - `kind`: `g` matches the code or was seen live; `r` means no such link exists in that direction in the code; `u` means it can't be checked; `x` is a problem (refused, broken, or attack traffic).
     - Optional overrides: `path: "x,y x,y"` and `labelAt: [x,y]` for an arrow, `at: [x1,x2,y]` for a box. Use them only after the automatic layout has been looked at.
   - `left_out`: `{match, why}` for each inventory line that is deliberately not drawn, such as other apps on the same PC or OS timers. A last-resort glob must say that it is one.
   - `questions`: answer all 12 from `build.py`'s `QUESTIONS`. "none" and "unknown: why" are answers; a blank is not. Bold anything that is a problem.
   - `notes`: short paragraphs under the map.
5. **Build and close every gap.** Run `build.py` with every `--inv`. It refuses to build while any of these is true:
   - an inventory line is neither covered nor left out;
   - a machine has no box in its transport, network or link band;
   - an arrow points at a box that doesn't exist;
   - a box has no details;
   - a question is unanswered.

   Fix the spec, don't silence it. Warnings name boxes with no arrows and stale patterns: deal with each one.
6. **Look at it.** Open the `--png` screenshot and fix labels that overlap or arrows that run through boxes. Change the order of nodes in the spec, a place's `cols`, or, as a last step, add `at`/`path` overrides. Click a few boxes in a real browser to check the trace.
7. **Deliver.** Copy the page to `outputs/YYYY-MM-DD-<app>-network-map.html`, add a line to `outputs/index.md`, and tell the user:
   - the problems found, such as ports open to the internet, root or password login, expired tokens, missing alerts and blocked IPs;
   - what was left out and why;
   - any machine that couldn't be inventoried.

   Never change a server's settings (firewall, sshd, services) as part of this skill. Offer it and wait for their yes.

## Rules
- Draw only what the inventory or the code shows. Mark guesses as `u` arrows and say "inferred" in the details.
- Every arrow between machines in the app band needs a carrier: an arrow, through the lower bands, that says how the traffic really travels (the tailnet, the internet, ssh).
- Keep secrets out: names of keys only, IPs to the /24 at most in the spec, and no `.tsv` files in the vault.
- Write the page in plain wording, without jargon soup. The details panel is where the long facts go.

## Lessons
- Always run the inventory before drawing. It finds what a hand-drawn map misses, such as cron jobs, remote desktop and ports open to the internet.
- The code scanner must not hide github.com or googleapis.com: they are real dependencies (deploys, rclone/Drive).
- Windows blocks unsigned .ps1 by default: always pass `-ExecutionPolicy Bypass`.
