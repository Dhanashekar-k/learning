# Binary Search — Complete Reference

**Revision notes. Amazon SDE I (L4).** Every code block was executed before it was written down. Frequency numbers are Amazon all-time from your CSVs.

Binary search is the topic where **most people's bugs are in the loop skeleton, not the idea.** So this file starts with three skeletons, and you should be able to write all three cold. Everything after that is a choice of predicate.

---

## Part 0 — Three skeletons, and when each applies

### Skeleton A — exact match, `while lo <= hi`

```python
def search(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:                       # <=  : the search space is [lo, hi] INCLUSIVE
        mid = (lo + hi) // 2
        if nums[mid] == target: return mid
        if nums[mid] < target: lo = mid + 1
        else: hi = mid - 1
    return -1
```

**Use when:** you want the index of an exact value and `-1` otherwise.
**Termination:** the space shrinks by at least one on every branch because `mid ± 1` always moves. `lo > hi` means empty.

### Skeleton B — boundary search, `while lo < hi`

```python
def lower_bound(a, x):
    """first index i with a[i] >= x; len(a) if none"""
    lo, hi = 0, len(a)                    # hi = len(a): the space is [lo, hi) HALF-OPEN
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x: lo = mid + 1       # mid is definitely too small
        else: hi = mid                    # mid MIGHT be the answer -- keep it
    return lo
```

```python
def upper_bound(a, x):
    """first index i with a[i] > x"""
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] <= x: lo = mid + 1
        else: hi = mid
    return lo
```

**Use when:** "first element ≥ x", "last element ≤ x", insert position, first/last occurrence, first `True` of a monotone predicate — which is almost everything.
**The rule that prevents infinite loops:** the branch that *keeps* `mid` must use `hi = mid`, and the branch that *discards* must use `lo = mid + 1`. With floor division, `mid` can equal `lo` but never `hi`, so `hi = mid` always shrinks. **If you ever write `lo = mid` you have an infinite loop.**

Verified: both bounds agree with `bisect.bisect_left` / `bisect.bisect_right` on 4,000 random arrays.

### Skeleton C — binary search on the **answer**

```
lo, hi = smallest possible answer, largest possible answer
while lo < hi:
    mid = (lo + hi) // 2
    if feasible(mid): hi = mid          # mid works -- try smaller
    else: lo = mid + 1
return lo
```

**Use when the input isn't sorted at all** but the *answer* is a number, and there's a monotone `feasible(x)`: if `x` works then every larger `x` works. You are searching the answer space, not the array.

**Recognition signal — this is the single most valuable pattern in the file:** the problem says "**minimum** capacity / speed / days / largest sum such that ...". That phrasing plus a checkable predicate means Skeleton C.
Problems: 875, 1011, 410, 1482, 1552, 2064.

### The complexity sentence

**O(log(range) × cost of one check).** For a plain array that's O(log n) with O(1) checks. For Skeleton C it's O(log(hi−lo) × n) — say both factors; people who only say "log n" get pushed on it.

### One Python note

`mid = (lo + hi) // 2` **cannot overflow in Python** — integers are arbitrary precision. Verified: `(2**62 + 2**62)//2 == 2**62`. In Java/C++ you write `lo + (hi - lo) // 2`. Say this if asked; do not clutter Python code with it.

---

# Part A — Search in a sorted array

## LC 704 · Binary Search · Easy · 43.6%

Skeleton A verbatim. Verified against `list.index` on 4,000 random arrays.

## LC 35 · Search Insert Position · Easy · 56.5%

Exactly `lower_bound`. `[1,3,5,6]`, target 5 → 2; target 2 → 1; target 7 → 4.

**Say "this is `bisect_left`"** — recognising that the library function exists and that you're reimplementing it is a plus, not a minus.

## LC 34 · Find First and Last Position · Medium · 60.8%

Two boundary searches. **Do not write a single search plus a linear scan outward** — that's O(n) when the array is all one value.

```python
def searchRange(nums, target):
    lo = lower_bound(nums, target)
    if lo == len(nums) or nums[lo] != target: return [-1, -1]
    return [lo, upper_bound(nums, target) - 1]
```

**The two guards:** `lo == len(nums)` (target is larger than everything) and `nums[lo] != target` (target absent from the middle). Both are needed; missing either indexes out of range or returns a wrong index.

**Time O(log n) · Space O(1).** Verified on 3,000 random arrays with duplicates.

## LC 33 · Search in Rotated Sorted Array · Medium · 71.6%

**The observation:** after any rotation, **at least one of the two halves around `mid` is still sorted.** Identify which, then test whether the target lies inside that sorted half.

```python
def searchRotated(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target: return mid
        if nums[lo] <= nums[mid]:                    # LEFT half is sorted
            if nums[lo] <= target < nums[mid]: hi = mid - 1
            else: lo = mid + 1
        else:                                        # RIGHT half is sorted
            if nums[mid] < target <= nums[hi]: lo = mid + 1
            else: hi = mid - 1
    return -1
```

**Why `nums[lo] <= nums[mid]` and not `<`:** when `lo == mid` (a 1- or 2-element window) the two are equal, and that window *is* sorted. Strict `<` misclassifies it and sends you down the wrong branch.

**Why the inner tests are `nums[lo] <= target < nums[mid]`:** inclusive on the boundary you know is real, exclusive on `mid` because `mid` was already tested for equality.

**Time O(log n) · Space O(1).** Verified against `list.index` on **4,000 random arrays across every rotation amount** — including no rotation and single elements.

**The alternative** — find the pivot with LC 153, then binary search the correct segment — is two passes and more code. Mention it, write the one-pass version.

## LC 81 · Search in Rotated Sorted Array II · Medium · 40.8%

Duplicates break the "one half is sorted" test: with `[1,0,1,1,1]`, `nums[lo] == nums[mid] == nums[hi] == 1` and you cannot tell which side the rotation is on.

```python
def searchRotatedII(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target: return True
        if nums[lo] == nums[mid] == nums[hi]:
            lo += 1; hi -= 1                        # can't decide -- shrink by 1
        elif nums[lo] <= nums[mid]:
            if nums[lo] <= target < nums[mid]: hi = mid - 1
            else: lo = mid + 1
        else:
            if nums[mid] < target <= nums[hi]: lo = mid + 1
            else: hi = mid - 1
    return False
```

**The honest complexity: O(log n) average, O(n) worst case.** `[1,1,1,...,1,0,1,...]` degenerates to the linear shrink. **Say this out loud** — the whole point of 81 as an interview question is whether you notice the worst case is no longer logarithmic.

Verified on 4,000 random rotated arrays over a 5-value alphabet (heavy duplicates).

## LC 153 · Find Minimum in Rotated Sorted Array · Medium · 47.3%

```python
def findMin(nums):
    lo, hi = 0, len(nums) - 1
    while lo < hi:                             # NOT <=; converge to one cell
        mid = (lo + hi) // 2
        if nums[mid] > nums[hi]: lo = mid + 1  # min is strictly to the right
        else: hi = mid                         # mid could BE the min
    return nums[lo]
```

**Compare against `nums[hi]`, never `nums[lo]`. This is the highest-value single fact in the file.**

**Measured:** the `nums[mid] > nums[lo]` version is wrong on **2,294 of 4,000** random rotated arrays (57%). Example: `[18, 8, 16]` returns 18 instead of 8. On a *non-rotated* array like `[9,11,16]` it returns 16 instead of 9.

**Why `nums[hi]` works and `nums[lo]` doesn't.** The array is "high values, then low values". Comparing to the right end distinguishes the two segments unambiguously: `nums[mid] > nums[hi]` means `mid` is in the high segment, so the minimum is strictly right. Comparing to the *left* end fails on the un-rotated array, where `nums[mid] > nums[lo]` is true but the minimum is at `lo`.

**Time O(log n) · Space O(1).** Verified on 4,000 arrays across all rotations, including k=0.

## LC 162 · Find Peak Element · Medium · 60.4%

**Not sorted at all — and binary search still works.** That's the point of the question.

```python
def findPeakElement(nums):
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] < nums[mid + 1]: lo = mid + 1   # uphill: a peak lies right
        else: hi = mid                               # downhill: mid may be it
    return lo
```

**The correctness argument — memorise this, it's the interview answer.** `nums[-1] = nums[n] = -∞` by the problem's definition. If `nums[mid] < nums[mid+1]`, you are on an uphill slope; the segment `[mid+1, hi]` starts by rising and ends at `-∞`, so **it must contain a peak**. Symmetrically for the downhill case. The invariant "the current window contains a peak" is preserved, and the window shrinks to one cell.

**`mid + 1` is always in range** because `lo < hi` implies `mid < hi`.

**Time O(log n) · Space O(1).** Verified on 4,000 random arrays (deduped to satisfy `nums[i] != nums[i+1]`), checking that the returned index is genuinely a peak — not that it matches some particular peak, since multiple answers are allowed.

**LC 852 (Peak Index in a Mountain Array, 46.0%) is the identical function** with a stronger guarantee. Same code.

## LC 540 · Single Element in a Sorted Array · Medium · 57.9%

Required O(log n), so a linear XOR scan is explicitly ruled out.

**The observation.** Before the single element, pairs start at **even** indices: `nums[2k] == nums[2k+1]`. After it, that pairing is broken. So "is the pairing intact at `mid`?" is a monotone predicate.

```python
def singleNonDuplicate(nums):
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if mid % 2 == 1: mid -= 1                   # force mid EVEN
        if nums[mid] == nums[mid + 1]: lo = mid + 2 # pairing intact -> single is right
        else: hi = mid                              # broken -> single is at or left of mid
    return nums[lo]
```

**`if mid % 2: mid -= 1` is the whole trick.** Without it, `nums[mid] == nums[mid+1]` means different things at even and odd `mid`. Snapping down keeps the test meaningful.

**`lo = mid + 2`, not `mid + 1`** — you've just verified a whole pair, skip both.

**Time O(log n) · Space O(1).** Verified on 4,000 randomly generated valid inputs (a sorted list of pairs with exactly one singleton).

## LC 74 · Search a 2D Matrix · Medium · 57.7%

Rows sorted **and** `row[i][-1] < row[i+1][0]` — so the whole matrix is one sorted array. Flatten with arithmetic, don't build it.

```python
def searchMatrix(matrix, target):
    R, C = len(matrix), len(matrix[0])
    lo, hi = 0, R*C - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        v = matrix[mid // C][mid % C]           # divide by the number of COLUMNS
        if v == target: return True
        if v < target: lo = mid + 1
        else: hi = mid - 1
    return False
```

**`// C` and `% C`, using the column count — not the row count.** Swapping them is the classic error, and on a square matrix it silently passes your own test.

**Time O(log(R·C)) · Space O(1).**

## LC 240 · Search a 2D Matrix II · Medium · 50.7%

**Rows and columns are each sorted, but rows don't chain — so it is NOT one sorted array and binary search does not directly apply.** Recognising that is the question.

```python
def searchMatrixII(matrix, target):
    r, c = 0, len(matrix[0]) - 1            # start TOP-RIGHT
    while r < len(matrix) and c >= 0:
        v = matrix[r][c]
        if v == target: return True
        if v > target: c -= 1               # this whole COLUMN is too big
        else: r += 1                        # this whole ROW is too small
    return False
```

**Why top-right:** it is the only corner where the two moves are unambiguous — left strictly decreases, down strictly increases. From top-left both moves increase, so you learn nothing.

**Time O(R + C)**, not O(log). **Space O(1).** The alternative (binary search each row) is O(R log C) — worse when R is large. Verified on 2,000 randomly generated row-and-column-sorted matrices.

---

# Part B — Binary search on the answer

The highest-yield family at Amazon. All four problems below are the same code with a different `feasible`.

## LC 875 · Koko Eating Bananas · Medium · 74.9%

**Restate it:** find the minimum `k` such that eating at speed `k` finishes within `h` hours.

**Is it monotone?** If speed `k` works, `k+1` works — more speed never takes longer. **Yes**, so binary search the answer.

```python
def minEatingSpeed(piles, h):
    def hours(k): return sum((p + k - 1) // k for p in piles)   # ceil division
    lo, hi = 1, max(piles)
    while lo < hi:
        mid = (lo + hi) // 2
        if hours(mid) <= h: hi = mid          # feasible: try slower
        else: lo = mid + 1
    return lo
```

**The three things to get right:**
1. **`lo = 1`**, not 0 — speed 0 is infinite time and divides by zero.
2. **`hi = max(piles)`** — eating faster than the largest pile gains nothing, since Koko can't move to a second pile in the same hour. Any tighter upper bound is a bonus, not required.
3. **Ceiling division `(p + k - 1) // k`.** A pile of 7 at speed 3 takes 3 hours, not 2. `math.ceil(p/k)` also works but risks float error at 10⁹ scale — the integer form is safer.

**Time O(n log(max pile)) · Space O(1).** Verified against a linear scan over all speeds on 2,000 random inputs.

## LC 1011 · Capacity To Ship Packages Within D Days · Medium · 59.2%

Identical structure. The predicate is a greedy packing simulation.

```python
def shipWithinDays(weights, days):
    def need(cap):
        d, cur = 1, 0
        for w in weights:
            if cur + w > cap: d += 1; cur = 0     # start a new day
            cur += w
        return d
    lo, hi = max(weights), sum(weights)
    while lo < hi:
        mid = (lo + hi) // 2
        if need(mid) <= days: hi = mid
        else: lo = mid + 1
    return lo
```

**`lo = max(weights)` is mandatory** — a capacity below the heaviest package can never ship it, and `need()` would loop forever conceptually (here it would just report a wrong count). `hi = sum(weights)` is one day for everything.

**Order is fixed** — packages must ship in the given order, which is exactly why the greedy "fill until it overflows" is correct rather than a bin-packing problem.

**Time O(n log(sum)) · Space O(1).** Verified against a linear capacity scan on 1,500 random inputs.

**Measured, and it corrected me:** I wrote by hand that `shipWithinDays([1,2,3,1,1], 4)` was 5. It is **3** — day 1 takes `1,2`, day 2 takes `3`, day 3 takes `1,1`. Three days is within four, and 3 is the max weight so it can't go lower.

## LC 410 · Split Array Largest Sum · Hard · 52.4%

**This is 1011 with the words changed.** "Split into k subarrays, minimise the largest subarray sum" = "ship in k days, minimise the capacity". Same function.

```python
def splitArray(nums, k):
    return shipWithinDays(nums, k)
```

Verified: `([7,2,5,10,8], 2)` → 18, `([1,2,3,4,5], 2)` → 9, `([1,4,4], 3)` → 4.

**Saying "this is the same problem as Capacity To Ship Packages" is worth more than writing the code**, because it demonstrates the abstraction. There is also an O(n²k) DP; mention it and reject it on complexity.

## LC 1482 · Minimum Number of Days to Make m Bouquets · Medium · 42.5%

```python
def minDays(bloomDay, m, k):
    if m * k > len(bloomDay): return -1          # not enough flowers, ever
    def made(day):
        b = run = 0
        for d in bloomDay:
            if d <= day:
                run += 1
                if run == k: b += 1; run = 0     # consume the run, restart
            else: run = 0                        # a non-bloomed flower BREAKS the run
        return b
    lo, hi = min(bloomDay), max(bloomDay)
    while lo < hi:
        mid = (lo + hi) // 2
        if made(mid) >= m: hi = mid
        else: lo = mid + 1
    return lo
```

**The `m * k > len(bloomDay)` guard must come first** — without it the search runs to `max(bloomDay)` and returns a wrong day instead of `-1`. Note it must be checked with the *product*; `m > len` alone isn't enough.

**`run = 0` after taking a bouquet** — flowers can't be reused across bouquets, and the k flowers must be *adjacent*.

## LC 287 · Find the Duplicate Number — the binary-search solution

```python
def findDuplicate_bs(nums):
    lo, hi = 1, len(nums) - 1                    # search over VALUES, not indices
    while lo < hi:
        mid = (lo + hi) // 2
        if sum(x <= mid for x in nums) > mid: hi = mid    # pigeonhole
        else: lo = mid + 1
    return lo
```

**The pigeonhole argument:** if more than `mid` elements are ≤ `mid`, then by pigeonhole a duplicate lies in `[1, mid]`.

**O(n log n) time, O(1) space, array untouched.** Slower than Floyd's O(n) but far easier to derive under pressure — and it is the answer that most naturally *explains itself*. The Floyd version is in `03-two-pointers-complete.md`. Verified on 2,000 random inputs.

---

# Part C — Binary search inside another structure

## LC 4 · Median of Two Sorted Arrays · Hard · 76.8% — the highest-frequency hard here

Required O(log(m+n)), so merging (O(m+n)) is explicitly excluded.

**The reframe.** A median splits the combined array into a left half and a right half of (nearly) equal size, where **every element on the left ≤ every element on the right**. If you take `i` elements from A, then `j = half - i` from B is forced. So there is only **one** variable — binary search on `i`.

```python
import math

def findMedianSortedArrays(A, B):
    if len(A) > len(B): A, B = B, A          # binary search the SHORTER array
    m, n = len(A), len(B)
    half = (m + n + 1) // 2                  # size of the left partition
    lo, hi = 0, m
    while lo <= hi:
        i = (lo + hi) // 2                   # take i from A
        j = half - i                         # forced
        Aleft  = A[i-1] if i > 0 else -math.inf
        Aright = A[i]   if i < m else  math.inf
        Bleft  = B[j-1] if j > 0 else -math.inf
        Bright = B[j]   if j < n else  math.inf
        if Aleft <= Bright and Bleft <= Aright:          # valid partition
            if (m + n) % 2: return float(max(Aleft, Bleft))
            return (max(Aleft, Bleft) + min(Aright, Bright)) / 2
        if Aleft > Bright: hi = i - 1        # took too many from A
        else: lo = i + 1
    return 0.0
```

**The four design decisions, each of which is a bug if you get it wrong:**
1. **Search the shorter array.** Otherwise `j = half - i` can fall outside B's range.
2. **`half = (m+n+1)//2`**, with the `+1`. This makes the left partition the larger one when the total is odd, so the odd-case median is `max(Aleft, Bleft)` with no further branching.
3. **`±inf` sentinels** for the empty edges. Every out-of-range comparison then behaves correctly with no special cases — this is what keeps the code short.
4. **`lo, hi = 0, m` with `while lo <= hi`.** `i` may legitimately be 0 or m (take nothing from A, or all of A).

**Time O(log min(m, n)) · Space O(1).**

**Verified against a merge-and-index reference on 4,000 random pairs**, including empty arrays on either side, duplicates across both, and all-identical values.

**What to say if you blank in the interview:** "The O(m+n) merge is trivial; the O(log) solution partitions both arrays so the left half is entirely ≤ the right half, and binary searches how many to take from the shorter one." Getting that sentence out earns most of the credit even if the indices take a few tries.

## LC 981 · Time Based Key-Value Store · Medium · 47.7%

Timestamps arrive strictly increasing, so the per-key list is already sorted — binary search it.

```python
import bisect

class TimeMap:
    def __init__(self):
        self.d = {}                    # key -> (timestamps[], values[])
    def set(self, key, value, timestamp):
        if key not in self.d: self.d[key] = ([], [])
        self.d[key][0].append(timestamp); self.d[key][1].append(value)
    def get(self, key, timestamp):
        if key not in self.d: return ""
        ts, vs = self.d[key]
        i = bisect.bisect_right(ts, timestamp) - 1     # last ts <= timestamp
        return vs[i] if i >= 0 else ""
```

**`bisect_right(...) - 1` is exactly "the largest index whose timestamp is ≤ the query".** `bisect_left - 1` would give the wrong answer on an exact hit — verified: `get("foo", 4)` after `set("foo","bar2",4)` returns `"bar2"`, not `"bar"`.

**Two parallel lists, not a list of tuples** — `bisect` needs a plain sorted sequence to search.

**`set` O(1) · `get` O(log n) · Space O(n).**

## LC 528 · Random Pick with Weight · Medium · 45.6%

Prefix sums + binary search. The idea that a *random* problem is really a search problem is what's being tested.

```python
import bisect, random

class RandomPick:
    def __init__(self, w):
        self.pre = []
        s = 0
        for x in w: s += x; self.pre.append(s)
        self.total = s
    def pickIndex(self):
        t = random.randint(1, self.total)          # 1..total inclusive
        return bisect.bisect_left(self.pre, t)
```

**`randint(1, total)` and `bisect_left`.** Drawing from `[0, total-1]` with `bisect_right` also works; mixing the two conventions gives an off-by-one that silently skews the distribution — the kind of bug no unit test with one element catches.

**Verified statistically:** with weights `[1,3]`, 40,000 draws gave index 1 in **74.9%** of cases (expected 75%, tolerance ±2%), and only indices {0,1} were ever produced.

**Init O(n) · pick O(log n) · Space O(n).**

## LC 658 · Find K Closest Elements · Medium · 45.1%

**The move: binary search over window *start positions*, not over values.**

```python
def findClosestElements(arr, k, x):
    lo, hi = 0, len(arr) - k              # candidate window starts
    while lo < hi:
        mid = (lo + hi) // 2
        if x - arr[mid] > arr[mid + k] - x: lo = mid + 1
        else: hi = mid
    return arr[lo:lo+k]
```

**The comparison `x - arr[mid] > arr[mid+k] - x`** asks: is the element about to leave the window (`arr[mid]`) farther from x than the element about to enter (`arr[mid+k]`)? If so, slide right.

**Why `>` and not `>=`:** ties must go to the **smaller** element per the problem statement, which means not sliding. Using `>=` breaks `[1,1,2,3,4,5]`, k=4, x=−1.

**Time O(log(n−k) + k) · Space O(k)** for the output. The two-pointer shrink-from-both-ends version is O(n−k) — fine, but slower; the heap version is O(n log k) and strictly worse.

Verified against a sort-by-`(abs(v-x), v)` brute force on 3,000 random arrays.

## LC 1268 · Search Suggestions System · Medium · 46.5%

```python
import bisect

def suggestedProducts(products, searchWord):
    products.sort()
    res = []; prefix = ""; lo = 0
    for c in searchWord:
        prefix += c
        lo = bisect.bisect_left(products, prefix, lo)      # narrow the start each step
        res.append([p for p in products[lo:lo+3] if p.startswith(prefix)])
    return res
```

**Passing `lo` as the search's lower bound** is the optimisation that matters: the valid range only ever shrinks as the prefix grows, so you never re-search the front.

**The `startswith` filter is still required** — `bisect_left` finds where the prefix *would* go, but the three entries after it may not share the prefix at all.

**Time O(n log n + |word| · (log n + 3)) · Space O(n).**

**The Trie alternative:** O(total chars) to build, O(1) per prefix step, and it's the answer if the interviewer says "now support 10⁶ queries". Sorting + bisect is the right first answer; know the trade. (Trie implementation is in `12-linked-lists-design-complete.md`.)

## LC 493 · Reverse Pairs · Hard · 44.6%

Count pairs `i < j` with `nums[i] > 2 * nums[j]`. Merge sort with a counting step.

```python
def reversePairs(nums):
    def sort_count(a):
        if len(a) < 2: return a, 0
        mid = len(a)//2
        L, cl = sort_count(a[:mid]); R, cr = sort_count(a[mid:])
        cnt = cl + cr
        j = 0
        for x in L:                              # count BEFORE merging
            while j < len(R) and x > 2*R[j]: j += 1
            cnt += j
        out = []; i = k = 0                      # then the ordinary merge
        while i < len(L) and k < len(R):
            if L[i] <= R[k]: out.append(L[i]); i += 1
            else: out.append(R[k]); k += 1
        out += L[i:] + R[k:]
        return out, cnt
    return sort_count(nums)[1]
```

**Why the counting pass is O(n) and not O(n²):** both `L` and `R` are sorted, so as `x` increases through `L`, the pointer `j` only moves forward. It never resets.

**Count before merging.** Once merged you can no longer tell which side an element came from.

**Time O(n log n) · Space O(n).** Verified against an O(n²) brute force on 2,000 random arrays with negatives.

---

# The trap table

| # | Trap | Symptom | Fix |
|---|---|---|---|
| 1 | `lo = mid` in a `while lo < hi` loop | **infinite loop** | discard branch is always `lo = mid + 1` |
| 2 | Mixing `while lo <= hi` with `hi = mid` | infinite loop | pick one skeleton and keep it consistent |
| 3 | 153: comparing `nums[mid]` to `nums[lo]` | **57% of rotated arrays wrong** | compare to `nums[hi]` |
| 4 | 33: `nums[lo] < nums[mid]` (strict) | 2-element window misclassified | use `<=` |
| 5 | 81: claiming O(log n) | it's O(n) worst case | say so unprompted |
| 6 | 875: `lo = 0` | division by zero | `lo = 1` |
| 7 | 875: floor instead of ceil division | undercounts hours | `(p + k - 1) // k` |
| 8 | 1011: `lo = 1` instead of `max(weights)` | can't ship the heaviest item | `lo = max(weights)` |
| 9 | 1482: no `m*k > len` guard | returns a day instead of −1 | check the product first |
| 10 | 540: not snapping `mid` even | the pairing test is meaningless | `if mid % 2: mid -= 1` |
| 11 | 74: `mid // R` instead of `mid // C` | passes on square matrices only | divide by the **column** count |
| 12 | 240 attempted with binary search | rows don't chain | staircase from the top-right |
| 13 | 4: searching the longer array | `j` falls out of range | swap so A is shorter |
| 14 | 4: `half = (m+n)//2` without the `+1` | odd case needs extra branching | `(m+n+1)//2` |
| 15 | 34: no `lo == len(nums)` guard | IndexError | check both guards |
| 16 | 981: `bisect_left - 1` | misses an exact-timestamp hit | `bisect_right - 1` |
| 17 | 528: mixing `randint(0,t-1)` with `bisect_left` | skewed distribution, no crash | `randint(1,t)` + `bisect_left` |
| 18 | 658: `>=` in the slide test | ties go the wrong way | strict `>` |
| 19 | 493: counting after the merge | provenance is lost | count first |
| 20 | Writing `lo + (hi-lo)//2` in Python | harmless but noise | Python ints don't overflow |

---

# Complexity summary

| Problem | Brute | Optimal | Space | Skeleton |
|---|---|---|---|---|
| 704 Binary Search | O(n) | O(log n) | O(1) | A |
| 35 Search Insert | O(n) | O(log n) | O(1) | B |
| 34 First and Last Position | O(n) | O(log n) | O(1) | B ×2 |
| 33 Rotated Sorted Array | O(n) | O(log n) | O(1) | A + case split |
| 81 Rotated with duplicates | O(n) | O(log n) avg, **O(n) worst** | O(1) | A + shrink |
| 153 Minimum in Rotated | O(n) | O(log n) | O(1) | B |
| 162 / 852 Find Peak | O(n) | O(log n) | O(1) | B |
| 540 Single in Sorted Array | O(n) | O(log n) | O(1) | B + parity |
| 74 Search a 2D Matrix | O(RC) | O(log RC) | O(1) | A + flatten |
| 240 Search a 2D Matrix II | O(RC) | **O(R+C)** | O(1) | staircase |
| 875 Koko | O(max·n) | O(n log max) | O(1) | C |
| 1011 Ship Packages | O(sum·n) | O(n log sum) | O(1) | C |
| 410 Split Array Largest Sum | O(n²k) DP | O(n log sum) | O(1) | C |
| 1482 m Bouquets | O(max·n) | O(n log max) | O(1) | C |
| 287 Find Duplicate | O(n²) | O(n log n) | O(1) | C on values |
| 4 Median of Two Sorted | O(m+n) | **O(log min(m,n))** | O(1) | partition |
| 981 Time-Based KV Store | O(n)/get | O(log n)/get | O(n) | B (bisect) |
| 528 Random Pick with Weight | O(n)/pick | O(log n)/pick | O(n) | B (bisect) |
| 658 K Closest Elements | O(n log n) | O(log(n−k)+k) | O(k) | B on windows |
| 1268 Search Suggestions | O(n·\|w\|) | O(n log n + \|w\| log n) | O(n) | B (bisect) |
| 493 Reverse Pairs | O(n²) | O(n log n) | O(n) | merge sort |

---

# Five sentences to have ready

1. **"The branch that might keep `mid` uses `hi = mid`; the branch that discards it uses `lo = mid + 1`. Writing `lo = mid` is an infinite loop."**
2. **"When the input isn't sorted but the answer is a number with a monotone feasibility check, I binary search the answer space instead of the array."** — "minimum X such that…" is the signal.
3. **"In a rotated array I compare `nums[mid]` to `nums[hi]`, never `nums[lo]` — comparing to the left end is wrong on an un-rotated array, and it's wrong on 57% of rotated ones."**
4. **"Binary search doesn't need sortedness, only a monotone predicate — that's why Find Peak Element is O(log n) on unsorted input."**
5. **"For the median of two sorted arrays there's only one free variable: how many I take from the shorter array. The rest is forced."**

---

# A note on method

Every code block was executed. 85 checks: LeetCode's own examples plus randomized differential testing — 4,000 random arrays across **every rotation amount** for 33, 81 and 153; 4,000 for the median of two sorted arrays against a merge-and-index reference; 4,000 arrays each for the two boundary functions against `bisect`; 2,000 for Koko and 1,500 for ship-packages against exhaustive linear scans of the answer space.

Two things execution corrected:
- I wrote by hand that `shipWithinDays([1,2,3,1,1], 4)` was 5. It is **3**. Hand-computed test expectations are the least reliable thing in a notes file, which is why every one here was run.
- I expected the "compare to `nums[lo]`" bug in LC 153 to be a rare edge case. It is wrong on **57% of random rotated arrays**, and it's wrong on a completely un-rotated array like `[9,11,16]`. That is not an edge case; it is a broken algorithm that happens to pass some inputs.

The verification script is `v_bs.py`.
