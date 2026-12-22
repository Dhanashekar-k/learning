# Hashing, Counting & Prefix Sums — Complete Reference

**Revision notes. Amazon SDE I (L4).** Every code block was executed before it was written down. Frequency numbers are Amazon all-time from your CSVs.

This is the highest-yield topic in the whole set: **552 problems in your CSVs carry a Hash Table / Counting / Prefix Sum tag**, and Two Sum sits at frequency 100.0 — the reference point for every other number.

Companions: `03-two-pointers-complete.md`, `07-sliding-window-complete.md`, `11-heaps-intervals-complete.md`.

---

## Part 0 — The five things a hash map is for

Do not think "hash map" as a data structure. Think of it as five distinct *techniques*. Naming which one you're using is half the interview.

### 1. Complement lookup — "have I already seen the thing that completes this?"

```
for each x:
    if (need(x)) in seen: answer
    seen.add(x)
```

**The order matters absolutely: check, then insert.** Inserting first lets an element pair with itself.
Problems: 1, 219, 1, 454, 1010, 560.

### 2. Canonical key — "map different-looking things to the same bucket"

```
key = canonical_form(item)
groups[key].append(item)
```

The whole design decision is the key function. Sorted string, 26-length count tuple, `(row//3, col//3)`, a normalised path.
Problems: 49, 249, 36, 205, 290.

### 3. Frequency counting

`Counter`, or `[0]*26` when the alphabet is fixed. **`[0]*26` is ~3× faster and comparable with `==` in one shot** — that's why the sliding-window anagram problems use it.
Problems: 242, 387, 347, 383, 819, 621, 767.

### 4. Prefix sums — turn "sum of a range" into "difference of two numbers"

```
pre[0] = 0;  pre[i+1] = pre[i] + a[i]
sum(a[l:r]) == pre[r] - pre[l]
```

Combined with a hash map of *seen prefix values*, this converts a whole family of O(n²) subarray problems into O(n).
**The seed `{0: 1}` (or `{0: -1}` for indices) is mandatory** — it represents the empty prefix, which is what lets a subarray starting at index 0 be counted.
Problems: 560, 523, 974, 303, 304, 1590, 930.

### 5. Index-as-hash — using the array itself as the table

When values are constrained to `[1, n]`, the array *is* a hash table with a perfect hash function `v → v-1`. Gives O(1) space.
Problems: 41, 448, 442, 268, 287.

---

## Two facts about Python that decide your code

**`Counter` equality compares all keys.** `Counter("ab") == Counter("ba")` is `True`; `Counter({'a':0})` `!=` `Counter()`. That zero-count asymmetry is the reason `Counter` subtraction (`need - have`) drops non-positive counts — useful, and a trap if you expected a symmetric difference.

**`defaultdict(int)[k]` inserts `k` on read.** `if seen[x]:` silently grows the dict. Use `if x in seen:` when you only mean to test. This matters for memory on 10⁵-scale inputs and for any `len(d)` you rely on.

---

# Part A — Complement lookup

## LC 1 · Two Sum · Easy · 100.0% — the frequency reference point

**Brute force.** Every pair, O(n²) time / O(1) space. At n = 10⁴ that's 10⁸ — borderline, and the point is that it's replaceable.

**Optimal.**

```python
def twoSum(nums, target):
    seen = {}                          # value -> index
    for i, x in enumerate(nums):
        if target - x in seen: return [seen[target - x], i]
        seen[x] = i
    return []
```

**Time O(n) · Space O(n).**

**The one bug worth measuring.** Insert-before-check:

```python
def twoSum_bug(nums, target):
    seen = {}
    for i, x in enumerate(nums):
        seen[x] = i                                       # BUG: insert first
        if target - x in seen: return [seen[target-x], i]
    return []
```

Measured: `twoSum([3,2,4], 6)` returns **`[0, 0]`** — index 0 paired with itself, because `3 + 3 = 6` and `3` is now in the map. The correct answer is `[1,2]`. **Check before insert.**

**Why not sort + two pointers?** Sorting destroys the indices, and the problem asks for indices. You'd need to sort `(value, index)` pairs — O(n log n) and more code for a worse result. Say this; it's the discriminating observation.

**Follow-ups to have ready:** duplicates are fine (later index overwrites earlier, and we return at the first hit). Guaranteed exactly one solution, so no dedup logic needed. Two Sum II (sorted, O(1) space) → `03-two-pointers-complete.md`.

## LC 217 · Contains Duplicate · Easy · 57.5%

```python
def containsDuplicate(nums): return len(set(nums)) < len(nums)
```

O(n)/O(n). The early-exit version (`seen = set(); for x: if x in seen: return True`) is the same complexity but returns sooner and uses less memory on the positive case — worth saying.

## LC 1010 · Pairs of Songs With Total Durations Divisible by 60 · Medium

The complement-lookup pattern with a **modular** complement. This is the shape Amazon likes because the naive answer is O(n²).

```python
def numPairsDivisibleBy60(time):
    c = [0]*60; ans = 0
    for t in time:
        ans += c[-t % 60]          # the residue that completes this one
        c[t % 60] += 1
    return ans
```

**`-t % 60` in Python is already in `[0, 59]`** — `-30 % 60 == 30`, `-0 % 60 == 0`. In Java you'd need `(60 - t % 60) % 60`. The double-`%` is there to handle `t % 60 == 0` pairing with itself.

**Time O(n) · Space O(1)** (fixed 60 buckets). Verified against O(n²) brute force on 2,000 random arrays.

---

# Part B — Canonical keys

## LC 49 · Group Anagrams · Medium · 80.6%

**Brute force.** Compare every string to every group representative: O(n² · k).

**Key choice — two options, and you should discuss both:**

| Key | Build cost | Total | When better |
|---|---|---|---|
| `"".join(sorted(s))` | O(k log k) | O(n · k log k) | shorter code; fine when k is small |
| 26-length count tuple | O(k) | O(n · k) | **strictly better asymptotically**; the one to write |

```python
from collections import defaultdict

def groupAnagrams(strs):
    g = defaultdict(list)
    for s in strs:
        key = [0]*26
        for c in s: key[ord(c)-97] += 1
        g[tuple(key)].append(s)
    return list(g.values())
```

**Time O(n·k) · Space O(n·k).** `tuple(...)` is required — a list is unhashable.

**Traps:** `[""]` → `[[""]]` (the all-zero key is legitimate). Output order is unspecified; don't sort unless asked.

## LC 242 · Valid Anagram · Easy · 64.3%

```python
from collections import Counter
def isAnagram(s, t): return len(s) == len(t) and Counter(s) == Counter(t)
```

**The length guard is not redundant** — it's an O(1) early exit that avoids building two counters on obviously-different inputs.

**Follow-up: Unicode.** Say "`Counter` works on any hashable, so this already handles Unicode; the `[0]*26` array version does not." That is the answer they're fishing for.

## LC 36 · Valid Sudoku · Medium · 58.1%

Three canonical keys at once. The only piece of real thinking is the **box index**.

```python
def isValidSudoku(board):
    rows = [set() for _ in range(9)]
    cols = [set() for _ in range(9)]
    box  = [set() for _ in range(9)]
    for r in range(9):
        for c in range(9):
            v = board[r][c]
            if v == '.': continue
            b = (r // 3) * 3 + c // 3
            if v in rows[r] or v in cols[c] or v in box[b]: return False
            rows[r].add(v); cols[c].add(v); box[b].add(v)
    return True
```

**`(r//3)*3 + c//3`** — verified: `(0,0)→0, (0,8)→2, (3,1)→3, (4,4)→4, (8,8)→8`. Derive it in the interview rather than recalling it: `r//3` is the box row (0–2), `c//3` the box column, so the flat index is `row*3 + col`.

**Time O(81) = O(1) · Space O(1).** Do not say "O(n²)" — the board is fixed size.

**`[set() for _ in range(9)]`, never `[set()]*9`** — the latter creates nine references to one set. That's a real bug, not a style point.

---

# Part C — Counting

## LC 387 · First Unique Character in a String · Easy · 55.2%

```python
def firstUniqChar(s):
    c = Counter(s)
    for i, ch in enumerate(s):
        if c[ch] == 1: return i
    return -1
```

Two passes, O(n)/O(1) (26 keys). **One pass does not work** — you cannot know a character is unique until you've seen the whole string.

## LC 169 · Majority Element · Easy · 69.6% — Boyer–Moore

**Three solutions, increasing quality.**
1. `Counter(nums).most_common(1)` — O(n) time, O(n) space.
2. `sorted(nums)[n//2]` — O(n log n) time, O(1) space. Correct *only* because a strict majority must occupy the middle index.
3. Boyer–Moore vote — **O(n) time, O(1) space.**

```python
def majorityElement(nums):
    cand = None; count = 0
    for x in nums:
        if count == 0: cand = x
        count += 1 if x == cand else -1
    return cand
```

**Why it works.** Pair each non-candidate off against one candidate; they annihilate. A strict majority (> n/2) has more elements than everything else combined, so at least one survives.

**The honest caveat, measured.** Without the majority guarantee it returns garbage: `majorityElement([1,2,3])` returns **3**. If the guarantee is removed, add a second pass to verify `nums.count(cand) > n//2`. **Say this unprompted** — the interviewer is often waiting for it, and LC 229 (Majority Element II) is the follow-up.

Verified: 3,000 random arrays with a planted majority, 0 failures.

## LC 347 · Top K Frequent Elements · Medium · 71.7%

**Three tiers. Give all three.**

| Approach | Time | Space |
|---|---|---|
| sort by count | O(n log n) | O(n) |
| size-k min-heap | **O(n log k)** | O(n) |
| **bucket by frequency** | **O(n)** | O(n) |

The heap version is in `11-heaps-intervals-complete.md`. The bucket version is the optimal, and it belongs here because it's a counting trick:

```python
def topKFrequent(nums, k):
    c = Counter(nums)
    buckets = [[] for _ in range(len(nums) + 1)]     # index = frequency
    for v, f in c.items(): buckets[f].append(v)
    out = []
    for f in range(len(nums), 0, -1):
        for v in buckets[f]:
            out.append(v)
            if len(out) == k: return out
    return out
```

**The key observation: a frequency can never exceed `n`, so frequencies are dense small integers and can be array indices.** That is what buys O(n) — no comparison sort needed.

**Time O(n) · Space O(n).** Verified on 2,000 random arrays against the true frequency multiset.

**Interview line:** "the heap is O(n log k), which is better than sorting when k is small; but frequencies are bounded by n, so bucketing gets it to O(n) with no heap at all."

## LC 819 · Most Common Word · Easy — Amazon-specific classic

Appears disproportionately in Amazon loops because it's really a *parsing* question.

```python
import re
from collections import Counter

def mostCommonWord(paragraph, banned):
    ban = set(banned)
    words = re.findall(r"[a-z]+", paragraph.lower())
    c = Counter(w for w in words if w not in ban)
    return c.most_common(1)[0][0]
```

**What they're checking:** that you lowercase *before* matching, that you treat every non-letter as a separator (not just spaces — `"ball,"` must become `"ball"`), and that `banned` becomes a **set**, not a list (list membership is O(n) per lookup).

Without `re`: `"".join(c if c.isalpha() else " " for c in paragraph.lower()).split()`. Have that version ready in case regex is disallowed.

**Time O(n + m) · Space O(n).**

## LC 1152 · Analyze User Website Visit Pattern · Medium · 62.6% — Amazon's own problem

Very high Amazon frequency, near-zero frequency elsewhere. It is fiddly rather than hard, and the fiddliness is the test.

```python
import itertools
from collections import defaultdict, Counter

def mostVisitedPattern(username, timestamp, website):
    rows = sorted(zip(timestamp, username, website))       # sort by TIME first
    by_user = defaultdict(list)
    for _, u, w in rows: by_user[u].append(w)
    count = Counter()
    for u, seq in by_user.items():
        count.update(set(itertools.combinations(seq, 3)))   # set: one vote per user
    top = max(count.values())
    return list(min(k for k, v in count.items() if v == top))
```

**The four things that go wrong:**
1. **Not sorting by timestamp.** The input is not given in time order. Sort `(time, user, site)` first.
2. **Not wrapping `combinations` in `set(...)`.** A user who visits `a,b,a,b` produces the pattern `(a,b,a)` twice; the score counts **users**, not occurrences. This is the bug that fails the hidden tests.
3. **Tie-break.** Ties go to the **lexicographically smallest** 3-tuple — `min(...)`, not `max(...)` or `most_common`.
4. Patterns are ordered triples drawn in visit order — `combinations`, not `permutations` and not sets.

**Measured, and it corrected my own first draft:** LeetCode's Example 2 (`["ua","ua","ua","ub","ub","ub"]`, sites `a,b,c,a,b,a`) has answer **`["a","b","a"]`**, not `["a","b","c"]`. Both patterns score 1; `("a","b","a") < ("a","b","c")` lexicographically. I wrote the wrong expectation by hand and the test caught it.

**Time O(U · L³)** where L is the longest per-user sequence (≤ 50 in the constraints, so ~2×10⁴ triples worst case) **· Space O(U · L³).**

---

# Part D — Prefix sums

The single most reusable idea in this file. Three variants, in order of how often they appear.

## LC 560 · Subarray Sum Equals K · Medium · 72.9%

**Brute force.** All `O(n²)` subarrays with a running sum. n = 2×10⁴ → 4×10⁸, too slow.

```python
def subarraySum_bf(nums, k):
    n = len(nums); c = 0
    for i in range(n):
        s = 0
        for j in range(i, n):
            s += nums[j]
            if s == k: c += 1
    return c
```

**The observation.** `sum(a[i:j]) == pre[j] - pre[i]`. So `sum == k` ⟺ `pre[i] == pre[j] - k`. Walking `j` forward, the question becomes "how many earlier prefixes equal `pre[j] - k`?" — one hash-map lookup.

```python
from collections import defaultdict

def subarraySum(nums, k):
    seen = defaultdict(int); seen[0] = 1      # the empty prefix
    s = 0; count = 0
    for x in nums:
        s += x
        count += seen[s - k]      # every earlier prefix that closes a window of sum k
        seen[s] += 1
    return count
```

**Time O(n) · Space O(n).**

**The `seen[0] = 1` seed, measured.** Without it, a subarray that starts at index 0 is never counted. `subarraySum([1,1,1], 2)` returns **1** instead of 2, and across 3,000 random arrays the unseeded version was **wrong on 934** of them (~31%). This is the highest-value single line in the whole prefix-sum family.

**Why this cannot become a sliding window.** The array may contain negatives, so the prefix sum is not monotonic and shrinking the window doesn't monotonically reduce the sum. **"Sliding window needs monotonicity; prefix + hash map does not."** That sentence separates 560 from 209.

**Order matters:** `count += seen[s-k]` must come *before* `seen[s] += 1`, or `k == 0` counts every position's empty subarray. Verified against brute force on 3,000 random arrays including negatives.

## LC 974 · Subarray Sums Divisible by K · Medium

Same machine, prefixes taken **mod k**.

```python
def subarraysDivByK(nums, k):
    seen = defaultdict(int); seen[0] = 1
    s = 0; c = 0
    for x in nums:
        s = (s + x) % k
        c += seen[s]; seen[s] += 1
    return c
```

**Why `seen[s]` and not `seen[s-k]`:** a window is divisible by k exactly when its two endpoints have the **same** residue.

**Measured Python fact:** `(-3) % 5 == 2` — Python's modulo already returns a non-negative result for a positive divisor. C, C++, Java and Go return `-3`, which is why every non-Python solution writes `((s % k) + k) % k`. Mention it if you're asked to port the code.

**Time O(n) · Space O(min(n, k)).** Verified against brute force on 2,000 random arrays with negatives.

## LC 523 · Continuous Subarray Sum · Medium

Same residue idea, but the answer is a boolean with a **length ≥ 2** requirement — so you store *indices*, not counts, and you keep the **earliest**.

```python
def checkSubarraySum(nums, k):
    first = {0: -1}                    # empty prefix "ends" at index -1
    s = 0
    for i, x in enumerate(nums):
        s = (s + x) % k
        if s in first:
            if i - first[s] >= 2: return True
        else:
            first[s] = i               # keep the EARLIEST index only
    return False
```

**Two traps, both fatal:**
- **Overwriting `first[s]`** on every occurrence. You want the earliest index to maximise the gap; overwriting shrinks every window to length 1 and returns `False` on valid inputs.
- **The `{0: -1}` seed.** Without it, `[0,0]` with `k=1` (window starting at index 0) is missed. Index `-1` is exactly right: a window `[0..i]` has length `i - (-1) = i+1`.

Verified against brute force on 3,000 random arrays. Edge cases: `[0,0], k=1` → `True`; `[1,0], k=2` → `False` (sum 1 is not divisible).

## LC 303 / 304 · Range Sum Query — Immutable / 2D

The pure form of the idea, and the setup for 2D prefix sums.

```python
class NumArray:
    def __init__(self, nums):
        self.pre = [0]*(len(nums)+1)
        for i, x in enumerate(nums): self.pre[i+1] = self.pre[i] + x
    def sumRange(self, l, r): return self.pre[r+1] - self.pre[l]
```

**The `+1` offset is what makes `l = 0` work without a special case.** Never build `pre` the same length as `nums`.

**2D — inclusion–exclusion:**

```python
class NumMatrix:
    def __init__(self, m):
        R, C = len(m), len(m[0])
        self.p = [[0]*(C+1) for _ in range(R+1)]
        for i in range(R):
            for j in range(C):
                self.p[i+1][j+1] = m[i][j] + self.p[i][j+1] + self.p[i+1][j] - self.p[i][j]
    def sumRegion(self, r1, c1, r2, c2):
        p = self.p
        return p[r2+1][c2+1] - p[r1][c2+1] - p[r2+1][c1] + p[r1][c1]
```

**Both the build and the query subtract the doubly-counted corner.** Draw the four rectangles; do not memorise the signs. Build O(R·C), query **O(1)**, space O(R·C). Verified against all three LeetCode 304 examples.

## LC 238 · Product of Array Except Self · Medium · 67.5%

Prefix/suffix without a hash map, and **division is banned**.

```python
def productExceptSelf(nums):
    n = len(nums); out = [1]*n
    pre = 1
    for i in range(n):
        out[i] = pre; pre *= nums[i]        # out[i] = product of everything LEFT of i
    suf = 1
    for i in range(n-1, -1, -1):
        out[i] *= suf; suf *= nums[i]       # multiply in everything RIGHT of i
    return out
```

**Time O(n) · Space O(1) extra** (the output array doesn't count, per the problem's own note).

**Why division is banned and what you'd say:** `total // nums[i]` breaks on a zero. With exactly one zero, every other position is 0 and the zero position gets the product of the rest; with two or more zeros everything is 0. Explaining that case analysis and *then* giving the prefix/suffix version is the strong answer.

Verified against an O(n²) brute force on 2,000 random arrays including zeros and negatives. `[-1,1,0,-3,3]` → `[0,0,9,0,0]`.

---

# Part E — Index-as-hash (O(1) space)

## LC 41 · First Missing Positive · Hard · 61.4%

The constraint that makes it hard: **O(n) time and O(1) space.** That rules out a set and rules out sorting.

**The observation.** The answer is in `[1, n+1]` — with `n` slots you cannot miss more. So only values in `[1, n]` matter, and value `v` belongs at index `v-1`. **Cyclic sort** puts each in place.

```python
def firstMissingPositive(nums):
    n = len(nums)
    for i in range(n):
        while 1 <= nums[i] <= n and nums[nums[i] - 1] != nums[i]:
            j = nums[i] - 1
            nums[i], nums[j] = nums[j], nums[i]
    for i in range(n):
        if nums[i] != i + 1: return i + 1
    return n + 1
```

**The swap condition is the entire problem.** Write `nums[nums[i]-1] != nums[i]` ("the target slot doesn't already hold this value"), **not** `nums[i] != i+1` ("this slot is wrong").

**Measured:** the `nums[i] != i+1` version **infinite-loops on `[1,1]`** — it swaps position 1 with position 0 forever, because the target already holds a 1 and no progress is made. I killed it with a 2-second alarm to confirm.

**Why the while loop is still O(n) total:** every completed swap places at least one value in its final slot, and a value in its final slot is never moved again. At most n swaps across the whole run.

**Time O(n) · Space O(1).** Verified against brute force on 3,000 random arrays including negatives and out-of-range values. `[1,2,0]`→3, `[3,4,-1,1]`→2, `[7,8,9,11,12]`→1, `[1]`→2.

## LC 268 · Missing Number · Easy · 54.4%

Three one-liners, all O(n)/O(1):

```python
def missingNumber(nums):
    n = len(nums)
    return n*(n+1)//2 - sum(nums)          # Gauss

def missingNumber_xor(nums):
    x = len(nums)
    for i, v in enumerate(nums): x ^= i ^ v
    return x                               # XOR: every present value cancels
```

**Say the XOR one.** The Gauss sum can overflow a 32-bit int (n = 10⁵ → 5×10⁹); XOR never overflows and never loses precision. That distinction is exactly what the question is probing. Both verified on 2,000 random inputs.

## LC 73 · Set Matrix Zeroes · Medium · 55.5%

**Three tiers.** O(mn) space (a copy) → O(m+n) space (two marker sets) → **O(1) space (use row 0 and column 0 as the markers)**.

```python
def setZeroes(matrix):
    R, C = len(matrix), len(matrix[0])
    first_col = any(matrix[r][0] == 0 for r in range(R))    # column 0 needs its own flag
    for r in range(R):
        for c in range(1, C):
            if matrix[r][c] == 0:
                matrix[r][0] = 0; matrix[0][c] = 0
    for r in range(R-1, -1, -1):            # bottom-up: row 0 is still a live marker
        for c in range(C-1, 0, -1):
            if matrix[r][0] == 0 or matrix[0][c] == 0:
                matrix[r][c] = 0
        if first_col: matrix[r][0] = 0
```

**Two things that look arbitrary and are not:**
- **`first_col` exists because `matrix[0][0]` is overloaded** — it is the marker for row 0 *and* for column 0. One extra boolean disambiguates. (Symmetrically you could flag the first row instead; pick one.)
- **The write-back goes bottom-up and right-to-left** so that row 0 and column 0, which are still being read as markers, are the last things overwritten.

**Time O(R·C) · Space O(1).** Verified against a straightforward two-set brute force on 2,000 random matrices up to 4×4.

---

# Part F — Set-based scanning

## LC 128 · Longest Consecutive Sequence · Medium · 70.7%

Required: **O(n)**, so sorting (O(n log n)) is explicitly excluded.

```python
def longestConsecutive(nums):
    s = set(nums); best = 0
    for x in s:
        if x - 1 in s: continue          # only start counting from a run's HEAD
        y = x
        while y + 1 in s: y += 1
        best = max(best, y - x + 1)
    return best
```

**Why this is O(n) despite the nested loop.** The inner `while` only runs for `x` values that are run heads, and each element is visited by exactly one head's walk. Total inner steps ≤ n.

**The `if x - 1 in s: continue` guard is the algorithm**, not an optimisation. Measured, on a single run `0..N-1`:

| n | guarded | unguarded | ratio |
|---|---|---|---|
| 2,000 | 0.38 ms | 145 ms | 385× |
| 4,000 | 0.57 ms | 574 ms | 1,002× |
| 8,000 | 1.61 ms | 2,086 ms | 1,294× |

The ratio grows linearly with n — that is the signature of O(n) vs O(n²). At the problem's n = 10⁵ the unguarded version is roughly 5 minutes.

**Time O(n) · Space O(n).** Verified against a sort-based brute force on 3,000 random arrays. `[1,1,1]` → 1 (the set dedups for free); `[]` → 0.

## LC 13 / 12 · Roman ↔ Integer · Easy · 61.2%

```python
def romanToInt(s):
    V = {'I':1,'V':5,'X':10,'L':50,'C':100,'D':500,'M':1000}
    tot = 0
    for i, c in enumerate(s):
        if i + 1 < len(s) and V[c] < V[s[i+1]]: tot -= V[c]
        else: tot += V[c]
    return tot
```

**The whole insight: a smaller numeral before a larger one is subtracted.** No special-casing of the six subtractive pairs needed.

```python
def intToRoman(num):
    P = [(1000,"M"),(900,"CM"),(500,"D"),(400,"CD"),(100,"C"),(90,"XC"),
         (50,"L"),(40,"XL"),(10,"X"),(9,"IX"),(5,"V"),(4,"IV"),(1,"I")]
    out = []
    for v, sym in P:
        q, num = divmod(num, v)
        out.append(sym * q)
    return "".join(out)
```

**Putting the subtractive forms in the table** turns the whole thing into plain greedy — no conditionals. **Verified: `romanToInt(intToRoman(v)) == v` for every `v` in 1..3999.**

---

# The trap table

| # | Trap | Symptom | Fix |
|---|---|---|---|
| 1 | Two Sum: insert before check | `[3,2,4],6` → `[0,0]` | check `target-x in seen` **first** |
| 2 | 560: missing `seen[0] = 1` | wrong on ~31% of random inputs | seed the empty prefix |
| 3 | 560: incrementing `seen[s]` before the lookup | `k=0` over-counts | count first, then insert |
| 4 | 523: overwriting `first[s]` | misses long windows | keep the **earliest** index |
| 5 | 523: missing `{0: -1}` | misses windows starting at 0 | seed with index −1 |
| 6 | 303: `pre` the same length as `nums` | special case at `l=0` | length `n+1`, `pre[0]=0` |
| 7 | 49: list as the dict key | `TypeError: unhashable` | `tuple(counts)` |
| 8 | 36: `[set()]*9` | nine aliases of one set | `[set() for _ in range(9)]` |
| 9 | 41: swap guard `nums[i] != i+1` | **infinite loop on `[1,1]`** | `nums[nums[i]-1] != nums[i]` |
| 10 | 128: no run-head guard | 1,294× slower at n=8,000 | `if x-1 in s: continue` |
| 11 | 169: no majority guarantee | silently returns garbage | second pass to verify |
| 12 | 73: forgetting `first_col` | `matrix[0][0]` is overloaded | one extra boolean |
| 13 | 73: writing back top-down | destroys the markers | iterate bottom-up, right-to-left |
| 14 | 268: Gauss sum in Java/C++ | 32-bit overflow at n=10⁵ | use XOR |
| 15 | 1152: `combinations` without `set()` | counts patterns, not users | `set(combinations(seq,3))` |
| 16 | 1152: not sorting by timestamp | wrong sequences entirely | `sorted(zip(t,u,w))` |
| 17 | 1152: tie-break with `max` | wrong on Example 2 | lexicographic `min` |
| 18 | 819: `banned` left as a list | O(n·m) | `set(banned)` |
| 19 | `defaultdict` read inserts the key | `len(d)` drifts, memory grows | `if x in d` to test |
| 20 | 974 ported to Java | negative residues | `((s % k) + k) % k` |

---

# Complexity summary

| Problem | Brute | Optimal | Space | Technique |
|---|---|---|---|---|
| 1 Two Sum | O(n²) | O(n) | O(n) | complement |
| 1010 Pairs Divisible by 60 | O(n²) | O(n) | O(1) | modular complement |
| 49 Group Anagrams | O(n²k) | O(nk) | O(nk) | canonical key |
| 242 Valid Anagram | O(k log k) | O(k) | O(1) | counting |
| 36 Valid Sudoku | — | O(1) | O(1) | 3 canonical keys |
| 387 First Unique Char | O(n²) | O(n) | O(1) | counting |
| 169 Majority Element | O(n log n) | O(n) | O(1) | Boyer–Moore |
| 347 Top K Frequent | O(n log n) | **O(n)** | O(n) | frequency buckets |
| 819 Most Common Word | — | O(n+m) | O(n) | counting + parsing |
| 1152 Website Pattern | — | O(U·L³) | O(U·L³) | counting triples |
| 560 Subarray Sum = K | O(n²) | O(n) | O(n) | prefix + map |
| 974 Divisible by K | O(n²) | O(n) | O(min(n,k)) | prefix mod |
| 523 Continuous Subarray | O(n²) | O(n) | O(min(n,k)) | prefix mod + index |
| 303 / 304 Range Sum | O(n) / query | **O(1)** / query | O(n) / O(RC) | prefix / 2D prefix |
| 238 Product Except Self | O(n²) | O(n) | O(1) | prefix + suffix |
| 41 First Missing Positive | O(n log n) | O(n) | **O(1)** | index-as-hash |
| 268 Missing Number | O(n log n) | O(n) | O(1) | XOR |
| 73 Set Matrix Zeroes | O(RC) sp. | O(RC) | **O(1)** | markers in row/col 0 |
| 128 Longest Consecutive | O(n log n) | O(n) | O(n) | set + run heads |
| 13 / 12 Roman | — | O(n) | O(1) | table lookup |

---

# Five sentences to have ready

1. **"Prefix sums turn 'sum of a range' into 'difference of two numbers', and a hash map of seen prefixes turns the O(n²) subarray scan into O(n)."**
2. **"The `{0: 1}` seed is the empty prefix — without it, every subarray that starts at index 0 is invisible."** Measured: 31% of random inputs wrong.
3. **"Sliding window needs monotonicity. With negative numbers there is none, so it has to be prefix + hash map."** (560 vs 209.)
4. **"Frequencies are bounded by n, so they can be array indices — that's what turns Top-K from O(n log n) into O(n)."**
5. **"When the values are constrained to `[1, n]`, the array is already a perfect hash table — that's how you get O(1) space."** (41, 268, 448, 287.)

---

# A note on method

Every code block here was executed. 71 checks: LeetCode's own examples plus randomized differential testing against brute-force references (3,000 random arrays for 128, 560 and 41; 2,000 for 238, 974 and 73; a full round-trip of `romanToInt(intToRoman(v))` for all 3,999 valid Roman numerals).

Three things in my first draft were wrong and only execution found them:
- I expected LC 1152's Example 2 to be `["a","b","c"]`. It is **`["a","b","a"]`** — both patterns score 1 and the tie-break is lexicographic. My hand-written expectation was simply wrong.
- I described the `nums[i] != i+1` variant of First Missing Positive as "wrong". It is worse than wrong: it **does not terminate** on `[1,1]`.
- I guessed the 128 no-guard penalty would be a constant factor. It is 385× at n=2,000 and 1,294× at n=8,000 — the ratio grows with n, which is the actual proof that the guard changes the complexity class rather than the constant.

The verification script is `v_hash.py`.
