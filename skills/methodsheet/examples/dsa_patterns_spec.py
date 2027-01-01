"""Example spec: freeCodeCamp 'Data Structure and Algorithm Patterns for LeetCode Interviews'.

Conventions shown here:
- "code": the full solution as plain Python source; build validates it with ast.parse and
  reformats it with black, so write it naturally and let the formatter own spacing.
- Step/formula lines starting with "> " are code lines (monospace, syntax-highlighted);
  write them with PEP 8 spacing: spaces around = and binary operators, after commas,
  none inside brackets. "= value" continuation lines show evaluated results.
- <c>...</c> marks inline code inside handwritten sentences.
"""
from engine import *

DECK = "DSA Patterns for LeetCode Interviews - Method Sheets"
SOURCE = ("Source: freeCodeCamp - Data Structure and Algorithm Patterns for LeetCode Interviews (Sheldon Chai). "
          "Solutions follow the course code; lines marked # fix correct bugs in it.")

TREE = [[3], [9, 20], [None, None, 15, 7]]
SHEETS = []
def add(slug, **spec): SHEETS.append((slug, spec))

# ---------------- II. Hash Maps ----------------
TS = [2, 11, 7, 15]
add("two_sum",
    title="Two Sum", tag="LeetCode 1", crumb="II. Hash Maps  >  V. Practice: Two Sum",
    goal="Return the indices of the two numbers in nums that add up to target, in one pass.",
    given={"draw": A(vals=TS, label="nums"),
           "text": ["> target = 9", "exactly one valid pair; an index can't be used twice"]},
    formula=["> complement = target - num", "check the map <hl>before</hl> inserting",
             "map stores value -> index; lookup O(1) average", "Time O(n);  Space O(n)"],
    code="""
def two_sum(nums, target):
    num_to_index = {}
    for i, num in enumerate(nums):
        complement = target - num
        if complement in num_to_index:
            return [num_to_index[complement], i]
        num_to_index[num] = i
    return []
""",
    steps=[
        {"title": "i = 0, num = 2", "lines": [('complement = target - num', '9 - 2 = 7, not seen'), ('num_to_index[num] = i', 'store num -> index')], "draw": V(A(vals=TS, hl={0: YEL}, ptrs={0: ("i", BLUE)}),
                                              S(items=["{2: 0}"], label="num_to_index after", hl=(0,))),
         "text": ["> complement = 9 - 2", "= <hl>7</hl>", "> 7 in num_to_index  <r>False</r>", "> num_to_index[2] = 0"]},
        {"title": "i = 1, num = 11", "lines": [('complement = target - num', '9 - 11 = -2, not seen'), ('num_to_index[num] = i', 'store num -> index')], "draw": V(A(vals=TS, hl={1: YEL}, dim=(0,), ptrs={1: ("i", BLUE)}),
                                               S(items=["{2: 0, 11: 1}"], label="num_to_index after", hl=(0,))),
         "text": ["> complement = 9 - 11", "= <hl>-2</hl>", "> -2 in num_to_index  <r>False</r>", "> num_to_index[11] = 1"]},
        {"title": "i = 2, num = 7", "lines": [('return [num_to_index[complement], i]', '2 seen at 0 -> [0, 2]')], "draw": V(A(vals=TS, hl={0: GRN, 2: GRN}, dim=(1,), ptrs={2: ("i", BLUE)}),
                                              S(items=["{2: 0, 11: 1}"], label="lookup 2 -> 0")),
         "text": ["> complement = 9 - 7", "= <hl>2</hl>", "> 2 in num_to_index  <g>True</g>",
                  "> return [num_to_index[2], i]", "= <hl>[0, 2]</hl>"]},
    ],
    answer="[0, 2]     (2 + 7 = 9)",
    answer_sub=["One pass, no nested loop: O(n) time, O(n) space."],
    note="Check BEFORE storing. Storing first lets a number pair with itself: target 8 with one 4 "
         "would return [0, 0].")

# ---------------- III. Two Pointers ----------------
PS = ["N", "o", ",", "sp", "o", "n", "!"]
add("valid_palindrome",
    title="Valid Palindrome", tag="LeetCode 125",
    crumb="III. Two Pointers  >  IV. Practice: Valid Palindrome",
    goal="Decide if s reads the same both ways, counting only letters/digits and ignoring case.",
    given={"draw": A(vals=PS, label="s  (sp = space)"),
           "text": ['> s = "No, on!"', "alnum only, lowercased:  n o o n"]},
    formula=["> l, r = 0, len(s) - 1", "skip <c>not s[i].isalnum()</c> on each side",
             "> s[l].lower() != s[r].lower()", "   -> return False", "Time O(n);  Space O(1)"],
    code="""
def is_palindrome(s):
    l, r = 0, len(s) - 1
    while l < r:
        while l < r and not s[l].isalnum():
            l += 1
        while l < r and not s[r].isalnum():
            r -= 1
        if s[l].lower() != s[r].lower():
            return False
        l += 1
        r -= 1
    return True
""",
    steps=[
        {"title": "Skip, then compare ends", "lines": [('while l < r and not s[r].isalnum():', "skip '!' -> r = 5"), ('if s[l].lower() != s[r].lower():', 'match -> move inward')],
         "draw": A(vals=PS, hl={0: GRN, 5: GRN}, cross=(6,), ptrs={0: ("l", BLUE), 5: ("r", ORG)}),
         "text": ["s[6] is '!' -> skipped", "> r -= 1  # r = 5", '> "n" == "n"  <g>True</g>', "> l, r = 1, 4"]},
        {"title": "Compare inner pair", "lines": [('if s[l].lower() != s[r].lower():', 'match -> move inward')],
         "draw": A(vals=PS, hl={1: GRN, 4: GRN}, dim=(0, 5), cross=(6,), ptrs={1: ("l", BLUE), 4: ("r", ORG)}),
         "text": ['> "o" == "o"  <g>True</g>', "> l, r = 2, 3"]},
        {"title": "Pointers meet", "lines": [('while l < r and not s[l].isalnum():', "skip ',' -> l = 3"), ('return True', 'l > r: no mismatch')],
         "draw": A(vals=PS, hl={3: YEL}, dim=(0, 1, 4, 5), cross=(2, 6), ptrs={3: [("l", BLUE), ("r", ORG)]}),
         "text": ["s[2] is ',' -> skipped", "> l += 1  # l = 3 = r", "compares s[3] with itself",
                  "> l, r = 4, 2", "<hl>l > r</hl> -> exit loop"]},
    ],
    answer="True",
    answer_sub=["No mismatch found; each character checked at most once. O(n) time, O(1) space."])

LV = [1, 2, 3, 4, 5, 6]
add("middle_of_linked_list",
    title="Middle of a Linked List", tag="LeetCode 876",
    crumb="III. Two Pointers  >  V. Practice: Middle of a Linked List",
    goal="Return the middle node; for an even-length list, return the second of the two middles.",
    given={"draw": LL(vals=LV),
           "text": ["6 nodes (even): middles are 3 and 4", "spec wants the <b>second</b> middle -> 4"]},
    formula=["slow moves 1 step, fast moves 2", "> while fast and fast.next:",
             "fast at the end -> slow at the middle", "Time O(n);  Space O(1)"],
    code="""
def middle_of_list(head):
    slow, fast = head, head
    while fast and fast.next:
        fast = fast.next.next
        slow = slow.next
    return slow  # fix: book returns slow.val; LeetCode wants the node
""",
    steps=[
        {"title": "Start at head", "lines": [('slow, fast = head, head', 'both start at node 1')], "draw": LL(vals=LV, ptrs={0: [("slow", GRN), ("fast", ORG)]}),
         "text": ["> slow, fast = head, head", "fast and fast.next exist -> loop"]},
        {"title": "Iteration 1", "lines": [('fast = fast.next.next', 'fast +2, slow +1')], "draw": LL(vals=LV, dim=(0,), ptrs={1: ("slow", GRN), 2: ("fast", ORG)}),
         "text": ["> fast = fast.next.next  # 3", "> slow = slow.next  # 2"]},
        {"title": "Iteration 2", "lines": [('fast = fast.next.next', 'fast +2, slow +1')], "draw": LL(vals=LV, dim=(0, 1), ptrs={2: ("slow", GRN), 4: ("fast", ORG)}),
         "text": ["> fast = fast.next.next  # 5", "> slow = slow.next  # 3", "5.next is 6 -> keep going"]},
        {"title": "Iteration 3", "lines": [('fast = fast.next.next', 'fast +2, slow +1'), ('return slow', 'slow stops at node 4')], "draw": LL(vals=LV, hl={3: YEL}, dim=(0, 1, 2), ptrs={3: ("slow", GRN), 6: ("fast", ORG)}),
         "text": ["> fast = fast.next.next", "= <hl>None</hl>", "> slow = slow.next", "= <hl>4</hl>", "loop condition False -> stop"]},
    ],
    answer="node 4",
    answer_sub=["slow walks n/2 steps while fast walks n: one traversal, O(n) time, O(1) space."],
    note="The book returns <c>slow.val</c>; LeetCode 876 expects the node itself, so return <c>slow</c>.")

# ---------------- IV. Sliding Window ----------------
SW = [2, 1, 5, 1, 3, 2]
add("max_subarray_length_k",
    title="Maximum Subarray of Length K", tag="fixed window (cf. LeetCode 643)",
    crumb="IV. Sliding Window  >  IV. Practice: Maximum Subarray of Length K",
    goal="Find the largest sum of any contiguous subarray of exactly k elements.",
    given={"draw": A(vals=SW, label="nums"), "text": ["> k = 3", "brute force re-sums each window: O(n*k)"]},
    formula=["> window_sum = sum(nums[:k])", "each slide:", "> window_sum -= nums[right - k]",
             "> window_sum += nums[right]", "Time O(n);  Space O(1)"],
    code="""
def max_subarray_sum(nums, k):
    window_sum = sum(nums[:k])
    largest = window_sum
    for right in range(k, len(nums)):
        left = right - k
        window_sum -= nums[left]
        window_sum += nums[right]
        largest = max(largest, window_sum)
    return largest
""",
    steps=[
        {"title": "Initial window [0..2]", "lines": [('window_sum = sum(nums[:k])', '2 + 1 + 5 = 8')], "draw": A(vals=SW, window=(0, 2, YEL)),
         "text": ["> window_sum = 2 + 1 + 5", "= <hl>8</hl>", "> largest = 8"]},
        {"title": "right = 3", "lines": [('window_sum -= nums[left]', 'drop left, add right')], "draw": A(vals=SW, window=(1, 3, YEL), cross=(0,), ptrs={0: ("left", RED), 3: ("right", GRN)}),
         "text": ["> window_sum = 8 - 2 + 1", "= <hl>7</hl>", "> largest = max(8, 7)  # 8"]},
        {"title": "right = 4", "lines": [('window_sum -= nums[left]', 'drop left, add right'), ('largest = max(largest, window_sum)', 'new best 9')], "draw": A(vals=SW, window=(2, 4, YEL), cross=(0, 1), ptrs={1: ("left", RED), 4: ("right", GRN)}),
         "text": ["> window_sum = 7 - 1 + 3", "= <hl>9</hl>", "> largest = max(8, 9)  # 9"]},
        {"title": "right = 5", "lines": [('window_sum -= nums[left]', 'drop left, add right'), ('return largest', '9')], "draw": A(vals=SW, window=(3, 5, YEL), cross=(0, 1, 2), ptrs={2: ("left", RED), 5: ("right", GRN)}),
         "text": ["> window_sum = 9 - 5 + 2", "= <hl>6</hl>", "> largest = max(9, 6)  # 9"]},
    ],
    answer="9     (window [5, 1, 3])",
    answer_sub=["Two updates per slide instead of re-summing k values: O(n) time, O(1) space."])

LS = list("abcbd")
add("longest_substring",
    title="Longest Substring Without Repeating Characters", tag="LeetCode 3",
    crumb="IV. Sliding Window  >  V. Practice: Longest Substring Without Repeating Chars",
    goal="Find the length of the longest substring of s that has no repeated character.",
    given={"draw": A(vals=LS, label="s"), "text": ['> s = "abcbd"', "return the length, not the substring"]},
    formula=["> counter[s[r]] += 1", "> while counter[s[r]] > 1:", ">     counter[s[l]] -= 1", ">     l += 1",
             "> longest = max(longest, r - l + 1)", "Time O(n);  Space O(alphabet)"],
    code="""
from collections import defaultdict

def length_of_longest_substring(s):
    longest = 0
    l = 0
    counter = defaultdict(int)
    for r in range(len(s)):
        counter[s[r]] += 1
        while counter[s[r]] > 1:
            counter[s[l]] -= 1
            l += 1
        longest = max(longest, r - l + 1)
    return longest
""",
    steps=[
        {"title": "r = 0..2: grow", "lines": [('counter[s[r]] += 1', 'add s[r] to window'), ('longest = max(longest, r - l + 1)', 'update best')], "draw": A(vals=LS, window=(0, 2, YEL), ptrs={0: ("l", BLUE), 2: ("r", ORG)}),
         "text": ['> counter == {"a": 1, "b": 1, "c": 1}', "no count > 1 -> no shrink", "> longest = 2 - 0 + 1", "= <hl>3</hl>"]},
        {"title": "r = 3: duplicate 'b'", "lines": [('while counter[s[r]] > 1:', "'b' twice -> shrink"), ('l += 1', 'l: 0 -> 1 -> 2')], "draw": A(vals=LS, window=(0, 3, RED), hl={1: RED, 3: RED}, ptrs={0: ("l", BLUE), 3: ("r", ORG)}),
         "text": ['> counter["b"] == 2  <r>invalid</r>', 'drop "a":', "> l += 1  # l = 1", 'drop "b":', "> l += 1  # l = 2"]},
        {"title": "Window after shrink", "lines": [('longest = max(longest, r - l + 1)', 'update best')], "draw": A(vals=LS, window=(2, 3, YEL), cross=(0, 1), ptrs={2: ("l", BLUE), 3: ("r", ORG)}),
         "text": ['window "cb" is valid', "> r - l + 1", "= <hl>2</hl>", "> longest = max(3, 2)  # 3"]},
        {"title": "r = 4: add 'd'", "lines": [('counter[s[r]] += 1', 'add s[r] to window'), ('longest = max(longest, r - l + 1)', 'update best')], "draw": A(vals=LS, window=(2, 4, YEL), cross=(0, 1), ptrs={2: ("l", BLUE), 4: ("r", ORG)}),
         "text": ['> counter["d"] == 1', "> longest = max(3, 4 - 2 + 1)", "= <hl>3</hl>"]},
    ],
    answer="3     ('abc', tied by 'cbd')",
    answer_sub=["Every character enters the window once and leaves at most once: O(n) time."],
    note="A last-seen-index map lets <c>l</c> jump straight past the duplicate instead of stepping - same O(n), fewer moves.")

# ---------------- V. Binary Search ----------------
RS = [30, 40, 50, 10, 20]
add("min_rotated_sorted_array",
    title="Find Minimum in Rotated Sorted Array", tag="LeetCode 153",
    crumb="V. Binary Search  >  IV. Practice: Min in Rotated Sorted Array",
    goal="Find the index of the minimum in a sorted array rotated at an unknown pivot.",
    given={"draw": V(A(vals=RS, label="nums"),
                     A(vals=["F", "F", "F", "T", "T"], label="nums[i] <= nums[-1] ?", hl={3: GRN, 4: GRN}, idx=False)),
           "text": ["rotated from [10, 20, 30, 40, 50]", "want the <b>first T</b>"]},
    formula=["> nums[mid] <= nums[-1]  # feasible", "pattern F F F T T", "> best, right = mid, mid - 1  # if T",
             "> left = mid + 1  # if F", "Time O(log n);  Space O(1)"],
    code="""
def find_min_rotated(nums):
    left, right = 0, len(nums) - 1
    best = -1
    while left <= right:
        mid = (left + right) // 2
        if nums[mid] <= nums[-1]:
            best = mid
            right = mid - 1
        else:
            left = mid + 1
    return best
""",
    steps=[
        {"title": "left = 0, right = 4", "lines": [('mid = (left + right) // 2', 'probe the middle'), ('left = mid + 1', '50 > 20 -> go right')], "draw": A(vals=RS, hl={2: RED}, ptrs={0: ("l", BLUE), 2: ("mid", YEL), 4: ("r", ORG)}),
         "text": ["> mid = (0 + 4) // 2  # 2", "> 50 <= 20  <r>False</r>", "> left = mid + 1  # 3"]},
        {"title": "left = 3, right = 4", "lines": [('mid = (left + right) // 2', 'probe the middle'), ('best = mid', '10 <= 20 -> best = 3')], "draw": A(vals=RS, hl={3: GRN}, cross=(0, 1, 2), ptrs={3: [("l", BLUE), ("mid", YEL)], 4: ("r", ORG)}),
         "text": ["> mid = (3 + 4) // 2  # 3", "> 10 <= 20  <g>True</g>", "> best = mid", "= <hl>3</hl>", "> right = mid - 1  # 2"]},
        {"title": "left > right: stop", "lines": [('return best', '3')], "draw": A(vals=RS, hl={3: YEL}, cross=(0, 1, 2, 4), ptrs={3: ("best", YEL)}),
         "text": ["search space is empty", "> return best", "= <hl>3</hl>"]},
    ],
    answer="index 3     (value 10)",
    answer_sub=["2 probes instead of 5: O(log n) time, O(1) space."],
    note="The array isn't sorted - the T/F condition is. That monotonic F...F T...T shape is all binary search needs.")

# ---------------- VI. BFS ----------------
add("level_order_traversal",
    title="Binary Tree Level Order Traversal", tag="LeetCode 102",
    crumb="VI. Breadth-First Search  >  IV. Practice: Binary Tree Level Order Traversal",
    goal="Return node values grouped by depth, top to bottom, left to right.",
    given={"draw": T(w=520, levels=TREE), "text": ["output: one list per level"]},
    formula=["> queue = deque([root])", "> n = len(queue)  # snapshot", "pop exactly n nodes = one level",
             "enqueue left, then right", "Time O(n);  Space O(width)"],
    code="""
from collections import deque

def level_order(root):
    if not root:  # fix: book crashes on an empty tree
        return []
    res = []
    queue = deque([root])
    while queue:
        n = len(queue)
        level = []
        for _ in range(n):
            node = queue.popleft()
            level.append(node.val)
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
        res.append(level)
    return res
""",
    steps=[
        {"title": "Level 0", "lines": [('n = len(queue)', 'snapshot level size'), ('res.append(level)', 'add [3]')], "draw": H(T(w=360, levels=TREE, hl={3: YEL}), S(items=["3"], label="queue"), 390),
         "text": ["> n = 1", "pop 3, push 9 and 20", "> res", "= <hl>[[3]]</hl>"]},
        {"title": "Level 1", "lines": [('n = len(queue)', 'snapshot level size'), ('res.append(level)', 'add [9, 20]')], "draw": H(T(w=360, levels=TREE, hl={9: YEL, 20: YEL}, dim=(3,)), S(items=["9", "20"], label="queue"), 390),
         "text": ["> n = 2  # snapshot", "pop 9 (leaf)", "pop 20, push 15 and 7", "> res[-1]", "= <hl>[9, 20]</hl>"]},
        {"title": "Level 2", "lines": [('n = len(queue)', 'snapshot level size'), ('res.append(level)', 'add [15, 7]')], "draw": H(T(w=360, levels=TREE, hl={15: YEL, 7: YEL}, dim=(3, 9, 20)), S(items=["15", "7"], label="queue"), 390),
         "text": ["> n = 2", "pop both (leaves)", "> res[-1]", "= <hl>[15, 7]</hl>", "queue empty -> return"]},
    ],
    answer="[[3], [9, 20], [15, 7]]",
    answer_sub=["Each node enqueued and dequeued once: O(n) time; the queue holds at most one level."],
    note="The book's version starts the queue as <c>[None]</c> on an empty tree and crashes on <c>node.val</c>; "
         "the guard marked <c># fix</c> handles it.")

FF0 = [[1, 1, 1], [1, 1, 0], [1, 0, 1]]
add("flood_fill",
    title="Flood Fill", tag="LeetCode 733",
    crumb="VI. Breadth-First Search  >  V. Practice: Flood Fill",
    goal="Recolor the 4-connected region containing (r, c) that shares its original color.",
    given={"draw": G(rows=FF0, hl={(1, 1): YEL}),
           "text": ["> r, c, color = 1, 1, 2", "up / down / left / right only"]},
    formula=["> original_color = image[r][c]", "paint + mark visited when ENQUEUED",
             "neighbor: in bounds and == original", "Time O(R*C);  Space O(R*C)"],
    code="""
from collections import deque

def flood_fill(image, r, c, color):
    rows, cols = len(image), len(image[0])
    original_color = image[r][c]  # fix: book set this inside bfs()

    def get_neighbors(row, col):
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = row + dr, col + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                if image[nr][nc] == original_color:
                    yield (nr, nc)

    def bfs(root):
        queue = deque([root])
        visited = [[False]*cols for _ in range(rows)]
        row, col = root
        image[row][col] = color
        visited[row][col] = True
        while queue:
            coord = queue.popleft()
            for neighbor in get_neighbors(*coord):
                nr, nc = neighbor
                if not visited[nr][nc]:
                    image[nr][nc] = color
                    visited[nr][nc] = True
                    queue.append(neighbor)

    bfs((r, c))
    return image
""",
    steps=[
        {"title": "Start at (1, 1)", "lines": [('original_color = image[r][c]', 'original color = 1'), ('image[row][col] = color', 'paint start (1, 1)')], "draw": H(G(rows=[[1, 1, 1], [1, 2, 0], [1, 0, 1]], hl={(1, 1): YEL}),
                                              S(items=["(1, 1)"], label="queue"), 250),
         "text": ["> original_color = 1", "> image[1][1] = 2", "> queue = deque([(1, 1)])"]},
        {"title": "Pop (1, 1)", "lines": [('image[nr][nc] = color', 'paint matching neighbor')], "draw": H(G(rows=[[1, 2, 1], [2, 2, 0], [1, 0, 1]], hl={(0, 1): YEL, (1, 0): YEL, (1, 1): BLUED}),
                                         S(items=["(0, 1)", "(1, 0)"], label="queue"), 250),
         "text": ["up (0, 1) is 1  <g>paint</g>", "down (2, 1) is 0  <r>no</r>", "left (1, 0) is 1  <g>paint</g>", "right (1, 2) is 0  <r>no</r>"]},
        {"title": "Pop (0, 1)", "lines": [('image[nr][nc] = color', 'paint matching neighbor'), ('if image[nr][nc] == original_color:', '(1, 1) is 2 now -> skip')], "draw": H(G(rows=[[2, 2, 2], [2, 2, 0], [1, 0, 1]],
                                           hl={(0, 0): YEL, (0, 2): YEL, (0, 1): BLUED, (1, 1): BLUED, (1, 0): BLUED}),
                                         S(items=["(1, 0)", "(0, 0)", "(0, 2)"], label="queue"), 250),
         "text": ["left (0, 0), right (0, 2)  <g>paint</g>", "down (1, 1) is already 2 -> skip"]},
        {"title": "Pop (1, 0), then drain", "lines": [('image[nr][nc] = color', 'paint matching neighbor'), ('return image', 'queue empty -> done')], "draw": H(G(rows=[[2, 2, 2], [2, 2, 0], [2, 0, 1]],
                                                       hl={(2, 0): YEL, (0, 0): BLUED, (0, 1): BLUED, (0, 2): BLUED, (1, 0): BLUED, (1, 1): BLUED}),
                                                     S(items=["(0, 0)", "(0, 2)", "(2, 0)"], label="queue"), 250),
         "text": ["down (2, 0) is 1  <g>paint</g>", "remaining pops add nothing", "> return image"]},
    ],
    answer="[[2, 2, 2], [2, 2, 0], [2, 0, 1]]",
    answer_sub=["(2, 2) keeps color 1: it touches the region only diagonally. O(R*C) time and space."],
    note="Book bug: <c>get_neighbors</c> reads <c>original_color</c>, but the book assigns it inside <c>bfs()</c>, "
         "so Python raises NameError. The <c># fix</c> line moves it up into <c>flood_fill</c>.")

# ---------------- VII. DFS ----------------
add("max_depth_binary_tree",
    title="Maximum Depth of Binary Tree", tag="LeetCode 104",
    crumb="VII. Depth-First Search  >  IV. Practice: Maximum Depth of Binary Tree",
    goal="Find the number of nodes on the longest root-to-leaf path.",
    given={"draw": T(w=520, levels=TREE), "text": ["answer bubbles up from the leaves"]},
    formula=["> dfs(None) == 0", "> max(dfs(node.left), dfs(node.right)) + 1",
             "post-order: children first", "Time O(n);  Space O(h) stack"],
    code="""
def max_depth(root):
    def dfs(node):
        if node is None:
            return 0
        left_depth = dfs(node.left)
        right_depth = dfs(node.right)
        return max(left_depth, right_depth) + 1

    return dfs(root)  # fix: book returns dfs(root) - 1 (edge count)
""",
    steps=[
        {"title": "Left leaf 9", "lines": [('return 0', 'None child -> 0'), ('return max(left_depth, right_depth) + 1', 'leaf 9 -> 1')], "draw": T(w=440, levels=TREE, hl={9: YEL}, notes={9: "1"}),
         "text": ["both children None", "> max(0, 0) + 1", "= <hl>1</hl>"]},
        {"title": "Right subtree", "lines": [('return max(left_depth, right_depth) + 1', '20 -> max(1, 1) + 1 = 2')], "draw": T(w=440, levels=TREE, hl={20: YEL}, notes={9: "1", 15: "1", 7: "1", 20: "2"}),
         "text": ["> dfs(15) == 1", "> dfs(7) == 1", "> max(1, 1) + 1", "= <hl>2</hl>"]},
        {"title": "Back at the root", "lines": [('return max(left_depth, right_depth) + 1', '3 -> max(1, 2) + 1 = 3')], "draw": T(w=440, levels=TREE, hl={3: YEL}, notes={9: "1", 15: "1", 7: "1", 20: "2", 3: "3"}),
         "text": ["> max(1, 2) + 1", "= <hl>3</hl>", "book: <c>dfs(root) - 1</c> = 2"]},
    ],
    answer="3     (LeetCode 104 counts nodes)",
    answer_sub=["The book's version returns 2 because it counts edges (root = depth 0). O(n) time, O(h) stack."],
    note="Submitting the book's <c>- 1</c> to LeetCode 104 fails. Return <c>dfs(root)</c> there.")

IS = [[1, 1, 0, 0], [1, 0, 0, 1], [0, 0, 1, 1], [1, 0, 0, 0]]
ISA = [(0, 0), (0, 1), (1, 0)]; ISB = [(1, 3), (2, 3), (2, 2)]
def sink(g, cells):
    g = [row[:] for row in g]
    for r, c in cells: g[r][c] = 0
    return g
add("number_of_islands",
    title="Number of Islands", tag="LeetCode 200",
    crumb="VII. Depth-First Search  >  V. Practice: Number of Islands",
    goal="Count groups of land cells connected up, down, left, or right.",
    given={"draw": G(rows=IS), "text": ["1 = land, 0 = water (strings '1'/'0' in code)", "diagonals do not connect"]},
    formula=["scan every cell", '> if grid[r][c] == "1":', ">     dfs(r, c)", ">     count += 1",
             "dfs sinks land so it is never recounted", "Time O(R*C);  Space O(R*C) stack"],
    code="""
def num_islands(grid):
    rows, cols = len(grid), len(grid[0])

    def get_neighbors(r, c):
        result = []
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                result.append((nr, nc))
        return result

    def dfs(r, c):
        if grid[r][c] == '0':
            return
        grid[r][c] = '0'  # mark as visited by sinking
        for nr, nc in get_neighbors(r, c):
            if grid[nr][nc] == '1':
                dfs(nr, nc)

    count = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == '1':
                dfs(r, c)
                count += 1
    return count
""",
    steps=[
        {"title": "Scan hits (0, 0)", "lines": [('count += 1', 'new island found')], "draw": G(rows=IS, hl={c: YEL for c in ISA}),
         "text": ["sinks (0, 0), (0, 1), (1, 0)", "> count += 1", "= <hl>1</hl>"]},
        {"title": "Scan hits (1, 3)", "lines": [('count += 1', 'new island found'), ('dfs(nr, nc)', '(1, 3) -> (2, 3) -> (2, 2)')], "draw": G(rows=sink(IS, ISA), hl={c: YEL for c in ISB}, dim=ISA),
         "text": ["dfs (1, 3) -> (2, 3) -> (2, 2)", "> count += 1", "= <hl>2</hl>"]},
        {"title": "Scan hits (3, 0)", "lines": [('count += 1', 'new island found')], "draw": G(rows=sink(IS, ISA + ISB), hl={(3, 0): YEL}, dim=ISA + ISB),
         "text": ["lone cell sinks itself", "> count += 1", "= <hl>3</hl>", "rest of scan sees only water"]},
    ],
    answer="3 islands",
    answer_sub=["Each cell is sunk at most once: O(R*C) time, O(R*C) worst-case recursion depth."],
    note="<c>dfs</c> mutates the grid. Copy it first if the caller needs it intact; huge all-land grids can hit "
         "Python's recursion limit.")

# ---------------- VIII. Backtracking ----------------
WB = [["A", "B", "C", "E"], ["S", "F", "C", "S"], ["A", "D", "E", "E"]]
def mark(cells):
    g = [row[:] for row in WB]
    for r, c in cells: g[r][c] = "*"
    return g
add("word_search",
    title="Word Search", tag="LeetCode 79",
    crumb="VIII. Backtracking  >  III. Practice: Word Search",
    goal="Decide if word can be traced through adjacent cells without reusing a cell.",
    given={"draw": G(rows=WB), "text": ['> word = "ABCCED"', "moves: up, down, left, right"]},
    formula=["mismatch -> return False (prune)", "last char matched -> return True",
             '> board[r][c] = "*"  # commit', "recurse into 4 neighbors", "> board[r][c] = temp  # undo",
             "Time O(R*C*3^L);  Space O(L)"],
    code="""
def word_search(board, word):
    rows, cols = len(board), len(board[0])

    def dfs(r, c, index):
        if board[r][c] != word[index]:
            return False
        if index == len(word) - 1:
            return True
        temp = board[r][c]
        board[r][c] = '*'  # mark as used
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                if dfs(nr, nc, index + 1):
                    board[r][c] = temp
                    return True
        board[r][c] = temp  # undo: restore original character
        return False

    for r in range(rows):
        for c in range(cols):
            if dfs(r, c, 0):
                return True
    return False
""",
    steps=[
        {"title": "Start (0, 0) = 'A'", "lines": [('if board[r][c] != word[index]:', 'mismatch -> prune'), ('if dfs(nr, nc, index + 1):', 'match -> go deeper')], "draw": G(rows=mark([(0, 0)]), hl={(0, 0): YEL, (1, 0): RED, (0, 1): GRN}),
         "text": ["'A' matches word[0], mark '*'", "down (1, 0) 'S' != 'B'  <r>prune</r>", "right (0, 1) 'B'  <g>match</g>"]},
        {"title": "B -> C -> C", "lines": [('if board[r][c] != word[index]:', 'mismatch -> prune'), ('if dfs(nr, nc, index + 1):', 'match -> go deeper')], "draw": G(rows=mark([(0, 0), (0, 1), (0, 2)]), hl={(0, 0): YEL, (0, 1): YEL, (0, 2): YEL, (1, 2): GRN, (1, 1): RED}),
         "text": ["at (0, 1): down 'F'  <r>prune</r>", "left '*'  <r>prune</r>", "right (0, 2) 'C' = word[2]",
                  "at (0, 2): down (1, 2) 'C'  <g>match</g>"]},
        {"title": "C -> E -> D", "lines": [('if board[r][c] != word[index]:', 'mismatch -> prune'), ('if index == len(word) - 1:', "'D' is last -> True")], "draw": G(rows=mark([(0, 0), (0, 1), (0, 2), (1, 2), (2, 2)]),
                                           hl={(0, 0): YEL, (0, 1): YEL, (0, 2): YEL, (1, 2): YEL, (2, 2): YEL, (2, 1): GRN}),
         "text": ["at (1, 2): up '*'  <r>prune</r>", "down (2, 2) 'E' = word[4]", "at (2, 2): left (2, 1) 'D'",
                  "> index == len(word) - 1", "= <hl>True</hl>"]},
        {"title": "Unwind", "lines": [('board[r][c] = temp', 'restore, then return True', 1)], "draw": G(rows=WB, hl={c: BLUED for c in [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2), (2, 1)]}),
         "text": ["every frame restores before returning:", "> board[r][c] = temp", "board ends exactly as it started"]},
    ],
    answer="True     (A -> B -> C -> C -> E -> D)",
    answer_sub=["Worst case O(R*C*3^L): after the first move each cell has at most 3 unvisited neighbors."])

# ---------------- IX. Heaps ----------------
KP = [(3, 3), (5, -1), (-2, 4)]
add("k_closest_points",
    title="K Closest Points to Origin", tag="LeetCode 973",
    crumb="IX. Priority Queues and Heaps  >  II. Practice: K Closest Points to Origin",
    goal="Return the k points nearest the origin (0, 0).",
    given={"draw": P(pts=KP, sel=(0, 2)), "text": ["> points = [[3, 3], [5, -1], [-2, 4]]", "> k = 2"]},
    formula=["> dist_sq = x * x + y * y  # no sqrt", "> heappush(heap, (dist_sq, [x, y]))", "pop k times",
             "Time O(n log n + k log n);  Space O(n)"],
    code="""
from heapq import heappush, heappop

def k_closest(points, k):
    heap = []
    for x, y in points:
        dist_sq = x * x + y * y
        heappush(heap, (dist_sq, [x, y]))
    result = []
    for _ in range(k):
        _, point = heappop(heap)
        result.append(point)
    return result
""",
    steps=[
        {"title": "Squared distances", "lines": [('dist_sq = x * x + y * y', '18, 26, 20')], "draw": A(vals=[18, 26, 20], label="dist_sq per point", idx=False, hl={0: YEL, 2: YEL}),
         "text": ["> 3 * 3 + 3 * 3", "= <hl>18</hl>", "> 5 * 5 + (-1) * (-1)", "= <hl>26</hl>", "> (-2) * (-2) + 4 * 4", "= <hl>20</hl>"]},
        {"title": "Push all three", "lines": [('heappush(heap, (dist_sq, [x, y]))', 'min-heap keyed by dist')], "draw": T(w=320, levels=[[18], [26, 20]], hl={18: YEL}),
         "text": ["> heappush(heap, (18, [3, 3]))", "> heappush(heap, (26, [5, -1]))", "> heappush(heap, (20, [-2, 4]))",
                  "root = smallest distance = <hl>18</hl>"]},
        {"title": "Pop k = 2 times", "lines": [('_, point = heappop(heap)', '(18, ...), then (20, ...)')], "draw": H(T(w=220, levels=[[20], [26]], hl={20: YEL}),
                                              S(items=["[3, 3]", "[-2, 4]"], label="result"), 260),
         "text": ["> heappop(heap)", "= (18, [3, 3])", "> heappop(heap)", "= (20, [-2, 4])"]},
    ],
    answer="[[3, 3], [-2, 4]]",
    answer_sub=["O(n log n) to push everything, O(k log n) to pop; O(n) space."],
    note="Interview upgrade: keep a max-heap capped at k (push <c>(-dist_sq, point)</c>, pop when size > k) "
         "for O(n log k) time, O(k) space.")

add("kth_largest_element",
    title="Kth Largest Element in an Array", tag="LeetCode 215",
    crumb="IX. Priority Queues and Heaps  >  III. Practice: Kth Largest Element",
    goal="Find the element that would sit k-th from the end if nums were sorted.",
    given={"draw": A(vals=[3, 2, 1, 5, 6, 4], label="nums"), "text": ["> k = 2", "sorted descending: 6, 5, 4, 3, 2, 1"]},
    formula=["negate so the min-heap acts as a max-heap", "> heapify(heap)  # O(n)", "pop k - 1 times",
             "> return -heappop(heap)", "Time O(n + k log n);  Space O(n)"],
    code="""
from heapq import heapify, heappop

def find_kth_largest(nums, k):
    heap = [-n for n in nums]
    heapify(heap)
    for _ in range(k - 1):
        heappop(heap)
    return -heappop(heap)
""",
    steps=[
        {"title": "Negate", "lines": [('heap = [-n for n in nums]', 'negate -> max-heap')], "draw": A(vals=[-3, -2, -1, -5, -6, -4], label="heap = [-n for n in nums]"),
         "text": ["heapq is a min-heap only;", "negating flips the order so", "the largest value sits on top"]},
        {"title": "heapify", "lines": [('heapify(heap)', 'O(n) -> root is -6')], "draw": T(w=420, levels=[[-6], [-5, -4], [-3, -2, -1, None]], hl={-6: YEL}),
         "text": ["> heapify(heap)", "= [-6, -5, -4, -3, -2, -1]", "root -6 is the largest (6)"]},
        {"title": "Pop k - 1 = 1 time", "lines": [('heappop(heap)', 'drop -6 (the 6)')], "draw": T(w=420, levels=[[-5], [-3, -4], [-1, -2, None, None]], hl={-5: YEL}),
         "text": ["> heappop(heap)", "= -6", "sift-down -> new root <hl>-5</hl>"]},
        {"title": "Final pop", "lines": [('return -heappop(heap)', '-(-5) = 5')], "draw": A(vals=[5], label="-heappop(heap)", idx=False, hl={0: YEL}),
         "text": ["> -heappop(heap)", "= <hl>5</hl>"]},
    ],
    answer="5",
    answer_sub=["O(n) heapify + O(k log n) pops; O(n) space."],
    note="Usual follow-up: a size-k min-heap of the raw values gives O(n log k) time and O(k) space.")
