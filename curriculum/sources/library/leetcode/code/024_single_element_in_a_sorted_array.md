# Single Element in a Sorted Array

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/single-element-in-a-sorted-array
**Topics:** Array, Binary Search
**Main Pattern:** Binary Search on a Broken Structural Invariant (pair-index parity)
**CSV Position:** 24
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We get a **sorted** array in which every value appears exactly twice, except one value that
appears exactly once. Return that lone value.

The details that decide the algorithm:

- **Sorted.** So the two copies of a duplicated value are adjacent — they cannot be separated
  by anything, because anything between them would have to be both `>=` and `<=` that value,
  and it would then be a third copy. That adjacency is the entire structure we will exploit.
- **Every other element appears exactly twice.** Not "at least twice", not "an even number of
  times". Exactly two. That makes the array length necessarily **odd**: `2k` paired elements
  plus one lone element, so `n = 2k + 1`.
- **Return the value, not the index.** A small thing, but it means the final line is
  `return nums[low]`, not `return low`.
- **`O(log n)` time and `O(1)` space are mandatory**, written into the statement. That is the
  whole point of the problem — the O(n) solutions are trivial and are explicitly ruled out.
- Constraints: `1 <= nums.length <= 10^5`, `0 <= nums[i] <= 10^5`. Note `n = 1` is legal:
  `[7]` is a valid input with answer `7`.

What actually makes it hard: binary search normally needs a *monotone predicate* — some
property that is false on a prefix and true on a suffix. There is no such property in the
values here; the values are just increasing, and the lone element is not distinguishable by
its value. The insight is that the predicate lives in the **index structure**, not in the
values: the single element breaks the alignment between "pair number" and "index", and that
breakage is monotone even though nothing about the values is.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and immediately note the two structural facts nobody hands you explicitly: the
   pairs are adjacent because the array is sorted, and the length must be odd.
2. State the O(log n) / O(1) requirement and what it forbids, because that is what turns a
   five-second problem into a real one.
3. Give the O(n) baselines anyway — a counter, and then the XOR fold — and say precisely which
   requirement each one violates.
4. Then go looking for a monotone predicate over indices.

Something you could actually say:

> "Every value appears twice except one, and it's sorted — so each duplicated pair sits
> adjacent, and the length has to be odd. The easy answers are: count occurrences in a
> dictionary, O(n) time and O(n) space; or XOR everything together, since `x ^ x = 0`, which
> is O(n) time and O(1) space and honestly quite elegant. But the problem asks for O(log n),
> so both are out — I'm not allowed to touch every element. That means binary search, and for
> binary search I need something monotone. The values aren't going to give me that. Let me
> look at what the *positions* do: before the single element, pairs start at even indices;
> after it, they start at odd ones. That's the flag I can binary search on."

That last observation is the whole interview. Say it out loud before you write any code.

---

# 3. Clarifying Questions

Only things genuinely open here:

- Is the array guaranteed well-formed — exactly one value appearing once, all others exactly
  twice — or should I detect a malformed input? (If malformed input is possible, binary search
  cannot be made safe and the requirement changes.)
- Is `n = 1` a legal input? (The constraint says `1 <= nums.length`, so yes, and it is worth
  confirming since it is the case where the loop body never executes.)
- Values are non-negative per the constraints — can I rely on that, or should I assume signed?
  (It matters only for the XOR variant's presentation, not for the binary search.)
- Does "O(1) space" permit modifying `nums`? (I do not need to, but I want the rule stated.)
- Should I return the value or its index?

Do **not** ask whether the array is sorted or whether duplicates are adjacent. The title says
sorted; adjacency follows from sortedness and you should derive it rather than ask.

**Which constraints actually decide the algorithm:** the explicit **O(log n)** requirement is
the only thing that matters, and it is decisive. `n <= 10^5` would let an O(n) scan pass
comfortably in Python, so without that stated requirement this problem would be a one-liner —
the requirement, not the input size, is what forces binary search. The **O(1) space** rule
additionally kills the `Counter` baseline but not the XOR one. And "every other element appears
exactly twice" is what guarantees odd length, which is what makes the even/odd index argument
well-defined in the first place.

---

# 4. What Should I Notice?

### "sorted" + "every element appears exactly twice"

Together these force **adjacency**: the two copies of a value `v` occupy consecutive indices.
Proof in one line — if `nums[a] = nums[b] = v` with `a < b - 1`, then any `c` strictly between
them satisfies `v <= nums[c] <= v`, so `nums[c] = v` and `v` would appear at least three times,
contradicting "exactly twice". Adjacency is not an assumption; it is a consequence, and being
able to derive it is worth a sentence in the interview.

### "except for one element which appears exactly once"

Count the elements: `k` duplicated values contribute `2k`, plus 1. So `n = 2k + 1` is **odd**,
and the lone element sits at an **even** index. Why even: everything to its left is a whole
number of complete pairs, so an even number of elements precede it.

### The pairs align to even indices — until they do not

This is the observation the whole solution rests on. Let `s` be the index of the single
element. Then:

- For `i < s`: the array up to `s` is a sequence of complete pairs starting at index 0, so
  pairs occupy `(0,1), (2,3), (4,5), ...`. Every pair **starts at an even index**, and for
  every even `i < s` we have `nums[i] == nums[i + 1]`.
- For `i > s`: the elements after `s` are again complete pairs, but now they start at index
  `s + 1`, which is **odd** (since `s` is even). So pairs occupy `(s+1, s+2), (s+3, s+4), ...`
  — every pair **starts at an odd index**, and for every even `i > s` we have
  `nums[i] != nums[i + 1]` (index `i` is the *second* half of the pair before it).

So define, over even indices only, the predicate

> `P(i) = (nums[i] != nums[i + 1])` — "the pairing has already broken at or before `i`".

`P` is **false** for every even `i < s` and **true** for every even `i >= s` (at `i = s` the
element at `s` is alone, so `nums[s] != nums[s + 1]` whenever `s + 1` exists). False on a
prefix, true on a suffix: that is exactly the monotone predicate binary search needs, and the
answer is the **first** even index where `P` holds.

### "must run in O(log n) time and O(1) space"

Stated, not implied. O(log n) means we cannot look at every element, so we need to *jump*, and
the only jumping tool over a sorted array is binary search. O(1) means the jumping cannot leave
a trail. Both point at the same three-variable loop.

### Values in `[0, 10^5]` with `n` up to `10^5`

Note that the value range is *not* usefully small relative to `n` — you cannot bucket. And
because there are at most `10^5` elements forming at most `5 * 10^4` distinct values, the
values are dense but that buys nothing. Mention them only to rule out counting tricks.

---

# 5. Brute-Force Approach

## Intuition

Forget the sortedness entirely. "The value that appears once" is a frequency question, so count
frequencies and report the value whose count is 1. This is the simplest thing that is certainly
correct, and it works on unsorted input too — which is precisely the sign that it is leaving
information on the table.

## Algorithm

1. Build a frequency map of `nums` with `collections.Counter`.
2. Walk the map's items; return the first value whose count is `1`.
3. Return `-1` if none is found — unreachable on well-formed input, but it keeps the function
   total.

## Python Code

```python
from collections import Counter
from typing import List


class Solution:
    def singleNonDuplicate(self, nums: List[int]) -> int:
        counts = Counter(nums)
        for value, occurrences in counts.items():
            if occurrences == 1:
                return value
        return -1
```

## Time Complexity

Building the `Counter` visits all `n` elements and does one expected-O(1) hash insert or
increment per element, so that phase is expected **O(n)**. Iterating the map visits at most
`k + 1 = (n + 1) / 2` distinct keys, which is also O(n). Total: **O(n) expected**.

## Space Complexity

**O(n)** — the map holds one entry per distinct value, and with `k = (n - 1) / 2` duplicated
values plus one lone value that is `(n + 1) / 2` entries, i.e. Θ(n).

## Why This Approach Is Too Slow / Not Ideal

Two separate failures, and they fail *different* stated requirements, which is why this problem
needs two optimisation steps rather than one.

- It **violates the O(1) space rule** outright: the map is linear.
- It **violates the O(log n) time rule**: it touches every element.

The concrete waste is that we are asking a *frequency* question when the input has already
answered it structurally. The array being sorted means we never needed to count anything —
adjacency already tells us which elements are paired. Every hash of every element is work spent
rediscovering "these two are the same", a fact the input handed us for free by placing them
next to each other.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two layers of waste, removed one at a time. Separating them is what makes this derivation feel
inevitable rather than magical.

**Layer 1 — the map is redundant.** The `Counter` records "value `v` has been seen `c` times"
for every distinct `v`. But sortedness means a value's two occurrences are *adjacent*, so
pairing is a purely local fact: `nums[i] == nums[i + 1]` decides it. We never need a global
record. Removing that record is the step from O(n) space to O(1) space.

The cleanest realisation of layer 1 is the XOR fold, which deserves to be written down because
it is what many candidates jump to and it is genuinely nice:

```python
from typing import List


class Solution:
    def singleNonDuplicate(self, nums: List[int]) -> int:
        answer = 0
        for value in nums:
            answer ^= value      # paired values cancel; the lone one survives
        return answer
```

It works because XOR is commutative and associative with `x ^ x = 0` and `x ^ 0 = x`, so every
duplicated value cancels itself out regardless of position, leaving only the single element.
O(n) time, O(1) space. Notice that it does not use sortedness at all — which is the tell that
it is still not the intended answer.

**Layer 2 — we are still reading all `n` elements.** Both the `Counter` and the XOR fold visit
every index. The requirement is `O(log n)`, which means we must be allowed to *skip* — to look
at one position and conclude something about a whole half of the array. That is what neither
baseline can do, and it is the real bottleneck.

## What information do I wish I had?

> "I wish that from a single probe at index `i` I could tell whether the single element is to
> my **left** or to my **right**."

That is precisely the requirement for binary search, and it is worth naming as a requirement
rather than a technique: binary search needs a predicate that is false on a prefix and true on a
suffix (or vice versa), so that one evaluation halves the search space.

The trap is looking for that predicate in the **values**. It is not there. Given
`nums = [1, 1, 2, 3, 3]`, standing at the value `2` tells you nothing — `2` looks exactly like
any other value, and comparing it to a neighbour tells you about *that* neighbour only, not
about a direction. Nothing about a value says "the odd one out is that way".

So look at the **indices** instead, and ask what the single element does to them. It shifts
everything after it by one position. Before the single element, a pair occupies
`(even, even + 1)`. After it, a pair occupies `(odd, odd + 1)`. The single element is exactly
the point where the pairing changes phase — and phase, unlike value, *is* directional. Standing
at an even index `i` and comparing `nums[i]` with `nums[i + 1]`:

- equal → pairing is still in the "starts at even" phase → the break is strictly to the right;
- different → the phase has already changed → the break is at `i` or to the left.

That is a monotone predicate. The wish is granted.

## What data structure or technique provides that?

**Binary search over the even indices only**, with `low` and `high` both maintained even. No
data structure at all — just three integers, which is what makes the O(1) space requirement
satisfiable.

The "even indices only" restriction is the part worth dwelling on, because it is what makes
the comparison *uniform*. Suppose you did not restrict, and probed an arbitrary `mid`:

- if `mid` is even, its partner (under the intact-pairing hypothesis) is `mid + 1`;
- if `mid` is odd, its partner is `mid - 1`.

So you would have to branch on parity before you could even ask the question, and each branch
would need its own update rule. Every off-by-one in this problem comes from getting one of
those four combinations wrong. Instead, **snap `mid` down to the nearest even index**:

```
mid = (low + high) // 2
if mid % 2 == 1:
    mid -= 1
```

Now `mid` is always the *first* slot of a hypothetical pair, the question is always the same
one (`nums[mid] == nums[mid + 1]?`), and there is a single update rule per outcome. You have
traded a two-way parity branch for one subtraction, and the code stops having places to hide
bugs.

Snapping down rather than up matters too: `low` and `high` are both even (we will maintain
that), and `mid = (low + high) // 2` can land on an odd index, but snapping *down* keeps
`low <= mid < high`, so the window strictly shrinks. Snapping *up* could produce `mid == high`,
and then `high = mid` makes no progress and the loop hangs.

## What complexity does that remove?

It removes the linear scan entirely. Instead of `n` element visits we do one probe per halving
of the window.

- `Counter`: O(n) time, O(n) space — fails both requirements.
- XOR fold: O(n) time, O(1) space — fixes space, still fails time.
- Even-index binary search: **O(log n) time, O(1) space** — meets both.

Concretely at `n = 10^5`: the scans read 100,000 elements; the binary search reads about 17
pairs, i.e. roughly 34 array accesses. Both are instant at this size, but the gap is the point
of the exercise, and the requirement is what is being tested.

---

# 7. Optimal Approach

## Core Idea

Maintain a window `[low, high]` of **even** indices that is guaranteed to contain the single
element. Probe the even index `mid` in the middle:

- `nums[mid] == nums[mid + 1]` → the pair starting at `mid` is intact, so everything from `low`
  through `mid + 1` is complete pairs, and the single element is at `mid + 2` or later. Set
  `low = mid + 2`.
- `nums[mid] != nums[mid + 1]` → the phase has already changed at or before `mid`, so the
  single element is at `mid` or earlier. Set `high = mid`.

When `low == high` the window is one index wide and `nums[low]` is the answer.

## Why This Works

Both updates follow from the phase argument of section 4, and both preserve evenness:

- `low = mid + 2` is even because `mid` is even. And it is sound: if `nums[mid] == nums[mid+1]`
  then `mid` is the start of a genuine pair, which (given the "starts at even" phase holds for
  everything before the single element) means the single element cannot be at `mid` or
  `mid + 1`, nor anywhere before — because a break earlier would have shifted `mid` into the
  odd phase and the equality would have failed.
- `high = mid` is even because `mid` is. And it is sound: `nums[mid] != nums[mid + 1]` means
  index `mid` is not the first half of a pair, which can only happen at or after the phase
  change, i.e. the single element is at index `<= mid`.

Because `low` and `high` are always even and always straddle the answer, and the answer's index
is even (section 4), the window never has to represent an odd index at all.

## Invariant

**At the top of every iteration: `low` and `high` are both even, `0 <= low <= high <= n - 1`,
and the index `s` of the single element satisfies `low <= s <= high`.**

Two supporting facts keep the body safe:

- Because `low < high` (loop guard) and both are even, `high >= low + 2`. Since
  `mid = (low + high) // 2` snapped down to even satisfies `low <= mid <= high - 2`, the read
  `nums[mid + 1]` is always in bounds — indeed `mid + 1 <= high - 1 < n`. There is no
  index-out-of-range case to special-case.
- The window width `high - low` is even and strictly decreases every iteration (either `low`
  rises by at least 2, or `high` drops to `mid <= high - 2`), so the loop terminates and always
  lands on `low == high` rather than crossing.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `low = 0` and `high = len(nums) - 1`. Both are even: `0` trivially, and `n - 1` because
   `n` is odd.
2. While `low < high`:
3. &nbsp;&nbsp;Compute `mid = (low + high) // 2`.
4. &nbsp;&nbsp;If `mid` is odd, do `mid -= 1`. Now `mid` is the first slot of a hypothetical
   pair, and `low <= mid <= high - 2`.
5. &nbsp;&nbsp;Compare `nums[mid]` with `nums[mid + 1]`.
6. &nbsp;&nbsp;If they are **equal**, the pairing is intact through `mid + 1`, so set
   `low = mid + 2`.
7. &nbsp;&nbsp;If they **differ**, the phase has already broken, so set `high = mid`.
8. When the loop exits, `low == high` and that index holds the lone element. Return
   `nums[low]`.

Three details that are easy to get wrong and worth stating as you write them: `high` starts at
`n - 1` (not `n`), the snap is `mid -= 1` (down, never up), and the intact case advances by
**two** (not one), because a confirmed pair consumes two positions.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def singleNonDuplicate(self, nums: List[int]) -> int:
        low, high = 0, len(nums) - 1

        while low < high:
            mid = (low + high) // 2
            if mid % 2 == 1:
                mid -= 1          # snap onto the even index, i.e. a pair's first slot

            if nums[mid] == nums[mid + 1]:
                low = mid + 2     # pairing still intact here; the single one is right
            else:
                high = mid        # pairing already broken at or before mid

        return nums[low]
```

---

# 10. Optimal Complexity

## Time Complexity

**O(log n).** Let `w = high - low` be the window width, always even. On the `equal` branch the
new width is `high - (mid + 2)`; on the `differ` branch it is `mid - low`. Since `mid` is the
midpoint snapped down to an even index, both `mid - low` and `high - mid` are at most
`w/2 + 1`, so each iteration leaves a window of at most about half the previous width. Starting
from `w = n - 1` and stopping at `w = 0`, the number of iterations is `O(log n)`.

The verification script measures this directly rather than trusting the argument: at
`n = 99999` (the largest odd length within `1 <= n <= 10^5`), and for the single element placed
at the front, the back, the middle and either side of the middle, the loop takes at most **20
iterations** — consistent with `log2(99999) ≈ 16.6` plus the snapping slack. Each iteration
does one integer division, one parity test, two array reads and one assignment, all O(1).

Note this is a *worst-case* bound, not amortized and not expected: there is no hashing here and
no charging argument. Every input of length `n` takes O(log n) steps.

## Space Complexity

**O(1) auxiliary**, as the statement demands. Three integers — `low`, `high`, `mid` — regardless
of `n`. The input is neither copied nor mutated, and the loop is iterative, so there is no call
stack to grow.

---

# 11. Why Is This Optimal?

**Time: yes, with a defensible lower bound.** Any correct algorithm must perform Ω(log n)
probes in the worst case. The intuition is an information-theoretic counting argument: the
single element can sit at any of the `k + 1 = (n + 1)/2` even indices, and those are all
distinguishable inputs requiring distinct outputs. Each probe of the array returns one of a
small number of outcomes that the algorithm branches on, so a decision tree of depth `d`
distinguishes at most a constant-branching `c^d` inputs. To separate `(n + 1)/2` possibilities
we need `d = Ω(log n)`. Our algorithm achieves `O(log n)`, so it is optimal up to constant
factors.

**Space: yes, trivially.** O(1) is mandated and O(1) is achieved; you cannot use less than
constant space.

Worth naming the tradeoff honestly: the XOR fold is *simpler*, equally constant-space, and in
practice at `n = 10^5` runs in well under a millisecond. If this were an unsorted array, or if
the "exactly twice" guarantee were weakened to "an even number of times", XOR would be the
right answer and binary search would not apply at all. The binary search is optimal for *this*
statement because the statement explicitly buys the O(log n) requirement with the sortedness
guarantee.

---

# 12. Correctness Reasoning

**It terminates.** Let `w = high - low`. Initially `w = n - 1 >= 0`, and `w` is always even
because `low` and `high` are always even (established below). While the loop runs, `w >= 2`.
Snapping down gives `low <= mid <= high - 2`. On the equal branch the new `low` is `mid + 2`,
so `w` decreases by at least 2. On the differ branch the new `high` is `mid <= high - 2`, so
again `w` decreases by at least 2. A non-negative even integer that strictly decreases must
reach 0, at which point `low == high` and the loop exits.

**Evenness is preserved.** `low` starts at `0` and `high` starts at `n - 1`, which is even
because `n = 2k + 1`. `mid` is forced even by the snap. `mid + 2` and `mid` are then both even.
So evenness holds at every step, by induction. This matters because the whole phase argument is
stated over even indices; if `low` ever became odd, the comparison `nums[mid] == nums[mid + 1]`
would be asking about a *different* pairing and the conclusions would be wrong.

**Every read is in bounds.** Inside the loop `low < high`, both even, so `high >= low + 2`.
Then `mid <= (low + high)//2 <= high - 1`, and since `mid` is even while `high` is even,
`mid != high - 1`, so in fact `mid <= high - 2`. Therefore `mid + 1 <= high - 1 <= n - 2 < n`.
No bounds check is needed.

**It never discards the answer.** Let `s` be the index of the single element; `s` is even
(section 4). Assume the invariant `low <= s <= high` holds at the top of an iteration.

- If `nums[mid] == nums[mid + 1]`: I claim `s > mid + 1`, hence `s >= mid + 2` and the new
  window still contains `s`. Suppose instead `s <= mid`. Since `s` and `mid` are both even and
  everything strictly after `s` is paired starting at the odd index `s + 1`, index `mid` (even,
  `> s`) is the *second* slot of the pair `(mid - 1, mid)`, so `nums[mid] != nums[mid + 1]` —
  contradiction. And `s = mid` is impossible for the same reason: the single element at `mid`
  cannot equal `nums[mid + 1]`, since that would be a second copy. So `s >= mid + 2`.
- If `nums[mid] != nums[mid + 1]`: I claim `s <= mid`, so the new window `[low, mid]` still
  contains `s`. Suppose instead `s > mid`. Then everything from `low` up to `s - 1` is complete
  pairs starting at even indices, and `mid` is even with `mid < s`, so `mid` is the first slot
  of a genuine pair and `nums[mid] == nums[mid + 1]` — contradiction.

The invariant therefore survives every iteration. Since the loop exits with `low == high` and
the invariant gives `low <= s <= high`, we have `s == low` and `nums[low]` is the single
element.

**The `n = 1` case.** `low = high = 0`, the loop body never runs, and `nums[0]` is returned —
which is correct, since the only element is the lone one.

**No assumption about value magnitudes or gaps.** Nothing above compared values for ordering;
only equality of adjacent entries was used. So dense values, sparse values and zero are all
handled identically.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, `n = 1` | `[7]` | A `do/while` or a loop guard that forces at least one probe, then reads `nums[1]` → IndexError | `low == high == 0` so the loop never runs; returns `nums[0]` |
| Single element at index 0 | `[2, 3, 3]` | Omitting the snap, or snapping **up**: `mid = 1` pairs indices 1 and 2, `low` jumps to 3, and `return nums[3]` raises IndexError | Snapping down makes `mid = 0`; `nums[0] != nums[1]` sets `high = 0` and the window closes on the answer |
| Single element at the last index | `[1, 1, 2]` | `low = mid + 1` instead of `mid + 2` — `low` lands on an odd index, the same pair is re-confirmed forever, **infinite loop** | `low = mid + 2` consumes the whole confirmed pair, so the window strictly shrinks and closes on `n - 1` |
| Single element dead centre | `[1, 1, 2, 3, 3]` | Snapping `mid` **up**: `mid` can reach `high`, `high = mid` makes no progress → infinite loop. Separately, `high = mid - 2` overshoots and returns `1` | Snap down, guaranteeing `low <= mid <= high - 2`; and `high = mid` keeps `mid` itself in play |
| Value 0 present | `[0, 1, 1]` and `[0, 0, 5]` | Using a falsy sentinel like `if not answer` to detect "unset" | Nothing is ever tested for truthiness; only index arithmetic and equality |
| Wide gaps between values | `[0, 0, 100000]` | Comparing values by *order* (e.g. `nums[mid] < nums[mid+1]`) and assuming consecutive values | Only equality of adjacent entries is tested; gaps are irrelevant |
| Maximum size | 99,999 elements | Any O(n) scan, or a recursive binary search that risks stack depth | ≤ 20 iterations measured, iterative, three integers |

---

# 14. Dry Run the Optimal Solution

`nums = [1, 1, 2, 3, 3, 4, 4, 8, 8]`, `n = 9`, single element `2` at index 2.

| iter | low | high | raw mid | snapped mid | nums[mid] | nums[mid+1] | equal? | action |
| ---: | --: | ---: | ------: | ----------: | --------: | ----------: | ------ | ------ |
| 1 | 0 | 8 | 4 | 4 | 3 | 4 | no | phase already broken → `high = 4` |
| 2 | 0 | 4 | 2 | 2 | 2 | 3 | no | still broken → `high = 2` |
| 3 | 0 | 2 | 1 | **0** | 1 | 1 | yes | intact pair → `low = 0 + 2 = 2` |
| — | 2 | 2 | — | — | — | — | — | `low == high`, exit; return `nums[2] = 2` |

Iteration 3 is the one to watch: the raw midpoint `1` is odd, and snapping it down to `0` turns
"is index 1 paired with index 2?" — a meaningless question, since index 1 is a *second* slot —
into "is index 0 paired with index 1?", which is the question the phase argument is about.

Worth being precise about what the snap buys, because it is easy to overstate. On *this* input
an unsnapped version survives: `nums[1] != nums[2]` pushes `high` to 1, an odd index, breaking
the invariant — and then the answer comes out right anyway, by luck. The luck runs out on
official Example 2, `nums = [3, 3, 7, 7, 10, 11, 11]`:

| iter | low | high | raw mid (no snap) | nums[mid] | nums[mid+1] | equal? | action |
| ---: | --: | ---: | ----------------: | --------: | ----------: | ------ | ------ |
| 1 | 0 | 6 | 3 | 7 | 10 | no | `high = 3` |
| 2 | 0 | 3 | 1 | 3 | 7 | no | `high = 1` |
| 3 | 0 | 1 | 0 | 3 | 3 | yes | `low = 2` |
| — | 2 | 1 | — | — | — | — | exit; returns `nums[2] = 7` — **wrong**, the answer is 10 |

That is the useful lesson: the missing snap does not fail loudly, it fails on the second
official example. Which is a good argument for running both examples rather than one.

A second correct trace, with the single element at the very end — `nums = [3, 3, 7, 7, 10]`:

| iter | low | high | raw mid | snapped mid | nums[mid] | nums[mid+1] | equal? | action |
| ---: | --: | ---: | ------: | ----------: | --------: | ----------: | ------ | ------ |
| 1 | 0 | 4 | 2 | 2 | 7 | 7 | yes | `low = 4` |
| — | 4 | 4 | — | — | — | — | — | exit; return `nums[4] = 10` |

---

# 15. How I Would Explain This While Coding

> "The array's sorted and everything is doubled except one, so the pairs are adjacent and the
> length is odd. Easy answers first: count with a dictionary, that's O(n) time and O(n) space;
> or XOR the whole array, since equal values cancel — O(n) time, O(1) space. Both are out
> because the problem wants O(log n), which means I have to skip elements, which means binary
> search, which means I need something monotone to search on.
>
> The values won't give me that — one value looks like any other. But the indices will. Before
> the odd one out, every pair starts at an even index. After it, everything's shifted by one,
> so every pair starts at an odd index. So 'is `nums[i]` equal to `nums[i+1]` for even `i`' is
> true on a prefix and false on a suffix — that's my predicate, and I want the first even index
> where it fails.
>
> I'll binary search with `low` and `high` both even. I take the midpoint and, if it's odd, I
> subtract one to snap it onto a pair's first slot — that way the comparison I make is always
> the same question and I don't need a parity branch. If `nums[mid] == nums[mid+1]` that pair
> is intact, so everything up to `mid+1` is fine and I jump `low` to `mid+2`. Otherwise the
> break is at or before `mid`, so `high = mid`. Loop until they meet, then return `nums[low]`.
> Three integers, so O(1) space, and each step halves the window, so O(log n)."

---

# 16. How I Should Code It in an Interview

1. Write `low, high = 0, len(nums) - 1` and say out loud "`n` is odd, so `high` is even" — that
   sentence is the one that makes the rest of the code legal.
2. Loop `while low < high:` — strict, so the exit condition is `low == high` and the answer is
   pinned to a single index.
3. Compute `mid = (low + high) // 2` and **immediately** snap: `if mid % 2 == 1: mid -= 1`.
   Write the snap on the line after the midpoint, before any array access, so there is no
   window in which an odd `mid` gets used.
4. Compare `nums[mid] == nums[mid + 1]` — this is the only array access in the function, and
   it is always asking the same question because of step 3.
5. Equal → `low = mid + 2`. Different → `high = mid`.
6. `return nums[low]` — the **value**, not the index.

Order-of-operations traps that actually bite here:

> **Snap down, never up.** If you write `if mid % 2: mid += 1`, then `mid` can equal `high`,
> the differ branch sets `high = mid`, nothing changes, and the loop spins forever —
> `[1, 1, 2, 3, 3]` hangs. Snapping down guarantees `mid <= high - 2`, so the window strictly
> shrinks on both branches. (On `[2, 3, 3]` snapping up instead throws IndexError, since
> `mid + 1` reaches index 3.)

> **Advance by two, not one.** `low = mid + 1` lands `low` on an odd index, which invalidates
> the "pairs start at even indices" premise. It does not merely give a wrong answer — the same
> pair gets re-confirmed forever and the function hangs. `[1, 1, 2]` is the smallest input that
> shows it. Confirming a pair consumes *two* positions, so skip two.

> **`high = mid`, not `mid - 2`.** The differ branch has only proved the break is at or
> *before* `mid`; `mid` itself is still a candidate. `high = mid - 2` skips right past it and
> returns `1` on `[1, 1, 2, 3, 3]`. The near-miss `high = mid - 1` is more interesting: it is
> equally unjustified, but it happens to be *masked*, because the answer is read off `low` and
> `low` only ever advances past confirmed pairs — see section 18. Write `high = mid` because
> it is what you can prove, not because the alternative always breaks.

> **`high` starts at `n - 1`.** Starting at `n` makes `high` odd, so the invariant is broken
> from line one and every later argument is void.

> **Return `nums[low]`, not `low`.** The question asks for the element.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [3, 3, 7, 7, 10, 11, 11]        (official Example 2)
Expected: 10
The single cheapest test for a missing `mid` snap: an unsnapped version walks
high 6 -> 3 -> 1, exits with low = 2, and returns 7. Note that Example 1 does NOT catch
this — run both.
```

```text
nums = [1]
Expected: 1
Minimum legal input. Catches any loop shape that probes before checking low < high, which
would read nums[1] and raise IndexError.
```

```text
nums = [2, 3, 3]
Expected: 2
Answer at index 0. Catches an unsnapped mid (which pairs indices 1 and 2, sets low = 3, and
raises IndexError on `return nums[3]`) and catches snapping UP (mid becomes 2, so nums[3]
raises immediately).
```

```text
nums = [1, 1, 2]
Expected: 2
Answer at the final index. Catches `low = mid + 1`: low lands on an odd index, the pair at
0 is re-confirmed every iteration, and the function never terminates. A hang is easy to miss
if you only eyeball outputs, so give this one a timeout.
```

```text
nums = [1, 1, 2, 3, 3]
Expected: 2
Answer dead centre. Catches snapping UP (infinite loop: mid reaches high, and high = mid
makes no progress) and catches `high = mid - 2`, which overshoots the answer and returns 1.
```

```text
Exhaustive: for every odd length up to ~121, place the single element at every legal
position and check all of them.
Expected: the planted value, every time.
Stronger than any hand-picked list — every off-by-one in the snap or in the low/high updates
shows up somewhere in that grid. It is what the verification script runs, twice: once with
densely packed values and once with widely spaced ones.
```

---

# 18. Common Interview Mistakes

- **Reaching for XOR and stopping there.** It is a correct O(n)/O(1) answer and it is worth
  saying — but the statement asks for O(log n), and offering XOR as the final answer means you
  did not read the requirement. Present it as a baseline you are about to beat.
- **Trying to binary search on the values.** "If `nums[mid] > mid` then..." style reasoning
  works for problems like *Missing Number* where values encode positions. Here values are
  arbitrary and only equality matters; any comparison using `<` or `>` between values is a sign
  you are solving a different problem.
- **Not snapping `mid`, and branching on parity instead.** It is doable — `partner = mid + 1 if
  mid % 2 == 0 else mid - 1` — but it doubles the number of update rules and is where the
  off-by-ones live. The snap collapses four cases into two.
- **Snapping up.** Produces `mid == high`, and the `high = mid` branch then makes no progress:
  an infinite loop on `[1, 1, 2, 3, 3]`, which in an interview reads much worse than a wrong
  answer.
- **`low = mid + 1` after confirming a pair.** Breaks the evenness invariant and hangs on
  `[1, 1, 2]` — the pair at index 0 is confirmed over and over.
- **`high = mid - 2`.** Excludes `mid`, which the differ branch never ruled out. Returns `1`
  on `[1, 1, 2, 3, 3]`.
- **`high = mid - 1`, and then believing it is fine because the tests pass.** This one is worth
  singling out. It is just as unjustified as `mid - 2` — the differ branch proves only that the
  break is at or *before* `mid` — yet it survives an exhaustive sweep of every position for
  every odd length up to 799, plus 20,000 randomised well-formed inputs. The reason is that the
  answer is read from `low`, never from `high`, and `low` only ever advances past a *confirmed*
  pair, so `low <= s` always holds; `high` sliding one too far just ends the loop early at the
  right place. Passing tests is not the same as having an argument, and here the two come
  apart. Write the update you can justify.
- **Forgetting that `n` is odd** and initialising `high = len(nums)`. Everything downstream
  assumes `high` is even.
- **Recursing.** A recursive binary search is fine logically but costs O(log n) stack frames,
  which technically violates the O(1) space requirement. Say why you chose the iterative form.
- **Returning the index.** The problem asks for the element.

---

# 19. Pattern Recognition

## Main Pattern

**Binary search on a structural invariant** — searching for the first index at which a
*positional* property (here, pair-to-index parity alignment) stops holding, rather than
searching for a value.

## What clues should make me think of it?

- The problem **states an O(log n) requirement** on an array that is sorted or otherwise
  regular. That is a direct instruction to find a monotone predicate; it is rarely a hint you
  need to infer.
- The array has a **regular repeating structure** — pairs, triples, "every index equals its
  value", "the first `k` are rotated" — and exactly one place where the regularity breaks.
- The thing you are looking for is characterised by **"the first position where X becomes
  true"**, and X is checkable locally from one or two array reads.
- Values themselves are **not** ordered in a way that identifies the answer, so a classic
  "search for a value" binary search does not apply.

## When should I NOT use this pattern?

- **When the structural property is not monotone.** If elements could appear an even number of
  times greater than two, or if the array were unsorted, "pairs start at even indices" is not
  false-then-true and binary search silently returns garbage. XOR is the correct answer in that
  world.
- **When the input is not guaranteed well-formed.** Binary search never inspects most of the
  array, so it cannot detect that the promise was violated. If you must validate, you are back
  to O(n).
- **When an O(n) scan is acceptable.** Without the stated O(log n) requirement, XOR is shorter,
  more robust to weakened guarantees, and obviously correct. Do not use a delicate binary search
  where a robust linear one suffices.

## Related pattern

The nearest siblings are *Find Minimum in Rotated Sorted Array* and *Search in Rotated Sorted
Array*, where the property being binary-searched is "am I in the first sorted run or the
second" — again positional structure rather than a value comparison against a target. *First
Bad Version* is the same skeleton stripped bare: find the first index where a monotone
predicate flips. And *Missing Number* / *Find the Duplicate Number* are the cousins where the
predicate genuinely does come from values-versus-indices, which is exactly the reasoning to
avoid importing here.

---

# 20. Interview Follow-Ups

**"What if the array were not sorted?"**
Binary search dies immediately — there is no monotone structure left. XOR still works and is
still O(n) time, O(1) space, because it never depended on position. This is the cleanest
demonstration of why XOR is worth mentioning rather than skipping.

**"What if every other element appeared three times instead of twice, with one appearing
once?"**
XOR no longer cancels (`x ^ x ^ x = x`). Two standard answers: sum the bits at each of the 32
positions modulo 3 and reassemble the value, giving O(32n) time and O(1) space; or, since the
array is sorted, binary search on blocks of three — probe `mid` snapped down to a multiple of
3 and check whether `nums[mid] == nums[mid + 2]`. Same idea, modulus 3 instead of 2.

**"What if two elements appeared once instead of one?"**
XOR of everything gives `a ^ b`. Take any set bit of that result — it is a bit where `a` and `b`
differ — and partition the array by that bit, XORing each half separately to recover `a` and
`b`. O(n) time, O(1) space. On a sorted array you could also binary search for the *first*
break, take that element, then binary search the remaining suffix, but the parity argument gets
fiddly and the bit trick is cleaner.

**"Return the index instead of the value."**
`return low` instead of `return nums[low]`. The algorithm already computes the index; the value
is the derived quantity, not the other way around.

**"Can you do it without the `mid % 2` check?"**
Yes — use `mid ^ 1` as the partner index, which maps even→`mid+1` and odd→`mid-1` in one
operation. That is section 21, and it removes the snap at the cost of a slightly less obvious
loop.

**"What is the constant-factor cost of binary search versus XOR at `n = 10^5`?"**
XOR does 100,000 array reads with perfect cache locality and no branching; binary search does
about 34 reads that are cache-hostile and branch-unpredictable. XOR may well be *faster* in
wall-clock terms at this size. Say this — recognising when an asymptotically better algorithm
is not practically better is a senior-level observation. The O(log n) requirement is about
demonstrating the technique, and it becomes genuinely decisive once `n` is large enough or the
array lives somewhere expensive to read.

---

# 21. Alternative Optimal Approach

**Partner index via `mid ^ 1`.** Instead of snapping `mid` onto an even index, compute the
index of `mid`'s *partner slot* directly: XOR with 1 maps `0↔1`, `2↔3`, `4↔5`, and so on. So
`mid ^ 1` is `mid + 1` when `mid` is even and `mid - 1` when `mid` is odd — exactly the other
half of `mid`'s hypothetical pair, whatever parity `mid` has.

```python
from typing import List


class Solution:
    def singleNonDuplicate(self, nums: List[int]) -> int:
        low, high = 0, len(nums) - 1

        while low < high:
            mid = (low + high) // 2
            # mid ^ 1 is mid's partner slot: even -> mid+1, odd -> mid-1.
            if nums[mid] == nums[mid ^ 1]:
                low = mid + 1     # mid's pair is intact, so the single one is right
            else:
                high = mid

        return nums[low]
```

- Time: **O(log n)** — same halving, and now every iteration halves cleanly since there is no
  snapping slack.
- Space: **O(1)** — same three integers.

How it differs: because the parity question is folded into `mid ^ 1`, `low` and `high` are no
longer required to be even, so the update is the textbook `low = mid + 1` / `high = mid`. That
makes it shorter and arguably harder to get wrong once you trust `mid ^ 1` — but it also makes
the *reason* it works less visible, and "why does XOR with 1 give the partner?" is a question
you must be ready to answer instantly. `mid ^ 1` flips only the lowest bit, and the lowest bit
is precisely what distinguishes the two slots of a pair.

Which to write in an interview: the even-snap version narrates better, because each line maps
onto a sentence of the phase argument. Mention `mid ^ 1` afterwards as the tightening. Both are
verified against the same exhaustive test grid.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Binary search for the first index where a positional invariant (pair-index parity)
breaks
**Brute Force:** `Counter` the values, return the one with count 1
**Brute Time:** O(n) expected, O(n) space — and the XOR fold fixes the space but not the time
**Bottleneck:** Both baselines read all `n` elements; the stated O(log n) forbids that, and the
values offer no monotone predicate to search on
**Key Insight:** `n` is odd and the single element sits at an even index; before it every pair
starts on an even index, after it every pair starts on an odd one. `nums[i] == nums[i+1]` for
even `i` is true-then-false — a monotone predicate over positions, not values.
**Optimal Algorithm:** `low, high = 0, n-1` (both even); `mid = (low+high)//2` snapped **down**
to even; equal → `low = mid + 2`; different → `high = mid`; return `nums[low]`
**Optimal Time:** O(log n) — window width strictly halves each iteration (≤ 20 steps at
`n = 99999`)
**Optimal Space:** O(1) — three integers, iterative, no recursion
**Invariant:** `low` and `high` are always even and always bracket the single element's index
**Main Edge Case:** `n = 1` (`[7]` → loop never runs) and the single element at index 0
(`[2, 3, 3]` → `high = mid`, never `mid - 1`)
**Main Coding Trap:** Snap `mid` **down**, advance by **two** on a match, and set
`high = mid` (not `mid - 1`)

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no Python or
notebook files. A search by problem title, by LeetCode slug (`single-element-in-a-sorted-array`)
and by normalised filename found no implementation to compare against.

If a solution appears here later, the five things to check are: (a) is it O(log n), or a scan
in disguise, (b) is `mid` snapped **down** to even (or is `mid ^ 1` used), never up, (c) does
the intact-pair branch advance by **two**, (d) is the break branch `high = mid` rather than
`mid - 1`, and (e) does it return `nums[low]` rather than `low`. A quick way to smoke-test any
candidate implementation: run it over every odd length up to ~121 with the single element at
every legal position, exactly as the verification script does.
