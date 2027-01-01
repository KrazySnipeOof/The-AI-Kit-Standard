---
name: "concept-animator"
description: "Build a step-through animation of a data structure, algorithm, code trace, memory layout or circuit from a screenshot, slide or description; circuits get animated current/voltage flow plus a live oscilloscope view. Use when the user says animate, visualize or show it playing out."
---

# Concept Animator

Turns a concept the user is studying (usually a screenshot of a course page, slide, notebook page or video frame) into an interactive, step-through animation that shows the thing actually running: pointers moving, frames pushing and popping, values changing, current flowing. Works for data structures and algorithms, code traces, memory (stack/heap/references), and circuits.

## Required output, every time

Every run of this skill produces BOTH of these in the same reply:
1. A newly rendered animation widget (show_widget, or the HTML fallback in Step 7).
2. When the subject includes code: a line-by-line explanation of that code in the reply text (rules in the "Line-by-line explanation" section).

Never skip either one. In particular:
- Render the animation in every run, even if the same code or the same screenshot was already animated earlier in the conversation. Never point back to an earlier widget instead of rendering one ("I'm reusing the one above" is not allowed); the user may be reading on another device or scrolling, and the skill's output must stand on its own. Re-rendering the same widget is fine and expected.
- Never answer with only the explanation, and never answer with only the widget when there is code.
- If the visualize tool fails or is unavailable, use the HTML fallback in Step 7; do not drop the animation.

For any circuit analysis request, the animation always has two linked parts: the schematic with current and voltage visibly flowing, and an oscilloscope screen showing what those same signals would look like on a real scope. The full rules are in the "Circuit mode" section below.

This skill works in claude.ai and Claude Code CLI. All instructions are stated in words; do not rely on markdown formatting to carry meaning.

## Workflow

Step 1 - Read the source exactly. Extract the code, values, diagram labels and the lesson's claim from the image or text. Use the source's own example values so the animation matches what the user is looking at. If they ask for something general (for example "animate BFS" or "animate an RC circuit"), pick a small concrete input (4-7 elements, 5-7 nodes, or round component values such as 10 V, 1 kilohm, 1 microfarad).

Step 2 - Verify before drawing. Trace the code by hand on the chosen input, and when there is code, run it in the sandbox and confirm the outputs the animation will show. If the source code has a bug, animate the fixed version and say what was wrong. If the source diagram is inaccurate for the language (common cases: Python has no primitives on the stack, ints are heap objects, small ints are cached, top-level names live in the module dict, a Python list holds references not raw values, C++ strings use small-string optimization), animate what really happens and add a tab or a note for the correction. For circuits, follow the verification rules in Circuit mode.

Step 3 - Pick the representation by subject:
- Array / string: a row of cells with index labels; pointers (i, left, right, slow, fast, mid) as labeled arrows that slide; windows as an outlined box that resizes.
- Linked list: data | next boxes, the next field showing the address it stores, arrows between nodes, a None terminator, head and current pointers.
- Tree / graph: circles and edges; a queue (BFS) or call stack (DFS) strip beside or below; directed edges get arrowheads.
- Grid problems: square cells with distance numbers, walls clickable when cheap.
- Stack / heap / references: two labeled regions; frames as stacked boxes; variables as slots holding arrows to heap objects; show reference counts and freed objects when relevant.
- Recursion / function calls: call stack frames pushing and popping, the paused line saved in each frame, a depth bar against the recursion limit when overflow is the point.
- Hash map / counting: the dict shown as a strip that updates each step.
- Circuits: always use Circuit mode below (schematic with animated flow on top, oscilloscope panel underneath, one shared time playhead).

Step 4 - Build the states first. Represent the animation as an array of snapshots (current line, pointer positions, cell colors, variables, output, one-sentence message). Generate the snapshots by running the algorithm in JavaScript where possible, not by hand-typing each frame, so changing the input or tab cannot desync the picture. render() draws one snapshot and nothing else. For circuits, the "snapshots" are time samples computed from the solved circuit equations (see Circuit mode).

Step 5 - Standard controls and panels on every animation:
- Back (arrow icon), Step, Play/Pause, Reset; Play loops back to the start when finished.
- A "Step n of N" counter.
- When code exists: a code panel with line numbers and the current line highlighted, kept in sync with the drawing.
- A variables line and an output panel when the code prints or returns.
- A message line that says in plain words what just happened, using the concrete values ("Dequeue 2. Enqueue 4, 5.").
- Tabs when the lesson is a contrast: buggy vs fixed, mutation vs rebinding, C vs Python, tree vs graph, infinite vs base case, underdamped vs overdamped.
- Optional interactive inputs when cheap and useful: a target dropdown, a start-node picker, a text input, clickable walls. Validate any typed input.

Step 6 - Visual rules. Use the visualize tool (read_me first, then show_widget) with its design system: 680-wide viewBox, c-* color classes, CSS variables so dark mode works, sentence case, two font weights, no emoji, monospace for code and values. Colors carry meaning, the same way every time: coral = current / being processed, amber = waiting (in queue, on stack, pending), teal = visited / done, purple = neighbor or item being checked, gray = untouched or eliminated, red = error or mismatch. Animate only transform and opacity (the one exception is the oscilloscope trace, which is redrawn as a path or on a canvas), respect prefers-reduced-motion, and keep labels clear of lines and arrows.

Step 7 - Fallback. If the visualize tool is unavailable or fails (for example in the CLI), build the same animation as one self-contained HTML file and deliver it (or publish it as an artifact on claude.ai if the user wants to keep it). The fallback still counts as the required animation; the line-by-line explanation still goes in the reply.

Step 8 - The reply. Render the widget first, then write the reply text. Do not restate what the widget shows. In this order:
1. One line on what it animates (and that the code was run in the sandbox, with the result).
2. When there is code: the line-by-line explanation (see the next section).
3. The key insight the animation makes visible.
4. Any correction to the source.
5. One practical caveat or real-world use if there is a real one. For circuits, this is usually about how the measurement would be taken on a real bench (probe placement, ground clip, current measurement).
Keep it plain. The explanation is the long part; everything else stays short.

## Line-by-line explanation

Required every time the source or the animation includes code, in any language, including small snippets, code that only appears in the widget's code panel, and code that was already explained earlier in the conversation (explain it again; the output must stand on its own).

L1 - Cover every line that does something, in order, as a numbered list. Use the same line numbers as the widget's code panel (and the source's numbering when it shows one), so the user can match the explanation to the highlighted line. Skip only blank lines and pure comments; if a comment states the lesson's point, mention it in the next line's explanation.

L2 - Each item starts with the code itself in inline code, then says in plain English what that line does at run time, not just what it "is". Example: "`current = current.next` follows the link just created, so current moves onto the new last node."

L3 - Tie each line to the animation: name what changes in the picture when that line runs (a node appears, an arrow is stored, a frame is pushed or popped, a pointer moves, a cell changes color), using the same concrete values the widget uses.

L4 - Lines that do several things at once get them spelled out in the order they happen. Common cases: `x = Foo(5)` (make the object, run __init__, bind the name), `a.next = b` (store the address, nothing is copied), `return x` (hand back the reference, pop the frame), a loop header (what range or iterable it produces and when it stops), augmented assignment on immutable values (makes a new object and moves the name).

L5 - Group lines only when they are one idea (for example the four lines of a small __init__, or a two-line if/return guard), and still name each line inside the group.

L6 - Say why each line is needed when that is not obvious: what would break or change if it were removed or reordered (for example "without this line every new node would overwrite the first node's next"). Do this for the lines that carry the algorithm, not for every line.

L7 - Keep each item to one or two sentences. Define a term the first time it is used (reference, frame, node, pointer) only if this conversation has not already defined it.

L8 - If the code was fixed (Step 2), explain the corrected line and say in that same item what the original line did wrong.

## Circuit mode

Use this whenever the request is about circuit analysis: DC resistive networks, nodal or mesh analysis, Thevenin/Norton, superposition, first-order RC and RL transients, second-order RLC responses, AC steady state and phasors, filters, op-amp circuits, diodes and rectifiers. Circuit problems usually have no code; when they do (a simulation script, a SPICE netlist, MATLAB), the line-by-line explanation applies to that code too.

C1 - Solve and verify first. Solve the circuit the way the course would (nodal, mesh, Thevenin, differential equation, phasors) and write down the closed-form expressions for every node voltage and branch current the animation will show. Then confirm them in the sandbox with an independent method: a numeric time-step simulation in Python (numpy, or scipy solve_ivp when available), or ngspice/PySpice if it is installed. Check initial value, final value, time constant or natural frequency, damping type, peak values and phase. Check that KCL holds at every node and KVL around every loop at several sampled times. If the source's answer is wrong, animate the correct one and say what was wrong.

C2 - Layout. One widget, two stacked panels sharing one time playhead:
- Top panel: the schematic, drawn with standard symbols (resistor zigzag, capacitor plates, inductor coils, source circles with + and -, ground symbol, op-amp triangle, diode arrow, switch with its open/closed state). Keep the textbook's node labels, component names and reference directions.
- Bottom panel: the oscilloscope screen.
- A shared time slider under both panels, plus the standard Back / Step / Play / Reset controls. Moving the slider moves the circuit state and the scope's time cursor together.

C3 - Animating current. Current is drawn as small dots (or short dashes) travelling along the wires and through each component.
- Speed is proportional to the magnitude of that branch's current at the playhead time; zero current means the dots stop.
- Direction follows the sign: positive current moves in the textbook's reference arrow direction, negative current moves against it, and the dots visibly slow, stop and reverse when the current changes sign (RLC ringing, AC).
- Use conventional current by default and say so in a small label; add an "electron flow" toggle only if the source uses electron flow.
- Each branch shows a small live readout of its current with units (for example "i1 = 3.2 mA").
- Current through a capacitor is drawn as dots arriving at one plate and leaving the other, with charge (+ and - marks) building on the plates; it is never drawn as dots crossing the gap.
- An inductor shows its stored energy growing and shrinking (for example field lines or a fill whose opacity follows i squared).

C4 - Animating voltage. Voltage is shown in two ways at once:
- Node coloring: each wire segment is tinted by its node voltage on one consistent scale (cool for low, warm for high, ground drawn neutral), with a small legend.
- Component labels: each component shows + and - polarity marks that match the passive sign convention and a live readout of the voltage across it (for example "vC = 6.32 V"). When the polarity flips, the marks flip.
- A capacitor's voltage readout can never jump at a switching instant, and an inductor's current can never jump; if the source implies otherwise, flag it.

C5 - The oscilloscope. Make it look and behave like a real bench scope so the user learns what they would see in lab:
- A dark screen with a 10 by 8 division graticule and finer tick marks on the center axes. The screen stays dark in both light and dark mode (this is the one place fixed colors are allowed); everything outside the screen follows the design system.
- Channel 1 trace in yellow and channel 2 trace in cyan, as on most bench scopes, with a matching channel label, a small ground-level marker on the left edge for each channel, and the volts-per-division setting shown for each channel (for example "CH1 2 V/div").
- A time-per-division setting (for example "1 ms/div"), a trigger marker on the top edge and a trigger-level marker on the right edge, with the trigger set so the waveform is stable (rising edge for a step or switching event, the source sine for AC).
- Pick volts-per-division and time-per-division from the 1-2-5 sequence so the important part of the waveform fills most of the screen: roughly 5 time constants for a first-order transient, several cycles for AC, the full ringing envelope for an underdamped RLC.
- The trace draws from left to right in step with the playhead, like a sweep. Past the playhead the screen is blank (or shows the faded previous sweep when looping).
- A vertical time cursor on the screen marks the playhead time, and the value of each channel at that cursor equals the live readouts on the schematic.
- A measurement row under the screen with the numbers that matter for the lesson: for transients, initial value, final value, time constant (with the 63.2 percent point marked on the trace); for AC, peak-to-peak, RMS, frequency, period and the phase shift between channels; for second-order, peak overshoot, damped frequency and settling time.
- Selectable volts-per-division and time-per-division (small dropdowns or plus/minus buttons) when cheap, so the user can practice reading the screen at different settings.

C6 - Probes on the schematic. Draw where each probe is attached: a probe icon labeled CH1 or CH2 at the measured node, and its ground clip on the circuit's ground. Default to channel 1 on the source or input and channel 2 on the quantity the lesson is about (capacitor voltage, inductor current, output). Let the user click a node to move a probe when cheap, and update the trace to match.
- A scope measures voltage. To show a current, either put channel 2 across a small sense resistor in series (show that resistor on the schematic and label the trace "voltage across R_sense, proportional to i") or draw a clamp-style current probe on the wire and label the channel in amps per division. Say which one is used.
- Bench scope ground clips are tied to earth ground. When the measured voltage is across a component with neither end at circuit ground, show the measurement as two probes plus the math channel "CH1 - CH2", and note in the reply that clipping a ground lead to that floating node on a real bench could short part of the circuit through earth.

C7 - Time stepping. Generate the time samples in JavaScript from the closed-form solution verified in C1 (or from the sandbox's numeric result embedded as an array), never hand-typed frames. Play runs in slow motion with the time scale stated on screen (for example "1 second of playback = 2 ms of circuit time"). The Step button jumps between the moments that matter, each with a plain message using the concrete values:
- Switching problems: t = 0- (before the switch), t = 0+ (just after), t = 1 tau, 2 tau, 3 tau, 5 tau, steady state. Example message: "t = 1 tau = 2 ms. vC = 6.32 V, 63 percent of the way to 10 V. i = 1.84 mA and falling."
- AC: zero crossings, peaks, and the moment the current and voltage peaks differ (to show the phase shift).
- RLC: each peak and trough of the ringing, then settling.
- DC resistive: one state per analysis step (for example each node equation, or each source in superposition), with the dots running at steady speed.

C8 - Subject-specific defaults:
- DC resistive / nodal / mesh: dots at constant speed, flat lines on the scope; if the lesson is superposition, use tabs for each source alone and both together.
- First-order RC or RL: switch toggle on the schematic, exponential trace, tau marked; a slider for R and for C or L that updates tau, the trace and the dot speeds live.
- Second-order RLC: tabs or a damping slider covering underdamped, critically damped and overdamped; dots visibly sloshing back and forth while underdamped.
- AC steady state: CH1 = source voltage, CH2 = the element under study; a small rotating phasor inset beside the scope when the lesson uses phasors; a frequency slider for reactive circuits and filters, with the measured amplitude ratio and phase updating.
- Op-amp: CH1 = input, CH2 = output; show clipping at the supply rails if the gain would exceed them, and show the virtual-short condition (v+ equals v-) as a live readout.
- Diodes / rectifiers: show the diode conducting (dots flowing, highlighted) or blocking (dots stopped, grayed) each half cycle, with the clipped or rectified waveform on the scope.

## Quality checks before sending

- The reply contains a newly rendered animation from this run (not a pointer to an earlier one).
- When there is code, the reply has a line-by-line explanation that covers every non-blank, non-comment line, uses the same line numbers as the widget's code panel, and matches what the animation shows for each line.
- The final output/answer in the widget matches the sandbox run.
- Every step's highlighted code line is the line that actually produced that change.
- Nothing overlaps; pointer labels stay readable when two pointers share a cell (put one above the row and one below).
- Back, Reset and tab switching all restore a correct state.
- Circuits: KCL and KVL hold at every sampled time; the scope value at the cursor matches the schematic readouts; dot speed and direction match the sign and size of each current; capacitor voltage and inductor current are continuous across switching; the volts-per-division and time-per-division settings keep the whole waveform on screen; probe icons on the schematic match the channels shown on the scope.