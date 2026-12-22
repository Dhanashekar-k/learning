# Sliding Window — Complete Reference

**Revision notes. Amazon SDE I (L4).** Every code block was executed before it was written down. Frequency numbers are Amazon all-time from your CSVs.

Companions: `03-two-pointers-complete.md` (the shape this specialises), `04-hashing-complete.md` (what to do when the window *doesn't* apply), `09-stacks-monotonic-complete.md` (monotonic deque).

---

## Part 0 — The one precondition, and the three templates

### The precondition that decides everything

**Sliding window works only when the window predicate is monotone in the window.** Concretely: if `[l, r]` is invalid, then every window containing it is also invalid — so shrinking from the left is guaranteed to be the right move, and `l` never needs to go backwards.

That holds when:
- values are **non-negative** and you're bounding a sum (adding an element never helps you get *under* a cap), or
- you're counting distinct elements / replacements / zeros (adding an element never *reduces* the count).

**It fails the moment negatives appear in a sum problem.** `[2, -1, 2]` with target ≥ 3: the window `[0,1]` sums to 1 (invalid) but the window `[0,2]` sums to 3 (valid). Growing fixed it — so shrinking on invalidity is wrong.

**When the precondition fails, the answer is prefix sums + a hash map (LC 560) or prefix sums + a monotonic deque (LC 862), not a window.** Get this test right and you will never pick the wrong tool.

**Measured:** the plain two-pointer applied to LC 862 (which has negatives) is wrong on **387 of 2,500** random arrays. Minimal counterexample `[-3, 1]` with `k=1` → returns `-1`, truth `1`. LeetCode's own case `[84,-37,32,40,95]`, `k=167` → returns `5`, truth `3`.

### Template 1 — Variable window, **longest** valid

```python
l = 0
for r in range(n):
    add(a[r])
    while INVALID:          # while, not if
        remove(a[l]); l += 1
    best = max(best, r - l + 1)
```

The window is *always valid* at the bottom of the loop, so you score unconditionally.
Problems: 3, 424, 340, 904, 1004, 159, 1493.

### Template 2 — Variable window, **shortest** valid

```python
l = 0
for r in range(n):
    add(a[r])
    while VALID:            # score INSIDE the shrink loop
        best = min(best, r - l + 1)
        remove(a[l]); l += 1
```

Note the inversion: you score *while valid* and shrink to find the tightest one.
Problems: 209, 76, 1658.

### Template 3 — Fixed window of size k

```
cur = sum/count of a[0:k]
for i in range(k, n):
    cur += f(a[i]) - f(a[i-k])      # add the entering, remove the leaving
    best = better(best, cur)
```

No `while` at all. Cost per step is O(1).
Problems: 643, 567, 438, 1456, 239, 30, 2461.

### The atMost trick — "exactly K" from "at most K"

```
exactly(K) = atMost(K) - atMost(K-1)
```

**Why you need it:** "exactly K distinct" is *not* monotone (adding an element can push you from exactly-K to exactly-K+1, i.e. from valid to invalid *and* back), so no single window works. "At most K" **is** monotone. Two windows, subtract.
Problems: 992, 930, 1248, 1358.

---

## The decision procedure

1. **Contiguous subarray/substring?** If no — not a window.
2. **Fixed length k, or variable?** Fixed → Template 3, no `while`.
3. **Longest or shortest?** Longest → Template 1 (score outside). Shortest → Template 2 (score inside).
4. **Is the predicate monotone?** Negatives in a sum problem → **stop**, use prefix sums.
5. **Does it say "exactly"?** → `atMost(K) - atMost(K-1)`.
6. **Is it a max/min over the window rather than a sum/count?** → monotonic deque (239, 862).

---

# Part A — Template 1: longest valid

## LC 3 · Longest Substring Without Repeating Characters · Medium · 84.5% — highest-frequency medium in this file

**Brute force.** Every start, extend until a repeat. O(n²) time, O(min(n, Σ)) space.

```python
def lengthOfLongestSubstring_bf(s):
    best = 0
    for i in range(len(s)):
        seen = set()
        for j in range(i, len(s)):
            if s[j] in seen: break
            seen.add(s[j]); best = max(best, j - i + 1)
    return best
```

**Two optimal forms. Know the second.**

*Form A — shrink one step at a time* (the plain Template 1):

```python
def lengthOfLongestSubstring_setver(s):
    seen = set(); l = 0; best = 0
    for r, c in enumerate(s):
        while c in seen:
            seen.remove(s[l]); l += 1
        seen.add(c)
        best = max(best, r - l + 1)
    return best
```

*Form B — jump `l` directly*, using last-seen indices:

```python
def lengthOfLongestSubstring(s):
    last = {}                     # char -> last index seen
    l = 0; best = 0
    for r, c in enumerate(s):
        if c in last and last[c] >= l:
            l = last[c] + 1       # jump, never step back
        last[c] = r
        best = max(best, r - l + 1)
    return best
```

**Both are O(n)** — Form A because `l` advances at most n times overall, Form B because there's no inner loop at all. Form B is the one to write; Form A is the one to *explain*, because it makes the amortisation obvious.

**The trap in Form B, measured.** Dropping the `last[c] >= l` guard makes `l` jump *backwards* to a stale index. `"abba"`: at the final `a`, `last['a'] = 0`, so `l` resets to 1 even though the window already starts at 2 — answer **3**, truth **2**. Across 4,000 random strings over a 4-letter alphabet the unguarded version was **wrong 1,577 times (39%)**.

**Time O(n) · Space O(min(n, Σ)).** Verified against brute force on 4,000 random strings.

## LC 424 · Longest Repeating Character Replacement · Medium · 59.8%

Longest window where `(length − count of the most frequent char) ≤ k`.

```python
from collections import Counter

def characterReplacement(s, k):
    count = Counter(); l = 0; best = 0; maxf = 0
    for r, c in enumerate(s):
        count[c] += 1
        maxf = max(maxf, count[c])          # deliberately never decreased
        if (r - l + 1) - maxf > k:
            count[s[l]] -= 1; l += 1        # `if`, not `while`
        best = max(best, r - l + 1)
    return best
```

**The two things everyone asks about, and the honest answers:**

**Why `maxf` is never decreased.** It can become stale (larger than the true max in the current window). A stale `maxf` makes the invalidity test *weaker*, so the window can be one element too wide — but `best` only ever increases when the window grows, and the window only grows past its previous record when a genuinely larger `maxf` is found. So the recorded answer is never inflated. This is a real proof obligation, not a hand-wave; I verified it against an O(n²) brute force on **3,000 random strings over `{A,B,C}` with k in 0..4, 0 disagreements.**

**Why `if` and not `while`.** Because `maxf` never decreases, the window never needs to shrink by more than one per step — it shrinks at most as fast as it grows. The `while` form is also correct, just redundant. Writing `if` and being able to say why is the stronger answer.

**Time O(n) · Space O(Σ) = O(26).**

## LC 340 / 159 · Longest Substring with At Most K Distinct · Medium

The canonical "at most K distinct" engine. Memorise this one — 904 and 992 are built from it.

```python
from collections import defaultdict

def lengthOfLongestSubstringKDistinct(s, k):
    if k == 0: return 0
    count = defaultdict(int); l = 0; best = 0
    for r, c in enumerate(s):
        count[c] += 1
        while len(count) > k:
            count[s[l]] -= 1
            if count[s[l]] == 0: del count[s[l]]     # the deletion IS the algorithm
            l += 1
        best = max(best, r - l + 1)
    return best
```

**`del` on reaching zero is mandatory.** `len(count)` is the distinct-count; a key left at 0 inflates it and shrinks every window. This is the single most common bug in the whole family.

**`k == 0` guard:** without it, `while len(count) > 0` runs `l` off the end.

**Time O(n) · Space O(k).**

## LC 904 · Fruit Into Baskets · Medium · 63.6%

It is 340 with `k = 2`. **Say that out loud** — recognising the reduction is the whole point of the question.

```python
def totalFruit(fruits):
    return lengthOfLongestSubstringKDistinct(fruits, 2)
```

Verified: `[1,2,1]`→3, `[0,1,2,2]`→3, `[1,2,3,2,2]`→4.

## LC 1004 · Max Consecutive Ones III · Medium · 56.0%

Flip at most k zeros. Count zeros instead of distinct characters.

```python
def longestOnes(nums, k):
    l = 0; zeros = 0; best = 0
    for r, x in enumerate(nums):
        if x == 0: zeros += 1
        while zeros > k:
            if nums[l] == 0: zeros -= 1
            l += 1
        best = max(best, r - l + 1)
    return best
```

**The "never shrink" variant worth knowing.** Because you only care about the *maximum* length, you can replace the `while` with an `if` and let the window keep its best-ever size — it never contracts, and the final `len(nums) - l` is the answer. Shorter, but harder to justify on the spot. Write the `while` version; mention the other exists.

**Time O(n) · Space O(1).**

## LC 1838 · Frequency of the Most Frequent Element · Medium · 44.6%

The window is over a **sorted** array, and the invalid test is a *cost formula*.

```python
def maxFrequency(nums, k):
    nums.sort()
    l = 0; s = 0; best = 1
    for r, x in enumerate(nums):
        s += x
        while x * (r - l + 1) - s > k:     # cost to raise the whole window to nums[r]
            s -= nums[l]; l += 1
        best = max(best, r - l + 1)
    return best
```

**The observation.** Sort first: the cheapest way to make `w` elements equal is to raise them all to the **largest** in the group, so the target is always `nums[r]`. Cost = `nums[r] * width − windowSum`.

**Sorting is what creates the monotonicity** — without it the cost isn't monotone in the window and no window works.

**Time O(n log n)** (dominated by the sort) **· Space O(1).** Verified against brute force on 2,000 random arrays.

## LC 395 · Longest Substring with At Least K Repeating Characters · Medium · 31.3%

**This is the one that looks like a window and isn't.** "At least k of *every* character present" is not monotone — extending a window can add a new character with count 1, breaking validity, and extending further can fix it again.

**Divide and conquer on a character that cannot be in the answer:**

```python
from collections import Counter

def longestSubstring(s, k):
    if len(s) < k: return 0
    c = Counter(s)
    for ch, f in c.items():
        if f < k:
            return max(longestSubstring(part, k) for part in s.split(ch))
    return len(s)                      # every char already appears >= k times
```

**Why it's correct:** if character `ch` appears fewer than `k` times in the whole string, it cannot appear in any valid substring — so every valid substring lies entirely inside one of the pieces `s.split(ch)`.

**Time O(Σ · n)** in the worst case (each level removes at least one of the 26 characters, and each level costs O(n)); commonly quoted as O(n · 26). **Space O(Σ · n)** for the recursion and the split pieces.

**The window version exists** — run 26 separate windows, one for each fixed target number of distinct characters (1..26), which restores monotonicity. Mention it; write the divide and conquer. Verified against brute force on 2,000 random strings.

---

# Part B — Template 2: shortest valid

## LC 209 · Minimum Size Subarray Sum · Medium · 48.9%

```python
def minSubArrayLen(target, nums):
    l = 0; s = 0; best = float('inf')
    for r, x in enumerate(nums):
        s += x
        while s >= target:
            best = min(best, r - l + 1)     # score INSIDE
            s -= nums[l]; l += 1
    return 0 if best == float('inf') else best
```

**The precondition, stated:** `nums[i] ≥ 1` in the constraints. **That positivity is why this is a window at all.** LC 862 is the same question with negatives allowed, and it needs a completely different algorithm (Part D).

**Return 0, not −1,** when nothing qualifies — read the spec.

**Time O(n)** — `r` advances n times and `l` advances at most n times. **Space O(1).** Verified against brute force on 3,000 random arrays.

## LC 76 · Minimum Window Substring · Hard · 61.7%

The hardest thing here at Amazon frequency. The engine is a single integer.

**Brute force.** Every substring, check it covers `t`. O(n² · Σ) — hopeless at n = 10⁵.

```python
from collections import Counter

def minWindow(s, t):
    if not t or not s: return ""
    need = Counter(t)
    missing = len(t)                 # MULTIPLICITY, not distinct-character count
    l = 0; best = (float('inf'), 0, 0)
    for r, c in enumerate(s):
        if need[c] > 0: missing -= 1
        need[c] -= 1                 # goes negative for surplus characters
        while missing == 0:
            if r - l + 1 < best[0]: best = (r - l + 1, l, r)
            need[s[l]] += 1
            if need[s[l]] > 0: missing += 1
            l += 1
    return "" if best[0] == float('inf') else s[best[1]:best[2]+1]
```

**The three lines that carry all the difficulty:**

1. **`missing = len(t)`, not `len(need)`.** If `t = "AABC"` you need *two* A's. Initialising with the distinct count accepts a window with one A.
2. **`if need[c] > 0` before decrementing.** Surplus characters push the count negative; they must not decrement `missing`. The guard is what distinguishes "I needed this" from "I already had enough".
3. **`if need[s[l]] > 0` after incrementing on the way out.** Symmetric: removing a *surplus* character (whose count was ≤ 0 and becomes ≤ 0) doesn't break coverage; only removing one that takes the count back above 0 does.

**Why store `(len, l, r)` rather than slicing:** slicing inside the loop is O(window) each time, making the whole thing O(n²) in the worst case. Slice once at the end.

**Time O(|s| + |t|) · Space O(Σ).** Verified against an O(n³) `Counter`-subset brute force on **2,500 random (s, t) pairs** over `{a,b,c}` — 0 disagreements. LeetCode's own cases: `("ADOBECODEBANC","ABC")` → `"BANC"`, `("a","a")` → `"a"`, `("a","aa")` → `""`.

## LC 1658 · Minimum Operations to Reduce X to Zero · Medium

**The reframe is the entire problem.** You remove elements from the two *ends*; equivalently, you **keep a contiguous middle window**. Minimising the number removed = **maximising the length of a middle window whose sum is `total − x`.**

```python
def minOperations(nums, x):
    target = sum(nums) - x
    if target < 0: return -1
    if target == 0: return len(nums)      # remove everything
    l = 0; s = 0; best = -1
    for r, v in enumerate(nums):
        s += v
        while s > target and l <= r:
            s -= nums[l]; l += 1
        if s == target: best = max(best, r - l + 1)
    return -1 if best < 0 else len(nums) - best
```

**`target == 0` must be special-cased** — the empty window has sum 0 and length 0, but the loop only records non-empty windows, so it would return −1 on a valid input.

**Time O(n) · Space O(1).** This "invert the complement" move also solves LC 1423 below and shows up constantly; practise recognising it.

---

# Part C — Template 3: fixed window

## LC 643 · Maximum Average Subarray I · Easy · 42.5%

```python
def findMaxAverage(nums, k):
    cur = sum(nums[:k]); best = cur
    for i in range(k, len(nums)):
        cur += nums[i] - nums[i-k]
        best = max(best, cur)
    return best / k
```

**Track the sum, divide once at the end** — floating-point per step both slows it down and introduces drift.

## LC 1456 · Maximum Number of Vowels · Medium

```python
def maxVowels(s, k):
    V = set("aeiou")
    cur = sum(c in V for c in s[:k])
    best = cur
    for i in range(k, len(s)):
        cur += (s[i] in V) - (s[i-k] in V)
        best = max(best, cur)
    return best
```

`(bool) - (bool)` arithmetic is idiomatic Python and correct here — `True` is 1.

## LC 567 · Permutation in String · Medium · 48.1%

Fixed window of size `len(s1)`, compared against a target count vector.

```python
def checkInclusion(s1, s2):
    n, m = len(s1), len(s2)
    if n > m: return False
    need = [0]*26; win = [0]*26
    for c in s1: need[ord(c)-97] += 1
    for i, c in enumerate(s2):
        win[ord(c)-97] += 1
        if i >= n: win[ord(s2[i-n])-97] -= 1     # evict once the window is full
        if win == need: return True
    return False
```

**Why `[0]*26` and not `Counter`.** Two reasons, both worth saying: list `==` is a single O(26) = O(1) comparison, and unlike `Counter` there is no zero-key asymmetry to worry about. `Counter` would need `del`-on-zero maintenance.

**Time O(m · 26) = O(m) · Space O(1).** Verified against brute force on 2,000 random pairs.

**The O(m) refinement:** keep a `matches` counter of how many of the 26 buckets currently agree, updated in O(1) per step, and test `matches == 26`. Mention it; the `win == need` version already passes.

## LC 438 · Find All Anagrams in a String · Medium · 46.0%

567 that collects every hit rather than returning on the first.

```python
def findAnagrams(s, p):
    n, m = len(p), len(s)
    if n > m: return []
    need = [0]*26; win = [0]*26; out = []
    for c in p: need[ord(c)-97] += 1
    for i, c in enumerate(s):
        win[ord(c)-97] += 1
        if i >= n: win[ord(s[i-n])-97] -= 1
        if i >= n-1 and win == need: out.append(i-n+1)
    return out
```

**`i >= n-1` guards the comparison** (the window isn't full before that) and **`i - n + 1`** is the start index. Both are classic off-by-ones. `("abab","ab")` → `[0,1,2]`.

## LC 1423 · Maximum Points You Can Obtain from Cards · Medium · 40.8%

Same inversion as 1658: take `k` from the ends ⟺ **leave a contiguous window of size `n − k`; minimise its sum.**

```python
def maxScore(cardPoints, k):
    n = len(cardPoints)
    if k >= n: return sum(cardPoints)
    w = n - k
    cur = sum(cardPoints[:w]); best = cur
    for i in range(w, n):
        cur += cardPoints[i] - cardPoints[i-w]
        best = min(best, cur)
    return sum(cardPoints) - best
```

**`k >= n` must be handled first** — otherwise `w = 0` and `sum(cardPoints[:0]) = 0` gives a wrong (though not crashing) answer.

**Time O(n) · Space O(1).** Verified against the O(k) "take i from the front, k−i from the back" brute force on 3,000 random arrays.

## LC 30 · Substring with Concatenation of All Words · Hard · 38.2%

All words are the same length `wl` — that's the fact that makes a window possible. Run **`wl` independent word-aligned windows**, one per starting offset.

```python
from collections import Counter

def findSubstring(s, words):
    if not s or not words: return []
    wl = len(words[0]); n = len(words)
    need = Counter(words); out = []
    for off in range(wl):                 # wl independent tracks
        l = off; have = Counter(); cnt = 0
        for r in range(off, len(s) - wl + 1, wl):
            w = s[r:r+wl]
            if w in need:
                have[w] += 1; cnt += 1
                while have[w] > need[w]:          # too many of THIS word
                    have[s[l:l+wl]] -= 1; cnt -= 1; l += wl
                if cnt == n:
                    out.append(l)
                    have[s[l:l+wl]] -= 1; cnt -= 1; l += wl   # slide past
            else:
                have.clear(); cnt = 0; l = r + wl             # hard reset
    return sorted(out)
```

**Three distinct cases, and the code needs all three:** unknown word → hard reset; too many of a known word → shrink until fixed; full match → record and slide by one word.

**Time O(wl · (n/wl) · wl) = O(n · wl)** — each of the `wl` tracks visits n/wl positions and each slice costs O(wl). With `wl ≤ 30` this is fine. **Space O(total word length).**

**The naive O(n · m · wl)** version (try every start index, chop into m words) is what most people write; it also passes, but the offset trick is the answer they're looking for.

Verified against an exhaustive brute force on 1,200 random inputs plus all three LeetCode examples (`"barfoofoobarthefoobarman"` with `["bar","foo","the"]` → `[6,9,12]`).

---

# Part D — The two escapes from the window

## LC 239 · Sliding Window Maximum · Hard · 65.6% — monotonic deque

**The window is fixed, but the quantity is a max, and a max cannot be "removed" the way a sum can.** That's the whole difficulty.

**Brute force.** `max()` per window: O(n·k). At n = 10⁵, k = 10⁵ → 10¹⁰.
**Heap:** O(n log n) with lazy deletion. Correct, and a fine first answer.
**Optimal:** a deque of *indices* with decreasing values, O(n).

```python
from collections import deque

def maxSlidingWindow(nums, k):
    dq = deque()          # indices, values strictly decreasing
    out = []
    for i, x in enumerate(nums):
        while dq and nums[dq[-1]] <= x: dq.pop()      # x dominates them: they can never win
        dq.append(i)
        if dq[0] <= i - k: dq.popleft()               # expired out of the window
        if i >= k - 1: out.append(nums[dq[0]])
    return out
```

**The invariant:** the deque holds exactly the indices that could still be the max of some future window — those whose value is greater than everything after them and that haven't expired. The front is therefore always the current max.

**Why it's O(n):** each index is appended once and popped at most once. 2n operations total, not n·k.

**Store indices, not values.** You cannot detect expiry from a value.

**Order matters:** pop-from-back (domination) → append → pop-from-front (expiry) → record. Doing the expiry check before appending can pop the element you were about to add in the k=1 case.

**Time O(n) · Space O(k).** Verified against `max(a[i:i+k])` on 3,000 random arrays.

## LC 862 · Shortest Subarray with Sum at Least K · Hard · 29.1% — prefix + monotonic deque

**The problem that proves the precondition.** Same question as 209, but `nums[i]` can be negative, so the window shrink rule is invalid.

```python
from collections import deque

def shortestSubarray(nums, k):
    n = len(nums)
    pre = [0]*(n+1)
    for i, x in enumerate(nums): pre[i+1] = pre[i] + x
    dq = deque()                     # indices into pre, values INCREASING
    best = n + 1
    for j in range(n+1):
        while dq and pre[j] - pre[dq[0]] >= k:
            best = min(best, j - dq.popleft())      # this left end is used up
        while dq and pre[dq[-1]] >= pre[j]:
            dq.pop()                                # j is a strictly better left end
        dq.append(j)
    return -1 if best == n + 1 else best
```

**The two pops, and why each is safe:**
- **Front pop:** once `pre[j] - pre[dq[0]] >= k`, index `dq[0]` has found its *shortest* right end (any later `j` is further away). It can be discarded permanently.
- **Back pop:** if `pre[dq[-1]] >= pre[j]` with `dq[-1] < j`, then `j` is both a *later* start (shorter window) and a *smaller* prefix (bigger sum). It dominates. Discard.

**Time O(n) · Space O(n).**

**Measured, against a brute force on 2,500 random arrays with negatives:** the naive two-pointer is wrong **387 times**. Minimal counterexample `[-3, 1]`, `k=1` → `-1` instead of `1`. LeetCode's `[84,-37,32,40,95]`, `k=167` → `5` instead of `3`.

**The sentence to say:** *"With negatives the prefix sum isn't monotone, so shrinking the window can't be justified. I need prefix sums plus a monotonic deque."*

---

# Part E — The atMost trick

## LC 992 · Subarrays with K Different Integers · Hard · 46.0%

"Exactly K distinct" is not monotone. "At most K" is.

```python
from collections import defaultdict

def subarraysWithKDistinct(nums, k):
    def atMost(m):
        c = defaultdict(int); l = 0; ans = 0
        for r, x in enumerate(nums):
            c[x] += 1
            while len(c) > m:
                c[nums[l]] -= 1
                if c[nums[l]] == 0: del c[nums[l]]
                l += 1
            ans += r - l + 1          # every window ENDING at r
        return ans
    return atMost(k) - atMost(k - 1)
```

**`ans += r - l + 1` is the counting insight.** With `l` at the leftmost valid start, the valid windows ending at `r` are exactly `[l..r], [l+1..r], …, [r..r]` — that's `r - l + 1` of them, all counted in O(1).

**Time O(n) · Space O(n).** Verified against brute force on 2,000 random arrays.

## LC 930 · Binary Subarrays With Sum · Medium

Identical structure, sum instead of distinct count.

```python
def numSubarraysWithSum(nums, goal):
    def atMost(g):
        if g < 0: return 0            # required: atMost(goal-1) with goal=0
        l = 0; s = 0; ans = 0
        for r, x in enumerate(nums):
            s += x
            while s > g:
                s -= nums[l]; l += 1
            ans += r - l + 1
        return ans
    return atMost(goal) - atMost(goal - 1)
```

**`if g < 0: return 0` is not optional** — `goal = 0` calls `atMost(-1)`, and without the guard the `while s > -1` loop runs `l` past `r`. `[0,0,0,0,0]`, goal 0 → 15.

## LC 713 · Subarray Product Less Than K · Medium · 38.2%

Direct `atMost`, no subtraction — the problem already asks for "less than".

```python
def numSubarrayProductLessThanK(nums, k):
    if k <= 1: return 0               # all values >= 1, so no product is < 1
    prod = 1; l = 0; ans = 0
    for r, x in enumerate(nums):
        prod *= x
        while prod >= k:
            prod //= nums[l]; l += 1
        ans += r - l + 1
    return ans
```

**`k <= 1` guard is mandatory** — without it, `prod //= nums[l]` runs `l` past `r` and then indexes out of range.

**Division is safe here** because the constraints give `nums[i] >= 1` — no zeros, and integer division is exact since we're removing a factor we multiplied in. **If zeros were allowed, this whole approach collapses** and you'd use logs or a prefix-of-logs. Worth saying.

**Time O(n) · Space O(1).** Verified against brute force on 3,000 random arrays.

---

# The trap table

| # | Trap | Symptom | Fix |
|---|---|---|---|
| 1 | Window on a sum with negatives | 387/2,500 random arrays wrong | prefix sums (560) or prefix+deque (862) |
| 2 | 3 Form B: no `last[c] >= l` guard | 39% of random strings wrong; `"abba"`→3 | guard the jump |
| 3 | 340/992: not `del`-ing a zero count | `len(count)` inflated, windows too short | `if c[x]==0: del c[x]` |
| 4 | 76: `missing = len(need)` | accepts one A when `t="AAB"` | `missing = len(t)` |
| 5 | 76: decrementing `missing` unconditionally | surplus chars break the count | `if need[c] > 0` first |
| 6 | 76: slicing inside the loop | O(n²) | store `(len,l,r)`, slice once |
| 7 | Template 1 vs 2 scoring in the wrong place | off-by-one or plain wrong | longest → score outside; shortest → inside |
| 8 | 424: decreasing `maxf` | slower, and the proof no longer applies | leave it stale; explain why that's safe |
| 9 | 438/567: comparing before the window is full | spurious hits | `if i >= n-1` |
| 10 | 438: reporting `i` not `i-n+1` | every index shifted | start = `i - n + 1` |
| 11 | 930: no `if g < 0` guard | `l` runs past `r` on goal=0 | return 0 for negative g |
| 12 | 713: no `k <= 1` guard | IndexError | early return 0 |
| 13 | 1658: no `target == 0` case | returns −1 on a valid input | return `len(nums)` |
| 14 | 1423: no `k >= n` case | wrong answer at w=0 | return `sum(cardPoints)` |
| 15 | 239: storing values not indices | can't detect expiry | store indices |
| 16 | 239: expiry check before the append | breaks at k=1 | pop-back → append → pop-front |
| 17 | 340: no `k == 0` guard | `l` runs off the end | early return 0 |
| 18 | "exactly K" with one window | not monotone; no window exists | `atMost(K) - atMost(K-1)` |
| 19 | 395 attempted as a window | the predicate isn't monotone | divide and conquer on a rare char |
| 20 | `if` where `while` is needed to shrink | window stays invalid | `while` in Templates 1 and 2 |

---

# Complexity summary

| Problem | Brute | Optimal | Space | Template |
|---|---|---|---|---|
| 3 Longest Substring | O(n²) | O(n) | O(min(n,Σ)) | 1 |
| 424 Char Replacement | O(n²) | O(n) | O(26) | 1 |
| 340 / 159 K Distinct | O(n²) | O(n) | O(k) | 1 |
| 904 Fruit Into Baskets | O(n²) | O(n) | O(1) | 1 (k=2) |
| 1004 Max Consecutive Ones III | O(n²) | O(n) | O(1) | 1 |
| 1838 Frequency of Most Frequent | O(n²) | O(n log n) | O(1) | 1 + sort |
| 395 At Least K Repeating | O(n²·Σ) | O(Σ·n) | O(Σ·n) | **not a window** |
| 209 Min Size Subarray Sum | O(n²) | O(n) | O(1) | 2 |
| 76 Minimum Window Substring | O(n²Σ) | O(n) | O(Σ) | 2 |
| 1658 Reduce X to Zero | O(n²) | O(n) | O(1) | 2 + inversion |
| 643 Max Average | O(nk) | O(n) | O(1) | 3 |
| 1456 Max Vowels | O(nk) | O(n) | O(1) | 3 |
| 567 Permutation in String | O(nm) | O(n) | O(1) | 3 |
| 438 Find All Anagrams | O(nm) | O(n) | O(1) | 3 |
| 1423 Max Points from Cards | O(2^k) | O(n) | O(1) | 3 + inversion |
| 30 Concatenation of Words | O(n·m·wl) | O(n·wl) | O(Σ|w|) | 3 × wl tracks |
| 239 Sliding Window Maximum | O(nk) | O(n) | O(k) | monotonic deque |
| 862 Shortest Subarray ≥ K | O(n²) | O(n) | O(n) | prefix + deque |
| 992 K Different Integers | O(n²) | O(n) | O(n) | atMost |
| 930 Binary Subarrays With Sum | O(n²) | O(n) | O(1) | atMost |
| 713 Product Less Than K | O(n²) | O(n) | O(1) | atMost |

---

# Five sentences to have ready

1. **"Sliding window needs the predicate to be monotone — if `[l,r]` is invalid, every window containing it must be invalid. Negatives in a sum break that, and then it's prefix sums instead."**
2. **"It's O(n) because `l` and `r` each advance at most n times across the whole run — the inner `while` is amortised, not nested."**
3. **"Longest → score outside the shrink loop; shortest → score inside it."**
4. **"'Exactly K' isn't monotone, but 'at most K' is, so I compute `atMost(K) - atMost(K-1)`."**
5. **"A max can't be removed from a window the way a sum can, so I keep a deque of indices whose values could still win."**

---

# A note on method

Every code block was executed. 71 checks: LeetCode's own examples plus randomized differential testing against brute-force references — 4,000 random strings for LC 3, 3,000 for 424, 2,500 for 76 and 862, 2,000 for 992, 395 and 567, 1,200 for LC 30.

Three measurements that changed what I wrote:
- I asserted the plain two-pointer would fail LC 862 on `[2,-1,2]`. **It doesn't** — it returns the correct answer 3. I had to search exhaustively to find the true minimal counterexample, `[-3,1]` with `k=1`. Repeating folklore counterexamples without running them is how wrong notes get written.
- The unguarded LC 3 jump is wrong on **39%** of random 4-letter strings, not on some rare edge case.
- The `maxf`-never-decreases argument in LC 424 is genuinely subtle; 3,000 randomized comparisons against an O(n²) reference is what makes it safe to write down rather than a hopeful assertion.

The verification script is `v_win.py`.
