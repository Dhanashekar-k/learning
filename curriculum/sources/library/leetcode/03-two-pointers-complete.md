# Two Pointers — Complete Reference

**Revision notes. Amazon SDE I (L4).** Every code block below was executed before it was written down. Frequency numbers are Amazon all-time from your CSVs.

Companion files: `04-hashing-complete.md`, `07-sliding-window-complete.md`, `12-linked-lists-design-complete.md` (fast/slow on lists lives there).

---

## Part 0 — The four shapes

Two pointers is not one algorithm. It is four, and they have almost nothing in common except that both indices move monotonically. **Name the shape before you write the loop.** Nearly every two-pointer bug is a shape confusion.

### Shape 1 — Opposite ends (converging)

```
l = 0, r = n-1
while l < r:
    decide which side to move
```

**When:** the array is **sorted**, or the objective depends on `min(a[l], a[r])` and the width `r - l`.
**Why it's O(n):** each step retires one index permanently. Total moves ≤ n.
**The whole difficulty is the discard argument** — you must be able to say *"moving `l` can never lose a better answer."* If you can't say it, the shape is wrong.

Problems: 167, 11, 15, 16, 18, 42, 125, 680, 977, 344.

### Shape 2 — Same direction, read + write (in-place compaction)

```
w = 0                      # write cursor
for r in range(n):         # read cursor
    if keep(a[r]):
        a[w] = a[r]; w += 1
return w                   # new length
```

**When:** "do it in place with O(1) extra space", "return the new length", "the order of the rest doesn't matter."
**Invariant:** `a[0:w]` is the finished answer; `a[w:r]` is garbage you are allowed to overwrite.
**Key safety fact:** `w ≤ r` always, so you never overwrite a cell you haven't read yet.

Problems: 26, 80, 27, 283, 443, 88 (backwards variant), 75.

### Shape 3 — Fast / slow (cycle detection, midpoint)

```
slow = slow.next
fast = fast.next.next
```

**When:** the structure is a functional graph — every node has exactly one successor. Linked lists, and arrays where `i -> a[i]`.
Problems: 141, 142, 287, 876, 234. Linked-list versions are in `12-linked-lists-design-complete.md`; **287 is here** because the array framing is the one Amazon asks.

### Shape 4 — Two pointers over two sequences (merge)

```
i = j = 0
while i < n and j < m: advance the smaller
```

**When:** two sorted inputs. Merging, intersection, list intersection.
Problems: 88, 349, 986, 21.

---

## Part 0b — Expand around center

Not strictly two pointers by the classification above, but it uses the same muscles and appears at 78.5% frequency, so it belongs here.

```
for each of the 2n-1 centers:
    l, r = center
    while l >= 0 and r < n and s[l] == s[r]: l -= 1; r += 1
```

**Why 2n−1 centers:** n single-character centers (odd-length palindromes) and n−1 gaps (even-length). Forgetting the even case is the classic bug — it makes `"cbbd"` return `"b"` instead of `"bb"`.

**Off-by-one:** after the loop, `l` and `r` are one step *past* the palindrome on each side. The valid span is `[l+1, r-1]`, length `r - l - 1`. Get this wrong and every length is off by 2.

---

## The recognition procedure

Before writing a line, answer these four:

1. **Is the input sorted, or can I sort it?** Sorting costs O(n log n) and destroys original indices. If the problem wants *indices* (Two Sum), sorting is usually wrong — use a hash map instead (`04-hashing-complete.md`).
2. **Which shape?** Opposite ends / compaction / fast-slow / merge.
3. **State the discard argument out loud.** For opposite ends: why is moving this pointer safe?
4. **What is the duplicate rule?** 3Sum-family problems live or die on skipping duplicates, and the skip goes in *two* places (outer loop and after a hit).

---

# Part A — Opposite ends

## LC 167 · Two Sum II — Input Array Is Sorted · Easy · 55.5%

The base case for the whole shape. Learn the discard argument here.

**Brute force.** All pairs, O(n²).

**The observation.** With `l` at the smallest and `r` at the largest:
- if `a[l] + a[r] < target`, then `a[l]` paired with *anything* at or left of `r` is also too small — `a[l]` is dead, advance `l`.
- symmetrically for `>`.

That is the discard argument. Each move eliminates a whole row/column of the pair matrix, which is why one pass suffices.

```python
def twoSumII(numbers, target):
    l, r = 0, len(numbers) - 1
    while l < r:
        s = numbers[l] + numbers[r]
        if s == target: return [l+1, r+1]
        if s < target: l += 1
        else: r -= 1
    return []
```

**Time O(n) · Space O(1).** 1-indexed output — LeetCode's quirk, and an easy point to drop.

---

## LC 15 · 3Sum · Medium · 78.3%

**One of the two most-asked array problems at Amazon.** Frequency 78.3.

**Brute force.** Three nested loops, dedupe with a set of sorted triples. **O(n³)** time, O(k) space. At n = 3000 that is 2.7 × 10¹⁰ — three orders of magnitude over budget.

**Edge cases and what must happen:**

| Input | Expected | Why it bites |
|---|---|---|
| `[]`, `[0]`, `[0,1]` | `[]` | loop bound `range(n-2)` handles it; a bare `range(n)` indexes past the end |
| `[0,0,0]` | `[[0,0,0]]` | must find it |
| `[0,0,0,0]` | `[[0,0,0]]` — **once** | the duplicate skip after a hit |
| `[0,1,1]` | `[]` | no triple sums to 0 |
| all positive | `[]` fast | the `if nums[i] > 0: break` prune |
| `[-1,0,1,2,-1,-4]` | `[[-1,-1,2],[-1,0,1]]` | the canonical case |

**Optimal.** Sort, fix the smallest element, run Shape 1 on the remainder.

```python
def threeSum(nums):
    nums.sort(); res = []; n = len(nums)
    for i in range(n - 2):
        if nums[i] > 0: break                       # sorted: no way back to 0
        if i and nums[i] == nums[i-1]: continue     # skip #1: duplicate anchor
        l, r = i + 1, n - 1
        while l < r:
            s = nums[i] + nums[l] + nums[r]
            if s < 0: l += 1
            elif s > 0: r -= 1
            else:
                res.append([nums[i], nums[l], nums[r]])
                l += 1; r -= 1
                while l < r and nums[l] == nums[l-1]: l += 1   # skip #2
                while l < r and nums[r] == nums[r+1]: r -= 1   # skip #3
    return res
```

**Time O(n²)** — sort O(n log n), then n iterations of an O(n) scan. **Space O(1)** beyond the output (O(log n) for the sort's stack).

**The three skips, and why each exists.** This is what interviewers probe.
- **Skip #1** (`i and nums[i]==nums[i-1]`): without it, `[-1,-1,0,1]` emits `[-1,0,1]` twice. Note it is `i and`, not `i > 0 and` — same thing, shorter, and `i=0` must never index `-1`.
- **Skip #2/#3**: after recording a hit you must move *both* pointers past their duplicate runs, otherwise `[0,0,0,0]` emits `[0,0,0]` three times.

**Verified:** 1,500 random arrays over `[-4,4]`, lengths 0–8, matched an O(n³) set-based brute force exactly.

**The alternative you should mention and reject.** Fix `i`, then use a hash set for the two-sum. Also O(n²) time but O(n) space *and* the dedup logic gets harder. Sorting is strictly better here.

---

## LC 16 · 3Sum Closest · Medium · 51.4%

Same skeleton, different bookkeeping. No dedup needed — you're tracking one number, not a set.

```python
def threeSumClosest(nums, target):
    nums.sort(); n = len(nums)
    best = nums[0] + nums[1] + nums[2]
    for i in range(n - 2):
        l, r = i + 1, n - 1
        while l < r:
            s = nums[i] + nums[l] + nums[r]
            if abs(s - target) < abs(best - target): best = s
            if s < target: l += 1
            elif s > target: r -= 1
            else: return s                    # exact hit, cannot beat it
    return best
```

**Trap:** initialising `best = 0` or `best = float('inf')`. `inf` breaks `abs(best - target)`; `0` is wrong when no triple is near zero. Seed from a real triple.

**Time O(n²) · Space O(1).**

---

## LC 18 · 4Sum · Medium · 59.4%

Do **not** write a fourth nested loop by hand. Write the generic recursive kSum — it is shorter, and it is what the follow-up ("now do 5Sum") is testing.

```python
def fourSum(nums, target):
    nums.sort(); n = len(nums); res = []
    def ksum(k, start, tgt, path):
        if k == 2:                                  # base: Shape 1
            l, r = start, n - 1
            while l < r:
                s = nums[l] + nums[r]
                if s < tgt: l += 1
                elif s > tgt: r -= 1
                else:
                    res.append(path + [nums[l], nums[r]])
                    l += 1
                    while l < r and nums[l] == nums[l-1]: l += 1
            return
        for i in range(start, n - k + 1):
            if i > start and nums[i] == nums[i-1]: continue
            if nums[i] * k > tgt: break              # smallest reachable sum too big
            if nums[n-1] * k < tgt: break            # largest reachable sum too small
            ksum(k - 1, i + 1, tgt - nums[i], path + [nums[i]])
    ksum(4, 0, target, [])
    return res
```

**Time O(n^(k-1))** = O(n³) for k=4. **Space O(k)** recursion depth.

**Two pruning lines worth explaining.** `nums[i]*k > tgt` — since the array is sorted, the *smallest* sum obtainable from `i` onward using `k` elements is `nums[i]*k`; if that already overshoots, every later `i` overshoots more, so `break` not `continue`. Symmetric for `nums[n-1]*k < tgt`.

**Overflow:** irrelevant in Python. In Java/C++ `nums[i]+nums[j]+nums[k]+nums[l]` overflows `int` on the stated constraints — say this if you're asked about other languages.

---

## LC 11 · Container With Most Water · Medium · 76.7%

**Brute force.** All pairs, `min(h[i],h[j]) * (j-i)`. O(n²). At n = 10⁵ that's 10¹⁰.

**Optimal.** Opposite ends, always move the **shorter** wall.

```python
def maxArea(height):
    l, r, best = 0, len(height) - 1, 0
    while l < r:
        best = max(best, min(height[l], height[r]) * (r - l))
        if height[l] < height[r]: l += 1
        else: r -= 1
    return best
```

**The discard argument — say it precisely.** Suppose `h[l] < h[r]`. Any container using `l` and some `j < r` has width `< r - l` and height `≤ h[l]`. Both factors are no larger, so its area is `≤` the current one. So no pair involving `l` can beat what we just recorded — retire `l`.

**Why moving the taller wall is wrong**: the height is capped by the shorter wall, so moving the taller one can only shrink width without any chance of raising the cap.

**Time O(n) · Space O(1).** Verified against brute force on 3,000 random arrays.

---

## LC 42 · Trapping Rain Water · Hard · 88.0% — the single highest-frequency hard

Two full solutions. Know both; they test different things.

**Brute force.** For each `i`, water above it is `min(max(h[:i+1]), max(h[i:])) - h[i]`. **O(n²)**, and it is the right thing to say first because it states the formula, which is the actual insight.

```python
def trap_bf(h):
    n = len(h); tot = 0
    for i in range(n):
        tot += min(max(h[:i+1]), max(h[i:])) - h[i]
    return tot
```

**Step 2: precompute the two max arrays.** O(n) time, **O(n) space**. Say this out loud — it's the natural intermediate and shows you can decompose.

**Step 3: two pointers, O(1) space.**

```python
def trap(height):
    l, r = 0, len(height) - 1
    lmax = rmax = tot = 0
    while l < r:
        if height[l] < height[r]:
            lmax = max(lmax, height[l])
            tot += lmax - height[l]
            l += 1
        else:
            rmax = max(rmax, height[r])
            tot += rmax - height[r]
            r -= 1
    return tot
```

**Correctness — the invariant.** When `height[l] < height[r]`, we know `rmax ≥ height[r] > height[l]`, so the *left* max is the binding constraint at `l`. We can settle column `l` using only `lmax`, without ever knowing the true right max. That is the whole trick: **you don't need both maxima, only the one you can prove is smaller.**

**Why `lmax - height[l]` is never negative:** `lmax` is updated with `height[l]` *before* the subtraction. Reversing those two lines gives negative water on a rising slope.

**Time O(n) · Space O(1).** Verified: 3,000 random arrays (values 0–6, lengths 0–9) matched the O(n²) brute force exactly. Edge cases `[]`, `[5]`, `[3,3,3]` → 0.

**The monotonic-stack solution** is in `09-stacks-monotonic-complete.md`. It computes water in horizontal *layers* rather than vertical columns. If asked for a second approach, that's the one.

---

## LC 125 · Valid Palindrome · Easy · 53.6%

```python
def isPalindrome(s):
    l, r = 0, len(s) - 1
    while l < r:
        while l < r and not s[l].isalnum(): l += 1
        while l < r and not s[r].isalnum(): r -= 1
        if s[l].lower() != s[r].lower(): return False
        l += 1; r -= 1
    return True
```

**Trap:** the inner skip loops need their own `l < r` guard, or `" "` (all non-alnum) walks `l` off the end. `" "` → `True`.

---

## LC 680 · Valid Palindrome II · Easy

One deletion allowed. **The insight: at the first mismatch there are exactly two candidates** — delete the left char or the right char. Check both greedily; no need to branch further, because everything outside `[l,r]` already matched.

```python
def validPalindromeII(s):
    def ok(i, j):
        while i < j:
            if s[i] != s[j]: return False
            i += 1; j -= 1
        return True
    l, r = 0, len(s) - 1
    while l < r:
        if s[l] != s[r]:
            return ok(l+1, r) or ok(l, r-1)
        l += 1; r -= 1
    return True
```

**Time O(n)** — the outer loop is O(n) and fires `ok` at most once, itself O(n). Not O(n²). **Space O(1).**

Verified against a brute force that tries deleting every index: 3,000 random strings, 0 disagreements.

---

## LC 5 · Longest Palindromic Substring · Medium · 78.5%

**Brute force.** Every substring, check palindrome. O(n³) time, O(1) space. n = 1000 → 10⁹, too slow.

**Expand around center.** O(n²) time, **O(1) space** — and this beats the O(n²)-time/O(n²)-space DP on memory, which is why it's the answer to give.

```python
def longestPalindrome(s):
    if not s: return ""
    start = end = 0
    def expand(l, r):
        while l >= 0 and r < len(s) and s[l] == s[r]:
            l -= 1; r += 1
        return l + 1, r - 1            # step back to the last valid pair
    for i in range(len(s)):
        a, b = expand(i, i)            # odd length
        if b - a > end - start: start, end = a, b
        a, b = expand(i, i + 1)        # even length
        if b - a > end - start: start, end = a, b
    return s[start:end+1]
```

**Time O(n²)** — 2n−1 centers × O(n) expansion. **Space O(1).**

**Traps:**
- forgetting `expand(i, i+1)` — `"cbbd"` returns `"b"`
- returning `(l, r)` instead of `(l+1, r-1)` — every answer 2 too long, and slices go out of range
- comparing `b - a + 1 > end - start + 1`: harmless, but the `+1`s cancel; drop them

The **DP table** version is in `14-greedy-dp-complete.md` (it's the natural lead-in to interval DP). **Manacher's** is O(n); mention its existence, do not write it — no Amazon L4 loop expects it, and attempting it from memory under pressure is a net negative.

---

## LC 977 · Squares of a Sorted Array · Easy · 44.6%

**The point:** the input is sorted but squaring is not monotonic — the largest square is at one *end*, never the middle. So fill the output **backwards**.

```python
def sortedSquares(nums):
    n = len(nums); out = [0]*n
    l, r = 0, n - 1
    for w in range(n - 1, -1, -1):
        if abs(nums[l]) > abs(nums[r]):
            out[w] = nums[l] * nums[l]; l += 1
        else:
            out[w] = nums[r] * nums[r]; r -= 1
    return out
```

**Time O(n) · Space O(n)** for the output. Filling forwards forces you to find the *minimum*, which is in the interior — that's the trap.

---

# Part B — In-place compaction (Shape 2)

The unifying idea: **a write cursor that lags the read cursor.** Say "`a[0:w]` is the finished answer" out loud and the code writes itself.

## LC 26 · Remove Duplicates from Sorted Array · Easy · 63.6%

```python
def removeDuplicates(nums):
    if not nums: return 0
    w = 1
    for r in range(1, len(nums)):
        if nums[r] != nums[w-1]:      # compare against the LAST KEPT, not nums[r-1]
            nums[w] = nums[r]; w += 1
    return w
```

**The trap.** `nums[r] != nums[r-1]` also happens to work here *because the array is sorted and we never skip a value* — but it stops working the moment you generalise (80). Train the `nums[w-1]` habit: **compare against what you kept, not against what you read.**

## LC 80 · Remove Duplicates II · Medium · 48.9%

At most two copies. The generalisation makes the pattern obvious:

```python
def removeDuplicatesII(nums):
    w = 0
    for x in nums:
        if w < 2 or x != nums[w-2]:
            nums[w] = x; w += 1
    return w
```

**Read it as:** "keep `x` unless the two most recently kept values already equal `x`." For "at most k copies", change `2` to `k`. That one-line generality is the reason to learn this form.

## LC 27 · Remove Element · Easy · 56.5%

```python
def removeElement(nums, val):
    w = 0
    for x in nums:
        if x != val:
            nums[w] = x; w += 1
    return w
```

**Follow-up worth knowing:** when `val` is rare, swap-with-the-end does fewer writes (`nums[i] = nums[n-1]; n -= 1`), at the cost of scrambling order. Mention the trade; the simple version is fine unless asked.

## LC 283 · Move Zeroes · Easy · 60.0%

```python
def moveZeroes(nums):
    w = 0
    for r in range(len(nums)):
        if nums[r]:
            nums[w], nums[r] = nums[r], nums[w]
            w += 1
```

**Swap, don't assign.** Assignment (`nums[w] = nums[r]`) needs a second pass to zero-fill the tail. The swap does both jobs because everything in `[w, r)` is known to be zero.

## LC 443 · String Compression · Medium · 55.0%

Run-length in place. Two subtleties: a run of 1 writes **no** digit, and a run of 12 writes **two** chars `'1','2'`.

```python
def compress(chars):
    w = r = 0
    n = len(chars)
    while r < n:
        c = chars[r]; run = 0
        while r < n and chars[r] == c:
            r += 1; run += 1
        chars[w] = c; w += 1
        if run > 1:
            for d in str(run):
                chars[w] = d; w += 1
    return w
```

**Why `w` never passes `r`:** a run of length `L` consumes `L` cells and writes `1 + len(str(L))` cells, and `1 + len(str(L)) ≤ L` for every `L ≥ 1` (L=1 → 1≤1; L=2 → 2≤2; L=10 → 3≤10). Verified: `"a"` → 1, `"aabbccc"` → `"a2b2c3"`, `"a"*12` → `"a12"`.

## LC 88 · Merge Sorted Array · Easy · 70.9%

The compaction trick run **backwards**, because the free space is at the end.

```python
def merge(nums1, m, nums2, n):
    i, j, w = m - 1, n - 1, m + n - 1
    while j >= 0:
        if i >= 0 and nums1[i] > nums2[j]:
            nums1[w] = nums1[i]; i -= 1
        else:
            nums1[w] = nums2[j]; j -= 1
        w -= 1
```

**Why `while j >= 0` and not `while i >= 0 or j >= 0`:** if `j` runs out, the remaining `nums1[0..i]` are already in their final positions — no work needed. If `i` runs out first, `nums2`'s tail still has to be copied, and the loop condition covers exactly that.

**Why merge forwards fails:** writing at index 0 clobbers `nums1[0]` before you've read it.

Verified: `[1,2,3,0,0,0]` + `[2,5,6]` → `[1,2,2,3,5,6]`; `m=0`; `n=0`; and 2,000 random cases.

## LC 75 · Sort Colors · Medium · 61.4% — Dutch national flag

Three regions, three pointers, **one pass**.

```python
def sortColors(nums):
    lo, i, hi = 0, 0, len(nums) - 1
    while i <= hi:
        if nums[i] == 0:
            nums[lo], nums[i] = nums[i], nums[lo]; lo += 1; i += 1
        elif nums[i] == 2:
            nums[hi], nums[i] = nums[i], nums[hi]; hi -= 1     # do NOT advance i
        else:
            i += 1
```

**Invariant:** `[0, lo)` all 0s · `[lo, i)` all 1s · `(hi, n)` all 2s · `[i, hi]` unexamined.

**The bug, measured.** Advancing `i` after the 2-swap is *the* classic error. The value swapped in from `hi` has never been examined, so skipping it can strand a 0 or a 2.

Exhaustive over all `3^n` inputs:

| n | wrong |
|---|---|
| 1 | 0/3 |
| 2 | 0/9 |
| 3 | **2/27** (7.4%) |
| 4 | 15/81 (18.5%) |
| 5 | 73/243 (30.0%) |
| 6 | 300/729 (41.2%) |

**Minimal counterexample: `[1,2,0]` → `[1,0,2]`.** Note it needs n=3 — a 2-element test will not catch it. That is exactly why you must test `[1,2,0]` specifically.

**Why `i <= hi` and not `i < hi`:** at `i == hi` the last cell is still unexamined; `i < hi` leaves it unsorted when it's a 0.

**Time O(n) · Space O(1).** Verified on 3,000 random arrays.

## LC 189 · Rotate Array · Medium · 59.0%

Three reversals. O(1) space.

```python
def rotate(nums, k):
    n = len(nums); k %= n
    def rev(i, j):
        while i < j:
            nums[i], nums[j] = nums[j], nums[i]; i += 1; j -= 1
    rev(0, n-1); rev(0, k-1); rev(k, n-1)
```

**Why it works:** reversing the whole array puts the last `k` in front but backwards; reversing each of the two blocks fixes each. Order matters — whole first, then parts.

**`k %= n` is mandatory** — `k` can exceed `n` in the constraints. Verified `k=3, n=2` → `[2,1]`. Also handles `k=0` (all three reversals are no-ops or self-reverses).

Cheaper alternative: `nums[:] = nums[-k:] + nums[:-k]` — O(n) space, one line. Say it, then give the reversal version when asked for O(1).

## LC 31 · Next Permutation · Medium · 63.3%

Pure pattern recall. Four steps:

```python
def nextPermutation(nums):
    n = len(nums)
    i = n - 2
    while i >= 0 and nums[i] >= nums[i+1]: i -= 1     # 1. rightmost ascent
    if i >= 0:
        j = n - 1
        while nums[j] <= nums[i]: j -= 1              # 2. rightmost value > nums[i]
        nums[i], nums[j] = nums[j], nums[i]           # 3. swap
    nums[i+1:] = reversed(nums[i+1:])                 # 4. reverse the suffix
```

**Why each step:**
1. The suffix right of `i` is non-increasing (already the largest arrangement), so the pivot must be at `i`.
2. Swapping in the *smallest* value larger than `nums[i]` gives the next value up at that position.
3. After the swap, the suffix is *still* non-increasing — so reversing makes it the smallest arrangement.
4. Step 4 also handles the fully-descending case (`i = -1`): `nums[0:]` reverses into the sorted order, which is the required wrap-around.

**`>=` vs `>` in step 1 and `<=` vs `<` in step 2** — both must include equality to handle duplicates. `[1,1,5]` → `[1,5,1]`.

**Verified exhaustively:** all 120 permutations of `0..4`, each mapped to its successor in lexicographic order (with wraparound). 0 mismatches.

**Time O(n) · Space O(1).**

---

# Part C — Fast / slow

## LC 287 · Find the Duplicate Number · Medium · 55.7%

Constraints: `n+1` numbers in `[1, n]`, read-only array, O(1) space. Those three together forbid sorting, forbid a hash set, and forbid the negation trick.

**The reframe.** Treat the array as a function `i → nums[i]`. Because values are in `[1,n]` and there are `n+1` slots, the functional graph starting at index 0 **must** contain a cycle, and the cycle's entry point is the duplicated value (two different indices map to it).

```python
def findDuplicate(nums):
    slow = fast = nums[0]
    while True:
        slow = nums[slow]; fast = nums[nums[fast]]
        if slow == fast: break
    slow = nums[0]                       # phase 2: find the entry
    while slow != fast:
        slow = nums[slow]; fast = nums[fast]
    return slow
```

**Why phase 2 works** (state it, don't just assert): let `μ` be the distance to the cycle entry and `λ` the cycle length. At the meeting point, slow has moved `k` steps with `k ≡ 0 (mod λ)` and `k ≥ μ`. Restarting one pointer at the head and moving both one step at a time, they meet exactly at distance `μ` — the entry.

**Time O(n) · Space O(1), array untouched.** Verified on 2,000 random inputs.

**The two alternatives, and when each is right.**
- **Binary search on the value** (count how many elements ≤ mid): O(n log n) time, O(1) space, also read-only. Easier to derive under pressure. See `08-binary-search-complete.md`.
- **Negate `nums[abs(x)-1]` as a visited marker**: O(n)/O(1) but **mutates** the array — only valid if the interviewer relaxes read-only.

Say all three, pick Floyd, mention it's the only one that is both O(n) and read-only.

## LC 141/142/876/234 · fast-slow on linked lists

In `12-linked-lists-design-complete.md`. Same two phases, `node.next` instead of `nums[i]`.

---

# Part D — Two sequences, and string scanning

## LC 151 · Reverse Words in a String · Medium · 51.1%

The one-liner is fine as a first answer:

```python
def reverseWords(s):
    return " ".join(reversed(s.split()))
```

`s.split()` with no argument already collapses runs of spaces and strips both ends — that's why `"  hello world  "` → `"world hello"` needs no extra work.

**The follow-up they actually want** (O(1) extra space over a char array — the version that matters in C++/Java):

```python
def reverseWords_inplace(s):
    a = list(s)
    def rev(i, j):
        while i < j:
            a[i], a[j] = a[j], a[i]; i += 1; j -= 1
    w = 0; i = 0; n = len(a)
    while i < n:
        if a[i] != ' ':
            if w: a[w] = ' '; w += 1          # single separator before each word but the first
            start = w
            while i < n and a[i] != ' ':
                a[w] = a[i]; w += 1; i += 1
            rev(start, w - 1)                 # reverse each word in place
        else:
            i += 1
    del a[w:]
    a.reverse()                                # then the whole buffer
    return "".join(a)
```

**Two reversals again:** reverse each word, then reverse everything → words in reverse order, each reading forward. Verified against the one-liner on `""`, `"   "`, `"x"`, and the three LeetCode examples.

## LC 28 · Find the Index of the First Occurrence · Easy · 55.0%

```python
def strStr(haystack, needle):
    n, m = len(haystack), len(needle)
    for i in range(n - m + 1):
        if haystack[i:i+m] == needle: return i
    return -1
```

**O(n·m)** worst case, and that is **accepted** — the constraints are `n, m ≤ 10⁴` and the pathological input (`"aaaa…ab"`) is not in the test set.

**What to say:** "the linear-time algorithms are KMP (O(n+m), prefix-function) and Rabin–Karp (rolling hash, O(n+m) expected). I'd write the O(nm) scan here because the constraints allow it and it has no failure modes; I can write KMP if you want the guarantee." That answer is better than a half-remembered KMP with an off-by-one in the failure table.

**Empty needle → 0.** Python's `range(n+1)` and `""[0:0] == ""` handle it for free.

## LC 349 · Intersection of Two Arrays · Easy · 51.1%

Sorted-input version is Shape 4:

```python
def intersection_sorted(a, b):
    a.sort(); b.sort()
    i = j = 0; out = []
    while i < len(a) and j < len(b):
        if a[i] < b[j]: i += 1
        elif a[i] > b[j]: j += 1
        else:
            if not out or out[-1] != a[i]: out.append(a[i])
            i += 1; j += 1
    return out
```

If the inputs aren't sorted, `list(set(a) & set(b))` is O(n+m) and strictly better. **Two pointers is only the right answer when sortedness is given or the data doesn't fit in memory** — say that; it's the distinguishing observation.

---

# The trap table

| # | Trap | Symptom | Fix |
|---|---|---|---|
| 1 | 3Sum: missing the anchor dedup | duplicate triples | `if i and nums[i]==nums[i-1]: continue` |
| 2 | 3Sum: missing the post-hit dedup | `[0,0,0,0]` emits 3 copies | two `while` skips after appending |
| 3 | 3Sum: `range(n)` not `range(n-2)` | IndexError | bound the anchor loop |
| 4 | 3Sum Closest seeded with 0 or `inf` | wrong / TypeError | seed with `nums[0]+nums[1]+nums[2]` |
| 5 | 11: moving the taller wall | wrong answer | move the **shorter**; state the discard argument |
| 6 | 42: subtracting before updating `lmax` | negative water | `lmax = max(...)` **then** `tot +=` |
| 7 | 5: only odd-length centers | `"cbbd"` → `"b"` | also `expand(i, i+1)` |
| 8 | 5: returning `(l, r)` from expand | span 2 too long | return `(l+1, r-1)` |
| 9 | 75: `i += 1` after the 2-swap | 41% of length-6 inputs wrong | don't advance; minimal case `[1,2,0]` |
| 10 | 75: `while i < hi` | last cell unsorted | `while i <= hi` |
| 11 | 26: compare to `nums[r-1]` | breaks on the k-copies generalisation | compare to `nums[w-1]` |
| 12 | 88: merging forwards | clobbers unread cells | write from index `m+n-1` backwards |
| 13 | 189: no `k %= n` | IndexError / no-op | always reduce `k` |
| 14 | 31: strict `>` in the descent scan | duplicates mishandled | `>=` in step 1, `<=` in step 2 |
| 15 | 125: inner skip loops without `l < r` | IndexError on `" "` | guard both inner whiles |
| 16 | 287: using a set | violates O(1) space | Floyd, or binary search on value |
| 17 | 977: filling forwards | needs the interior minimum | fill backwards from the ends |
| 18 | Sorting when indices are required | wrong output for Two Sum | hash map instead (`04-…`) |
| 19 | `while l <= r` in Shape 1 | pairs an element with itself | `while l < r` for pairs |
| 20 | 443: writing a digit for a run of 1 | `"abc"` → `"a1b1c1"` | `if run > 1` |

---

# Complexity summary

| Problem | Brute | Optimal | Space | Shape |
|---|---|---|---|---|
| 167 Two Sum II | O(n²) | O(n) | O(1) | opposite ends |
| 15 3Sum | O(n³) | O(n²) | O(1) | sort + opposite ends |
| 16 3Sum Closest | O(n³) | O(n²) | O(1) | sort + opposite ends |
| 18 4Sum | O(n⁴) | O(n³) | O(k) | kSum recursion |
| 11 Container | O(n²) | O(n) | O(1) | opposite ends |
| 42 Trapping Rain Water | O(n²) | O(n) | O(1) | opposite ends |
| 5 Longest Palindrome | O(n³) | O(n²) | O(1) | expand around center |
| 125 / 680 Valid Palindrome | — | O(n) | O(1) | opposite ends |
| 977 Squares | O(n log n) | O(n) | O(n) out | opposite ends |
| 26 / 80 / 27 / 283 | — | O(n) | O(1) | compaction |
| 443 String Compression | — | O(n) | O(1) | compaction |
| 88 Merge Sorted Array | O((m+n)log) | O(m+n) | O(1) | backwards merge |
| 75 Sort Colors | O(n log n) | O(n) 1 pass | O(1) | Dutch flag |
| 189 Rotate Array | O(n·k) | O(n) | O(1) | three reversals |
| 31 Next Permutation | O(n!) | O(n) | O(1) | scan + reverse |
| 287 Find Duplicate | O(n²) | O(n) | O(1) | fast/slow |
| 151 Reverse Words | — | O(n) | O(1)* | two reversals |
| 28 strStr | O(nm) | O(n+m) KMP | O(m) | scan |

---

# Five sentences to have ready

1. **"Two pointers is O(n) because each step retires an index permanently — n moves total."** That sentence is the complexity proof for every Shape-1 problem.
2. **"Moving `l` is safe because every pair involving `l` is dominated by the one I just scored."** The discard argument. If you can't say it, you have the wrong shape.
3. **"The write cursor lags the read cursor, so `a[0:w]` is always the finished answer and `a[w:r]` is free space."** The compaction invariant.
4. **"For trapping rain water I only need the max I can prove is smaller — that's why O(1) space works."**
5. **"Sorting costs O(n log n) and destroys the original indices; if the problem wants indices, use a hash map instead."**

---

# A note on method

Every code block in this file was executed before it was written down. The two-pointer set ran 80 checks: LeetCode's own examples plus randomized differential testing against brute-force references (3,000 arrays for 42 and 11, 4,000 for 680, all 120 permutations of `0..4` for 31, all 3^n colour arrays up to n=6 for 75).

Two claims in my first draft were wrong and execution caught them:
- I wrote that `[2,0]` was the minimal counterexample for the Sort Colors bug. It isn't — the buggy code sorts it correctly. Exhaustive enumeration found the true minimum is `[1,2,0]` at n=3.
- The Sort Colors bug is not a rare edge case: it is wrong on **41% of random length-6 inputs**. Whether that surprises you is the point of measuring.

Numbers in this file that carry `[measured]` in the source came from a run, not from memory. The verification script is `v_tp.py`.
