#!/usr/bin/env python3
"""Generate cycle.json: the DSA 50 tests of the 7 + 1 cycle (new content, Dec 2026).

Each test follows seven learning days (six lesson days and a coverage day) and is not one of the 50 days.
Tests 1 to 6 keep the cold set (and simulation, if any) of the checkpoint they replace; Test 7 has a new cold
set. Each adds a written test in the formats interviews use. Run this file to regenerate
cycle.json; it first executes every bug snippet and trace below and stops if a model answer is wrong,
and checks that no "Recognise the pattern" problem is already in the plan (so those stay unseen).

Usage: python3 gen_cycle.py
"""
import json, os, re, textwrap

HERE = os.path.dirname(os.path.abspath(__file__))

def md(s):
    return textwrap.dedent(s).strip("\n")

# ---------------------------------------------------------------- shared text
AREAS = {
    "Recognise the pattern": "Statements you have not practised. For each: the tool, the words in the statement that give it away, the invariant in one sentence, and the target complexity. No code, about two minutes each. This trains the step blocked practice never trains: choosing the tool before you know the topic.",
    "Follow-up ladder": "Interviewers rarely stop at the first solution; they change one constraint at a time. For each rung say what breaks, the new approach and its complexity, as you would say it out loud.",
    "Find the bug": "Each snippet looks right and is wrong. Give the line, an input on which it fails, what it returns and what it should, and the fix.",
    "Complexity": "Time and space with the reason, including what Python does underneath. Then say whether it can be improved.",
    "Prove it": "Why the method is correct, in three or four sentences. \"Why does this work?\" is how interviewers separate recall from understanding.",
    "Trace it": "Run the algorithm by hand and give the state asked for. If your trace and the model answer disagree, find the step where they split.",
    "Edge cases": "The inputs you would test before submitting, and what each one catches.",
    "Explain it aloud": "Say it out loud, as to an interviewer, in about two minutes; then write the outline. Communication is scored separately from correctness.",
    "Carried forward": "Key items from earlier tests, asked again at growing gaps (one, two and four tests later). Answer them fresh: a copy is a new retrieval, not a re-read.",
}
MIN = {"Recognise the pattern": 2, "Follow-up ladder": 6, "Find the bug": 4, "Complexity": 3,
       "Prove it": 4, "Trace it": 4, "Edge cases": 4, "Explain it aloud": 4}

HOW = md("""
    A test follows every seven learning days and tests them, plus everything carried forward. Tests are not among the 50 days: the plan is 50 learning days plus 7 test days, and no lesson or problem gave up its place for them. Tests 1 to 6 come after Days 7, 14, 21, 28, 35 and 42; Test 7 is the final test and comes after Day 50 (fifty days are seven weeks and one day, so the last block has eight). They measure transfer, not recall.

    1. **Cold set** (kept from the original checkpoints; on Test 7, the original final cold set, compared with Day 1): unlabeled problems on the clock, logged like any attempt. It sets your suggested mode for the next seven days.
    2. **Written test**, in the formats interviews use: recognise the tool from a statement you have not seen, follow-up ladders, find the bug, complexity, prove it, trace it, edge cases, explain it aloud.
    3. **Carried forward**: key items from earlier tests come back one, two and four tests later as fresh copies, and Test 7, the final test, gathers one from every test.
    4. **Still open**: anything you mark *Missed* or *Partly* on any test is listed at the top of every later test until a later copy is marked *Got it*.

    Mark yourself honestly. *Got it* means your answer contains the model answer's key point and you wrote it before opening the model answer.
""")
TEST_NOTE = ("Closed book. Write your answer first, then open the model answer and mark yourself Got it, Partly or Missed. "
             "Missed and Partly items stay on your still-open list on every later test until a later copy is marked Got it.")
RESPACE = md("""
    Spaced retrieval of problems you already solved, so that solving is not followed by forgetting. Without opening anything, for each problem below say or write, in about a minute:

    1. the words in the statement that name the tool,
    2. the brute force and its cost,
    3. the redundancy: *the brute force recomputes ___ for every ___*,
    4. the invariant your code keeps,
    5. time and space.

    Then open the problem and check. Any you could not say in full: re-solve it from a blank editor and log it as a re-solve. The problems come from 1, 3, 7, 15 and 30 learning days back, so each one returns at growing gaps.
""")

def blocks(cold_min, cold_detail, oa=None, carried=True, mode_days="", lesson=False):
    b = [{"min": 10, "label": "Read your still-open list",
          "detail": "The list at the top of this page: earlier test items you marked Missed or Partly, and cold problems not yet cleared. No review-queue re-solves today; the test is the review."},
         {"min": cold_min, "label": "Cold set, exam conditions", "detail": cold_detail}]
    if oa and lesson:
        b.append({"min": 15, "label": "Before the simulation: the lesson card", "detail": "Write your time plan (the before-the-lesson task on the study page), then reveal and read the card on sitting an online assessment."})
    if oa:
        b.append({"min": oa[1], "label": oa[0], "detail": f"Start the {oa[1]}-minute clock. Two problems. Read both first. No help until the clock stops."})
    b.append({"min": 60, "label": "Written test", "detail": "Recognise, follow-ups, find the bug, complexity, prove it, trace, edge cases, explain aloud. Closed book; write each answer before you open its model answer."})
    if carried:
        b.append({"min": 20, "label": "Carried forward", "detail": "Key items from earlier tests, asked again. Answer them fresh."})
    b.append({"min": 45, "label": "Mark and post-mortem", "detail": "Mark every written item against the model answer. For each cold miss, tag the first failed step of the loop and write the redundancy sentence and the invariant you needed."})
    b.append({"min": 10, "label": "Read your gate", "detail": f"Open Progress. The cold set sets your suggested mode for {mode_days}."})
    return b

def Q(id, area, q, a, key=False, lc=None):
    d = {"id": id, "area": area, "q": md(q), "a": md(a), "min": MIN[area]}
    if key:
        d["key"] = True
    if lc:
        d["lc"] = lc
    return d

# ---------------------------------------------------------------- code checked by the harness below
SNIP = {}

SNIP["t1_window"] = '''
def min_subarray_len(target, nums):
    left = total = 0
    best = float("inf")
    for right, x in enumerate(nums):
        total += x
        if total >= target:
            best = min(best, right - left + 1)
            total -= nums[left]
            left += 1
    return 0 if best == float("inf") else best
'''
SNIP["t1_prefix"] = '''
def subarray_sum(nums, k):
    seen = {}
    prefix = count = 0
    for x in nums:
        prefix += x
        count += seen.get(prefix - k, 0)
        seen[prefix] = seen.get(prefix, 0) + 1
    return count
'''
SNIP["t1_dup"] = '''
def has_dup(words):
    for i in range(len(words)):
        if words[i] in words[i + 1:]:
            return True
    return False
'''
SNIP["t1_concat"] = '''
def join_words(words):
    s = ""
    for w in words:
        s += w + " "
    return s
'''
SNIP["t2_lower"] = '''
def lower_bound(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo
'''
SNIP["t2_ng"] = '''
def next_greater(nums):
    res = [-1] * len(nums)
    st = []
    for i, x in enumerate(nums):
        while st and nums[st[-1]] <= x:
            res[st.pop()] = x
        st.append(i)
    return res
'''
SNIP["t2_mergek"] = '''
def merge_k(lists):          # k sorted Python lists, N items in total
    out = []
    for l in lists:
        out = sorted(out + l)
    return out
'''
SNIP["t2_count"] = '''
def count(n):
    if n <= 1:
        return 1
    return count(n - 1) + count(n - 1)
'''
SNIP["t3_subsets"] = '''
def subsets(nums):
    res, path = [], []
    def go(i):
        if i == len(nums):
            res.append(path)
            return
        path.append(nums[i]); go(i + 1); path.pop()
        go(i + 1)
    go(0)
    return res
'''
SNIP["t3_bfs"] = '''
from collections import deque
def shortest(grid, s, t):
    q = deque([(s, 0)])
    seen = set()
    while q:
        (r, c), d = q.popleft()
        if (r, c) == t:
            return d
        seen.add((r, c))
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if (0 <= nr < len(grid) and 0 <= nc < len(grid[0])
                    and grid[nr][nc] == 0 and (nr, nc) not in seen):
                q.append(((nr, nc), d + 1))
    return -1
'''
SNIP["t4_uf"] = '''
parent = list(range(n))
def find(x):
    while parent[x] != x:
        x = parent[x]
    return x
def union(a, b):
    parent[a] = b
'''
SNIP["t4_knap"] = '''
def can_partition(nums):
    s = sum(nums)
    if s % 2:
        return False
    t = s // 2
    dp = [True] + [False] * t
    for x in nums:
        for c in range(x, t + 1):
            dp[c] = dp[c] or dp[c - x]
    return dp[t]
'''
SNIP["t5_bits"] = '''
def count_bits(x):
    c = 0
    while x:
        x &= x - 1
        c += 1
    return c
'''
SNIP["t5_pi"] = '''
def prefix_function(s):
    pi = [0] * len(s)
    for i in range(1, len(s)):
        j = pi[i - 1]
        if j > 0 and s[i] != s[j]:
            j = pi[j - 1]
        if s[i] == s[j]:
            j += 1
        pi[i] = j
    return pi
'''
SNIP["t6_bit"] = '''
class BIT:
    def __init__(self, n):
        self.t = [0] * (n + 1)
    def add(self, i, d):            # i is 1-based
        while i <= len(self.t):
            self.t[i] += d
            i += i & -i
    def query(self, i):             # sum of positions 1..i
        s = 0
        while i > 0:
            s += self.t[i]
            i -= i & -i
        return s
'''
SNIP["t6_lis"] = '''
from bisect import bisect_right
def lis(nums):
    tails = []
    for x in nums:
        i = bisect_right(tails, x)
        if i == len(tails):
            tails.append(x)
        else:
            tails[i] = x
    return len(tails)
'''

SNIP["t3_bst"] = '''
def is_bst(node):
    if node is None:
        return True
    if node.left and node.left.val >= node.val:
        return False
    if node.right and node.right.val <= node.val:
        return False
    return is_bst(node.left) and is_bst(node.right)
'''
SNIP["t5_lcs"] = '''
def lcs(a, b):
    dp = [0] * (len(b) + 1)
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                dp[j] = dp[j - 1] + 1
            else:
                dp[j] = max(dp[j], dp[j - 1])
    return dp[len(b)]
'''
SNIP["t7_lru"] = '''
from collections import OrderedDict
class LRUCache:
    def __init__(self, cap):
        self.cap, self.d = cap, OrderedDict()
    def get(self, k):
        return self.d.get(k, -1)
    def put(self, k, v):
        self.d[k] = v
        self.d.move_to_end(k)
        if len(self.d) > self.cap:
            self.d.popitem(last=False)
'''

def code(key):
    return "```python\n" + SNIP[key].strip("\n") + "\n```"

# ---------------------------------------------------------------- the tests
T = []

# ===== Test 1: after Days 1 to 7 (complexity, hashing, two pointers, sliding window, prefix sums, NeetCode coverage)
T.append({
    "absorbs": 7, "title": "Test 1: hashing, two pointers, windows and prefix sums",
    "goal": "Find out whether Days 1 to 7 transfer to problems and question formats you have not practised, and set your mode for Days 8 to 14.",
    "notes": "First test: nothing is carried forward yet. From Test 2 on, this test's key items come back.",
    "blocks": blocks(165, "Six problems, one at a time. No hints, no notes, no searching. Stop at each limit and move on.", carried=False, mode_days="Days 8 to 14"),
    "questions": [
        Q("r1", "Recognise the pattern", "Return the length of the longest substring in which every character appears at most twice.",
          "**Variable sliding window** with a count per character. Cue: *longest substring* + a condition that only breaks when you add a character. Invariant: every count in the window is at most 2; when adding `s[r]` makes its count 3, advance `l` until it is 2 again. O(n) time, O(alphabet) space. (LeetCode 3090.)", lc=3090),
        Q("r2", "Recognise the pattern", "Remove the shortest contiguous subarray (possibly empty, but not the whole array) so that the sum of what remains is divisible by p. Return its length or -1. Values are positive and up to 10^9; n up to 10^5.",
          "**Prefix sums modulo p with a hash map of the last index of each remainder.** Cue: *contiguous* + *divisible*. Let `need = total % p`; you want the shortest `(i, j]` with `(prefix[j] - prefix[i]) % p == need`, so at each j look up the latest i with `prefix[i] % p == (prefix[j] - need) % p`. Store `{0: -1}` first. Answer -1 if the best length is n. O(n) time and space. A sliding window does not apply: the condition is not monotone in the window. (LeetCode 1590.)", key=True, lc=1590),
        Q("r3", "Recognise the pattern", "Given an array and a target, count the pairs i < j with nums[i] + nums[j] < target.",
          "**Sort, then converging two pointers.** Cue: *pairs* + a comparison with a sum; the count does not depend on original positions, so sorting is allowed. Invariant: if `a[lo] + a[hi] < target`, then `lo` pairs with every index in `(lo, hi]`, so add `hi - lo` and move `lo`; otherwise `hi` pairs with nothing left, so move `hi`. O(n log n) for the sort, O(n) for the scan. (LeetCode 2824.)", lc=2824),
        Q("r5", "Recognise the pattern", "Return true if some value appears twice at indices i and j with |i - j| <= k.",
          "**Hash map from value to its last index** (or a hash set holding the last k values, as a fixed window). Cue: *duplicate within distance k*. Invariant: the map holds the latest index of every value seen so far, so the closest earlier occurrence is the only one that matters. O(n) time, O(min(n, k)) space with the set. (LeetCode 219.)", lc=219),
        Q("r6", "Recognise the pattern", "n flights numbered 1..n and a list of bookings [first, last, seats]: each booking reserves seats on every flight from first to last. Return the total seats on each flight. n and the number of bookings are up to 2 * 10^4.",
          "**Difference array, then a prefix sum.** Cue: *add the same amount to a whole range, many times, then read every position*. Add `seats` at `first`, subtract at `last + 1`, then run a prefix sum. Invariant: the prefix sum at i equals the sum of all bookings whose range covers i. O(n + m) instead of O(n * m). (LeetCode 1109.)", lc=1109),
        Q("r7", "Recognise the pattern", "Positive integers and k: count the contiguous subarrays whose product is strictly less than k.",
          "**Sliding window** (valid because all values are positive, so growing the window never decreases the product). Shrink from the left while `product >= k`; every subarray ending at `r` and starting in `[l, r]` is valid, so add `r - l + 1`. O(n). Handle k <= 1: the answer is 0. (LeetCode 713.)", key=True, lc=713),
        Q("r8", "Recognise the pattern", "Group strings that are shifts of each other (\"abc\", \"bcd\" and \"xyz\" are one group; shifting wraps from z to a).",
          "**Hash map keyed by a canonical form.** Cue: *group things that are equivalent under a transformation*. Key: the tuple of differences between consecutive letters modulo 26 (equivalently, shift each string so it starts with 'a'). Invariant: two strings share a key exactly when one is a shift of the other. O(total characters). (LeetCode 249.)", lc=249),
        Q("rn1", "Recognise the pattern", "Count the pairs i < j with nums[i] + rev(nums[j]) == nums[j] + rev(nums[i]), where rev reverses the digits (rev(120) = 21). n up to 10^5; answer modulo 10^9 + 7.",
          "**Rewrite the condition, then count equal keys in a hash map.** Cue: *a pair condition that can be rearranged so each side depends on one index*: `nums[i] - rev(nums[i]) == nums[j] - rev(nums[j])`. Count the values of `x - rev(x)`; add the running count of each key as you go (or c(c-1)/2 per group). O(n * digits). (LeetCode 1814.)", lc=1814),
        Q("f1", "Follow-up ladder", """
            Base: Two Sum on an unsorted array; return the two indices. You give the one-pass hash map solution.

            1. The array is sorted and you may use only O(1) extra space.
            2. Return the number of pairs i < j (values may repeat) instead of indices.
            3. The numbers arrive as a stream: `add(x)` and `find(target)` calls are interleaved. Which do you make fast?
        """, """
            1. **Converging two pointers**, O(n) time and O(1) space: if the sum is too small move `lo`, too big move `hi`. Sortedness is what makes discarding safe.
            2. **Hash map of counts**: for each x, add `count[target - x]` *before* inserting x, so an element never pairs with itself and each pair is counted once. O(n).
            3. It depends on the ratio, and you should say so. Many finds: keep a set of all pairwise sums (add O(n), find O(1)). Many adds: keep a counter of values (add O(1), find O(n) by checking each value's complement, careful with `x == target - x`). Ask which call is more frequent before choosing. (LeetCode 170.)
        """),
        Q("f2", "Follow-up ladder", """
            Base: longest substring without repeating characters (sliding window).

            1. At most k distinct characters.
            2. Count the substrings with exactly k distinct characters.
            3. The string is a stream too large to store. Can you still answer the base problem?
        """, """
            1. Window with a count per character and a distinct counter; shrink while distinct > k. O(n).
            2. `exactly(k) = atMost(k) - atMost(k - 1)`, where `atMost(k)` counts windows by adding `r - l + 1` at each r. "Exactly" is not monotone; "at most" is. O(n).
            3. Yes for the base problem: a window without repeats is at most the alphabet size, so you only buffer the window itself (O(alphabet) memory) and drop characters from its left as you shrink. In general a sliding window needs the window's contents, so the memory bound is the window size, not the input size.
        """),
        Q("b1", "Find the bug", "Minimum length of a contiguous subarray (positive integers) whose sum is at least `target`, or 0:\n\n" + code("t1_window"),
          "The `if` must be `while`: after the window first reaches `target`, it shrinks by one element only, so it is not shrunk to its minimum. Input `target = 7, nums = [1, 1, 1, 1, 7]` returns 5; the answer is 1 (`[7]`). Fix: `while total >= target:`. Invariant to state: after the inner loop, the window ending at `right` is the shortest one with sum >= target, or the sum is below target."),
        Q("b2", "Find the bug", "Count the subarrays whose sum equals k:\n\n" + code("t1_prefix"),
          "`seen` must start as `{0: 1}`: the empty prefix lets subarrays that start at index 0 be counted. Input `nums = [3], k = 3` returns 0; the answer is 1. Fix: `seen = {0: 1}`.", key=True),
        Q("c1", "Complexity", "Time and space?\n\n" + code("t1_dup"),
          "O(n^2 * L) time for n words of length up to L: each iteration copies a slice of up to n references (O(n)) and `in` scans it, comparing strings in up to O(L). The slice also costs O(n) extra space while it lives. A set gives O(n * L): hashing each word once."),
        Q("c2", "Complexity", "Time? (`words` has N characters in total.)\n\n" + code("t1_concat"),
          "Worst case O(N^2): strings are immutable, so `s += ...` may copy the whole string each time. CPython sometimes resizes in place when nothing else references `s`, but that is an implementation detail you cannot rely on, and other Pythons do not do it. `\" \".join(words)` is O(N). Say *amortised O(N) if the in-place optimisation applies, O(N^2) in general*."),
        Q("p1", "Prove it", "Container With Most Water: you are at (lo, hi) and height[lo] <= height[hi]. Why is it safe to move lo inward?",
          "Every container that keeps `lo` and uses a nearer right wall `j < hi` has a smaller width and height at most `height[lo]`, so its area is at most `height[lo] * (j - lo) < height[lo] * (hi - lo)`, which is the area already counted. So no unconsidered container that uses `lo` can beat the best so far, and `lo` can be discarded.", key=True),
        Q("p2", "Prove it", "The sliding window for \"longest subarray with sum <= k\" is correct when every value is non-negative and wrong when values can be negative. Why? Give a counterexample.",
          "With non-negative values the window sum is monotone: extending a window never decreases it, so once `[l, r]` exceeds k, every `[l, r']` with `r' >= r` does too, and dropping `l` loses nothing. With negatives a later element can bring the sum back down, so dropping `l` can lose the answer. Counterexample: `nums = [2, -3, 2], k = 1`. The window drops index 0 at the start and returns 2; the whole array has sum 1 and length 3. Prefix sums (Day 6) handle negative values; Day 9's monotonic deque makes that version O(n)."),
        Q("t1", "Trace it", "Run subarray-sum-equals-k (with `seen = {0: 1}`) on `nums = [1, 2, 1, 2, 1], k = 3`. Give the prefix sums, the count after each step, and the final answer.",
          "Prefix sums: 1, 3, 4, 6, 7. The count after each step: 0 (looks up -2), 1 (looks up 0), 2 (looks up 1), 3 (looks up 3), 4 (looks up 4). Final answer **4**: [1,2], [2,1], [1,2], [2,1]."),
        Q("e1", "Edge cases", "Your 3Sum (sort, fix i, two pointers on the rest). Which inputs do you test before submitting?",
          "Fewer than three numbers (no crash, empty result). `[0, 0, 0]` (one triple) and `[0, 0, 0, 0]` (still one: skip equal values at i, and at lo/hi after recording). All positive, e.g. `[1, 2, 3]` (empty; you may stop when `nums[i] > 0`). Duplicates at the outer index: `[-1, -1, 0, 1, 2]` gives `[-1, -1, 2]` and `[-1, 0, 1]` once each. Inner duplicates: `[-2, 0, 1, 1, 2]` gives `[-2, 0, 2]` and `[-2, 1, 1]`. Maximum n (3000): O(n^2) is about 9 million steps, fine."),
        Q("x1", "Explain it aloud", "Explain why hash-map Two Sum is O(n), and what you say when the interviewer asks about hash collisions.",
          "One pass; for each x look up `target - x`, then insert x (insert after the lookup so x never pairs with itself). Dictionary operations are O(1) **expected**, so the total is O(n) expected time and O(n) space. Worst case, adversarial collisions make lookups O(n) and the whole thing O(n^2); Python's integer hash is the value itself, so crafted inputs can collide, although CPython's probing scrambles the sequence. If a guaranteed bound matters: sort (value, index) pairs and use two pointers, O(n log n) worst case. Saying *expected versus worst case* out loud is the point."),
    ],
})

# ===== Test 2: after Days 8 to 14 (stacks, monotonic stack and deque, binary search I and II, linked lists, sorting and intervals)
T.append({
    "absorbs": 14, "title": "Test 2: stacks, binary search, linked lists and intervals",
    "goal": "Find out whether Days 8 to 14 transfer, run your first online-assessment simulation, and set your mode for Days 15 to 21.",
    "notes": "Do the written test after the simulation, with a short break in between.",
    "blocks": blocks(150, "Five problems, 30 minutes each. No hints, no notes, no searching.", oa=("Online-assessment simulation 1", 90), mode_days="Days 15 to 21", lesson=True),
    "questions": [
        Q("r4", "Recognise the pattern", "A string of capital letters. Repeatedly delete any occurrence of \"AB\" or \"CD\" (deletions can create new ones). Return the minimum possible final length.",
          "**Stack.** Cue: *removing adjacent pairs that can cascade*. Push each character; if it completes `AB` or `CD` with the top, pop instead. Invariant: the stack holds the fully reduced prefix, and no pair inside it can be removed. O(n). The order of deletions does not matter because each deletion only touches neighbours. (LeetCode 2696.)", lc=2696),
        Q("r1", "Recognise the pattern", "Return the lexicographically smallest subsequence of length k (keep the order of the original array).",
          "**Monotonic increasing stack with a budget of deletions.** Cue: *smallest subsequence of a given length*. While the top is larger than the current value and there are enough elements left to still reach k (`len(stack) - 1 + remaining >= k`), pop. Push if the stack has fewer than k. Invariant: the stack is the best length-`len(stack)` prefix achievable. O(n). (LeetCode 1673.)", key=True, lc=1673),
        Q("r2", "Recognise the pattern", "Given a mountain array (strictly increasing, then strictly decreasing), return the index of the peak in O(log n).",
          "**Binary search on the slope.** Cue: *O(log n) on an array that is not sorted but has one turn*. If `a[mid] < a[mid + 1]` the peak is to the right (`lo = mid + 1`), else it is at mid or to the left (`hi = mid`). Invariant: the peak is in `[lo, hi]`. The predicate *a[i] < a[i+1]* is True then False, so it is monotone. (LeetCode 852.)", lc=852),
        Q("r3", "Recognise the pattern", "n positions on a line (unsorted) and m balls. Place the balls in positions to maximise the minimum distance between any two balls.",
          "**Binary search on the answer** (the distance) with a greedy feasibility check. Cue: *maximise the minimum*. Sort positions; `feasible(d)`: place greedily from the left whenever the gap is at least d, and check you placed m. If d is feasible, every smaller d is, so the predicate is monotone. O(n log n + n log(range)). This is Striver's \"aggressive cows\" in different clothes; saying so is part of the answer. (LeetCode 1552.)", lc=1552),
        Q("r4", "Recognise the pattern", "Split a singly linked list into k consecutive parts whose sizes differ by at most one (earlier parts larger). Some parts may be empty.",
          "**Count the length, then cut with pointer walks.** Cue: *sizes as equal as possible*. With length L, part i has `L // k + (1 if i < L % k else 0)` nodes; walk that many, set the last node's `next` to None. O(L + k). (LeetCode 725.)", lc=725),
        Q("r5", "Recognise the pattern", "Events [start, end, value]: choose at most two non-overlapping events (an event ending at t overlaps one starting at t) to maximise total value.",
          "**Sort by start + suffix maximum + binary search** (or sort by end with a running best). Cue: *at most two, non-overlapping, maximise*. For each event, find the first event starting after its end with `bisect`, and add the best value among events from there on (a suffix max). O(n log n). (LeetCode 2054.)", lc=2054),
        Q("rn1", "Recognise the pattern", "Is a string valid if it can be built from the empty string by repeatedly inserting \"abc\" anywhere?",
          "**Stack**: push each character; whenever the top three are a, b, c, pop them. Valid if the stack ends empty. Cue: *repeated insertions of a fixed pattern* are repeated removals run backwards, and those cascade like matching brackets. O(n). (LeetCode 1003.)", lc=1003),
        Q("rn2", "Recognise the pattern", "Repeatedly delete runs of consecutive nodes that sum to 0 from a linked list until none remain; return the head.",
          "**Prefix sums along the list with a hash map from prefix sum to the last node that reached it.** Cue: *a contiguous run with sum 0* is two equal prefix sums. Pass 1: map each prefix sum to the last node with it (a dummy head holds sum 0). Pass 2: from each node, set `next` to the node after the last occurrence of the same prefix sum. O(n). (LeetCode 1171.)", lc=1171),
        Q("f1", "Follow-up ladder", """
            Base: return the first index of target in a sorted array with duplicates, or -1.

            1. Return how many times target occurs.
            2. The array is rotated at an unknown pivot (distinct values). Find target.
            3. The array is too big to know its length; you only have `get(i)`, which returns infinity past the end.
        """, """
            1. `bisect_right(a, t) - bisect_left(a, t)`: two O(log n) boundary searches.
            2. At each step one half is sorted: if `a[lo] <= a[mid]` the left half is sorted, so go left if `a[lo] <= t < a[mid]`, else right; mirror for the right half. O(log n).
            3. **Exponential search**: double `hi` (1, 2, 4, ...) until `get(hi) >= target`, then binary search in `[hi / 2, hi]`. O(log p), where p is the target's position.
        """),
        Q("f2", "Follow-up ladder", """
            Base: reverse a singly linked list.

            1. Reverse only positions left to right, in one pass.
            2. Reverse every group of k nodes; leave a final shorter group as it is.
            3. Your interviewer asks for the recursive version. What does it cost, and when does it fail in Python?
        """, """
            1. Dummy head, walk to the node before `left`, then move the next node to the front of the sublist `right - left` times. One pass, O(1) space.
            2. Before reversing a group, check that k nodes remain; reverse the k, reconnect the previous group's tail to the new head, continue. O(n) time, O(1) extra space iteratively.
            3. O(n) time and O(n) call stack. CPython's default recursion limit is about 1000 frames, so a list of a few thousand nodes raises RecursionError. Raising the limit risks crashing the interpreter; prefer the iterative version and say why.
        """),
        Q("b1", "Find the bug", "First index i with `nums[i] >= target` (len(nums) if none):\n\n" + code("t2_lower"),
          "`hi` must start at `len(nums)`: the answer can be past the last index, and with `hi = len(nums) - 1` the search can never return it. Input `nums = [1, 2, 3], target = 5` returns 2; the answer is 3. Fix: `hi = len(nums)`. State the invariant: the answer is always in `[lo, hi]`.", key=True),
        Q("b2", "Find the bug", "For each element, the next strictly greater element to its right, or -1:\n\n" + code("t2_ng"),
          "The comparison must be `<`, not `<=`: with `<=`, an equal value pops the earlier one and is recorded as its next greater element. Input `[2, 2]` returns `[2, -1]`; the answer is `[-1, -1]`. Fix: `while st and nums[st[-1]] < x`."),
        Q("c1", "Complexity", "Time? Then give a better approach.\n\n" + code("t2_mergek"),
          "Each step sorts `out + l`. Timsort detects the two sorted runs and merges them, so each step is close to linear, O(|out| + |l|), and the total is O(k * N) (out grows to N; summing over k steps). With a sort that ignored runs it would be O(k * N log N). Better: merge pairs of lists level by level with the merge step of merge sort (Day 13), O(N log k): every level touches each item once, and there are log k levels. A heap of the k list heads gives the same bound; heaps come on Day 18."),
        Q("cn1", "Complexity", "A monotonic-stack loop has a `while` inside a `for`. Why is it O(n) and not O(n^2)?",
          "Count the work over the whole run, not per outer step: each index is pushed once and popped at most once, so all the `while` iterations together are at most n. With the n pushes that is at most 2n stack operations, O(n) (amortised O(1) per element). The same argument covers two pointers and sliding windows: count the total moves of each pointer.", key=True),
        Q("p1", "Prove it", "\"Binary search on the answer\" needs a monotone predicate. Why, and why is \"Koko can finish in h hours at speed k\" monotone?",
          "Binary search finds the single boundary where the predicate switches from False to True. If `ok(k)` implies `ok(k + 1)`, the True values form a suffix, so each comparison discards a half that cannot contain the boundary. Without monotonicity there can be several switches, and discarding a half can throw away the smallest True. For Koko, `hours(k) = sum(ceil(p / k))` never increases as k increases, so `hours(k) <= h` stays true once it becomes true.", key=True),
        Q("p2", "Prove it", "Merge intervals: after sorting by start, why is it enough to compare each interval only with the last merged one?",
          "Invariant: the merged list is sorted, pairwise disjoint, and covers every interval processed so far. Every earlier merged interval ends before the last merged one starts. The current interval starts at or after the last merged start (sorted order), so it starts after every earlier merged interval has ended and cannot touch them. It either overlaps the last merged interval (extend its end) or starts after it (append)."),
        Q("t1", "Trace it", "Largest rectangle in a histogram with a monotonic stack of indices and a sentinel 0 at the end: heights `[2, 1, 5, 6, 2, 3]`. List each pop with the width and area it computes, and the answer.",
          "At i=1 (h=1): pop 0 (h=2), width 1, area 2. At i=4 (h=2): pop 3 (h=6), width 1, area 6; pop 2 (h=5), width 2, area 10. At the sentinel i=6 (h=0): pop 5 (h=3), width 1, area 3; pop 4 (h=2), width 4, area 8; pop 1 (h=1), width 6, area 6. Answer **10**. Width when popping: `i - stack[-1] - 1`, or `i` if the stack is empty."),
        Q("e1", "Edge cases", "Your search in a rotated sorted array (distinct values). Which inputs do you test?",
          "Length 1, target present and absent. Not rotated at all. Rotated by n - 1 (the minimum is last). Target equal to the minimum and to the maximum. Target absent but between the two sorted ranges. Two elements, `[3, 1]`, for each target: this is where `a[lo] <= a[mid]` (with `<=`) matters, because `lo == mid`."),
        Q("xn1", "Explain it aloud", "Explain how you write a binary search for a boundary without off-by-one errors.",
          "Define the predicate and the answer's range first: \"the first index where `ok(i)` is true, in `[lo, hi]`, with `hi = n` meaning none\". Keep that invariant: if `ok(mid)`, the answer is at mid or to its left, so `hi = mid`; otherwise it is to the right, so `lo = mid + 1`. Loop while `lo < hi`; `mid = (lo + hi) // 2` is always below hi, so the range shrinks every step. At the end `lo == hi` is the answer. Then test an empty array, all true, all false and one element."),
    ],
})

# ===== Test 3: after Days 15 to 21 (recursion, trees I and II, heaps, backtracking I and II)
T.append({
    "absorbs": 21, "title": "Test 3: recursion, trees, heaps and backtracking",
    "goal": "Find out whether Days 15 to 21 transfer, and set your mode for Days 22 to 28.",
    "notes": "",
    "blocks": blocks(180, "Six problems, 30 minutes each. No hints, no notes, no searching.", mode_days="Days 22 to 28"),
    "questions": [
        Q("r6", "Recognise the pattern", "n friends sit in a circle; counting k clockwise removes a friend; return the winner. n up to 500, but can you do O(n) time and O(1) space?",
          "**Recursion on a smaller instance (Josephus).** Cue: *the same process on a circle one smaller*. With 0-based answers, `J(1) = 0` and `J(n) = (J(n - 1) + k) % n`; add 1 at the end. The iterative loop is O(n) time, O(1) space. Simulating with a list is O(n^2). (LeetCode 1823.)", key=True, lc=1823),
        Q("r7", "Recognise the pattern", "Return the sum of the values of nodes that have an even-valued grandparent.",
          "**Top-down DFS that passes the parent's and grandparent's values down.** Cue: *a property that depends on ancestors*. `dfs(node, parent_val, grand_val)` adds `node.val` if `grand_val` is even. O(n) time, O(h) stack. (LeetCode 1315.)", lc=1315),
        Q("r8", "Recognise the pattern", "Return the lowest common ancestor of the deepest leaves of a binary tree.",
          "**Bottom-up DFS that returns (depth, candidate).** Cue: *a property of whole subtrees*. For a node, compare the left and right depths: equal means this node is the LCA of its deepest leaves; otherwise pass up the deeper side's candidate. O(n). (LeetCode 1123, also 865.)", lc=1123),
        Q("r1", "Recognise the pattern", "Return the largest value in each row of a binary tree.",
          "**BFS by levels** (process `len(queue)` nodes per round), taking the maximum per level; or DFS passing depth down and keeping `best[depth]`. O(n). (LeetCode 515.)", lc=515),
        Q("r2", "Recognise the pattern", "Given a BST and low <= high, return the sum of node values in [low, high].",
          "**DFS pruned by the BST property.** If `node.val < low`, only the right subtree can contain values in range; if `node.val > high`, only the left. O(n) worst case, about O(k + h) when the range is narrow. (LeetCode 938.)", lc=938),
        Q("r3", "Recognise the pattern", "Piles of gifts; each second take the largest pile and leave floor(sqrt) of it. Return the total left after k seconds.",
          "**Max-heap** (negate values for heapq): pop the largest, push back its square root, k times. Cue: *repeatedly take the best*. O(n + k log n) with heapify. (LeetCode 2558.)", lc=2558),
        Q("r4", "Recognise the pattern", "Perform exactly k operations; each removes floor(pile / 2) stones from a pile of your choice. Minimise the stones left.",
          "**Greedy with a max-heap**: always halve the current largest pile, because floor(p / 2) is largest for the largest pile (an exchange argument shows this never costs you later). Cue: *k operations, each on the best current element*. O(n + k log n). (LeetCode 1962.)", key=True, lc=1962),
        Q("r5", "Recognise the pattern", "Split a string into the maximum number of non-empty substrings that are all different.",
          "**Backtracking with a set** of used substrings: at each position try every next cut, add the piece if unused, recurse, remove it. Prune when `used + remaining characters <= best`. n is at most 16, so the exponential search is fine. (LeetCode 1593.)", lc=1593),
        Q("r6", "Recognise the pattern", "Return all n-digit numbers (no leading zero) in which consecutive digits differ by exactly k.",
          "**Backtracking (or BFS) over digits**: start with 1 to 9, append `last + k` and `last - k` when they are digits; when k = 0 append only once. At most 9 * 2^(n-1) numbers. (LeetCode 967.)", lc=967),
        Q("f1", "Follow-up ladder", """
            Base: the k points closest to the origin.

            1. Points arrive as a stream; answer at any time.
            2. k is close to n.
            3. The points are spread over many machines.
        """, """
            1. **Max-heap of size k** keyed by distance: push each point, pop when the size exceeds k. O(log k) per point; the heap is the answer.
            2. Keep the n - k farthest instead, or use **quickselect** (average O(n), offline), or heapify all points and pop k (O(n + k log n)).
            3. Each machine sends its local k closest; the coordinator selects k from the m * k candidates. Correct because every global top-k point is in its own machine's top k.
        """),
        Q("fn1", "Follow-up ladder", """
            Base: maximum depth of a binary tree (recursive DFS).

            1. The tree can be a chain of 10^5 nodes.
            2. Return the diameter (the longest path between any two nodes) instead.
            3. Nodes have values, possibly negative: return the maximum sum of any node-to-node path.
        """, """
            1. Python's recursion limit (about 1000 frames) fails on a chain: use an iterative DFS with a stack of (node, depth), or BFS counting levels. O(n) time, O(h) space.
            2. The same post-order DFS, but each node returns its height and updates a separate best with `left + right` (in edges). The longest path need not pass through the root, which is why the best is kept apart from the return value.
            3. Each node returns the best *downward* path starting at it, `node.val + max(0, left, right)` (negative branches are dropped), and updates the global best with `node.val + max(0, left) + max(0, right)`. The return value and the answer are different quantities; saying so is the point. (LeetCode 124.)
        """),
        Q("b1", "Find the bug", "All subsets:\n\n" + code("t3_subsets"),
          "`res.append(path)` stores the same list object every time, and that list is empty when the recursion finishes, so every entry is `[]`. Input `[1, 2]` returns `[[], [], [], []]`. Fix: `res.append(path[:])`.", key=True),
        Q("bn1", "Find the bug", "Is this binary tree a valid BST?\n\n" + code("t3_bst"),
          "It compares each node only with its own children, but the BST property is about whole subtrees: every value in the left subtree must be smaller than the node. Input: root 5, left child 3, and 3's right child 6. Every parent-child pair passes, so it returns True, yet 6 sits in 5's left subtree. Fix: pass bounds down, `valid(node, lo, hi)` requiring `lo < node.val < hi`, narrowing to `(lo, node.val)` on the left and `(node.val, hi)` on the right; or check that the in-order traversal is strictly increasing.", key=True),
        Q("c2", "Complexity", "Time and space?\n\n" + code("t2_count"),
          "Time O(2^n): each call makes two calls on n - 1, so there are about 2^n calls. Space O(n): only one root-to-leaf chain of calls is on the stack at a time. The two calls compute the same thing; `return 2 * count(n - 1)` (or memoisation) makes it O(n) time."),
        Q("c1", "Complexity", "You `heapify` n items, then do m pushes and m pops. Cost? And if you kept a sorted list and used `list.pop(0)` instead?",
          "`heapify` is O(n); each push and pop is O(log n), so O(n + m log n). With a sorted list, the initial sort is O(n log n), `pop(0)` shifts every remaining element (O(n) each), and keeping it sorted on push with `bisect.insort` is O(n) too, so O(n log n + m * n)."),
        Q("c2", "Complexity", "Backtracking that generates every permutation of n distinct items and copies each into the output: time and space?",
          "There are n! permutations; copying each costs O(n), so O(n * n!) time. Besides the output, O(n) space for the path, the used flags and the recursion. The output itself is O(n * n!)."),
        Q("p2", "Prove it", "Why does an in-order traversal of a BST visit the values in sorted order?",
          "By induction on the tree. An empty tree gives an empty, sorted sequence. For a node, in-order visits its left subtree (sorted by induction, all values smaller than the node), then the node, then its right subtree (sorted, all values larger). Concatenating them is sorted."),
        Q("pn1", "Prove it", "Subsets with duplicates: after sorting, the loop skips `nums[i]` when `i > start and nums[i] == nums[i - 1]`. Why does that remove every duplicate subset and lose none?",
          "At one level of the recursion, choosing any of several equal values as the next element leads to the same family of subsets, so only the first of them should start a branch. `i > start` limits the skip to choices at the same level: the first copy is still taken, and the deeper level can still take the next copy after it (giving [1, 1]), so no distinct subset is lost. Each distinct subset is produced exactly once, by the branch that uses the leftmost copies of each value it contains."),
        Q("t1", "Trace it", "With `heapq`, starting from an empty list: push 5, 3, 8, 1, then pop once, then push 2. Give the list after each step.",
          "push 5: `[5]`; push 3: `[3, 5]`; push 8: `[3, 5, 8]`; push 1: `[1, 3, 8, 5]` (1 sifts up past 5 and then 3); pop returns 1, leaving `[3, 5, 8]`; push 2: `[2, 3, 8, 5]`."),
        Q("e1", "Edge cases", "Your k-th smallest element in a BST (iterative in-order). Which inputs do you test?",
          "k = 1 (the leftmost node) and k = n (the largest). A single node. A completely skewed tree (a chain: the iterative version is fine, a recursive one hits the recursion limit at a few thousand nodes). Ask how duplicates are placed in this BST. And the follow-up: if the tree changes often, store subtree sizes so each query is O(h)."),
        Q("x1", "Explain it aloud", "Explain, using diameter of a binary tree, the difference between passing state down a DFS and returning state up.",
          "State the contract first: `dfs(node)` returns the height of node's subtree. The diameter through a node needs both children's heights, which only exist after the children return, so this is a post-order, return-up computation; each node updates a best value with `left + right`. Passing state down suits properties of the path from the root (path sums, the maximum so far, an ancestor's value). O(n) time, O(h) stack; mention that a skewed tree makes h = n and Python's recursion limit becomes a concern."),
    ],
})

# ===== Test 4: after Days 22 to 28 (graphs I to IV, union-find, weighted shortest paths, tries and design, consolidation)
T.append({
    "absorbs": 28, "title": "Test 4: graphs, union-find, shortest paths, tries and design",
    "goal": "Find out whether Days 22 to 28 transfer, and set your mode for Days 29 to 35.",
    "notes": "",
    "blocks": blocks(180, "Six problems, 30 minutes each. No hints, no notes, no searching.", mode_days="Days 29 to 35"),
    "questions": [
        Q("r7", "Recognise the pattern", "A grid of colours, a starting cell and a new colour: recolour only the border of the start's connected component (cells on the grid edge or next to a different colour).",
          "**Flood fill (DFS or BFS) that decides per cell before recolouring.** Explore the component with the original colour; mark a cell as border if it is on the grid edge or has a neighbour outside the component; recolour borders after the search, so the test is not confused by cells already recoloured. O(mn). (LeetCode 1034.)", lc=1034),
        Q("r8", "Recognise the pattern", "Snakes and ladders on an n x n board numbered boustrophedon-style: the fewest dice rolls to reach the last square.",
          "**BFS over squares** (each roll is an edge of cost 1 to the next six squares, following a snake or ladder if there is one). The hard part is converting a square number to (row, column) with alternating directions. O(n^2 * 6). (LeetCode 909.)", lc=909),
        Q("r1", "Recognise the pattern", "Weighted undirected roads between n cities. Return the minimum possible score of a path from city 1 to city n, where a path's score is its smallest edge weight, and paths may revisit cities and roads.",
          "**Union-find or BFS over the component**: because the path may wander, the answer is simply the smallest edge weight anywhere in city 1's connected component (it contains n). Not Dijkstra; the clue is *paths may revisit*. O(E α(n)). (LeetCode 2492.)", lc=2492),
        Q("r2", "Recognise the pattern", "A string and a list of index pairs that may be swapped any number of times. Return the lexicographically smallest string.",
          "**Union-find over indices**: indices in one component can be permuted arbitrarily, so sort each component's characters and write them back into its sorted indices. O(n log n + p α(n)). (LeetCode 1202.)", key=True, lc=1202),
        Q("r3", "Recognise the pattern", "For each word in a list (no word is a prefix of another), return the shortest prefix that no other word in the list shares.",
          "**Trie with a count per node** (how many words pass through it). For each word, walk down until a node's count is 1; the path so far is its shortest unique prefix. O(total characters). (A classic; not on LeetCode.)"),
        Q("rn1", "Recognise the pattern", "n courses with prerequisite pairs; any number of courses per semester once their prerequisites are done. The minimum number of semesters, or -1 if impossible.",
          "**Topological sort by levels (Kahn's algorithm as BFS)**: start with every course of in-degree 0; each BFS layer is one semester; -1 if some course is never reached (there is a cycle). The answer is the number of nodes on the longest path of the DAG. O(V + E). (LeetCode 1136.)", lc=1136),
        Q("rn2", "Recognise the pattern", "Design a graph class: add a directed weighted edge at any time, and answer the cheapest path cost between two nodes. Up to 100 nodes, 100 edge additions and 100 queries.",
          "**Dijkstra per query** on an adjacency list (O(E log V) each), enough at these sizes: 100 queries on at most 100 nodes and a few hundred edges are tiny. Choose from the operation counts, and say so. (Day 39 adds an all-pairs alternative for when queries dominate.) (LeetCode 2642.)", key=True, lc=2642),
        Q("rn3", "Recognise the pattern", "Design an authentication manager: a token expires ttl seconds after it is generated or renewed; renewing an expired token does nothing; count the unexpired tokens at a given time. Times only increase.",
          "**Hash map from token to expiry**, kept in expiry order: an `OrderedDict` works because renewing moves a token to the end and times only increase, so expiries stay sorted; drop expired tokens from the front before counting (amortised O(1)). A plain dict with an O(n) scan per count is also correct for small inputs. (LeetCode 1797.)", lc=1797),
        Q("f2", "Follow-up ladder", """
            Base: number of islands.

            1. The grid is 3000 x 3000 and mostly land.
            2. Land is added one cell at a time; report the island count after each addition.
            3. Count distinct island shapes (translations are the same shape).
        """, """
            1. Recursive DFS would exceed Python's recursion limit; use an iterative stack or BFS. Mark cells when you push them, not when you pop.
            2. **Union-find**: each new land cell starts a new set (+1), then union with land neighbours (-1 per successful union). O(k α(mn)) for k additions.
            3. Record each island's cells relative to its first cell (or the DFS path including the backtrack moves) as a tuple, and count the distinct tuples in a set.
        """),
        Q("f2", "Follow-up ladder", """
            Base: Dijkstra from one source.

            1. Every edge has the same weight.
            2. Some edges are negative (no negative cycles).
            3. At most k edges may be used (cheapest flights within k stops).
        """, """
            1. **Plain BFS** (Day 23): with equal weights, the first time BFS reaches a node it has used the fewest edges, which is also the cheapest path. O(V + E), no heap.
            2. Dijkstra's invariant (a popped distance is final) breaks. **Bellman-Ford**, O(VE); a further improvement after V - 1 rounds reveals a negative cycle.
            3. Bellman-Ford limited to k + 1 rounds, updating from a copy of the previous round's distances so each round adds at most one edge; or BFS over (node, edges used) states. O(k * E).
        """),
        Q("b2", "Find the bug", "Shortest path in a grid of 0 (open) and 1 (wall):\n\n" + code("t3_bfs"),
          "Cells are marked as seen when they are popped, not when they are pushed, so the same cell can be queued many times. Distances are still correct (BFS order), but the queue can grow enormously: on a large open grid the number of entries grows far beyond the number of cells (TLE or out of memory). On open grids it enqueues 922 entries for a 6 x 6 grid (36 cells) and 184,754 for 10 x 10 (100 cells): the count grows with the number of shortest paths, not the number of cells. Fix: add `s` to `seen` at the start and add each neighbour when you push it."),
        Q("b1", "Find the bug", "Union-find (n elements):\n\n" + code("t4_uf"),
          "`union` must link roots: `parent[find(a)] = find(b)`. Overwriting the parent of a non-root `a` can cut it away from its set. Input n = 3: `union(0, 1)`, then `union(0, 2)` leaves 1 and 2 in different sets although both were joined to 0. Also add path compression or union by size, or `find` can be O(n).", key=True),
        Q("c2", "Complexity", "Inserting N words of average length L into a trie: time and space, with dict children versus a 26-slot array per node?",
          "Time O(N * L). Space: O(N * L) nodes in the worst case (no shared prefixes). With dict children each node stores only the edges it has; with a 26-slot array each node costs 26 slots, so O(26 * N * L) memory for faster child access. Shared prefixes reduce both."),
        Q("cn1", "Complexity", "Dijkstra with `heapq` and lazy deletion (push a new entry on every improvement, skip stale entries when popped): time and space?",
          "Each successful relaxation pushes one entry, so the heap holds up to E entries: O(E log E) time, which is O(E log V) because E <= V^2 makes log E <= 2 log V; O(V + E) space. A heap with decrease-key would stay at V entries, but heapq has none, and lazy deletion is simpler and about as fast."),
        Q("p1", "Prove it", "Why does BFS find shortest paths in an unweighted graph?",
          "The queue holds nodes in non-decreasing order of distance, and at any time only distances d and d + 1. Nodes are discovered in that order, so when a node is first discovered from a node at distance d, every node at distance d or less has already been discovered; a shorter path would have discovered it earlier. So the first discovery gives the shortest distance, and marking on discovery is safe.", key=True),
        Q("p2", "Prove it", "Show with a small graph why Dijkstra fails with a negative edge.",
          "Edges A to B (1), A to C (2), C to B (-2), source A. Dijkstra pops B at distance 1 and finalises it before popping C at 2; the path A, C, B costs 0. The proof that a popped distance is final assumes that extending a path never makes it cheaper, which is false with negative edges.", key=True),
        Q("tn1", "Trace it", "Kahn's algorithm on nodes 0 to 5 with edges 5→2, 5→0, 4→0, 4→1, 2→3, 3→1. The queue starts with the in-degree-0 nodes in increasing order, and nodes freed by one pop are pushed in increasing order. Give the output order.",
          "In-degrees: 0:2, 1:2, 2:1, 3:1, 4:0, 5:0. Queue [4, 5]. Pop 4: 0 and 1 drop to 1. Pop 5: 0 and 2 drop to 0, push 0 then 2. Pop 0. Pop 2: 3 drops to 0, push 3. Pop 3: 1 drops to 0, push 1. Pop 1. Order **4, 5, 0, 2, 3, 1**; all six nodes came out, so there is no cycle."),
        Q("en1", "Edge cases", "Your course schedule check (Kahn's algorithm or three-colour DFS). Which inputs do you test?",
          "No prerequisites (every course works). A self-loop [a, a] (a cycle of length 1). A two-course cycle. Duplicate pairs (an in-degree counted twice must be decremented twice, or deduplicate first). Several components, one of them cyclic. A chain of 10^5 courses: recursive DFS hits the recursion limit, Kahn's algorithm does not. Courses that appear in no pair at all."),
        Q("x1", "Explain it aloud", "Explain how you choose between DFS and BFS on a grid problem.",
          "BFS when the question is about the fewest steps in an unweighted grid, or something spreading level by level from one or many sources (start them all in the queue at distance 0). Either works for connectivity: flood fill, counting components, checking reachability. Both are O(rows * cols). In Python, recursive DFS on a large grid can exceed the recursion limit, so I would use an iterative stack or BFS there. Mark cells when they are added, not when they are processed."),
    ],
})

# ===== Test 5: after Days 29 to 35 (dynamic programming I to IV, greedy, mixed set)
T.append({
    "absorbs": 35, "title": "Test 5: dynamic programming and greedy",
    "goal": "Find out whether Days 29 to 35 transfer, run simulation 3, and set your mode for Days 36 to 42.",
    "notes": "For DP items, write the state and what it means in one sentence before any recurrence.",
    "blocks": blocks(180, "Six problems, 30 minutes each. No hints, no notes, no searching.", oa=("Online-assessment simulation 3", 70), mode_days="Days 36 to 42"),
    "questions": [
        Q("r4", "Recognise the pattern", "Phone key presses: '7' and '9' have four letters, the rest three; pressing a key i times types its i-th letter. Count the possible texts for a pressed sequence, modulo 10^9 + 7.",
          "**1D DP like decode ways**: `dp[i] = sum of dp[i - j]` for each j (1 to 3, or 1 to 4 for 7 and 9) such that the last j presses are the same key. O(n). (LeetCode 2266.)", lc=2266),
        Q("r5", "Recognise the pattern", "Minimum ASCII sum of deleted characters to make two strings equal.",
          "**2D DP on prefixes, an LCS variant**: `dp[i][j]` is the cost for `s1[:i]` and `s2[:j]`; equal last characters cost nothing extra, otherwise delete one of them, adding its ASCII value. O(mn) time, O(n) space with rolling rows. (LeetCode 712.)", lc=712),
        Q("r6", "Recognise the pattern", "Count the square submatrices of a 0/1 matrix that are all ones.",
          "**Grid DP**: for a 1 cell, `dp[i][j] = 1 + min(top, left, top-left)` is the side of the largest all-ones square ending there, and it also counts the squares ending there; sum all `dp`. O(mn). (LeetCode 1277.)", lc=1277),
        Q("r7", "Recognise the pattern", "n dice with k faces: count the ways to roll a total of target, modulo 10^9 + 7.",
          "**Bounded knapsack counting**: `dp[d][s]` = ways for d dice to sum to s; `dp[d][s] = sum(dp[d - 1][s - f])` for faces f from 1 to k. O(n * target * k), or O(n * target) with a sliding prefix sum. (LeetCode 1155.)", key=True, lc=1155),
        Q("r8", "Recognise the pattern", "Taps along a garden [0, n], tap i waters [i - r[i], i + r[i]]. Return the minimum number of taps to water the whole garden, or -1.",
          "**Greedy interval covering, as in Jump Game II**: for each start point, record the farthest reach; sweep, and each time you pass the current reach, open the tap that reaches farthest. -1 if the farthest reach does not advance. O(n). (LeetCode 1326.)", lc=1326),
        Q("r1", "Recognise the pattern", "Maximum sum of a non-empty subarray in which you may delete at most one element (the result must stay non-empty).",
          "**State-machine DP with two states**: `keep` = best sum ending here with no deletion (Kadane), `deleted` = best ending here with one deletion: `deleted = max(deleted + x, keep_previous)`, `keep = max(keep + x, x)`. Answer the maximum over both. O(n), O(1). (LeetCode 1186.)", key=True, lc=1186),
        Q("r8", "Recognise the pattern", "Two players take turns choosing an unused integer from 1 to m and add it to a running total; whoever reaches at least target wins. Can the first player force a win? m <= 20.",
          "**Memoised game search where the state is the set of numbers already used** (Day 33's memoised search, and Day 34's cue: m <= 20 next to 'can you force' means the state can be a subset). Key the memo by a frozenset or a tuple of booleans. A state wins if some move reaches the target or leads to a losing state for the opponent; the running total follows from the set, so the set alone is the state. About 2^m states, O(2^m * m). (Day 36 shows the faster bitmask form.) (LeetCode 464.)", lc=464),
        Q("rn1", "Recognise the pattern", "The length of the longest subarray whose product is positive (the array may contain zeros).",
          "**State-machine DP with two lengths per index**: the longest subarray ending here with a positive product, and with a negative one. A positive value extends both (the negative one only if it exists); a negative value swaps them and adds 1; a zero resets both to 0. O(n), O(1). (LeetCode 1567.)", lc=1567),
        Q("f1", "Follow-up ladder", """
            Base: fewest coins to make an amount (unlimited coins of each type).

            1. Count the combinations instead (order does not matter).
            2. Each coin may be used at most once.
            3. The amount is up to 10^9 and the coins are up to 100.
        """, """
            1. `dp[0] = 1`; loop over **coins outside, amounts inside**, so each combination is counted once in coin order. Amounts outside counts ordered sequences instead (a different problem). O(amount * coins).
            2. **0/1 knapsack**: iterate the amount downward for each coin, so a coin cannot be reused in the same pass.
            3. The DP is O(amount * coins), too much. Ask whether the system is canonical (then greedy is optimal). In general, there is an optimal solution where the coins other than the largest number fewer than `c_max`: any `c_max` coins contain a non-empty subset whose sum is divisible by `c_max` (pigeonhole on prefix sums), and that subset can be replaced by at most as many largest coins. So run the DP up to about `c_max^2` and fill the rest with the largest coin.
        """),
        Q("fn1", "Follow-up ladder", """
            Base: edit distance between two strings (insert, delete, replace).

            1. Only insertions and deletions are allowed.
            2. Return the operations, not just their number.
            3. Both strings have 10^5 characters and you may use only O(min(m, n)) memory for the count.
        """, """
            1. Without replace the cost is `m + n - 2 * LCS(a, b)`: keep a longest common subsequence, delete the rest of a, insert the rest of b. (LeetCode 583.)
            2. Keep the whole table and walk back from `dp[m][n]`, at each cell taking the move that explains its value (the diagonal when the characters match, otherwise the replace, delete or insert neighbour plus one). O(mn) memory, or Hirschberg's divide and conquer to reconstruct in O(min(m, n)) memory.
            3. Two rows over the shorter string, saving the diagonal before it is overwritten. But O(mn) time is 10^10 at that size, so also ask whether a bound k on the distance is acceptable: then only a band of width 2k + 1 around the diagonal matters, O(k * n).
        """),
        Q("b2", "Find the bug", "Can the array be split into two subsets with equal sums?\n\n" + code("t4_knap"),
          "The inner loop runs upward, so `dp[c - x]` may already include x from this same pass: each number can be used many times (unbounded knapsack). Input `[1, 2, 5]` returns True (1 + 1 + 1 + 1 = 4); the answer is False. Fix: `for c in range(t, x - 1, -1)`.", key=True),
        Q("bn1", "Find the bug", "Longest common subsequence with one row of memory:\n\n" + code("t5_lcs"),
          "On a match it uses `dp[j - 1]`, which was already overwritten in this row, so it extends the current row's left neighbour instead of the previous row's diagonal. Input `a = \"ab\", b = \"bb\"` returns 2 (the single 'b' of a is matched twice); the answer is 1. Fix: keep the old diagonal: `prev = 0` at the start of each row; in the loop `tmp = dp[j]`, on a match `dp[j] = prev + 1`, else `dp[j] = max(dp[j], dp[j - 1])`; then `prev = tmp`.", key=True),
        Q("c1", "Complexity", "Memoised recursion (`@lru_cache`) for the longest common subsequence of two strings of length m and n: time and space? Anything Python-specific to watch?",
          "There are m * n states, each O(1) given its subproblems, so O(mn) time and O(mn) memory for the cache. The recursion depth is up to m + n, so two strings of length 1000 need about 2000 frames and exceed the default recursion limit. Tabulate bottom-up (and keep two rows for O(n) space) when the inputs are large."),
        Q("c2", "Complexity", "A DP over all subsets of n items with a loop over the items in each subset: time? Up to which n is it feasible in Python?",
          "O(2^n * n). At n = 20 that is about 2 * 10^7 steps: borderline in Python (seconds to tens of seconds unless the inner loop is tight), easy in C++. n = 30 is about 3 * 10^10, not feasible anywhere. Past that, look for structure or meet in the middle (two halves of 2^(n/2))."),
        Q("p1", "Prove it", "Activity selection: why is picking the interval that ends first optimal?",
          "Exchange argument. Let an optimal schedule start with interval o1; greedy's choice g1 ends no later than o1. Replacing o1 with g1 keeps the schedule valid (g1 ends before anything that started after o1 ended) and the same size. Repeat the argument on the intervals that start after g1 ends: by induction greedy matches the optimal count."),
        Q("pn1", "Prove it", "Why is Kadane's update `best_here = max(x, best_here + x)` correct?",
          "Let E(i) be the best sum of a subarray ending exactly at i. Such a subarray is either `[a[i]]` alone or a subarray ending at i - 1 extended by `a[i]`, and the best of those is `E(i - 1) + a[i]` because adding the same `a[i]` keeps the best one best. So `E(i) = max(a[i], E(i - 1) + a[i])` by induction on i, and the answer is the maximum of E(i) over all i, since every subarray ends somewhere."),
        Q("t1", "Trace it", "Fill the LCS table for `abcde` (rows) and `ace` (columns). Give the last row and the answer.",
          "Rows for a, b, c, d, e (columns for the empty prefix, a, c, e): `[0,1,1,1]`, `[0,1,1,1]`, `[0,1,2,2]`, `[0,1,2,2]`, `[0,1,2,3]`. Last row `[0, 1, 2, 3]`, answer **3** (\"ace\")."),
        Q("e1", "Edge cases", "Your word break DP (dictionary in a set). Which inputs do you test?",
          "The empty string (True by `dp[0]`). Words that are prefixes of each other (\"cat\", \"cats\"). A case where taking the longest match first fails: `s = \"aaab\"` with words `[\"aaa\", \"aa\", \"ab\"]`: longest-first takes \"aaa\" and is stuck on \"b\", while \"aa\" + \"ab\" works, so the DP must try every split. A long string of a's ending in b with words a, aa, aaa: False, and exponential without memoisation. Limit the inner loop to the longest word length."),
        Q("x1", "Explain it aloud", "Explain top-down versus bottom-up DP, and when you would choose each.",
          "Same recurrence, two evaluation orders. Top-down is the brute-force recursion plus a memo: quickest to derive, computes only the states it reaches, but has call overhead and Python's recursion limit. Bottom-up fills a table in dependency order: no recursion, and you can often keep only the last row or two, cutting space. I derive top-down, then convert to bottom-up if depth, speed or memory matters, and say that I am doing so."),
        Q("x1", "Explain it aloud", "Explain how you recognise a DP problem and choose the state, using best time to buy and sell stock with cooldown.",
          "Each day is a choice (buy, sell, rest) whose options depend on recent history, and we want an optimum over all sequences of choices: that is DP. The state is what the future needs to know: the day and whether I hold a stock, plus whether I just sold (the cooldown). Three values per day: held, sold today, resting; write the transitions, initialise, answer max(sold, resting) on the last day. O(n) time, O(1) space with rolling variables."),
    ],
})

# ===== Test 6: after Days 36 to 42 (bits and number theory, string algorithms, sweep line, advanced shortest paths, graph structure, range queries)
T.append({
    "absorbs": 45, "title": "Test 6: bits, string algorithms, sweep lines, advanced graphs and range queries",
    "goal": "Find out whether the advanced topics transfer, run simulation 6, and choose what to repair on Days 46 and 50.",
    "notes": ("The checkpoint this test replaces also had 1043 (Partition Array for Maximum Sum), which needs Day 43's partition DP. "
              "Nothing here needs a day you have not had yet, so 1043 moved to Day 49's coverage set and 2080 (range queries, Day 41) took its place."),
    "coldOut": [1043],
    "cold": [{"id": 2080, "title": "Range Frequency Queries", "url": "https://leetcode.com/problems/range-frequency-queries/",
              "diff": "Medium", "role": "cold", "topic": "rangeq", "limit": 30}],
    "blocks": blocks(165, "Five problems at their limits. No hints, no notes, no searching. Classify each one before you code: which day's tool is it?", oa=("Online-assessment simulation 6", 70), mode_days="Days 43 to 49"),
    "questions": [
        Q("r2", "Recognise the pattern", "Count the triplets i < j <= k with a[i] ^ ... ^ a[j-1] == a[j] ^ ... ^ a[k].",
          "**Prefix XOR**: the two sides are equal exactly when `px[i] == px[k + 1]`, and then every j between them works (k - i choices). Group equal prefix values and sum the index differences, O(n) with a hash map (O(n^2) is also acceptable for n <= 300). (LeetCode 1442.)", lc=1442),
        Q("r3", "Recognise the pattern", "Given left and right up to 10^6, return the two closest primes in [left, right] (smallest pair if tied).",
          "**Sieve of Eratosthenes** up to `right`, then scan consecutive primes in the range for the smallest gap. O(right log log right). (LeetCode 2523.)", lc=2523),
        Q("r4", "Recognise the pattern", "Count the distinct non-empty substrings of s that are a string concatenated with itself (like \"abcabc\"). n up to 2000.",
          "**Rolling hash** (or the Z-function) to compare `s[i:i+L]` with `s[i+L:i+2L]` in O(1), over all i and half-lengths L, putting the hash of each match in a set. O(n^2). (LeetCode 1316.)", lc=1316),
        Q("r5", "Recognise the pattern", "Flowers bloom on [start, end]; people arrive at given times. For each person, how many flowers are in bloom?",
          "**Sweep with two sorted arrays**: sorted starts and sorted ends; for time t the answer is `bisect_right(starts, t) - bisect_left(ends, t)`. O((n + q) log n). (LeetCode 2251.)", key=True, lc=2251),
        Q("r6", "Recognise the pattern", "A frog runs along 3 lanes past obstacles; changing lanes (sideways) costs 1, moving forward costs 0. The minimum number of side jumps to reach the end.",
          "**0-1 BFS** over (position, lane), forward edges cost 0 and side jumps cost 1; or a DP over positions with three lanes. O(n). (LeetCode 1824.)", lc=1824),
        Q("r7", "Recognise the pattern", "n cities and costs of possible connections: the minimum total cost to connect all cities, or -1.",
          "**Minimum spanning tree**: Kruskal (sort edges, union-find, take an edge when it joins two components) or Prim with a heap. -1 if fewer than n - 1 edges were taken. O(E log E). (LeetCode 1135.)", lc=1135),
        Q("r1", "Recognise the pattern", "Soldiers stand in a line with distinct ratings. Count the teams of three (i < j < k) whose ratings are strictly increasing or strictly decreasing. n up to 1000; can you do better than O(n^2)?",
          "**Count around the middle element**: for each j, with `lessL`, `greaterL` to its left and `lessR`, `greaterR` to its right, it is the middle of `lessL * greaterR + greaterL * lessR` teams. O(n^2) by counting directly; O(n log n) with a **Fenwick tree over ratings** (after coordinate compression) swept left to right, then right to left. (LeetCode 1395.)", lc=1395),
        Q("r2", "Recognise the pattern", "Support `add(l, r, v)` (add v to every element in [l, r]) and `get(i)` (one element), 10^5 of each.",
          "**Fenwick tree over the difference array**: `add(l, v)` and `add(r + 1, -v)`; `get(i)` is the prefix sum up to i. O(log n) each. A segment tree with lazy propagation also works but is more than needed."),
        Q("f1", "Follow-up ladder", """
            Base: find the first occurrence of a pattern in a text with KMP.

            1. Return every occurrence, overlapping ones included.
            2. Search for many patterns at once.
            3. The text is a stream you see once.
        """, """
            1. After a match, set `j = pi[j - 1]` and continue instead of stopping. O(n + m).
            2. **Aho-Corasick** (a trie of the patterns plus failure links), O(text + total pattern length + matches); or, for patterns of one length, Rabin-Karp with a set of their hashes.
            3. KMP is already online: the state is just the matched length j, so each character is processed once with O(m) memory for the pattern.
        """),
        Q("f2", "Follow-up ladder", """
            Base: network delay time (Dijkstra).

            1. Count the shortest paths to each node.
            2. Find the second-shortest (strictly longer) path length to the target.
            3. 10^5 nodes and many distance queries between arbitrary pairs.
        """, """
            1. Keep `ways[v]`: when a distance improves, `ways[v] = ways[u]`; when it ties, `ways[v] += ways[u]`. Pop each node once.
            2. Keep the two best distinct distances per node; a node may be popped twice. O(E log V).
            3. Floyd-Warshall (O(n^3)) is impossible. Answer each query with Dijkstra (or bidirectional Dijkstra), or exploit structure: a tree gives distances through the lowest common ancestor in O(log n) per query.
        """),
        Q("f2", "Follow-up ladder", """
            Base: a segment tree for range sums with point updates.

            1. Updates now add a value to a whole range.
            2. Positions go up to 10^9 and arrive online.
            3. Why not a Fenwick tree for range minimum with arbitrary updates?
        """, """
            1. **Lazy propagation**: tag a node with the pending addition and push it to its children only when you descend. O(log n) per range update and query.
            2. Offline, compress coordinates. Online, use a dynamic (sparse) segment tree that creates nodes on demand: O(log range) per operation, O(q log range) memory.
            3. A Fenwick tree answers ranges as a difference of two prefixes, which needs an inverse operation. Minimum has no inverse, so a Fenwick tree only gives prefix minima, and only when values never increase. A segment tree handles any associative operation.
        """),
        Q("b1", "Find the bug", "Count the set bits of an integer:\n\n" + code("t5_bits"),
          "For a negative input it never stops: Python integers are unbounded, so `x & (x - 1)` never reaches 0 for a negative x. `count_bits(-1)` loops forever. Fix: mask to a fixed width first, `x &= 0xFFFFFFFF` for 32 bits, or use `x.bit_count()` on a non-negative number.", key=True),
        Q("b2", "Find the bug", "Prefix function (KMP failure table):\n\n" + code("t5_pi"),
          "The fallback must be a `while` loop: one step back along the failure links is not always enough. Input `\"aaab\"`: the correct table is `[0, 1, 2, 0]`; this code gives `[0, 1, 2, 1]`. At i = 3, j = 2 fails ('b' vs 'a'), one fallback gives j = 1, which also fails, and the code stops there and records 1, claiming \"a\" is a border of \"aaab\". Fix: `while j > 0 and s[i] != s[j]: j = pi[j - 1]`."),
        Q("b1", "Find the bug", "Fenwick tree:\n\n" + code("t6_bit"),
          "In `add`, the bound must be `i < len(self.t)` (that is, `i <= n`). With `<=`, when i reaches n + 1 it indexes past the end. With n = 5, `add(5, 1)` updates t[5], then i becomes 6 and `self.t[6]` raises IndexError. Fix: `while i <= n` with `n = len(self.t) - 1`."),
        Q("c1", "Complexity", "The sieve of Eratosthenes up to n: time and space, and where does log log n come from?",
          "O(n log log n) time, O(n) space. Each prime p crosses off about n / p multiples, and the sum of 1 / p over primes up to n grows like ln ln n. Starting each prime's crossing at p^2 saves work but does not change the bound."),
        Q("p1", "Prove it", "Meeting rooms with half-open meetings [start, end): when you sort start and end events, which comes first at equal times, and why?",
          "Ends before starts. A meeting ending at t frees its room for one starting at t, because [s, t) and [t, e) do not overlap. Processing the start first momentarily counts both and over-counts rooms: [1, 2) and [2, 3) would need 2 rooms instead of 1. For closed intervals the rule is the opposite.", key=True),
        Q("p2", "Prove it", "Why is 0-1 BFS correct?",
          "The deque always holds distances d (at the front) and d + 1 (at the back). Relaxing a 0-edge gives d again, so pushing to the front keeps the order; a 1-edge gives d + 1 at the back. So nodes come off the deque in non-decreasing distance order, exactly as Dijkstra would pop them, with two buckets instead of a heap. A node can be pushed twice; skip it if its recorded distance is already smaller."),
        Q("p2", "Prove it", "Why does a range update with lazy propagation cost O(log n)?",
          "Any range [l, r] decomposes into at most two canonical nodes per level of the tree, so O(log n) nodes cover it. The update tags those nodes instead of visiting their descendants, and a tag is pushed down one level only when a later operation passes through that node, which that operation pays for. So both updates and queries touch O(log n) nodes."),
        Q("t1", "Trace it", "Compute the prefix function of `ababcabab`.",
          "`[0, 0, 1, 2, 0, 1, 2, 3, 4]`. At index 4 ('c'): j = 2, 'c' != 'a', fall back to pi[1] = 0, 'c' != 'a', so 0. Then \"abab\" rebuilds 1, 2, 3, 4."),
        Q("e1", "Edge cases", "Your Dijkstra with heapq and a distance dictionary. Which inputs do you test?",
          "An unreachable node (report infinity or -1, not a crash). Several edges between the same pair (keep the cheapest effect). Self-loops. Zero-weight edges. Stale heap entries: `if d > dist[u]: continue`. Source equal to target. A single node."),
        Q("xn1", "Explain it aloud", "Explain when you would use prefix sums, a Fenwick tree or a segment tree for range queries.",
          "Prefix sums when the array never changes: O(n) to build, O(1) per range sum. A Fenwick tree for point updates with queries that decompose into prefixes with an inverse (sums, counts): O(log n) each, very little code. A segment tree when the operation has no inverse (min, max, gcd), when updates cover ranges (lazy propagation), or when a node needs a custom merge (longest run, best subarray): O(log n) each, more code. I pick the simplest structure that supports the operations the problem actually needs, and say why the simpler one fails if I go further."),
    ],
})

# ===== Test 7: after Days 43 to 49 (DP V and VI, design II, repair day 1, simulation 4, live mocks 4 and 5)
T.append({
    "absorbs": None, "final": True, "title": "Test 7 (final): advanced DP, design, interview performance and the whole plan",
    "goal": "Find out whether Days 43 to 50 transfer, and measure the whole plan against Day 1.",
    "notes": ("Test 7 is the final test, so the plan is 50 learning days and 7 test days. Its written part covers Days 43 to 50, with key items "
              "carried from Tests 3, 5 and 6, plus a cumulative part with one key item from each of Tests 1, 2 and 4. Its cold set is the "
              "original final cold set, so the numbers compare with Day 1. Two pieces moved so that this day stays one sitting of about "
              "six and a half hours: the five new cold problems on Days 43 to 49 open Day 50 (their misses are repaired there, before this "
              "test), and Online-assessment simulation 5 is on Day 48."),
    "cold": [
        {"id": 1105, "title": "Filling Bookcase Shelves", "url": "https://leetcode.com/problems/filling-bookcase-shelves/", "diff": "Medium", "role": "cold", "topic": "advdp", "limit": 30},
        {"id": 1262, "title": "Greatest Sum Divisible by Three", "url": "https://leetcode.com/problems/greatest-sum-divisible-by-three/", "diff": "Medium", "role": "cold", "topic": "dp", "limit": 30},
        {"id": 1600, "title": "Throne Inheritance", "url": "https://leetcode.com/problems/throne-inheritance/", "diff": "Medium", "role": "cold", "topic": "design", "limit": 30},
        {"id": 1690, "title": "Stone Game VII", "url": "https://leetcode.com/problems/stone-game-vii/", "diff": "Medium", "role": "cold", "topic": "advdp", "limit": 30},
        {"id": 1335, "title": "Minimum Difficulty of a Job Schedule", "url": "https://leetcode.com/problems/minimum-difficulty-of-a-job-schedule/", "diff": "Hard", "role": "cold", "topic": "advdp", "limit": 45},
    ],
    "blocks": [],   # Test 7 is the final test: the builder composes its schedule from the final day's blocks
    "questions": [
        Q("r3", "Recognise the pattern", "Each node of a binary tree has some coins; n coins in total over n nodes. One move passes a coin along an edge. The fewest moves so that every node has one coin.",
          "**Post-order DFS that returns each subtree's excess** (`coins - nodes`): every unit of excess must cross the edge to the parent, so add `abs(excess)` for each child edge. O(n). (LeetCode 979.)", lc=979),
        Q("r4", "Recognise the pattern", "The fewest elements to remove so that the array becomes a mountain (strictly up, then strictly down, both parts non-empty).",
          "**LIS from the left and LIS from the right** at every index (O(n log n) each with tails arrays, or O(n^2)); the best peak maximises `inc[i] + dec[i] - 1` with both above 1; the answer is n minus that. (LeetCode 1671.)", lc=1671),
        Q("r5", "Recognise the pattern", "Count the integers x with num1 <= x <= num2 (both up to 10^22, given as strings) whose digit sum lies in [min_sum, max_sum].",
          "**Digit DP**: `count(N)` = numbers in [0, N] with digit sum in range, with state (position, sum so far, tight); answer `count(num2) - count(num1 - 1)`. About 23 * 400 * 2 states times 10 digits. (LeetCode 2719.)", lc=2719),
        Q("r6", "Recognise the pattern", "Design a stack with push, pop, top, peekMax and popMax (remove the most recent maximum).",
          "**Two structures**: a doubly linked list for stack order and a max-heap (or a sorted container) of (value, insertion id) with lazy deletion. popMax takes the heap top, unlinks that node in O(1); pop removes the list tail and marks it deleted for the heap. O(log n) per operation. A two-stack solution makes popMax O(n). (LeetCode 716.)", lc=716),
        Q("r7", "Recognise the pattern", "Given an array, consider all binary trees whose leaves in order are the array and where each internal node is the product of the largest leaf in its left and right subtrees. Minimise the sum of internal nodes.",
          "**Interval DP** (`dp[i][j]` = min over k of `dp[i][k] + dp[k+1][j] + max(i..k) * max(k+1..j)`), O(n^3); or the greedy **monotonic stack** that removes the smallest element next to a larger neighbour first, O(n). (LeetCode 1130.)", lc=1130),
        Q("r8", "Recognise the pattern", "Design `change(index, number)` and `find(number)` (the smallest index holding number, or -1), 10^5 calls.",
          "**Hash map index to number plus, per number, a min-heap of indices with lazy deletion**: on `find`, pop while the top index no longer holds that number. Amortised O(log n). A sorted container per number also works. (LeetCode 2349.)", lc=2349),
        Q("rn1", "Recognise the pattern", "n people (n <= 10) and 40 hat types; each person likes some hats. Count the ways for everyone to wear a different hat they like, modulo 10^9 + 7.",
          "**Bitmask DP over the smaller side**: process hats one by one (40) with a mask of which people already wear one (2^10 states); `dp[mask | 1 << p] += dp[mask]` for each person p who likes the current hat and is not in mask. O(40 * 2^10 * 10). The cue is the lopsided sizes: a mask over 40 hats would be impossible. (LeetCode 1434.)", lc=1434),
        Q("rn2", "Recognise the pattern", "Count the strictly increasing paths of any length (moving in four directions) in an m x n grid, modulo 10^9 + 7.",
          "**Memoised DFS on an implicit DAG**: edges go from a smaller to a larger value, so there are no cycles; `paths(cell) = 1 + sum of paths(larger neighbour)`, summed over all cells. Or sort the cells by value and fill a table in that order. O(mn). (LeetCode 2328.)", lc=2328),
        Q("f1", "Follow-up ladder", """
            Base: LIS length in O(n log n) with a tails array.

            1. Return one longest subsequence, not just its length.
            2. Non-decreasing instead of strictly increasing.
            3. Envelopes (w, h): the most envelopes nested inside each other.
        """, """
            1. Store, for each element, the index of the element before it (the tail at position i - 1 when it was placed) and the index held at each tails position; walk back from the last tail.
            2. Use `bisect_right` instead of `bisect_left`, so equal values extend instead of replacing.
            3. Sort by width ascending and, for equal widths, height **descending** (so two envelopes of one width cannot both be used), then LIS on heights. O(n log n).
        """),
        Q("fn1", "Follow-up ladder", """
            Base: an LRU cache with O(1) get and put.

            1. Evict the least frequently used key instead (ties broken by least recently used).
            2. Many threads use the cache at once.
            3. Every entry also expires after a TTL.
        """, """
            1. **LFU**: a map from key to (value, frequency), a map from frequency to an ordered set of keys (an OrderedDict per frequency) and the current minimum frequency; an access moves the key to frequency + 1 and raises the minimum when its old bucket empties. Every operation O(1). (LeetCode 460.)
            2. One lock around each operation is correct and simple. To scale, shard by key hash, with a lock and an LRU list per shard (eviction becomes approximately global LRU). A read-write lock helps little because every get also reorders the list.
            3. Store an expiry time per entry; treat an expired entry as missing on get and delete it then (lazy expiry), and evict expired entries first when full or sweep them in the background, so dead keys do not hold memory.
        """),
        Q("b2", "Find the bug", "Length of the longest strictly increasing subsequence:\n\n" + code("t6_lis"),
          "`bisect_right` lets equal values extend the sequence, so this computes the longest non-decreasing subsequence. Input `[2, 2, 2]` returns 3; the answer is 1. Fix: `bisect_left`.", key=True),
        Q("bn1", "Find the bug", "LRU cache:\n\n" + code("t7_lru"),
          "`get` does not mark the key as recently used, so eviction follows insertion order, not use. With capacity 2: `put(1, 1)`, `put(2, 2)`, `get(1)`, `put(3, 3)`, then `get(1)` returns -1 because key 1 was evicted; the answer is 1 (key 2 is the least recently used). Fix: in `get`, when the key is present, call `self.d.move_to_end(k)` before returning it.", key=True),
        Q("c1", "Complexity", "An interval DP over all [i, j] with a split point k: time and space? Is n = 500 fine in Python?",
          "O(n^3) time, O(n^2) space. For n = 500 that is about 2 * 10^7 inner steps (n^3 / 6): borderline in Python, comfortable in C++; n = 2000 is not feasible. Knuth's optimisation (O(n^2)) applies only when the cost satisfies the quadrangle inequality; say so rather than assume it."),
        Q("c2", "Complexity", "An LRU cache built on `collections.OrderedDict`: the cost of get and put, and why?",
          "O(1) average for both: the dictionary finds the entry, `move_to_end(key)` relinks it in the internal doubly linked list in O(1), and `popitem(last=False)` removes the oldest in O(1). In an interview you may be asked to build that list yourself: a hash map from key to node, plus sentinel head and tail nodes."),
        Q("p1", "Prove it", "In patience-sorting LIS, why is the tails array always sorted, and why is its length the LIS length?",
          "`tails[k]` is the smallest possible last value of an increasing subsequence of length k + 1. It is strictly increasing: a subsequence of length k + 2 ending at `tails[k + 1]` contains one of length k + 1 ending at a smaller value, so `tails[k] < tails[k + 1]`. Placing x at the first tail >= x keeps that minimality for every length, and the array grows only when x extends the longest subsequence so far, so its length is the longest length achieved.", key=True),
        Q("t1", "Trace it", "Minimum cost to cut a stick of length 7 at positions [1, 3, 4, 5] (each cut costs the current piece's length). Give the answer and one optimal order.",
          "With cut points [0, 1, 3, 4, 5, 7], `dp[i][j] = min over k of dp[i][k] + dp[k][j] + (c[j] - c[i])`. Answer **16**, for example cutting at 3 (cost 7), then 1 (cost 3), then 5 (cost 4), then 4 (cost 2)."),
        Q("e1", "Edge cases", "Your LRU cache (hash map and doubly linked list). Which sequences of calls do you test?",
          "Capacity 1. `get` of a missing key. `put` of an existing key: update the value and make it most recent, with no eviction. A `get` that changes which key is evicted next. `put` on a full cache evicts the least recent, not the most recent. Sentinel head and tail nodes so that no case needs a None check. A long sequence of operations to confirm each is O(1)."),
        Q("x1", "Explain it aloud", "Ten minutes left, no optimal solution in sight. What do you say and do?",
          "Say where I am: the brute force and its complexity, and the bottleneck in one sentence. If the brute force is quick to write, write it and test it, because working code scores. Then describe the idea I would try next and its complexity, and what I would need to check to finish it. Interviewers score progress, correctness, testing and communication; going silent loses all four. Never claim an unproven complexity.", key=True),
    ],
})

FINAL = {
    "minutes": 25,
    "detail": "Six new recognition items mixing every topic, then one key item from each of Tests 1, 2 and 4 (Tests 3, 5 and 6 come back in the Days 43 to 50 part). Closed book. Do it after the cold set, before the readout.",
    "questions": [
        Q("r1", "Recognise the pattern", "For every window of size k in an array, return the median.",
          "**Two heaps with lazy deletion** (or a sorted list with bisect): a max-heap for the lower half and a min-heap for the upper half, rebalanced as the window slides; elements leaving the window are marked for deletion and removed when they reach a top. O(n log k). (LeetCode 480.)", lc=480),
        Q("r2", "Recognise the pattern", "Find every start index in s where a concatenation of all the given words (each of the same length, any order) appears.",
          "**Sliding window over word-sized steps**, run for each offset 0 to len(word) - 1, with a counter of words in the window. O(n * word length). (LeetCode 30.)", lc=30),
        Q("r3", "Recognise the pattern", "The k-th smallest element in an n x n matrix whose rows and columns are sorted.",
          "**Binary search on the value**, counting the elements <= mid with a staircase walk from the bottom-left in O(n); or a min-heap of row heads. O(n log(range)) or O(k log n). (LeetCode 378.)", lc=378),
        Q("r4", "Recognise the pattern", "People with money and a list of \"a is richer than b\"; for each person, the quietest person among those at least as rich.",
          "**DFS with memoisation (or a topological order) on the richer-than DAG**: `answer[x]` is the quietest among x and the answers of everyone directly richer than x. O(n + edges). (LeetCode 851.)", lc=851),
        Q("r5", "Recognise the pattern", "The maximum dot product of two non-empty subsequences of equal length taken from two arrays.",
          "**2D DP over prefixes**, an LCS shape: `dp[i][j] = max(a[i] * b[j] + max(dp[i-1][j-1], 0), dp[i-1][j], dp[i][j-1])`. The `max(..., 0)` lets a pair start fresh, and the non-empty rule matters when every product is negative. O(mn). (LeetCode 1458.)", lc=1458),
        Q("r6", "Recognise the pattern", "The longest subsequence of a lowercase string in which adjacent letters differ by at most k in the alphabet.",
          "**DP over the 26 letters**: `best[c]` = longest valid subsequence ending in letter c; for each character, `best[c] = 1 + max(best[d] for d within k of c)`. O(26n). (LeetCode 2370.)", lc=2370),
    ],
}

# ---------------------------------------------------------------- harness: every answer above that makes a claim about code is checked
def check():
    def run(key, extra=""):
        g = {}
        exec(SNIP[key] + extra, g)
        return g
    g = run("t1_window"); assert g["min_subarray_len"](7, [1, 1, 1, 1, 7]) == 5
    g = run("t1_prefix"); assert g["subarray_sum"]([3], 3) == 0
    fixed = SNIP["t1_prefix"].replace("seen = {}", "seen = {0: 1}"); g = {}; exec(fixed, g)
    assert g["subarray_sum"]([1, 2, 1, 2, 1], 3) == 4
    g = run("t2_lower"); assert g["lower_bound"]([1, 2, 3], 5) == 2
    g = run("t2_ng"); assert g["next_greater"]([2, 2]) == [2, -1]
    g = run("t2_count"); assert g["count"](5) == 16
    g = run("t3_subsets"); assert g["subsets"]([1, 2]) == [[], [], [], []]
    g = run("t3_bfs")
    import collections
    pushes = [0]
    class D(collections.deque):
        def append(self, x):
            pushes[0] += 1; super().append(x)
    g["deque"] = D
    grid = [[0] * 6 for _ in range(6)]
    assert g["shortest"](grid, (0, 0), (5, 5)) == 10 and pushes[0] == 922, pushes
    g = {}; exec("n = 3\n" + SNIP["t4_uf"], g)
    g["union"](0, 1); g["union"](0, 2); assert g["find"](1) != g["find"](2)
    g = run("t4_knap"); assert g["can_partition"]([1, 2, 5]) is True
    fixed = SNIP["t4_knap"].replace("range(x, t + 1)", "range(t, x - 1, -1)"); g = {}; exec(fixed, g)
    assert g["can_partition"]([1, 2, 5]) is False
    g = run("t5_pi"); assert g["prefix_function"]("aaab") == [0, 1, 2, 1], g["prefix_function"]("aaab")
    fixed = SNIP["t5_pi"].replace("if j > 0 and", "while j > 0 and"); g = {}; exec(fixed, g)
    assert g["prefix_function"]("aaab") == [0, 1, 2, 0]
    assert g["prefix_function"]("ababcabab") == [0, 0, 1, 2, 0, 1, 2, 3, 4]
    g = run("t6_bit")
    b = g["BIT"](5)
    try:
        b.add(5, 1); raise AssertionError("expected IndexError")
    except IndexError:
        pass
    g = run("t6_lis"); assert g["lis"]([2, 2, 2]) == 3
    # traces
    import heapq
    h = []; states = []
    for x in (5, 3, 8, 1):
        heapq.heappush(h, x); states.append(list(h))
    heapq.heappop(h); states.append(list(h)); heapq.heappush(h, 2); states.append(list(h))
    assert states == [[5], [3, 5], [3, 5, 8], [1, 3, 8, 5], [3, 5, 8], [2, 3, 8, 5]], states
    def lcs_rows(a, b):
        dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
        for i in range(1, len(a) + 1):
            for j in range(1, len(b) + 1):
                dp[i][j] = dp[i - 1][j - 1] + 1 if a[i - 1] == b[j - 1] else max(dp[i - 1][j], dp[i][j - 1])
        return dp
    assert lcs_rows("abcde", "ace")[1:] == [[0, 1, 1, 1], [0, 1, 1, 1], [0, 1, 2, 2], [0, 1, 2, 2], [0, 1, 2, 3]]
    def hist(hs):
        st, best, log = [], 0, []
        hs = hs + [0]
        for i, x in enumerate(hs):
            while st and hs[st[-1]] > x:
                j = st.pop(); w = i - st[-1] - 1 if st else i; best = max(best, hs[j] * w); log.append((j, w, hs[j] * w))
            st.append(i)
        return best, log
    best, log = hist([2, 1, 5, 6, 2, 3])
    assert best == 10 and log == [(0, 1, 2), (3, 1, 6), (2, 2, 10), (5, 1, 3), (4, 4, 8), (1, 6, 6)], log
    from functools import lru_cache
    cuts = [0, 1, 3, 4, 5, 7]
    @lru_cache(None)
    def cost(i, j):
        return 0 if j - i < 2 else min(cost(i, k) + cost(k, j) for k in range(i + 1, j)) + cuts[j] - cuts[i]
    assert cost(0, 5) == 16 and 7 + 3 + 4 + 2 == 16
    def window_neg(nums, k):
        l = s = best = 0
        for r, x in enumerate(nums):
            s += x
            while s > k and l <= r:
                s -= nums[l]; l += 1
            best = max(best, r - l + 1)
        return best
    assert window_neg([2, -3, 2], 1) == 2 and sum([2, -3, 2]) <= 1
    def gas(n, rs):  # taps greedy sanity (LeetCode 1326 example)
        reach = [0] * (n + 1)
        for i, r in enumerate(rs):
            lo, hi = max(0, i - r), min(n, i + r); reach[lo] = max(reach[lo], hi)
        taps = cur = far = 0
        for i in range(n + 1):
            if i > far: return -1
            if i > cur: taps += 1; cur = far
            far = max(far, reach[i])
        return taps
    assert gas(5, [3, 4, 1, 1, 0, 0]) == 1 and gas(3, [0, 0, 0, 0]) == -1
    # items added for the 7-test layout
    g = {}; exec("class N:\n    def __init__(s, v, l=None, r=None): s.val, s.left, s.right = v, l, r\n" + SNIP["t3_bst"], g)
    N = g["N"]; assert g["is_bst"](N(5, N(3, None, N(6)))) is True
    g = run("t5_lcs"); assert g["lcs"]("ab", "bb") == 2
    def lcs_fixed(a, b):
        dp = [0] * (len(b) + 1)
        for i in range(1, len(a) + 1):
            prev = 0
            for j in range(1, len(b) + 1):
                tmp = dp[j]
                dp[j] = prev + 1 if a[i - 1] == b[j - 1] else max(dp[j], dp[j - 1])
                prev = tmp
        return dp[len(b)]
    assert lcs_fixed("ab", "bb") == 1 and lcs_fixed("abcde", "ace") == 3
    g = run("t7_lru"); c = g["LRUCache"](2); c.put(1, 1); c.put(2, 2); c.get(1); c.put(3, 3); assert c.get(1) == -1
    import collections as _c
    edges = [(5, 2), (5, 0), (4, 0), (4, 1), (2, 3), (3, 1)]
    indeg = [0] * 6; adj = [[] for _ in range(6)]
    for u, v in edges: adj[u].append(v); indeg[v] += 1
    q = _c.deque(sorted(i for i in range(6) if indeg[i] == 0)); out = []
    while q:
        u = q.popleft(); out.append(u); freed = []
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0: freed.append(v)
        q.extend(sorted(freed))
    assert out == [4, 5, 0, 2, 3, 1], out

def check_unseen(tests):
    plan = set()
    for f in ("dsa40.json", "dsa50-extension.json"):
        for d in json.load(open(os.path.join(HERE, f), encoding="utf-8"))["days"]:
            plan |= {p["id"] for p in d["problems"]}
    plan |= {a["id"] for a in json.load(open(os.path.join(HERE, "coverage.json"), encoding="utf-8"))["neetcodeAdd"]}
    bad = [(q["id"], q["lc"]) for t in tests for q in t["questions"] if q.get("lc") in plan]
    assert not bad, f"recognition problems already in the plan: {bad}"
    bank = {b["lcSlug"] for b in json.load(open(os.path.join(HERE, "a2z-bank.json"), encoding="utf-8"))["items"] if b["lcSlug"]}
    cold = [p for t in tests for p in t.get("cold", [])]
    bad = [p["id"] for p in cold if p["id"] in plan or p["url"].rstrip("/").split("/")[-1] in bank]
    assert not bad, f"new cold problems already in the plan or the A2Z bank: {bad}"

# The sequence of DSA 50 content days (DSA 50 numbering): each block of six lesson days is followed by a
# coverage day (built by the builder from coverage.json) and then a test; day 49 (repair day 2) is the
# fiftieth learning day, and Test 7, the final test, comes after it (the last block has eight learning days).
BLOCKS = [[1, 2, 3, 4, 5, 6], [8, 9, 10, 11, 12, 13], [15, 16, 17, 18, 19, 20], [22, 23, 24, 25, 26, 27],
          [29, 30, 31, 32, 33, 34], [36, 37, 38, 39, 40, 41], [42, 43, 44, 46, 47, 48]]
TAIL = [49]

def renumber(t):
    """Ids are r1, r2, ... f1, ... within each test (items were regrouped, so their source ids collide)."""
    cnt = {}
    for q in t["questions"]:
        p = q["id"][0]; cnt[p] = cnt.get(p, 0) + 1; q["id"] = f"{p}{cnt[p]}"

def main():
    check()
    check_unseen(T + [FINAL])
    for t in T + [FINAL]:
        renumber(t)
    for t in T + [FINAL]:
        ids = [q["id"] for q in t["questions"]]
        assert len(ids) == len(set(ids))
    for t in T:
        assert sum(1 for q in t["questions"] if q.get("key")) >= 3, t["title"]
    out = {"version": "2026-12-25", "note": "Generated by gen_cycle.py. New content (Dec 2026).",
           "learnPerTest": 7, "blocks": BLOCKS, "tail": TAIL, "howTestDayWorks": HOW, "testNote": TEST_NOTE, "respaceDetail": RESPACE,
           "areas": AREAS, "tests": T, "final": FINAL}
    json.dump(out, open(os.path.join(HERE, "cycle.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n = sum(len(t["questions"]) for t in T) + len(FINAL["questions"])
    print(f"cycle.json: {len(T)} tests, {n} written items, harness passed")

if __name__ == "__main__":
    main()
