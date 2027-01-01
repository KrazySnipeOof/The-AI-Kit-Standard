# The 12 sections

Generate all of them, in order, using the framing column that matches
PROJECT_TYPE. Hybrid projects use both framings side by side where they
diverge. Each section names the visual it should include; every visual
follows the OUTPUT_STYLE rules in SKILL.md.

## 1. Conceptual layer (the "why")
Purpose: core problem, approach, and the key assumptions — including any
unproven assumption the whole project rests on. Call that one out by name.
Visual: problem → approach flow, with the biggest risk annotated in red.

## 2. Architectural overview (the "what")
Software: components, services, data stores, and their relationships.
Hardware: subsystems on the board, plus the neighbors (host, PSU, module).
Visual: component/subsystem box diagram with external interfaces.

## 3. Stack breakdown
Software: languages/runtimes, core libraries (purpose · why not the
alternative · gotcha), infrastructure/deployment.
Hardware: board technology (materials, stackup, impedance), key silicon,
tooling and lab gear.
Visual: table.

## 4. Flow (the pipeline)
Software: data flow — inputs, transformation stages, intermediate shapes,
outputs, error paths.
Hardware: power-up sequence and signal flow, with the fault path explicit.
Visual: staged flow diagram with the failure/escape path in red.

## 5. Core techniques
Software: algorithms — inputs, outputs, complexity, why needed.
Hardware: engineering techniques — impedance control, sequencing FSMs,
link training, matching rules.
Visual: pseudocode or state chain for the one or two that matter most.

## 6. Key design patterns
Both: name the patterns actually in use (gates, off-ramps, DNP/feature
flags, rev strategies, pub-sub, pipelines) and what each one buys.
No visual required; a short list beats a forced diagram.

## 7. Dependency graph
Both: what blocks what, where money/effort commits, the critical path.
Visual: DAG with the gate(s) and any off-ramp branch, fail paths in red.

## 8. Configuration & parameterization
Software: env vars, config files, flags — changeable at runtime vs baked in.
Hardware: stuffing options and firmware constants vs frozen-at-layout.
The payoff line: where are mistakes survivable?

## 9. Failure modes & recovery
Both: enumerate the realistic failures, each with its recovery. Include the
"everything is healthy and it still doesn't work" scenario if one exists.

## 10. Performance characteristics
Both: the numbers that matter (throughput, latency, bandwidth, thermal),
what they gate, and what they don't. Quantify why any deliberate
performance sacrifice is or isn't cheap.

## 11. Integration points
Software: external APIs, databases, filesystems, protocols.
Hardware: host firmware/BIOS requirements, drivers, buses, PSU interface.
Include the diagnostic ground truth (the command or reading that proves
integration works).

## 12. Testing strategy
Both: staged, cheapest-first. Each stage names what it proves and what it
costs. Gates that exist to avoid spend go first and get flagged as such.

## Mental Model Summary (always last)
Three to six sentences that compress the whole map: the few simple jobs the
system really does, wrapped around whatever single unknown or hard part
dominates the risk. This is the paragraph the user should be able to recite.
