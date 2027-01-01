---
name: "coding-drills"
description: "Generate a set of practice coding problems plus a separate answer key whose solutions carry aligned plain-English pseudocode comments on every line. Use when the user asks for coding problems, drills or practice."
---

# Coding Drills

Produces two things for every request: a problem set the user can work through in Jupyter, and an answer key where every solution line has a plain-English pseudocode comment aligned beside it. The answer key is the part that teaches; it must match the format in "Answer key format" exactly.

This skill works in claude.ai and Claude Code CLI. All instructions are stated in words; do not rely on markdown formatting to carry meaning.

## Workflow

Step 1 - Scope. Take the topic, language and count from the request. Defaults when not given: Python, 10 problems, the topic the user is currently studying in this conversation (for example doubly linked lists, hash tables, sliding window). Do not ask unless the topic itself is unclear.

Step 2 - Design the set. Order problems from easy to hard in lettered tiers: A (one idea, one loop), B (two ideas combined, or one tricky edge case), C (interview-level). Give each an ID (A1, A2, B1 ...) and a function signature. Cover the topic's core moves and its classic traps (empty input, single element, head/tail ends, duplicates, None checks before attribute access, off-by-one). No two problems should test the same move the same way.

Step 3 - Write each problem with:
- Header: ID and signature, for example "B9 - links_ok(head)".
- One or two sentences saying exactly what to return or print, including the empty-input case.
- An examples block (input -> output), at least two rows, one of them an edge case.
- A collapsible hint (HTML details tag) that points at the idea, not the code.
- A stub cell: the signature plus `raise NotImplementedError`.
- A test cell headed "# run to check <ID>" using the harness (Step 4), with every example plus at least one hidden edge case.

Step 4 - Harness. The first code cell of both notebooks defines the shared test tools, plus any builders the topic needs (for example `build(values)` returning `(head, tail)` for a doubly linked list, or a Node class). Minimum harness:

    import contextlib, io, traceback

    def expect(actual, expected, label):
        ok = actual == expected
        print(("PASS " if ok else "FAIL ") + label)
        if not ok:
            print(f"   expected {expected!r}, got {actual!r}")
            raise AssertionError(label)

    def printed(fn, *args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            fn(*args)
        return buf.getvalue().splitlines()

    def test(pid):
        def run(check):
            try:
                check()
                print(f"{pid}: all checks passed")
            except NotImplementedError:
                print(f"{pid}: not attempted yet")
            except AssertionError:
                print(f"{pid}: see FAIL above")
            except Exception:
                traceback.print_exc()
            return check
        return run

Use `printed(...)` for problems whose answer is printed output. Use `is` checks inside expect calls when identity matters (for example `expect(node.next.prev is node, True, ...)`).

Step 5 - Solve and verify every problem in the sandbox before delivering. Write each solution, add the comments (next section), then run the full answer-key notebook top to bottom (jupyter nbconvert --execute, or extract the cells and run them with python). Every test must print "all checks passed". Also run the problem notebook and confirm each test cell prints "not attempted yet" rather than crashing. Fix and re-run until both are clean. Never deliver an answer that has not passed its own tests.

Step 6 - Deliver two Jupyter notebooks, named after the topic:
- `<topic>_drills_<N>.ipynb`: the problems (harness, then each problem's markdown, stub and test cell). No answers anywhere in it.
- `<topic>_drills_<N>_KEY.ipynb`: the same layout with each stub replaced by the commented solution, so every test cell passes when run.
Build them with nbformat (pip install nbformat if missing) or by writing the notebook JSON directly. On claude.ai, send both files with the file-sending tool, problems first. In Claude Code CLI, write them to the working directory and print both absolute paths. In the reply, list the problem IDs and titles in one short list, and do not paste the answers into the chat unless the user asks for them.

## Answer key format (required)

Every solution in the key looks like this example:

    def links_ok(head):                      # get the first node of the list
        if head is None:                     # IF the list is empty
            return True                      #     no links, so nothing is broken -> True
        if head.prev is not None:            # IF the first node points back at something
            return False                     #     wrong: nothing comes before the head -> False
        node = head                          # stand on the first node
        while node.next is not None:         # WHILE there is a node after the one I'm on
            if node.next.prev is not node:   #     IF that next node's back-pointer isn't me
                return False                 #         the link is broken -> False
            node = node.next                 #     link is fine, step forward to the next node
        return True                          # every back-pointer checked out -> True

Rules:
K1 - Every non-blank line gets a comment, including the def line (say what the inputs are) and every return.
K2 - Comments are plain-English pseudocode of what the line does, in the voice of someone walking the data ("stand on the first node", "step forward"), never a restatement of the syntax ("assign head to node" is wrong).
K3 - All the `#` marks in one function start in the same column: at least three spaces after the longest code line in that function. Different functions may use different columns.
K4 - The comment text mirrors the code's nesting: lines at the function-body level start right after "# "; each deeper block level adds four spaces after the "#", so the comments read as an indented outline.
K5 - Control-flow lines start with the keyword in capitals: IF, ELSE IF, ELSE, WHILE, FOR EACH, TRY, EXCEPT. A line inside a branch says what it means, not what it does mechanically.
K6 - Return lines end with "-> value" after the reason, for example "no links, so nothing is broken -> True". Raise lines end with "-> raise <Error>".
K7 - Keep each full line under 100 characters. If a comment would run past that, shorten the comment; never wrap a comment onto a second line and never break the code line.
K8 - Follow the guard-first rules the course teaches: check for None before reading .data, .next or .prev; use `is` / `is not` with None and for node identity.
K9 - After writing the comments, run a small check in the sandbox that, for each function, every non-blank line contains "#" and all "#" columns are equal, and that the file still parses with ast.parse. Fix any misalignment before delivering.

## Quality checks before sending

- Every key solution passes all of its tests in a fresh run of the KEY notebook.
- The problem notebook runs without errors and shows "not attempted yet" for each problem.
- Every solution follows K1 to K9; the alignment check passed.
- No answer, hint-that-is-really-the-answer, or solution code appears in the problems notebook or the chat reply.
- Examples in each problem statement match what the key solution actually returns.