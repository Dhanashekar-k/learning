# 07 — Prefix Sums, Difference Arrays & Range Techniques

> There is exactly **one** idea in this file and it is a sentence long: *if an operation has
> an inverse, you can precompute every cumulative value once and answer any range in O(1) by
> cancelling.* Sum has an inverse (subtraction). XOR has an inverse (itself). Min does not,
> which is why min is not in this file and is in **28** instead.
>
> Everything else is bookkeeping — but the bookkeeping is where the marks are lost. Two
> specific pieces of bookkeeping carry most of this file's weight:
>
> 1. **The `+1` shift.** `pre` has length `n+1`, not `n`. This is not a convention, it is what
>    makes `i = 0` stop being a special case. §0.2 shows the exact silent wrong answer Python
>    gives you when you skip it.
> 2. **The difference array** — the inverse operator. Prefix sums make *range queries* free at
>    the cost of expensive updates; difference arrays make *range updates* free at the cost of
>    an O(n) materialise. They are duals, and knowing which one a problem wants is usually the
>    whole solve. This half of the file is the part with no coverage anywhere else in the
>    knowledge base, so it gets the fullest treatment.
>
> The third theme is **transform, then prefix**. The prefix machinery never changes; the
> creativity is entirely in what you feed it. Map `0 → -1` and "equal counts" becomes "sum 0".
> Map values to their residue mod k and "divisible" becomes "equal". Map vowels to bits and
> "all counts even" becomes "equal masks". Once you see that, a dozen apparently unrelated
> mediums collapse into one problem.

---

## Recognition card

**Structure in one line:** one O(n) pass that stores every *cumulative* value, so a range
aggregate becomes the difference of two stored values — plus its inverse, the **difference
array**, which stores *deltas* so a range update becomes two point writes.

**The invariant.** With `⊕` an associative operation that has an inverse `⊖`, and `e` its
identity:

```
pre[0] = e,   pre[i+1] = pre[i] ⊕ a[i]          (so pre[i] aggregates a[0 .. i-1])
  ⇒   a[i] ⊕ … ⊕ a[j]  =  pre[j+1] ⊖ pre[i]
```

The dual invariant, for difference arrays: `a[i] = diff[0] + diff[1] + … + diff[i]` holds at
all times. So writing to `diff[k]` shifts the whole **suffix** `a[k..]`, and two writes
bracket exactly one range.

**Signals in the problem statement**
- "sum of the subarray", "range sum query", "you are given `q` queries `[l, r]`"
- "the array **does not change**" / "immutable" (the licence to precompute)
- "**how many subarrays** such that …", "**longest/shortest** subarray such that …"
- "divisible by k", "equal number of 0s and 1s", "every vowel an even number of times", "XOR"
- "**add `val` to every element between `l` and `r`**", "return the array after all operations"
- "at no point may the total exceed C", "how many integer points are covered by some interval"
- `n, q ≤ 10^5` — the shape of a problem that wants O(n + q), not O(nq)

**Anti-signals — looks like a prefix sum, is not**

| Looks like | Actually |
|---|---|
| "minimum / maximum of every range" | `min` has **no inverse**: `premin[j+1]` and `premin[i]` do not determine `min(a[i..j])` (§2.2 has the two-array counterexample). → sparse table / segment tree, file **28**, or monotonic deque, file **11** |
| "the array is updated **between** queries" | every `pre[t]` for `t > p` is stale after a point write at `p`; rebuilding is O(n) per update → Fenwick tree, file **28** |
| "shortest subarray with sum ≥ k, values may be **negative**" | `pre` is not monotone, so binary search is illegal → prefix sums **plus** a monotonic deque, LC 862 (§2.4) |
| "sub**sequence**", "any subset" | prefix sums address *contiguous* ranges only → DP, files **23**/**24** |
| "count **distinct** values in `[l, r]`" | distinct-count is not `f(pre[j]) ⊖ f(pre[i])` — it is not decomposable at all → Mo's algorithm / offline BIT, files **28**/**31** |
| "maximum sum subarray" (LC 53) | Kadane is O(1) space; the prefix form (`max(pre[j] - min pre[i<j])`) also works but needs no hash map — reaching for a map here is a tell |
| "at most k distinct characters" | that's a window predicate, not a cancellable aggregate → sliding window, file **06** |
| "product of a range, with zeros" | division is not total on ℤ — `pre[j]//pre[i]` raises `ZeroDivisionError` (§2.3) |

**Cost table**

| Operation | Cost | Reason |
|---|---|---|
| build `pre` | O(n) time, O(n) space | one `+` per element, one cell per element |
| build with `itertools.accumulate` | O(n), ~4× faster constant | the loop body runs in C, not bytecode |
| range aggregate query | O(1) | one subtraction, two array reads |
| point update **then** query | O(n) | the whole suffix of `pre` is stale; only a rebuild fixes it |
| "count subarrays with property P" via hash map | O(n) time, O(n) space | one dict read + one dict write per index, O(1) expected each; ≤ `n+1` distinct prefix values are stored |
| difference array: one range update | **O(1)** | exactly two writes, `diff[l] += v` and `diff[r+1] -= v` |
| difference array: materialise | O(n) | one prefix-sum sweep |
| `m` range updates over `n` cells | O(n + m) | vs O(n·m) elementwise — measured ~1750× at n = m = 2·10⁴ (§Pattern 6) |
| event sweep over `m` intervals | O(m log m) | the sort dominates; the sweep itself is one pass |
| 2-D prefix build / query | O(mn) / O(1) | 3 adds per cell; 4 reads per query (inclusion–exclusion) |
| 2-D difference: update / materialise | O(1) / O(mn) | 4 corner writes; two prefix passes (rows, then columns) |

**Template skeleton**

```python
from itertools import accumulate

def prefix(a):                       # pre[i] = sum of a[:i]; pre[0] = 0 is the whole trick
    return list(accumulate(a, initial=0))

def range_sum(pre, i, j):            # inclusive a[i..j]
    return pre[j + 1] - pre[i]       # no special case at i == 0

def apply_range_updates(n, updates): # updates: (l, r, v), inclusive
    diff = [0] * (n + 1)             # n+1 so that r == n-1 makes r+1 == n legal
    for l, r, v in updates:
        diff[l] += v                 # +v from l onwards
        diff[r + 1] -= v             # cancel it from r+1 onwards
    return list(accumulate(diff))[:n]

pre = prefix([3, 1, 4, 1, 5])
assert pre == [0, 3, 4, 8, 9, 14]
assert range_sum(pre, 1, 3) == 1 + 4 + 1
assert apply_range_updates(5, [(1, 3, 2), (0, 0, 7)]) == [7, 2, 2, 2, 0]
```

---

## Trick index

The inventory of *moves*. Scan this when stuck; each line is meant to fire on its cue.

1. **Build `pre` with a leading identity** (`pre[0] = 0`, `pre[i+1] = pre[i] + a[i]`) — reach
   for it the instant a question mentions the sum of a *contiguous* segment, so that
   `sum(a[i..j]) = pre[j+1] - pre[i]` has no special case at `i = 0`.
2. **Seed the prefix→map with `{0: 1}` (counts) or `{0: -1}` (indices)** — reach for it
   whenever a valid subarray may start at index 0. It is trick 1's sentinel wearing a hash map.
3. **Choose the map's *value* from the question's verb**: a **count** for "how many", the
   **earliest** index for "longest", the **latest** index for "shortest", mere presence for
   "does one exist" — reach for it as soon as you have decided the key.
4. **Map the values to ±1** — reach for it when the property is "equal numbers of two things"
   (0s and 1s, A's and B's, up-moves and down-moves); equality becomes "sum == 0".
5. **Take prefixes mod k** — reach for it on "divisible by k" / "sum ≡ r (mod k)". In Python
   `%` already returns a non-negative residue, so the `((x % k) + k) % k` fix-up other
   languages need is dead code here.
6. **Add a distance guard `j - i >= L` before accepting a hit** — reach for it when the
   problem demands a minimum subarray length (LC 523's "size **at least two**").
7. **Swap `+`/`-` for `^`** — reach for it when the aggregate is XOR. XOR is its own inverse,
   so `pre[j+1] ^ pre[i]` *is* the range XOR; nothing else changes.
8. **Encode "which of ≤ 26 things currently has an odd count" as a bitmask, one XOR per
   character** — reach for it on "every X appears an even number of times".
9. **Look for `pre[i] == pre[j]` instead of a difference** — reach for it whenever the target
   is the identity (sum 0, XOR 0, equal counts, mask 0); the map key is the prefix value itself.
10. **`diff[l] += v; diff[r+1] -= v`, then one prefix sweep** — reach for it when many range
    updates all land before any query.
11. **Allocate `diff` with length `n+1`** — reach for it *always*; it makes `r == n-1` legal
    and you simply discard the last cell.
12. **Ask "is the right end inclusive?" before writing `r+1`** — reach for it every single
    time. Half-open ranges (LC 1094's drop-off point) use `diff[r] -= v`, with **no** `+1`.
13. **Convert 1-indexed statements at the boundary** (`diff[first-1] += s; diff[last] -= s`) —
    reach for it when the statement labels things `1..n` (LC 1109's flights).
14. **Sweep the diff array checking a running condition, never materialising it** — reach for
    it when the question is "does the running total ever exceed C?" rather than "what is the
    final array?".
15. **Count positions where the running value is > 0** — reach for it on "how many integer
    points are covered by at least one interval".
16. **Turn the diff array into a sorted event list `(x, +v), (x_end, -v)`** — reach for it when
    coordinates reach 10⁹ or are not integers, so an array of that size cannot exist.
17. **Sort events as bare `(x, delta)` tuples** — reach for it for **half-open** intervals:
    `-1 < +1`, so at a shared coordinate ends are processed before starts, for free.
18. **Use `(l, +1)` and `(r+1, -1)` for closed integer intervals** — reach for it when both
    endpoints are inclusive; the `+1` deletes the tie-breaking question entirely.
19. **Coordinate-compress, then weight each gap by `xs[i+1] - xs[i]`** — reach for it when the
    answer is a covered *length* rather than a count of points.
20. **Keep the difference array in a `dict` and sort its keys per query** — reach for it in
    online/streaming interval problems (LC 732) where you cannot pre-size an array.
21. **2-D prefix by inclusion–exclusion** (`P[i+1][j+1] = P[i][j+1] + P[i+1][j] - P[i][j] +
    a[i][j]`) — reach for it for repeated submatrix sums.
22. **2-D difference: four corner deltas with signs `+ - - +`** — reach for it for many
    submatrix updates. It is the 1-D trick applied once per axis.
23. **Fix a pair of columns, collapse each row to one number, then run the 1-D prefix+hash-map
    routine** — reach for it on "count submatrices summing to target" (LC 1074): it turns one
    4-index search into O(n²) copies of a 1-D problem you already know.
24. **Prefix product to the left × suffix product to the right** — reach for it on "product of
    everything except self" when division is banned *or* zeros are possible.
25. **Prefix-max and suffix-max arrays** — reach for it when each index's answer needs "the
    best to my left" and "the best to my right" simultaneously (LC 42).
26. **Keep a single running prefix, no array** — reach for it when only the aggregate *so far*
    matters and no past prefix is ever re-read (LC 121, LC 724). O(1) space instead of O(n).
27. **Per-symbol running-count arrays `cnt[c][i]`** — reach for it for O(1) "how many `c` in
    `s[l..r]`" over a small fixed alphabet.
28. **Prefix sums of a *sorted* array** — reach for it on "sum of |a_i − a_j| over all j"
    (LC 1685): sortedness removes the absolute values, and each side becomes `v·k − prefix`.
29. **`bisect` on `pre`** — reach for it only when every value is ≥ 0, so `pre` is
    non-decreasing. One negative value and the search is silently wrong (§2.4).
30. **Stop at "point update **and** range query, interleaved"** — that is a Fenwick tree
    (file **28**), not a prefix array. Say so out loud in an interview; it is a recognition mark.
31. **Stop at a non-invertible aggregate (min, max, gcd, AND, OR)** — sparse table for a static
    array, monotonic deque for a sliding window. There is no `pre[j] ⊖ pre[i]` to write.
32. **Contribution counting**: "sum of `f` over all subarrays" = "for each element, `f` × the
    number of subarrays containing it" = `(i+1)·(n-i)` — reach for it when the sum ranges over
    *all* subarrays rather than asking you to find one.

---

# Part 0 — The two operators, and why they are inverses of each other

## 0.1 The identity, derived rather than quoted

Define the prefix array so that **`pre[i]` is the aggregate of the first `i` elements** — note
"first `i`", not "up to index `i`". That phrasing is the whole design:

```
pre[0] = 0                          (aggregate of zero elements = the identity)
pre[i+1] = pre[i] + a[i]
```

Unrolling, `pre[k] = a[0] + a[1] + … + a[k-1]`. Now take the range `a[i..j]` inclusive:

```
pre[j+1] = a[0] + … + a[i-1] + a[i] + … + a[j]
pre[i]   = a[0] + … + a[i-1]
--------------------------------------------------  subtract
pre[j+1] - pre[i] =                a[i] + … + a[j]
```

The subtraction cancels the shared head. That cancellation is the only thing happening in this
entire topic, and it requires the operation to **have an inverse** — remember that, because
§2.2 is about what happens when it doesn't.

```python
from itertools import accumulate

def prefix(a):
    pre = [0] * (len(a) + 1)
    for i, v in enumerate(a):
        pre[i + 1] = pre[i] + v      # pre[i+1] aggregates a[0..i]
    return pre

def range_sum(pre, i, j):            # inclusive
    return pre[j + 1] - pre[i]

a = [3, 1, 4, 1, 5, 9, 2, 6]
pre = prefix(a)
assert pre == [0, 3, 4, 8, 9, 14, 23, 25, 31]
assert range_sum(pre, 2, 4) == 4 + 1 + 5 == 10
assert range_sum(pre, 0, 7) == sum(a) == 31
assert range_sum(pre, 3, 2) == 0                 # empty range falls out for free
assert prefix(a) == list(accumulate(a, initial=0))
```

Two consequences worth naming:

- **`range_sum(pre, i, i-1) == 0`.** The empty range is handled by the arithmetic, not by an
  `if`. Code that special-cases empty ranges is code that built `pre` wrong.
- **`range_sum(pre, 0, n-1) == pre[n]`.** The total is just the last cell — no `sum()` call.

## 0.2 The sentinel: skip it and Python does not even raise

The tempting alternative is `pre[i] = a[0] + … + a[i]` — same length as `a`, no wasted cell.
Then the identity reads `sum(a[i..j]) = pre[j] - pre[i-1]`, which is correct *except* at
`i = 0`, where `pre[-1]` should mean "aggregate of nothing".

In C you get a segfault or a compiler warning. In Python, `pre[-1]` is the **last element** —
i.e. the total sum. No exception, no warning, just a wrong number:

```python
def prefix_nosentinel(a):
    p = list(a)
    for i in range(1, len(a)):
        p[i] += p[i - 1]
    return p

b = [1, 2, 3, 4]
p = prefix_nosentinel(b)
assert p == [1, 3, 6, 10]

# "sum(b[i..j]) = p[j] - p[i-1]"  -- looks fine, until i == 0
assert p[2] - p[0] == 5           # sum(b[1..2]) = 2 + 3 = 5   correct
assert p[2] - p[-1] == -4         # sum(b[0..2]) = 6 ... but Python reads p[-1] as p[3] = 10
assert sum(b[0:3]) == 6           # the truth
```

**Input `[1,2,3,4]`, query `sum(a[0..2])`. Wrong output `-4`. Right output `6`.** And because a
negative range sum is perfectly plausible on an array with negatives, this bug survives casual
testing. It is the single most common prefix-sum defect.

The fix is not "remember to write `if i == 0`". The fix is the extra cell, because the extra
cell *is* the `i == 0` case, computed once at build time instead of on every query.

The same sentinel reappears three more times in this file and it is worth pre-labelling all
three so you recognise it:

| Where | The sentinel | What it represents |
|---|---|---|
| `pre` array | `pre[0] = 0` | the aggregate of the empty prefix |
| hash-map patterns | `seen = {0: 1}` or `{0: -1}` | the empty prefix has value 0 and ends "before" index 0 |
| difference arrays | `diff` has length `n+1` | a legal place to cancel an update that runs to the last cell |

## 0.3 `accumulate`, and when the loop is still better

`itertools.accumulate` runs the fold in C. Use it by default:

```python
from itertools import accumulate
from operator import xor, mul

assert list(accumulate([3, 1, 4, 1, 5], initial=0)) == [0, 3, 4, 8, 9, 14]
assert list(accumulate([3, 1, 4, 1, 5])) == [3, 4, 8, 9, 14]        # no sentinel
assert list(accumulate([1, 3, 4, 8], xor, initial=0)) == [0, 1, 2, 6, 14]
assert list(accumulate([1, 2, 3, 4], mul, initial=1)) == [1, 1, 2, 6, 24]
assert list(accumulate([3, 1, 4], max)) == [3, 3, 4]                # prefix max
```

`initial=` requires Python 3.8+. Two cases where a hand loop still wins:

- You need the running value **and** to do something with it at each step (a dict update, a
  comparison). Then you are looping anyway, and materialising `pre` is wasted space — see
  trick 26.
- You need `pre` **and** the loop index in the same expression; `enumerate(accumulate(...))`
  is fine but rarely clearer.

## 0.4 The difference operator, and the duality

Define `D(a)[i] = a[i] - a[i-1]`, with `a[-1]` read as 0. Define `S(d)[i] = d[0] + … + d[i]`
(the *unshifted* prefix sum — length `n`, no sentinel, because here we are reconstructing `a`
rather than answering range queries). Then:

```python
def difference(a):
    prev = 0
    out = []
    for v in a:
        out.append(v - prev)
        prev = v
    return out

def integrate(d):
    run = 0
    out = []
    for v in d:
        run += v
        out.append(run)
    return out

a = [3, 1, 4, 1, 5]
assert difference(a) == [3, -2, 3, -3, 4]
assert integrate(difference(a)) == a          # S ∘ D = identity
assert difference(integrate(a)) == a          # D ∘ S = identity

import random
random.seed(0)
for _ in range(2000):                          # verified both directions on random inputs
    n = random.randint(0, 8)
    arr = [random.randint(-9, 9) for _ in range(n)]
    assert integrate(difference(arr)) == arr
    assert difference(integrate(arr)) == arr
```

`S` and `D` are **mutually inverse linear operators** — discrete integration and
differentiation. That is not decoration; it tells you exactly what each one buys and costs:

| | prefix sums (`S` precomputed) | difference array (work in `D`-space) |
|---|---|---|
| **cheap** | range **query** in O(1) | range **update** in O(1) |
| **expensive** | point update: O(n) rebuild | point query: O(n) sweep (or O(i) partial) |
| **shape of the problem** | array fixed, many queries | many updates, then read the array once |
| **the trick** | store cumulative values, subtract | store deltas, add up at the end |
| **both cheap?** | — | you need a Fenwick tree / segment tree → file **28** |

**The decision rule, in one line:** *do the queries come after all the updates?* If yes, one of
these two arrays solves it in O(n + q). If updates and queries are interleaved and both must be
sublinear, you are out of prefix-sum territory and into file 28. Saying that sentence out loud
in an interview is worth more than any implementation detail below.

## 0.5 What "invertible" actually requires

`pre[j+1] ⊖ pre[i]` needs `(values, ⊕)` to be a **group**: associative, with an identity, and
every element having an inverse. Check your aggregate against that before reaching for prefix:

| Aggregate | Group? | Range query by cancellation? |
|---|---|---|
| `+` on ints | yes (inverse `-x`) | ✅ |
| `^` (XOR) | yes — **every element is its own inverse** | ✅ `pre[j+1] ^ pre[i]` |
| `+` mod m | yes | ✅ (and Python's `%` is already non-negative) |
| `*` on ints | **no** — 0 has no inverse, and non-units don't divide evenly | ❌ (§2.3) |
| `*` mod p, p prime, no zeros | yes | ✅ with modular inverse — CP only, file **27** |
| `min` / `max` | no inverse | ❌ → sparse table (28) or monotonic deque (11) |
| `gcd` | no inverse | ❌ → sparse table (idempotent, so O(1) queries) |
| `AND` / `OR` | no inverse | ❌ → sparse table, or the bit-count sliding window in **26** |

Associativity alone gives you a **segment tree**; invertibility is the extra ingredient that
collapses it to two array reads. That is the actual dividing line between this file and 28.

---

# Part 1 — The patterns

## Pattern 1 — Static range aggregate (the identity, used directly)

> Covered in less depth here on purpose: file **04** (hashing) already carries LC 303 and the
> basic prefix-sum drill. What is worth re-reading is §1.3 — the two places the `+1` shows up —
> and the "running prefix, no array" variant, which is the version people forget exists.

### 1. Intuition, no code

You are asked the same *kind* of question many times about an array that never changes. Pay
once, up front, for a table of cumulative values; every question afterwards is a subtraction.
The mental image is a tape measure: you don't measure each segment from scratch, you read off
two marks and subtract.

### 2. Recognition — how to spot it in an unseen problem

Three properties must all hold:

- the array (or string) is **fixed** for the whole session — "immutable" in the title is a
  giveaway, so is a constructor that takes the array and separate query methods;
- the queried thing is **contiguous** (`nums[l..r]`, `s[l..r]`) — not a subsequence;
- the aggregate is **invertible** (§0.5) — sum, XOR, count-of-a-symbol; not min/max.

If there is only **one** query, prefix sums are wasted: `sum(nums[l:r+1])` is O(n) once, and
building `pre` is O(n) too. The pattern earns its keep when `q` queries would otherwise cost
O(nq).

**Where it looks applicable and is not:** LC 307 *Range Sum Query — Mutable*. Identical
interface to LC 303 with one extra method, `update(index, val)`. That single method destroys
the pattern: after an update, every `pre[t]` with `t > index` is wrong. With `n = q = 3·10⁴`
the rebuild-per-update solution is ~9·10⁸ operations. → Fenwick tree, file **28**.

### 3. Minimal template, derived from the invariant

The invariant is `pre[i] = sum(a[:i])`, `pre[0] = 0`. Two lines follow from it mechanically:

- the build must write `pre[i+1]`, not `pre[i]`, because index `i+1` is the one that "includes
  `a[i]`";
- the query must read `pre[right + 1]` and `pre[left]` — the `+1` on the right end converts an
  *inclusive* endpoint into the *exclusive* count-of-elements that `pre` is indexed by.

```python
from itertools import accumulate

class NumArray:
    def __init__(self, nums):
        self.pre = list(accumulate(nums, initial=0))   # len == n+1
    def sumRange(self, left, right):
        return self.pre[right + 1] - self.pre[left]    # inclusive -> exclusive

na = NumArray([-2, 0, 3, -5, 2, -1])
assert na.sumRange(0, 2) == 1
assert na.sumRange(2, 5) == -1
assert na.sumRange(0, 5) == -3
```

### 4. Worked LeetCode example — LC 303 *Range Sum Query — Immutable*

**a. Problem.** Implement `NumArray(nums)` and `sumRange(left, right)` returning the inclusive
sum `nums[left] + … + nums[right]`. Constraints: `1 ≤ len(nums) ≤ 10^4`,
`-10^5 ≤ nums[i] ≤ 10^5`, up to `10^4` calls to `sumRange`.

**Thought process — what actually goes through your head, in order:**

1. *"Immutable" is in the title and there is no `update` method.* That is a licence to
   precompute. Constraints confirm it: 10⁴ elements × 10⁴ queries = 10⁸ if I answer each query
   by slicing — borderline-to-dead in Python. So the intended solution front-loads work.
2. *First idea: cache each `(left, right)` pair in a dict.* Rejected: there are
   `n(n+1)/2 ≈ 5·10⁷` possible pairs, so the cache neither bounds memory nor helps if the
   queries are all distinct. Caching only pays when queries repeat, which nothing promises.
3. *Second idea: precompute all `n²/2` range sums in a table.* Rejected on space for the same
   reason — 5·10⁷ ints is ~400 MB in Python. But it points at the right shape: I want O(1)
   queries from a precomputed table; I just need the table to be O(n) rather than O(n²).
4. *The observation:* every range shares a head with the range starting at 0. `sum(l..r)` and
   `sum(0..r)` differ by exactly `sum(0..l-1)`. So storing only the `n+1` prefixes is enough —
   they generate all `n²/2` answers by subtraction. **The cue that fires the pattern:
   "contiguous range" + "immutable" + "many queries".**
5. *Last decision: where does the off-by-one go?* I want `sumRange(0, r)` to need no branch, so
   I define `pre[0] = 0` and `pre[k] = sum of the first k elements`. Then the right endpoint
   `right` (inclusive) becomes `right + 1` (a count), and the left endpoint `left` is already a
   count of the elements to skip. `pre[right+1] - pre[left]`. Done.

**b. Brute force + complexity.** `sum(nums[left:right+1])` per query — O(n) per query because
the slice copies and re-adds up to `n` elements, so O(nq) = 10⁸ total, plus a fresh list
allocation per call.

**c. The key observation that kills it.** Every range sum is the difference of two prefix sums;
there are only `n+1` distinct prefix sums.

**d. Derivation.** Above, step 5.

**e. Dry run** on `nums = [-2, 0, 3, -5, 2, -1]`:

| k | `pre[k]` | meaning |
|---|---|---|
| 0 | 0 | sum of no elements |
| 1 | −2 | −2 |
| 2 | −2 | −2+0 |
| 3 | 1 | −2+0+3 |
| 4 | −4 | +(−5) |
| 5 | −2 | +2 |
| 6 | −3 | +(−1) |

`sumRange(2, 5) = pre[6] - pre[2] = -3 - (-2) = -1`, and indeed `3 - 5 + 2 - 1 = -1`.
`sumRange(0, 2) = pre[3] - pre[0] = 1 - 0 = 1`.

**f. Final code.** The template in §3, verified above.

**g. Complexity.** **Time:** O(n) once in the constructor — one addition per element, run in C
by `accumulate`; then **O(1) per query** — two list index reads and one subtraction, none of
which depend on `n`. Total O(n + q) versus the brute force's O(nq). **Space:** O(n) — exactly
`n+1` extra ints, the only allocation.

### 5. Correctness / invariant proof

*Claim:* after the constructor, `pre[k] = Σ_{t<k} nums[t]` for every `0 ≤ k ≤ n`.

*Induction on k.* Base `k = 0`: the empty sum is 0, which is `initial=0`. Step: `accumulate`
sets `pre[k+1] = pre[k] + nums[k]`, which by hypothesis is `Σ_{t<k} nums[t] + nums[k] =
Σ_{t<k+1} nums[t]`. ∎

*Query.* `pre[right+1] - pre[left] = Σ_{t<right+1} nums[t] - Σ_{t<left} nums[t]`. Since
`left ≤ right+1`, the second sum's index set is a subset of the first's, and the difference is
`Σ_{left ≤ t ≤ right} nums[t]`. Subtraction is legal precisely because integer addition is a
group — this is the step that fails for `min` in §2.2. ∎

### 6. Common mistakes, each with a concrete counterexample

- **`pre[right] - pre[left]`** (forgetting the `+1`). On `nums = [1,2,3]`, `sumRange(0,2)`
  returns `pre[2] - pre[0] = 3`, but the answer is `6`. Silently drops the last element.
- **Building without the sentinel and then writing `pre[right] - pre[left-1]`.** §0.2:
  `nums = [1,2,3,4]`, `sumRange(0,2)` returns **−4** instead of **6**, because `pre[-1]` wraps.
- **Rebuilding `pre` inside `sumRange`.** Passes the tests, is O(nq), and is the exact thing
  the problem exists to prevent. If your constructor is empty, you have not solved LC 303.
- **Using `pre = list(accumulate(nums))` (no `initial`) and then indexing `pre[left-1]`.** Same
  wrap-around bug as above, now hidden inside a one-liner.

### 7. Interview variations

- **LC 724 *Find Pivot Index*** — "is there an index where the left sum equals the right sum?"
  You never re-read an old prefix, only the running one, so no array is needed at all
  (trick 26): O(1) extra space.

  ```python
  def pivotIndex(nums):
      total = sum(nums)
      left = 0
      for i, v in enumerate(nums):
          if left == total - left - v:      # right sum = total - left - nums[i]
              return i
          left += v
      return -1

  assert pivotIndex([1, 7, 3, 6, 5, 6]) == 3
  assert pivotIndex([1, 2, 3]) == -1
  assert pivotIndex([2, 1, -1]) == 0        # left sum of nothing is 0, not "invalid"
  ```

  Verified against `sum(nums[:i]) == sum(nums[i+1:])` on 4000 random arrays of length ≤ 9.

- **"How many elements in `[l, r]` satisfy P?"** — prefix over the **indicator** `1 if P(x)
  else 0`. Same identity, different feed (this is Pattern 5's whole idea in miniature).
- **Weighted / averaged queries** — store `pre` of `a[i]` and of `i*a[i]` and combine.
- **Immutable 2-D** → Pattern 8. **Mutable 1-D** → file **28**. **Streaming with only the last
  k** → sliding window, file **06**.
- **"The array is given as a generator / cannot be stored"** — you can still answer queries
  offline: sort the queries by right endpoint and answer them during the single pass.

### 8. Practice — no solutions

- **Entry:** 303 Range Sum Query — Immutable · 724 Find Pivot Index · 1480 Running Sum of 1d Array
- **Core:** 1732 Find the Highest Altitude · 2574 Left and Right Sum Differences · 1685 Sum of Absolute Differences in a Sorted Array
- **Stretch:** 307 Range Sum Query — Mutable (recognise that it is *not* this pattern) · 1893 Check if All Integers in a Range Are Covered

---

## Pattern 2 — Prefix value + hash map: the O(n²) → O(n) recipe

> This is the highest-value idea in the file after difference arrays. File **04** works LC 560,
> 974 and 523 as hashing problems; what is written out here is the **general recipe** they are
> three instances of, so that you can derive the fourth one you have never seen.

### 1. Intuition, no code

You want to count (or measure) subarrays with some property. Fix the **right** endpoint `j` and
ask: *which left endpoints `i` make `a[i..j]` valid?* Because the aggregate of `a[i..j]` is
`pre[j+1] ⊖ pre[i]`, the property becomes a statement relating `pre[i]` to `pre[j+1]` — and for
every property in this family that statement has the shape

```
        a[i..j] is valid   ⟺   key(pre[i]) == want(pre[j+1])
```

i.e. **for a fixed right endpoint, the acceptable left endpoints all share one key.** So keep a
hash map from key to "what I need to know about the left endpoints seen so far", and each right
endpoint is answered by a single lookup. The n² pairs never get enumerated; they get bucketed.

Picture it as a filing cabinet you walk past once. At each step you (1) *look up* the drawer
your current position needs and take what's in it, then (2) *file* your own position in your
own drawer, for future positions to find.

### 2. Recognition — how to spot it in an unseen problem

The cues, in the order they usually appear:

- the object is a **subarray** (contiguous), not a subsequence;
- the question is **how many / longest / shortest / does one exist**, not "what is the maximum
  sum" (that's Kadane) or "what is the sum of a given range" (that's Pattern 1);
- the predicate involves an **additive** (or XOR-able) aggregate over the subarray: sum,
  count of a symbol, parity, XOR;
- there are **negative numbers or zeros**, which kills the sliding-window alternative. *This is
  the single most reliable discriminator.* A two-pointer window needs the aggregate to move
  monotonically as the window grows; with negatives it does not.

**Where it looks applicable and is not.**
LC 209 *Minimum Size Subarray Sum* — "shortest subarray with sum ≥ target". It smells identical,
but `≥` is not an equality on a key: for a fixed `j`, the acceptable `pre[i]` form an *interval*
`(-∞, pre[j+1] - target]`, not a single value. A hash map cannot answer interval queries. Since
that problem promises `nums[i] > 0`, `pre` is increasing and a sliding window (file **06**) or a
`bisect` (trick 29) is right. Drop the positivity promise and you need a monotonic deque —
LC 862, §2.4. **Rule: equality on a key → hash map; inequality on a value → window, bisect or
deque.**

Second non-example: LC 152 *Maximum Product Subarray*. Contiguous, aggregate-flavoured, but the
aggregate is not invertible (§2.3) and the question is a maximum, not an equality. It is a DP.

### 3. The recipe, stated explicitly

> **If the validity of `a[i..j]` can be written as `key(pre[i]) == want(pre[j+1])` for two
> functions computable in O(1), then a hash map over prefix keys turns O(n²) into O(n).**
>
> Three decisions, and they are the whole design:
>
> | Decision | Determined by | Examples |
> |---|---|---|
> | **the key** | the predicate | identity (sum == k), `pre % k` (divisible), parity bitmask (even counts), prefix XOR |
> | **`want`** | rearranging the predicate for the current right endpoint | `pre[j+1] - k`, `pre[j+1] % k`, `pre[j+1]` itself when the target is 0 |
> | **the stored value** | the question's verb | count → **how many** so far; longest → **earliest** index; shortest → **latest** index; exists → membership |
>
> And one fixed piece of scaffolding: **seed the map with the empty prefix** (`{0: 1}` for
> counts, `{0: -1}` for indices) so that subarrays starting at index 0 are found.

The instances, side by side — note that only the middle three columns change:

| Problem | transform | key | `want(pre[j+1])` | stored value |
|---|---|---|---|---|
| 560 subarray sum == k | none | `pre` | `pre - k` | count |
| 974 count sum ≡ 0 (mod k) | none | `pre % k` | `pre % k` | count |
| 523 exists, sum ≡ 0 (mod k), len ≥ 2 | none | `pre % k` | `pre % k` | **earliest** index |
| 525 longest with #0 == #1 | `0 → -1` | `pre` | `pre` | **earliest** index |
| 1371 longest, all vowels even | `char → bit` | parity mask | same mask | **earliest** index |
| 1442 XOR triplets | none | prefix XOR | same value | count **and** index-sum |
| 1590 shortest with sum ≡ t (mod p) | none | `pre % p` | `(pre - t) % p` | **latest** index |

Read that table top to bottom once. It is seven "different" problems and one algorithm.

**Why earliest for longest and latest for shortest.** The candidate length is `j - i`. For a
fixed `j`, maximising it means minimising `i` (store the first occurrence and never overwrite);
minimising it means maximising `i` (overwrite on every occurrence). Getting this backwards is
mistake #2 below and it is a genuinely common one.

### 4. Worked LeetCode example — LC 560 *Subarray Sum Equals K*

**a. Problem.** Count the contiguous subarrays of `nums` whose sum equals `k`.
Constraints: `1 ≤ len(nums) ≤ 2·10^4`, `-1000 ≤ nums[i] ≤ 1000`, `-10^7 ≤ k ≤ 10^7`.
Note the negatives — they are load-bearing.

**Thought process — what actually goes through your head, in order:**

1. *"Count subarrays with sum exactly k."* Subarray = contiguous, so the search space is the
   `n(n+1)/2` pairs `(i, j)`. `n = 2·10^4` makes that 2·10⁸ pairs — too slow in Python, so an
   O(n²) enumeration is out and I need to answer each right endpoint in roughly O(1).
2. *First idea: sliding window.* Grow the window while the sum is < k, shrink while > k. I
   start writing it and then look at the constraints again: `nums[i]` can be **negative**.
   Growing the window can *decrease* the sum, so "sum too big ⇒ shrink" is not valid — the
   window's sum is not monotone in its endpoints. Concretely, on `nums = [1, -1, 0]`, `k = 0`
   a window discipline that shrinks whenever the sum exceeds 0 will never see `[1,-1]` and
   `[1,-1,0]` and `[-1,0]`... it reports fewer than the true 3. **Rejected: negatives.** (If the
   problem had said `nums[i] >= 1`, the window would have been right and simpler.)
3. *Second idea: fix `j`, and characterise the good `i`s.* `sum(a[i..j]) = pre[j+1] - pre[i]`,
   so `sum == k` ⟺ `pre[i] == pre[j+1] - k`. That is an **equality on a single value** — I do
   not need to search a range of `i`, I need to *count how many earlier prefixes equal one
   specific number*. That is a dictionary.
4. *The pattern fires.* Cue: "count subarrays" + "the predicate rearranges into `pre[i] ==
   something computable from `j``". Walk left to right, maintain `Counter` of prefix values seen
   *strictly before* the current right endpoint, add `cnt[run - k]` to the answer, then insert
   `run`.
5. *Last worry: does `i = 0` work?* The subarray `a[0..j]` corresponds to `pre[0] = 0`, which is
   never inserted by the loop body. So I must seed the map with `{0: 1}` before starting. On
   `nums = [3]`, `k = 3` the unseeded version returns **0** instead of **1** — I check this case
   explicitly every time I write this pattern.
6. *And the order inside the loop?* Look up **before** inserting the current prefix. Inserting
   first would let `i == j+1` match itself, counting an empty subarray whenever `k == 0`. On
   `nums = [1]`, `k = 0` the insert-first version returns 1 (an empty subarray) instead of 0.

**b. Brute force + complexity.** Two nested loops with a running inner sum: O(n²) time — one
addition and one comparison per `(i, j)` pair, and there are `n(n+1)/2` of them — O(1) space.
2·10⁸ pair-steps at ~10⁷ Python ops/s is minutes.

**c. Key observation.** `sum(a[i..j]) == k` ⟺ `pre[i] == pre[j+1] - k`. Equality on one value
⇒ hash map.

**d. Derivation.** For each `j` in order, all `i ≤ j` have already been inserted, so
`cnt[pre[j+1] - k]` is exactly the number of valid left endpoints for this right endpoint.
Summing over `j` counts every valid pair exactly once, because each pair has one right endpoint.

**e. Dry run** on `nums = [1, 2, 3, -3, 1, 1, 1]`, `k = 3`. `run` is `pre[i+1]`; `cnt` is seeded
`{0: 1}`.

| i | `nums[i]` | `run` | `run - k` | `cnt[run-k]` | ans | `cnt` after inserting `run` |
|---|---|---|---|---|---|---|
| — | — | 0 | — | — | 0 | `{0:1}` |
| 0 | 1 | 1 | −2 | 0 | 0 | `{0:1, 1:1}` |
| 1 | 2 | 3 | 0 | **1** | 1 | `{0:1, 1:1, 3:1}` |
| 2 | 3 | 6 | 3 | **1** | 2 | `{…, 6:1}` |
| 3 | −3 | 3 | 0 | **1** | 3 | `{0:1,1:1,3:2,6:1}` |
| 4 | 1 | 4 | 1 | **1** | 4 | `{…, 4:1}` |
| 5 | 1 | 5 | 2 | 0 | 4 | `{…, 5:1}` |
| 6 | 1 | 6 | 3 | **2** | 6 | `{…, 6:2}` |

Answer 6. The six subarrays, by `(i, j)`: `(0,1) [1,2]`, `(0,3) [1,2,3,-3]`,
`(1,4) [2,3,-3,1]`, `(2,2) [3]`, `(2,6) [3,-3,1,1,1]`, `(4,6) [1,1,1]`. Note row `i = 6`:
`cnt[3] == 2` contributes **two** subarrays at once — that is the "bucketed, not enumerated"
behaviour, and it is why the loop stays O(n) even though the output can be Θ(n²).

**f. Final code.**

```python
from collections import defaultdict

def subarraySum(nums, k):
    seen = defaultdict(int)
    seen[0] = 1                    # the empty prefix: lets subarrays start at index 0
    run = ans = 0
    for v in nums:
        run += v                   # run == pre[j+1]
        ans += seen[run - k]       # look up BEFORE inserting: no empty subarray
        seen[run] += 1
    return ans

assert subarraySum([1, 1, 1], 2) == 2
assert subarraySum([1, 2, 3], 3) == 2
assert subarraySum([3], 3) == 1                     # the seed case
assert subarraySum([1], 0) == 0                     # the "look up first" case
assert subarraySum([1, 2, 3, -3, 1, 1, 1], 3) == 6
assert subarraySum([-1, -1, 1], 0) == 1
```

Cross-checked against the O(n²) brute force on 3000 random arrays of length ≤ 9 with values in
`[-4, 4]` and `k ∈ [-5, 5]`.

**g. Complexity.** **Time O(n)** — one `+`, one dict read and one dict write per element, each
O(1) expected (int hashing is O(1) for machine-word ints). **Space O(n)** — the map holds at
most `n+1` distinct prefix values. Worst case is real: strictly positive `nums` gives `n+1`
distinct prefixes.

> **Python footnote worth knowing.** `seen[run - k]` on a `defaultdict` **inserts** the missing
> key with value 0. On adversarial input this doubles the dict's size. If that matters, use a
> plain `dict` and `seen.get(run - k, 0)`; the read then does not mutate. It is never a
> correctness bug, only a memory one — but it is the kind of detail an interviewer enjoys.

### 5. Correctness / invariant proof

*Invariant.* Immediately before processing index `j`, `seen[v]` equals
`#{ i : 0 ≤ i ≤ j, pre[i] == v }` — the count of prefixes ending strictly before `j`, including
the empty prefix `pre[0]`.

*Base.* Before `j = 0`, only `pre[0] = 0` qualifies, and the seed puts `seen[0] = 1`. ✓

*Step.* At index `j` we first read `seen[pre[j+1] - k]`, which by the invariant is the number
of `i ≤ j` with `pre[i] = pre[j+1] - k`, i.e. with `sum(a[i..j]) = k` — precisely the valid left
endpoints for right endpoint `j`. We then insert `pre[j+1]`, restoring the invariant for `j+1`.

*No double counting, no misses.* Every subarray `a[i..j]` has a unique right endpoint `j`, and
is counted exactly at that iteration, exactly once. Every counted pair satisfies `i ≤ j`
(because only prefixes with index ≤ j are in the map), so no empty or reversed subarray is
counted. ∎

### 6. Common mistakes, each with a concrete counterexample

1. **Forgetting the `{0: 1}` seed.** `subarraySum([3], 3)` returns **0**; the answer is **1**.
   More insidiously, `subarraySum([1,2,3], 3)` returns **1** instead of **2** — it finds `[3]`
   but not `[1,2]`, so the output is plausible.

   ```python
   from collections import defaultdict
   def subarraySum_noseed(nums, k):
       seen = defaultdict(int)          # BUG: empty prefix never recorded
       run = ans = 0
       for v in nums:
           run += v
           ans += seen[run - k]
           seen[run] += 1
       return ans
   assert subarraySum_noseed([3], 3) == 0        # should be 1
   assert subarraySum_noseed([1, 2, 3], 3) == 1  # should be 2
   ```

2. **Storing the latest index when the question says "longest".** For LC 525, overwriting
   `first[run]` on every visit makes the answer the *shortest* balanced stretch ending at each
   point. See mistake 1 of Pattern 4 for the exact counterexample.

3. **Inserting before looking up.** Lets a prefix match itself, counting the empty subarray.
   `subarraySum([1], 0)` becomes 1 instead of 0.

4. **Using a sliding window because the examples happened to be positive.** `[1,-1,0]`, `k = 0`:
   the true answer is **3** — `[1,-1]`, `[1,-1,0]` and `[0]` — and any "shrink while the sum is
   too big" discipline misses at least one of them, because adding `-1` *reduces* the window
   sum. Check the constraint line for negatives *before* choosing.

5. **`if run - k in seen:` then `ans += seen[run - k]` on a plain dict, but `seen[run] += 1`
   without a default.** `KeyError` on the first insert. Use `defaultdict(int)` or
   `seen[run] = seen.get(run, 0) + 1` — consistently, both lines.

### 7. Interview variations

**LC 974 — count subarrays with sum divisible by k.** Transform: work mod `k`. Two prefixes with
the same residue bracket a sum ≡ 0.

```python
from collections import Counter

def subarraysDivByK(nums, k):
    cnt = Counter({0: 1})
    run = ans = 0
    for v in nums:
        run = (run + v) % k          # Python's % is already non-negative
        ans += cnt[run]
        cnt[run] += 1
    return ans

assert subarraysDivByK([4, 5, 0, -2, -3, 1], 5) == 7
assert subarraysDivByK([5], 9) == 0
assert (-1) % 5 == 4 and (-7) % 5 == 3       # in C/Java these are -1 and -2
```

Verified against brute force on 3000 random arrays (length ≤ 9, values in `[-9, 9]`, `k ≤ 7`).
Equivalent closed form, if you prefer counting pairs at the end: `Σ_v C(cnt[v], 2)`.

```python
from collections import Counter
def subarraysDivByK_pairs(nums, k):
    cnt = Counter({0: 1})
    run = 0
    for v in nums:
        run = (run + v) % k
        cnt[run] += 1
    return sum(c * (c - 1) // 2 for c in cnt.values())
assert subarraysDivByK_pairs([4, 5, 0, -2, -3, 1], 5) == 7
```

**LC 523 — does a subarray of length ≥ 2 have sum divisible by k?** Same key, but the verb is
"exists **and** is long enough", so store the **earliest** index and never overwrite.

```python
def checkSubarraySum(nums, k):
    first = {0: -1}                      # empty prefix "ends" before index 0
    run = 0
    for i, v in enumerate(nums):
        run = (run + v) % k
        if run in first:
            if i - first[run] >= 2:      # length = i - first[run]
                return True
        else:
            first[run] = i               # NEVER overwrite: we want the earliest
    return False

assert checkSubarraySum([23, 2, 4, 6, 7], 6) is True
assert checkSubarraySum([23, 2, 6, 4, 7], 13) is False
assert checkSubarraySum([1, 0], 2) is False
assert checkSubarraySum([1, 0, 0], 2) is True
```

Verified against brute force on 4000 random arrays. The overwrite bug is real and quiet:

```python
def checkSubarraySum_bug(nums, k):
    first = {0: -1}
    run = 0
    for i, v in enumerate(nums):
        run = (run + v) % k
        if run in first and i - first[run] >= 2:
            return True
        first[run] = i                   # BUG: clobbers the earliest index
    return False

# nums = [1, 0, 0], k = 2: the subarray [0, 0] sums to 0, so the true answer is True.
# The bug overwrites first[1] = 1 at index 1, so at index 2 the gap reads 1, not 2.
assert checkSubarraySum_bug([1, 0, 0], 2) is False       # true answer: True
```

**Other twists to expect:** sum in a range `[lo, hi]` instead of exactly `k` (a hash map is no
longer enough — sort/BIT over prefix values, or divide and conquer, file **16**); "count
subarrays with **average** ≥ x" (subtract x from every element first — Pattern 5); "the array is
circular" (double it, or answer `total - (minimum subarray)`); "count subarrays with exactly k
odd numbers" (map odd → 1, even → 0, then this is LC 560 — Pattern 5 again).

### 8. Practice — no solutions

- **Entry:** 560 Subarray Sum Equals K · 1480 Running Sum of 1d Array · 303 Range Sum Query — Immutable
- **Core:** 974 Subarray Sums Divisible by K · 523 Continuous Subarray Sum · 525 Contiguous Array · 930 Binary Subarrays With Sum · 1524 Number of Sub-arrays With Odd Sum
- **Stretch:** 1590 Make Sum Divisible by P · 1477 Find Two Non-overlapping Sub-arrays Each With Target Sum · 2488 Count Subarrays With Median K · 862 Shortest Subarray with Sum at Least K (and see why the map fails)

---

## Pattern 3 — Prefix XOR

### 1. Intuition, no code

Everything in Patterns 1 and 2 needed one property of `+`: that it has an inverse, so a shared
head cancels. XOR has an inverse too, and an unusually convenient one — **it is its own
inverse**, `x ^ x == 0`. So the prefix machinery transfers with a single character changed:

```
pre[0] = 0,  pre[i+1] = pre[i] ^ a[i]        ⇒   a[i] ^ … ^ a[j] = pre[j+1] ^ pre[i]
```

There is no `⊖` to write. "Subtracting the head" and "adding the head" are the same operation,
which is why prefix XOR looks slightly magical the first time: the *same* symbol builds and
un-builds. The only real difference from sums is that XOR values do not grow, do not overflow
(irrelevant in Python), and — the useful one — **the identity 0 is reached often**, because
every value is its own inverse. `pre[i] == pre[j]` is therefore a common, meaningful event: it
says the XOR of everything between them is zero.

### 2. Recognition

- the statement literally contains **XOR**, `⊕`, or "bitwise exclusive or" over a *range*;
- repeated queries "XOR of `arr[l..r]`" — the Pattern 1 shape with a different operator;
- "how many subarrays have XOR == k" — the Pattern 2 shape with a different operator;
- a condition of the form "the XOR of the left part equals the XOR of the right part", which
  after cancellation always collapses to "two prefix values are equal";
- **anything about parity of counts** — see Pattern 4, which is prefix XOR over a bitmask.

**Where it looks applicable and is not.** LC 421 *Maximum XOR of Two Numbers in an Array* has
XOR in the title but no *range*: it asks for `max(a[i] ^ a[j])` over **pairs of elements**, not
over subarrays, so there is nothing to cancel. That is a binary trie (file **19**). The
discriminator: does the aggregate run over a **contiguous stretch**? If not, prefix anything is
irrelevant.

Second non-example: "AND (or OR) of `arr[l..r]`" (LC 1521, LC 2411). AND has no inverse — you
cannot un-AND a prefix — so this is a sparse table / bit-count window problem, not a prefix problem.
§2.2 and file **26**.

### 3. Minimal template, derived from the invariant

The invariant is `pre[i] = a[0] ^ … ^ a[i-1]`, `pre[0] = 0` (0 is XOR's identity, so the
sentinel is again "the aggregate of nothing"). To get `a[l..r]`:

```
pre[r+1] = (a[0]^…^a[l-1]) ^ (a[l]^…^a[r])
         = pre[l] ^ (a[l]^…^a[r])
XOR both sides by pre[l]:   pre[r+1] ^ pre[l] = a[l]^…^a[r]      (since pre[l]^pre[l] == 0)
```

```python
from itertools import accumulate
from operator import xor

def xorQueries(arr, queries):
    pre = list(accumulate(arr, xor, initial=0))    # pre[i] = arr[0]^…^arr[i-1]
    return [pre[r + 1] ^ pre[l] for l, r in queries]

assert xorQueries([1, 3, 4, 8], [[0, 1], [1, 2], [0, 3], [3, 3]]) == [2, 7, 14, 8]
assert xorQueries([4, 8, 2, 10], [[2, 3], [1, 3], [0, 0], [0, 3]]) == [8, 0, 4, 4]
```

Every `+`/`-` from Pattern 1 became `^`; nothing else moved.

### 4. Worked LeetCode example — LC 1442 *Count Triplets That Can Form Two Arrays of Equal XOR*

**a. Problem.** Given `arr`, count triples `(i, j, k)` with `0 ≤ i < j ≤ k < n` such that

```
a = arr[i] ^ arr[i+1] ^ … ^ arr[j-1]        (the part left of the split)
b = arr[j] ^ arr[j+1] ^ … ^ arr[k]          (the part right of the split)
a == b
```

Constraints: `1 ≤ len(arr) ≤ 300`, `1 ≤ arr[i] ≤ 10^8`.

**Thought process — what actually goes through your head, in order:**

1. *Three indices, `n ≤ 300`.* 300³ = 2.7·10⁷ triples — and each one naively costs another O(n)
   to compute two XORs, so the fully naive version is ~10¹⁰. The small `n` is a hint that O(n²)
   is *intended* to pass, but I would like to understand the structure well enough to do better.
2. *First idea: precompute prefix XOR and just evaluate all triples in O(1) each.* That gets me
   to O(n³) = 2.7·10⁷, which in Python is ~30 s — too slow, and it does not use the structure
   at all. Rejected on speed, but the prefix array it builds is the right first move.
3. *Look at the condition with prefixes.* `a = pre[j] ^ pre[i]`, `b = pre[k+1] ^ pre[j]`.
   Setting `a == b` and XOR-ing both sides by `pre[j]`:
   `pre[j] ^ pre[i] == pre[k+1] ^ pre[j]` ⟺ `pre[i] == pre[k+1]`. **`j` vanishes entirely.**
   That is the moment the problem changes shape: the condition does not depend on the split
   point at all.
4. *So what does `j` do?* Nothing — except that it must satisfy `i < j ≤ k`. So for each valid
   pair `(i, k)` there are exactly `k - i` choices of `j`. The problem is now: *for every pair
   `i < k+1` with `pre[i] == pre[k+1]`, add `k - i`.* That is O(n²) with two loops and no inner
   XOR work — comfortably fast at `n = 300`.
5. *Can I do better?* The sum `Σ (k - i)` over pairs with equal prefix value is a *linear*
   function of `i`, so I can bucket by prefix value and keep, per bucket, the **count** and the
   **sum of indices** — then each right endpoint contributes `cnt·(m-1) - idxsum` in O(1). Cue:
   "sum a linear function of the left index over all matching left indices" → *store an
   aggregate in the map's value, not just a count*. That's the generalisation of Pattern 2's
   third design decision.
6. *Sanity check on the wrong turn I nearly took:* I first wrote the map keyed on `pre` and
   accumulated `cnt * m - idxsum`, forgetting that the contribution is `k - i = (m-1) - i`, not
   `m - i`. That is off by `cnt` per step and gives 8 instead of 4 on `[2,3,1,6,7]`. Deriving
   `m = k+1` on paper before coding is what stops this.

**b. Brute force + complexity.** All `(i, j, k)` with two `reduce(xor, …)` calls inside:
O(n³)·O(n) = O(n⁴) at worst, or O(n³) with prefix XOR — 2.7·10⁷ triples at `n = 300`.

**c. Key observation.** The condition `a == b` is equivalent to `pre[i] == pre[k+1]`, entirely
free of `j`; `j` then contributes a multiplicity of `k - i`.

**d. Derivation.** Let `m = k + 1`, so `m` ranges over `1..n` and the condition is
`pre[i] == pre[m]` with `i < m`, contributing `k - i = m - 1 - i`. Walk `m` upward maintaining,
for each prefix value `v`, `cnt[v]` = number of earlier indices with that value and `idxsum[v]`
= their index sum. The contribution at `m` is `Σ_{i} (m-1-i) = cnt[pre[m]]·(m-1) - idxsum[pre[m]]`.
Seed with `cnt[0] = 1, idxsum[0] = 0` for `pre[0] = 0` at index 0 (the sentinel again).

**e. Dry run** on `arr = [2, 3, 1, 6, 7]`. Prefix XORs: `pre = [0, 2, 1, 0, 6, 1]`.

| m | `arr[m-1]` | `pre[m]` | `cnt[pre[m]]` before | `idxsum` before | contribution `cnt·(m−1) − idxsum` | ans |
|---|---|---|---|---|---|---|
| 1 | 2 | 2 | 0 | 0 | 0 | 0 |
| 2 | 3 | 1 | 0 | 0 | 0 | 0 |
| 3 | 1 | **0** | 1 (index 0) | 0 | 1·2 − 0 = **2** | 2 |
| 4 | 6 | 6 | 0 | 0 | 0 | 2 |
| 5 | 7 | **1** | 1 (index 2) | 2 | 1·4 − 2 = **2** | 4 |

Answer 4. Reading row `m = 3`: `pre[0] == pre[3] == 0`, so `i = 0, k = 2`, and `j ∈ {1, 2}` —
two triples. Row `m = 5`: `pre[2] == pre[5] == 1`, so `i = 2, k = 4`, `j ∈ {3, 4}` — two more.

**f. Final code**, both versions. The O(n²) one is what most people write and is what the
constraints expect; the O(n) one is the version that shows you understood step 5.

```python
from collections import defaultdict

def countTriplets_n2(arr):
    """O(n^2): for each i, extend k and add (k-i) whenever the running XOR is 0."""
    n = len(arr)
    ans = 0
    for i in range(n):
        x = 0
        for k in range(i, n):
            x ^= arr[k]                 # x == XOR of arr[i..k] == pre[k+1] ^ pre[i]
            if x == 0:                  # <=> pre[i] == pre[k+1]
                ans += k - i            # number of legal j in (i, k]
    return ans

def countTriplets(arr):
    """O(n): bucket left endpoints by prefix value, keeping count and index-sum."""
    cnt = defaultdict(int)
    idxsum = defaultdict(int)
    cnt[0] = 1                          # pre[0] = 0 sits at index 0
    run = ans = 0
    for m in range(1, len(arr) + 1):
        run ^= arr[m - 1]               # run == pre[m]
        ans += cnt[run] * (m - 1) - idxsum[run]
        cnt[run] += 1
        idxsum[run] += m
    return ans

assert countTriplets([2, 3, 1, 6, 7]) == 4
assert countTriplets([1, 1, 1, 1, 1]) == 10
assert countTriplets_n2([2, 3, 1, 6, 7]) == 4
assert countTriplets_n2([1, 1, 1, 1, 1]) == 10
assert countTriplets([1]) == 0
```

Both cross-checked against a literal O(n³) triple loop (recomputing both XORs with
`functools.reduce`) on 400 random arrays of length ≤ 8 with values in `[0, 7]`.

**g. Complexity.** `countTriplets_n2`: **time O(n²)** — the inner loop does one XOR and one
comparison per `(i, k)` pair and there are `n(n+1)/2` of them; **space O(1)**.
`countTriplets`: **time O(n)** — one XOR, two dict reads and two dict writes per index, each
O(1) expected; **space O(n)** — at most `n+1` distinct prefix values, each with two counters.

### 5. Correctness / invariant proof

*Step 1 — the reduction is an equivalence, not an implication.* With `⊕` written for XOR and
using associativity and self-inverse:

```
a == b  ⟺  (pre[j] ⊕ pre[i]) == (pre[k+1] ⊕ pre[j])
        ⟺  pre[j] ⊕ pre[j] ⊕ pre[i] == pre[j] ⊕ pre[k+1] ⊕ pre[j]      (⊕ pre[j] both sides)
        ⟺  pre[i] == pre[k+1]
```

XOR-ing both sides by a fixed value is a bijection on values, so no solutions are gained or
lost. (This is the step that would be *invalid* for AND or OR: they are not cancellative.)

*Step 2 — the count.* For a fixed pair `(i, k)` with `pre[i] == pre[k+1]`, the constraint on `j`
is `i < j ≤ k`, giving exactly `k - i` values, each producing a distinct triple. Distinct pairs
`(i, k)` produce disjoint sets of triples because `(i, k)` is recoverable from the triple.
Therefore the answer is `Σ_{i<k+1, pre[i]=pre[k+1]} (k - i)`, which is what both programs
compute — the first by enumerating pairs, the second by bucketing.

*Step 3 — the O(n) accumulation.* Before iteration `m`, `cnt[v]` and `idxsum[v]` describe
exactly the indices `i ∈ [0, m-1]` with `pre[i] = v` (base: the seed covers `i = 0`; step: `m`
is inserted at the end of iteration `m`). Hence
`Σ_{i<m, pre[i]=pre[m]} (m-1-i) = cnt[pre[m]]·(m-1) - idxsum[pre[m]]`. ∎

### 6. Common mistakes, each with a concrete counterexample

1. **Using `m` instead of `m-1` in the contribution.** `cnt*m - idxsum` counts `j` ranging over
   `i < j ≤ k+1`, one too many. On `[2,3,1,6,7]` it returns **6**; the answer is **4**.

   ```python
   from collections import defaultdict
   def countTriplets_offby1(arr):
       cnt = defaultdict(int); idxsum = defaultdict(int)
       cnt[0] = 1
       run = ans = 0
       for m in range(1, len(arr) + 1):
           run ^= arr[m - 1]
           ans += cnt[run] * m - idxsum[run]     # BUG: should be (m - 1)
           cnt[run] += 1
           idxsum[run] += m
       return ans
   assert countTriplets_offby1([2, 3, 1, 6, 7]) == 6      # true answer 4
   ```

2. **Forgetting `cnt[0] = 1`.** Drops every triple with `i = 0`. On `[2,3,1,6,7]` the answer
   falls from 4 to 2 — and on `[1,1,1,1,1]` from 10 to 6. Plausible-looking wrong numbers.

3. **Writing `pre[r] ^ pre[l]` in a range-XOR query.** Same `+1` bug as Pattern 1:
   `xorQueries([1,3,4,8], [[0,3]])` returns `pre[3]^pre[0] = 6` instead of `14`.

4. **Assuming XOR range queries need `arr[i] > 0`.** They don't — but note that `pre[i] ==
   pre[j]` with `i < j` means the XOR *between* them is 0, which for **positive** values still
   does not mean the subarray is empty. `[1, 1]` has `pre = [0, 1, 0]`: two equal prefixes, one
   genuine subarray. People sometimes "optimise away" equal prefixes thinking they are trivial.

5. **Reaching for prefix XOR on a *pairwise* max-XOR problem** (LC 421). No range, nothing to
   cancel. → binary trie, file **19**.

### 7. Interview variations

- **"Count subarrays with XOR equal to `k`."** Pattern 2's routine with `^`: seed `{0: 1}`,
  `ans += cnt[run ^ k]`, `cnt[run] += 1`. Note `run ^ k` where sums would say `run - k` — same
  rearrangement, XOR's inverse being itself. LC 1442 above is the `k = 0` case of exactly this,
  with an extra multiplicity factor; LC 2564 *Substring XOR Queries* is the string version.
- **"Longest subarray with XOR 0"** — store the earliest index per prefix value (Pattern 2's
  third decision, "longest → earliest").
- **LC 1310 with updates** — XOR is invertible, so a Fenwick tree works with `^` in place of
  `+` (file **28**); this is one of the few aggregates where the BIT generalises unchanged.
- **Two-dimensional XOR** — LC 1738 *Find Kth Largest XOR Coordinate Value*: the 2-D
  inclusion–exclusion of Pattern 8 with `^`, where the "minus" terms are also `^`, and the
  double-subtraction correction term `^ P[i][j]` appears for the same reason (each cell must be
  XOR-ed an odd number of times). Worth doing right after Pattern 8.
- **XOR with a twist: "make the XOR of every window of size k equal to zero"** (LC 1787) — no
  longer a prefix problem; it is a DP over `k` residue classes and 2¹⁰ mask values, file **24**.

### 8. Practice — no solutions

- **Entry:** 1310 XOR Queries of a Subarray · 136 Single Number (the degenerate "whole array" case)
- **Core:** 1442 Count Triplets That Can Form Two Arrays of Equal XOR · 1707 Maximum XOR With an Element From Array (recognise the trie) · 1738 Find Kth Largest XOR Coordinate Value
- **Stretch:** 1734 Decode XORed Permutation · 1803 Count Pairs With XOR in a Range · 2564 Substring XOR Queries

---

## Pattern 4 — Prefix parity and bitmask prefixes: the state is the key

### 1. Intuition, no code

Pattern 2 keyed the map on a *number*. Nothing requires the key to be a number — it only has to
be (a) computable in O(1) from the previous key and the new element, and (b) such that two
positions with the same key bracket a valid subarray. Any such quantity is a **prefix state**.

The most useful non-numeric state is a **parity vector**: for each of `k ≤ 26` symbols, one bit
saying "have I seen an odd number of these so far?". Reading a character flips exactly one bit:
`mask ^= 1 << id(ch)`. And then the punchline:

> **The number of occurrences of every symbol between `i` and `j` is even ⟺ `mask[i] == mask[j]`.**

Because `count(i..j) = count(0..j) - count(0..i-1)`, and a difference of two integers is even
exactly when they have the same parity — bit by bit, that is exactly mask equality. So "all
counts even in this window" is *literally* Pattern 2's `pre[i] == pre[j]` with a 5-bit or 26-bit
prefix value. Prefix parity is prefix XOR over a vector of bits.

The generalisation, once you see it: the map's key can be **any state that is a function of the
prefix and is cheap to extend** — a residue, a parity vector, a sorted tuple of counts, a
canonical form. The rest of the routine never changes.

### 2. Recognition

- "every / each ... appears an **even** number of times", "an even count of each vowel";
- "equal numbers of X and Y" (a 1-bit state after the `±1` transform — LC 525);
- "**at most one** character with an odd count" (a palindrome permutation condition — then the
  key is not equality but `mask` and `mask ^ (1<<c)` for each `c`, one extra lookup per bit,
  LC 1177 / LC 267-flavoured);
- a **small fixed alphabet** — vowels (5), letters (26), digits (10). The mask must fit in an
  int you are happy to hash, so ≤ ~30 symbols.

**Where it looks applicable and is not.** "Longest substring where every character appears **at
least k** times" (LC 395). *At least k* is not a parity or a difference — you cannot recover
per-character counts from two masks, only their parities. That problem is divide and conquer on
a character that cannot appear (file **16**), or a 26-pass sliding window. The discriminator:
**parity/equality is recoverable from two prefixes; magnitude is not.**

### 3. Minimal template, derived from the invariant

Invariant: after reading index `i`, `mask` has bit `t` set iff symbol `t` has appeared an odd
number of times in `s[0..i]`. Consequences, each forcing one line:

- extend with `mask ^= 1 << t` — XOR because the parity bit must *flip*, and only for the symbol
  read (characters outside the tracked alphabet leave `mask` alone);
- the seed is `first = {0: -1}` — before reading anything the mask is 0, at "index −1", so a
  valid substring starting at index 0 has length `i - (-1) = i + 1`;
- record the **earliest** index per mask and never overwrite, because the verb is "longest"
  (Pattern 2, decision 3);
- compare *after* updating the mask for the current character, because the substring
  `s[first+1 .. i]` must include `s[i]`.

```python
def longest_even_counts(s, symbol_id):
    """Longest substring in which every tracked symbol occurs an even number of times."""
    first = {0: -1}                      # mask 0 occurs "before" index 0
    mask = best = 0
    for i, ch in enumerate(s):
        t = symbol_id(ch)
        if t is not None:
            mask ^= 1 << t               # flip this symbol's parity bit
        if mask in first:
            best = max(best, i - first[mask])
        else:
            first[mask] = i              # earliest only: never overwrite
    return best

VOW = {'a': 0, 'e': 1, 'i': 2, 'o': 3, 'u': 4}
assert longest_even_counts("eleetminicoworoep", VOW.get) == 13
assert longest_even_counts("bcbcbc", VOW.get) == 6         # no vowels at all: whole string
```

### 4. Worked LeetCode example — LC 1371 *Find the Longest Substring Containing Vowels in Even Counts*

**a. Problem.** Given a lowercase string `s`, return the length of the longest substring in
which each of `a, e, i, o, u` occurs an **even** number of times (zero counts as even).
Constraints: `1 ≤ len(s) ≤ 5·10^5`, lowercase English letters.

**Thought process — what actually goes through your head, in order:**

1. *`n = 5·10^5`.* That kills anything quadratic outright — 1.25·10¹¹ substrings. So the answer
   is a single pass with O(1) work per character, and I should be looking for a prefix trick
   before I look for anything else.
2. *First idea: sliding window.* "Longest substring such that P" is the classic window shape.
   I start writing it and then ask the mandatory window question: **is P monotone?** Is it true
   that if a window is valid, every sub-window is valid (or every super-window invalid)? No —
   `"ae"` is invalid, `"aeae"` is valid, `"aeaea"` is invalid. Validity oscillates as the window
   grows, so there is no shrink rule. **Rejected: the predicate is not monotone**, which is the
   precise reason windows fail here and hash maps do not.
3. *Second idea: prefix counts of each vowel.* Store `cnt[v][i]` for `v` in 5 vowels; a window is
   valid iff all five differences are even. That is correct, O(5n) memory, and O(5) per pair —
   but I am still enumerating pairs. It does, however, tell me the *only* thing that matters is
   the **parity** of each of the five differences, not the counts.
4. *The collapse.* Parity of a difference = equality of parities. Five parities = a 5-bit
   number, 32 possible values. So the condition "window `(i, j]` is valid" becomes
   "`mask[i] == mask[j]`". **Cue: 'even number of times' → parity → one bit per symbol → prefix
   XOR of a bitmask.** Now it is exactly Pattern 2's `pre[i] == pre[j]` with a different key.
5. *Longest ⇒ earliest index.* Store the first index at which each of the 32 masks appears, and
   for each new position look up its mask. Never overwrite — overwriting would answer "shortest".
6. *The seed, and the trap I check for.* Mask 0 must map to −1, not 0. If I initialise
   `first = {}` and let index 0 fill it in, then on `"aa"` I record `first[mask_a] = 0`, and at
   index 1 the mask returns to 0 which is *not in the map*, so I record `first[0] = 1` and return
   0 instead of 2. The `{0: -1}` seed is exactly the empty-prefix sentinel from §0.2.

**b. Brute force + complexity.** For every `(i, j)`, count the five vowels: O(n³) naive, O(n²)
with per-vowel prefix counts (5 comparisons per pair). At `n = 5·10^5` both are hopeless.

**c. Key observation.** Only the five parities matter, and "all differences even" ⟺ "the two
5-bit parity masks are equal".

**d. Derivation.** Steps 4–6 above. The answer is
`max over j of (j - first_occurrence_of(mask[j]))`, with mask 0 seeded at index −1.

**e. Dry run** on `s = "leetcodeisgreat"` (answer 5, the substring `"leetc"`). Mask bits are
`aeiou` with `a` the low bit, printed here as `uoiea` left-to-right for readability of the
5-bit value.

| i | ch | mask (binary, `u o i e a`) | in map? | length `i − first[mask]` | best |
|---|---|---|---|---|---|
| 0 | l | 00000 | yes, first = −1 | 1 | 1 |
| 1 | e | 00010 | new → first = 1 | — | 1 |
| 2 | e | 00000 | yes, first = −1 | 3 | 3 |
| 3 | t | 00000 | yes, first = −1 | 4 | 4 |
| 4 | c | 00000 | yes, first = −1 | **5** | **5** |
| 5 | o | 01000 | new → first = 5 | — | 5 |
| 6 | d | 01000 | yes, first = 5 | 1 | 5 |
| 7 | e | 01010 | new → first = 7 | — | 5 |
| 8 | i | 01110 | new → first = 8 | — | 5 |
| 9 | s | 01110 | yes, first = 8 | 1 | 5 |
| 10 | g | 01110 | yes, first = 8 | 2 | 5 |
| 11 | r | 01110 | yes, first = 8 | 3 | 5 |
| 12 | e | 01100 | new → first = 12 | — | 5 |
| 13 | a | 01101 | new → first = 13 | — | 5 |
| 14 | t | 01101 | yes, first = 13 | 1 | 5 |

Row 4 is the answer: mask is back to 0, and 0 was first seen at −1, so `s[0..4] = "leetc"` has
every vowel an even number of times (`e` twice, the rest zero).

**f. Final code.**

```python
def findTheLongestSubstring(s):
    VOW = {'a': 0, 'e': 1, 'i': 2, 'o': 3, 'u': 4}
    first = {0: -1}                     # empty prefix: mask 0 "ends" at index -1
    mask = ans = 0
    for i, ch in enumerate(s):
        if ch in VOW:
            mask ^= 1 << VOW[ch]        # flip that vowel's parity bit
        if mask in first:
            ans = max(ans, i - first[mask])
        else:
            first[mask] = i             # earliest occurrence only
    return ans

assert findTheLongestSubstring("eleetminicoworoep") == 13
assert findTheLongestSubstring("leetcodeisgreat") == 5
assert findTheLongestSubstring("bcbcbc") == 6
assert findTheLongestSubstring("a") == 0
assert findTheLongestSubstring("") == 0
```

Cross-checked against an O(n²) counter-based brute force on 3000 random strings of length ≤ 10
over the alphabet `aeioubcd` (deliberately vowel-heavy so the parity logic is exercised).

**g. Complexity.** **Time O(n)** — one dict lookup and at most one dict insert per character,
both O(1) expected on small ints; no inner loop over the alphabet. **Space O(2^5) = O(1)** —
the map cannot hold more than 32 keys, because that is how many 5-bit masks exist. (For a
26-letter version the bound is `min(n, 2^26)`, so O(n) in practice.)

### 5. Correctness / invariant proof

*Invariant.* After processing index `i`, bit `t` of `mask` equals `count_t(s[0..i]) mod 2`.
Base: before the loop `mask = 0` and all counts are 0. Step: reading `s[i]` increments exactly
one count (or none), and XOR-ing that bit flips exactly that parity. ✓

*Validity criterion.* For `l ≤ r`, `count_t(s[l..r]) = count_t(s[0..r]) - count_t(s[0..l-1])`.
This is even for all `t` ⟺ the two counts have equal parity for all `t` ⟺
`mask_after(r) == mask_after(l-1)`. ✓

*Maximality.* Fix `r`. The valid `l` are exactly those with `mask_after(l-1) == mask_after(r)`,
and `length = r - (l-1)`, maximised by the **smallest** `l-1`, i.e. the earliest index at which
that mask value occurred — which is what `first` stores because it is written only on the first
sighting. Taking the maximum over `r` therefore examines, for every `r`, the best possible `l`,
so no longer substring can exist. ∎

### 6. Common mistakes, each with a concrete counterexample

1. **Overwriting `first[mask]` on every occurrence** (answering "shortest" by accident):

   ```python
   def findTheLongestSubstring_bug(s):
       VOW = {'a': 0, 'e': 1, 'i': 2, 'o': 3, 'u': 4}
       first = {0: -1}
       mask = ans = 0
       for i, ch in enumerate(s):
           if ch in VOW:
               mask ^= 1 << VOW[ch]
           if mask in first:
               ans = max(ans, i - first[mask])
           first[mask] = i               # BUG: clobbers the earliest index
       return ans
   assert findTheLongestSubstring_bug("leetcodeisgreat") == 2   # true answer 5
   ```

2. **Omitting the `{0: -1}` seed.** `findTheLongestSubstring("aa")` returns **0** instead of
   **2**, because the reset-to-zero mask at index 1 is treated as a first sighting.
3. **Updating `mask` after the lookup.** Then the substring compared excludes `s[i]`; on
   `"aa"` you get 1 instead of 2.
4. **Using `|=` instead of `^=`.** Parity must flip, not saturate. `"aa"` gives mask 1 forever
   and the answer becomes 1 instead of 2 — and the bug is invisible on strings where each vowel
   appears at most once.
5. **Building a 26-bit mask when the problem only tracks 5 symbols.** Correct, but the map can
   now hold up to `n` keys instead of 32, and — worse — you will be tempted to `continue` on
   non-vowels and forget that the *index* still advances.

### 7. Interview variations

- **LC 525 *Contiguous Array* — longest subarray with equally many 0s and 1s.** This is the
  1-bit case, and the standard framing is the `±1` transform (Pattern 5): map `0 → -1`, then
  "equal counts" ⟺ "sum 0" ⟺ "two prefix sums equal".

  ```python
  def findMaxLength(nums):
      first = {0: -1}
      run = ans = 0
      for i, v in enumerate(nums):
          run += 1 if v == 1 else -1      # the ±1 transform
          if run in first:
              ans = max(ans, i - first[run])
          else:
              first[run] = i
      return ans

  assert findMaxLength([0, 1]) == 2
  assert findMaxLength([0, 1, 0]) == 2
  assert findMaxLength([0, 0, 1, 0, 0, 0, 1, 1]) == 6
  ```

  Verified against O(n²) brute force on 4000 random 0/1 arrays of length ≤ 10. Note it is
  *equally* a parity problem: `run % 2` is not enough, you need the actual difference, so here
  the state is an integer rather than a bit. The choice of state is yours; the routine is not.

- **"At most one odd count"** (permutable to a palindrome): the answer for a fixed `r` is the
  best over `mask` **and** the 26 masks differing in one bit — 27 lookups per index, still
  O(26n). LC 1177 *Can Make Palindrome from Substring* uses the offline version of this.
- **"Every character appears a multiple of 3 times"** — parity generalises to counts mod 3, but
  then the state is a base-3 vector, not a bitmask; the key becomes a tuple or an integer in
  base 3. The routine survives; only the key encoding changes.
- **Counting instead of maximising** — "how many substrings have all vowels even" needs a
  Counter of masks and `ans += cnt[mask]` before the insert, exactly Pattern 2.
- **Fixed window length** — then it is a rolling mask, not a prefix map: file **26**, Pattern 10.

### 8. Practice — no solutions

- **Entry:** 525 Contiguous Array · 1524 Number of Sub-arrays With Odd Sum
- **Core:** 1371 Find the Longest Substring Containing Vowels in Even Counts · 1177 Can Make Palindrome from Substring · 1930 Unique Length-3 Palindromic Subsequences (different tool — notice why)
- **Stretch:** 1915 Number of Wonderful Substrings · 2588 Count the Number of Beautiful Subarrays · 1542 Find Longest Awesome Substring

---

## Pattern 5 — Transform the values, *then* prefix

### 1. Intuition, no code

The prefix machinery is fixed and boring. Every "new" problem in this family is the same three
lines of code fed a different array. So the actual work in an unseen problem is answering one
question:

> **What number should I put at position `i` so that "the property holds on `a[i..j]`" becomes
> "the prefix sums at `i` and `j+1` are related in the simplest possible way"?**

That is the entire creative act. A catalogue of the transforms that keep coming up:

| The property | Put at position `i` | Then the property is |
|---|---|---|
| equal numbers of 0s and 1s | `+1` for 1, `−1` for 0 | prefix sums **equal** |
| equal numbers of `a` and `b` in a string | `+1` / `−1` / `0` | prefix sums equal |
| "as many opens as closes so far" | `+1` for `(`, `−1` for `)` | prefix ≥ 0 everywhere, ends at 0 |
| count of elements satisfying P in a range | `1` if `P(a[i])` else `0` | difference of prefixes |
| average of the subarray ≥ `x` | `a[i] − x` | sum ≥ 0 |
| average of the subarray == `x` exactly | `a[i] − x` | sum == 0 → *equal* prefixes |
| sum divisible by `k` | `a[i] mod k` (and prefix mod k) | prefix residues equal |
| sum ≡ `t` (mod p) | as above | residues differ by `t` |
| every symbol an even number of times | `1 << id(c)`, folded with XOR | masks equal |
| more `1`s than `0`s (strictly) | `+1` / `−1` | prefix strictly increases across the range |
| product of a range (no zeros, positives) | `log(a[i])` or the exponent vector | sums — but see §2.3, prefer prefix/suffix products |
| "number of steps net upward" | `+1` / `−1` per move | position = prefix |

Two things to notice about that table. First, **the right column has only three entries**:
*equal prefixes*, *difference of prefixes*, *sign of a prefix*. Second, the transform is always
a **pointwise** function of the element — it never looks at neighbours. If your would-be
transform needs to look left, it isn't a transform, and you're in DP territory.

### 2. Recognition

You are in this pattern whenever the statement's predicate is *almost* "the sum of the subarray
is X", with a wrapper you can dissolve:

- **"equal number of"** → `±1`;
- **"divisible by" / "modulo"** → residues;
- **"average"** → subtract the target from every element (the classic disguise: LC 1013
  *Partition Array Into Three Parts With Equal Sum* is a sum problem; "average of a subarray of
  length ≥ k is maximised" is a **binary search on the answer** plus this transform, LC 644);
- **"even/odd number of"** → parity bits;
- **"count of X in the range"** → 0/1 indicator;
- **"more/fewer than"** → `±1` and a sign question.

**Where it looks applicable and is not.** LC 1124 *Longest Well-Performing Interval* — "tiring
days (> 8 hours) strictly outnumber non-tiring days" — *does* respond to the `±1` transform, and
the condition becomes `pre[j+1] - pre[i] > 0` — but that is a **strict inequality**, not an
equality, so a plain hash-map lookup is not enough (you need the earliest index with prefix
`pre[j+1] - 1`, exploiting that prefixes move by ±1 and so cannot skip a value). The transform
was right; the lookup had to change. Contrast LC 152 *Maximum Product Subarray*, where no
pointwise transform helps at all: `log` fails on zeros and negatives, and the answer depends on
sign interactions between neighbours. That one is a two-state DP.

### 3. Minimal template, derived from the invariant

There is no new template — the invariant is Pattern 2's. What is worth writing down is the
**checklist** the transform must satisfy, because each item corresponds to a real bug:

1. **Pointwise.** `t(a[i])` may not depend on `i` or on other elements. (If it does, the prefix
   telescoping identity does not hold.)
2. **Preserves the question.** `property(a[i..j]) ⟺ predicate(sum of t over i..j)`. Write this
   equivalence out; do not assume it.
3. **Handles the empty prefix.** `t` applied to nothing is 0, which is why the `{0: …}` seed is
   still correct after transforming.
4. **Keeps values small enough to hash.** Residues and masks are fine; `float` logs are not —
   floating point equality on accumulated logs is a genuine wrong-answer source.

```python
def count_subarrays_with_transformed_sum(a, transform, k):
    """Count subarrays whose transformed sum equals k. The transform IS the algorithm."""
    from collections import defaultdict
    seen = defaultdict(int)
    seen[0] = 1
    run = ans = 0
    for v in a:
        run += transform(v)
        ans += seen[run - k]
        seen[run] += 1
    return ans

# "how many subarrays contain exactly 3 odd numbers"  (LC 1248 with k = 3)
assert count_subarrays_with_transformed_sum([1, 1, 2, 1, 1], lambda v: v & 1, 3) == 2
# "how many subarrays have equally many 0s and 1s"    (the ±1 transform, k = 0)
assert count_subarrays_with_transformed_sum([0, 1, 0], lambda v: 1 if v else -1, 0) == 2
```

### 4. Worked LeetCode example — LC 1590 *Make Sum Divisible by P*

**a. Problem.** Given `nums` and `p`, remove the **smallest possible contiguous subarray** (but
not the whole array) so that the sum of the remaining elements is divisible by `p`. Return its
length, or `-1` if impossible. Return `0` if the array already qualifies.
Constraints: `1 ≤ len(nums) ≤ 10^5`, `1 ≤ nums[i] ≤ 10^9`, `1 ≤ p ≤ 10^9`.

**Thought process — what actually goes through your head, in order:**

1. *"Remove a contiguous subarray so the rest is divisible by p."* The thing I remove is a
   subarray, so this is a subarray problem in disguise — but the **condition is on the
   complement**, which is the first thing to fix.
2. *First idea: binary search on the answer length.* "Smallest length L such that some window of
   length L works" — tempting because "smallest" often means binary search. Rejected quickly:
   the predicate is not monotone in L. A window of length 3 working does not imply one of
   length 4 works (divisibility does not improve with size). **Rejected: no monotonicity.**
3. *Rewrite the condition on the complement.* Let `total = Σ nums` and let `S` be the sum of the
   removed window. `(total - S) % p == 0` ⟺ `S ≡ total (mod p)`. Define `target = total % p`.
   If `target == 0` the answer is 0 immediately. Otherwise I need the **shortest subarray whose
   sum ≡ target (mod p)**. Now it is a plain subarray problem again.
4. *Transform.* Work entirely in residues: `run = (run + v) % p`. Then
   `S ≡ target` ⟺ `pre[j+1] - pre[i] ≡ target` ⟺ `pre[i] ≡ pre[j+1] - target (mod p)`.
   Equality on one key → hash map. **Cue: "divisible by p" → residues; "shortest" → store the
   latest index.**
5. *Which index to store?* Length is `j+1 - i`; minimising it means maximising `i`, so I
   **overwrite** `last[residue]` at every step — the exact opposite of LC 523 and LC 1371, and
   the thing I get wrong if I run on autopilot. Writing "shortest ⇒ latest" on the scratch pad
   before coding is what prevents it.
6. *Two edge cases I check before submitting.* (i) Removing the whole array is forbidden, so a
   candidate of length `n` must be rejected — initialise `best = n` and return `-1` if it never
   improves. (ii) `target == 0` must short-circuit *before* the loop: with `target = 0` the
   lookup key equals the key just inserted, so the loop finds a spurious length-1 window and
   returns 1 where the answer is 0 (`nums = [4, 0]`, `p = 4`).
7. *The negative-modulo worry, and why it evaporates.* `(run - target) % p` could be negative in
   C or Java, and would need `((x % p) + p) % p`. In Python `%` always returns a value in
   `[0, p)`, so the naive expression is already the canonical residue. One fewer line than the
   C++ editorial, and worth saying out loud in an interview.

**b. Brute force + complexity.** For every `(i, j)`, check `(total - sum(i..j)) % p == 0` using
prefix sums: O(n²) pair-steps = 10¹⁰ at `n = 10^5`. Dead.

**c. Key observation.** The condition on the *complement* becomes a condition on the *window*:
`S ≡ total (mod p)`. Once phrased that way it is Pattern 2 with `key = pre % p` and
`want = (pre - target) % p`.

**d. Derivation.** Steps 3–5.

**e. Dry run** on `nums = [3, 1, 4, 2]`, `p = 6`. `total = 10`, `target = 10 % 6 = 4`. Seed
`last = {0: -1}`.

| i | `v` | `run = (run+v) % 6` | `want = (run − 4) % 6` | `last[want]` | candidate `i − last[want]` | best | `last` after |
|---|---|---|---|---|---|---|---|
| — | — | 0 | — | — | — | 4 | `{0: −1}` |
| 0 | 3 | 3 | 5 | absent | — | 4 | `{0:−1, 3:0}` |
| 1 | 1 | 4 | 0 | **−1** | 1 − (−1) = **2** | 2 | `{0:−1, 3:0, 4:1}` |
| 2 | 4 | 2 | 4 | **1** | 2 − 1 = **1** | **1** | `{…, 2:2}` |
| 3 | 2 | 4 | 0 | −1 | 3 − (−1) = 4 | 1 | `{…, 4:3}` |

Answer 1 — remove `nums[2] = 4`, leaving `3 + 1 + 2 = 6`, divisible by 6. Row `i = 2` is where
the overwrite discipline matters: `last[4]` was 1 (not −1), giving the short window.

**f. Final code.**

```python
def minSubarray(nums, p):
    total = sum(nums)
    target = total % p
    if target == 0:
        return 0                       # nothing to remove
    n = len(nums)
    last = {0: -1}                     # residue -> most recent index of that prefix
    run = 0
    best = n                           # n means "only the whole array works" = illegal
    for i, v in enumerate(nums):
        run = (run + v) % p
        want = (run - target) % p      # Python % is already in [0, p)
        if want in last:
            best = min(best, i - last[want])
        last[run] = i                  # SHORTEST -> keep the latest index
    return best if best < n else -1

assert minSubarray([3, 1, 4, 2], 6) == 1
assert minSubarray([6, 3, 5, 2], 9) == 2
assert minSubarray([1, 2, 3], 3) == 0
assert minSubarray([1, 2, 3], 7) == -1
assert minSubarray([1000000000, 1000000000, 1000000000], 3) == 0
```

Cross-checked against an O(n²) brute force (`(total - window_sum) % p == 0`, rejecting the
full-array window) on 4000 random arrays of length ≤ 8 with values in `[0, 12]` and `p ≤ 9`.

**g. Complexity.** **Time O(n)** — one modular add, one dict read and one dict write per
element, each O(1) expected. **Space O(min(n, p))** — the map holds one entry per distinct
residue seen, and there are at most `p` residues and at most `n+1` insertions.

### 5. Correctness / invariant proof

*Reduction.* Removing `nums[i..j]` leaves sum `total - S` where `S = pre[j+1] - pre[i]`. Then
`(total - S) ≡ 0 (mod p)` ⟺ `S ≡ total ≡ target (mod p)`. The two problems have identical
solution sets, so the minimum length is the same. ✓

*Invariant.* Before processing index `i`, `last[v]` is the **largest** index `t ≤ i` with
`pre[t] ≡ v`; it is maintained by overwriting on every insert, and seeded with `pre[0] = 0` at
index −1. ✓

*Optimality.* Fix the right endpoint `i`. Valid left endpoints are exactly the `t` with
`pre[t] ≡ (pre[i+1] - target)`, and the window length is `i - t`, minimised by the largest such
`t` — which is what `last` holds. Taking the minimum over all `i` therefore examines the best
window for every right endpoint, so no shorter valid window exists. ✓

*The `-1` case.* `best` starts at `n`. A window of length `n` is the whole array, which the
statement forbids; every legal window has length `< n`. So `best < n` after the loop iff a legal
window was found. Note also that a length-`n` "match" always exists when `target != 0` only if
`total ≡ target`, which is true by definition — so the guard is not decorative, it fires. ∎

### 6. Common mistakes, each with a concrete counterexample

1. **Storing the earliest index (copying LC 523 / LC 1371 by muscle memory).** The failure is
   not subtle: on `nums = [2, 1]`, `p = 2` it returns **−1** — "impossible" — when the answer is
   **1** (remove the `1`, leaving `[2]`).

   ```python
   def minSubarray_earliest(nums, p):
       total = sum(nums); target = total % p
       if target == 0: return 0
       n = len(nums); first = {0: -1}; run = 0; best = n
       for i, v in enumerate(nums):
           run = (run + v) % p
           want = (run - target) % p
           if want in first:
               best = min(best, i - first[want])
           if run not in first:            # BUG: earliest, not latest
               first[run] = i
       return best if best < n else -1

   assert minSubarray_earliest([2, 1], 2) == -1           # true answer 1
   assert minSubarray_earliest([6, 1, 0, 9, 9], 2) == 2   # true answer 1
   ```

   The second case is the more dangerous shape: a plausible number, just not the smallest.

2. **Forgetting `target == 0 → 0`.** Without the short-circuit, `want == run`, and the map
   already holds `run` from the previous step, so the loop happily "finds" a window. On
   `nums = [4, 0]`, `p = 4` it returns **1** instead of **0** — it removes an element from an
   array that was already divisible.
3. **Forgetting the "not the whole array" rule.** Initialising `best = n + 1` and returning
   `best` when `best <= n` lets `[1,2,3]`, `p = 7` return **3** instead of **−1**.
4. **Taking `% p` of `total` but not of the running prefix** (or vice versa). Mixing residue
   space and integer space makes `want` meaningless; on large values it silently under-counts.
5. **Porting `((run - target) % p + p) % p` from a C++ solution.** Harmless, but it signals you
   have not internalised that Python's `%` is already non-negative — and the double-mod hides
   the one place where a genuine sign bug *could* live if you ever used `math.fmod` or `divmod`
   on floats.

### 7. Interview variations

- **LC 1248 *Count Number of Nice Subarrays*** — "exactly `k` odd numbers". Transform
  `v → v & 1`, then it is LC 560 verbatim.
- **LC 930 *Binary Subarrays With Sum*** — already 0/1; the interesting variant is "at most S"
  minus "at most S−1", which is the standard trick for turning *exactly* into two *at-most*
  window queries (file **06**).
- **LC 1074 (2-D)** — collapse a column range to a single number per row, then this pattern.
  See Pattern 8.
- **"Longest subarray with average ≥ x"** — subtract `x`, then you need the longest subarray
  with sum ≥ 0: a *monotonic-stack over prefix minima* problem (LC 962-flavoured), not a hash
  map, because the target is an inequality.
- **"Split the array into three parts with equal sums"** (LC 1013) — transform is none, but the
  prefix array plus arithmetic on `total // 3` solves it in one pass.
- **Weighted counting** — "sum of `i` over all valid left endpoints" is Pattern 3's `idxsum`
  idea: the map's value can be any aggregate, not just a count.

### 8. Practice — no solutions

- **Entry:** 1248 Count Number of Nice Subarrays · 525 Contiguous Array · 1013 Partition Array Into Three Parts With Equal Sum
- **Core:** 1590 Make Sum Divisible by P · 930 Binary Subarrays With Sum · 1524 Number of Sub-arrays With Odd Sum
- **Stretch:** 1124 Longest Well-Performing Interval · 644 Maximum Average Subarray II · 2488 Count Subarrays With Median K

---

## Pattern 6 — Difference arrays: range update in O(1), one sweep at the end

> **This is the pattern with no coverage anywhere else in the knowledge base.** It is small,
> it is mechanical, and it converts a class of "obviously O(n·m)" problems into O(n + m) with
> four lines of code. Read this section twice.

### 1. Intuition, no code

Suppose a road crew adds `v` metres of tarmac to every kilometre marker from `l` to `r`. You
could walk the whole stretch and add `v` to each marker — `r - l + 1` writes. Or you could put
up **two signs**: one at `l` saying "*from here on, everything is `v` higher*", and one at
`r+1` saying "*from here on, that `v` no longer applies*". Two writes, regardless of how long
the stretch is. At the end of the day you walk the road **once**, carrying a running total, and
read off every marker's true height.

That is the whole pattern:

```
updates ---(2 writes each)---> diff array ---(one prefix-sum sweep)---> the real array
```

And the reason it is *exactly* correct rather than approximately correct is §0.4: `diff` is the
discrete derivative of `a`, and a prefix sum is the discrete integral. Editing the derivative on
two points and re-integrating gives you the array you wanted, because integration turns a
"+v spike at `l`" into "+v for everything from `l` onwards" — a **step function**. Two steps of
opposite sign make a **box**, and a box is a range update.

```
diff:   0   0  +v   0   0  -v   0   0
                l           r+1
sweep:  0   0  +v  +v  +v   0   0   0        <- exactly [l, r] raised by v
              (l                r)
```

Everything difficult about difference arrays is contained in that picture. If you can redraw it
from memory you will never write `diff[r] -= v` by accident.

### 2. Recognition — how to spot it in an unseen problem

The tell is a **mismatch between what is cheap to describe and what is expensive to do**:

- the input is a list of **operations on ranges** — `[l, r, val]`, `[first, last, seats]`,
  `[start, end]`, "add 1 to every element between …";
- **all** the updates are given up front, and the query comes afterwards ("return the final
  array", "return the maximum", "was the capacity ever exceeded");
- the sizes multiply badly: `n ≤ 10^5` cells **and** `m ≤ 10^5` updates ⇒ 10¹⁰ elementwise
  writes, but only 2·10⁵ delta writes;
- the array starts as all zeros (or as a known array you can convert with one `difference()`
  call);
- a phrase like "**you don't need to return anything, modify in place**" attached to range ops.

**Where it looks applicable and is not.**

- **Updates interleaved with queries.** "After each update, report the maximum" — the diff array
  gives you O(1) updates but O(n) reads, so you are back to O(nm). That is a segment tree with
  lazy propagation, file **28**. The discriminator: *is there a query between two updates?*
- **Non-additive range operations.** "Set every element in `[l, r]` to `v`" (assignment, not
  addition) does not compose as deltas — two overlapping assignments do not add. That is lazy
  propagation or an interval map. Likewise "multiply the range by `v`" (unless you take logs, or
  work with a second diff array over exponents).
- **The range is defined by *values*, not indices.** "Add 1 to every element that is greater
  than x" is not a contiguous range unless the array is sorted.

### 3. Minimal template, derived from the invariant

**The invariant:** at all times, `a[i] = diff[0] + diff[1] + … + diff[i]`. So `diff[k]` owns
"the amount by which everything from index `k` onwards is raised".

**Derivation 1 — from the invariant directly.** I want `a[i] += v` exactly for `l ≤ i ≤ r`.
Writing `diff[l] += v` raises the running sum for every `i ≥ l` — right on `[l, ∞)`, wrong on
`(r, ∞)`. Cancel the overshoot by writing `diff[r+1] -= v`, which lowers everything from `r+1`
onwards by the same `v`. Net effect: `+v` exactly on `[l, r]`. Two writes, and there is nothing
to choose — the `r+1` is *forced*, because `r` itself must still be raised.

**Derivation 2 — from the difference operator (the formal one).** Let `b[i] = a[i] + v·[l ≤ i ≤ r]`.
Then

```
D(b)[i] = b[i] - b[i-1]
        = D(a)[i] + v·( [l ≤ i ≤ r] - [l ≤ i-1 ≤ r] )
```

The bracketed indicator difference is `+1` when `i == l` (the box starts), `-1` when `i == r+1`
(the box ends), and `0` everywhere else — a box function's derivative is a pair of opposite
spikes. Hence `D(b) = D(a)` except `D(b)[l] = D(a)[l] + v` and `D(b)[r+1] = D(a)[r+1] - v`. ∎

**Why length `n+1`.** When `r == n-1`, `r+1 == n` is out of range for an `n`-cell array. Three
bad options exist (skip the write when `r == n-1`; use a `try`; use `min(r+1, n-1)` — which is
*wrong*), and one good one: allocate `n+1` cells and throw the last away after the sweep. The
extra cell is the same sentinel as `pre[0]`, on the other end.

```python
from itertools import accumulate

def apply_range_updates(n, updates):
    """updates: (l, r, v) with l, r inclusive. Returns the final array."""
    diff = [0] * (n + 1)                  # n+1: r+1 may legitimately be n
    for l, r, v in updates:
        diff[l] += v                      # raise everything from l onwards
        diff[r + 1] -= v                  # ...and undo it from r+1 onwards
    return list(accumulate(diff))[:n]     # one sweep; drop the sentinel cell

assert apply_range_updates(5, [(1, 3, 2)]) == [0, 2, 2, 2, 0]
assert apply_range_updates(5, [(0, 4, 1), (2, 2, 10)]) == [1, 1, 11, 1, 1]
assert apply_range_updates(3, [(0, 2, 5)]) == [5, 5, 5]        # r+1 == n, uses the extra cell
```

Verified against a naive elementwise loop on 4000 random instances (`n ≤ 12`, up to 6 updates,
values in `[-5, 5]`).

If the array does **not** start at zero, convert it once — `diff = difference(a)` from §0.4 —
apply the updates, and sweep. That is the general form, packaged:

```python
from itertools import accumulate

class Difference:
    """Range-add / read-later array. O(1) per update, O(n) to materialise."""
    def __init__(self, n, base=None):
        self.n = n
        self.d = [0] * (n + 1)
        if base is not None:
            prev = 0
            for i, v in enumerate(base):
                self.d[i] = v - prev        # d = discrete derivative of base
                prev = v
    def add(self, l, r, v):                 # inclusive [l, r]
        self.d[l] += v
        self.d[r + 1] -= v
    def build(self):
        return list(accumulate(self.d))[:self.n]

D = Difference(5, [1, 2, 3, 4, 5])
D.add(1, 3, 10)
D.add(0, 0, -1)
assert D.build() == [0, 12, 13, 14, 5]
```

Verified against elementwise application on 3000 random bases and update lists.

### 4. Worked LeetCode example — LC 1109 *Corporate Flight Bookings*

**a. Problem.** There are `n` flights labelled `1` to `n`. `bookings[i] = [first, last, seats]`
means `seats` seats were booked on **every** flight from `first` to `last` **inclusive**. Return
an array of length `n` where entry `j` is the total seats booked on flight `j+1`.
Constraints: `1 ≤ n ≤ 2·10^4`, `1 ≤ len(bookings) ≤ 2·10^4`,
`1 ≤ first ≤ last ≤ n`, `1 ≤ seats ≤ 10^4`.

**Thought process — what actually goes through your head, in order:**

1. *Read the two sizes together.* `n ≤ 2·10^4` flights and `2·10^4` bookings. A booking can span
   the whole range, so the obvious loop is 2·10⁴ × 2·10⁴ = **4·10⁸ writes**. In Python that is
   ~minutes. So the intended solution must not touch every cell of every range. That single
   observation — *the total work must not be proportional to the total range length* — is the
   whole problem statement, restated.
2. *First idea: sort the bookings and merge overlapping ones.* Rejected: merging is for
   *unioning* intervals; here overlapping bookings **add**, they don't collapse. Merging would
   lose the multiplicities. (This is the reflex from the intervals file, file **14**, misfiring —
   worth naming, because it is the most common wrong turn here.)
3. *Second idea: for each flight, ask which bookings cover it.* That is the transpose of the same
   O(n·m) work, dressed up. Rejected for the same reason — unless I can answer "which bookings
   cover flight j" in better than O(m), which needs an interval tree I don't want to write.
4. *Third idea: a running total.* Walk the flights left to right carrying a running count of
   "seats currently active". A booking `[first, last, seats]` **joins** the running count at
   `first` and **leaves** it after `last`. So all I need is, per flight, the *net change* to the
   running count. **That is the difference array.** Cue: "**many range updates, one read at the
   end**".
5. *Now the indexing, which is where this problem actually bites.* Flights are labelled `1..n`
   but the output array is 0-indexed. I decide once, at the boundary: flight `f` lives at output
   index `f-1`. So a booking `[first, last, seats]` covers output indices `first-1 .. last-1`,
   and the two writes are `diff[first-1] += seats` and `diff[(last-1)+1] = diff[last] -= seats`.
   The `-1` and the `+1` cancel on the right end and *that is why the code looks asymmetric*.
   Writing it as `diff[last-1+1]` on the scratch pad before simplifying is what stops the error.
6. *Size check.* `last` can be `n`, so `diff` must have index `n` available ⇒ length `n+1`.
7. *Sanity check before coding:* one booking `[1, n, 1]` must produce all-ones. `diff[0] += 1`,
   `diff[n] -= 1`, sweep → `[1]*n` and the `-1` lands in the discarded cell. ✓

**b. Brute force + complexity.** `for f, l, s in bookings: for i in range(f-1, l): ans[i] += s`
— O(n·m) time because each booking writes to every cell it covers, and both are 2·10⁴, so
4·10⁸ writes worst case. O(n) space.

**c. The key observation that kills the brute force.** A range update is a *constant-size* edit
to the difference array. The information "add `s` to a stretch" costs two numbers, not
`last - first + 1` numbers.

**d. Derivation.** §3, plus the 1-indexed conversion in thought-step 5.

**e. Dry run** on `bookings = [[1,2,10],[2,3,20],[2,5,25]]`, `n = 5`. `diff` has 6 cells.

| booking | writes | `diff` after |
|---|---|---|
| — | — | `[0, 0, 0, 0, 0, 0]` |
| `[1, 2, 10]` | `diff[0] += 10`, `diff[2] -= 10` | `[10, 0, −10, 0, 0, 0]` |
| `[2, 3, 20]` | `diff[1] += 20`, `diff[3] -= 20` | `[10, 20, −10, −20, 0, 0]` |
| `[2, 5, 25]` | `diff[1] += 25`, `diff[5] -= 25` | `[10, 45, −10, −20, 0, −25]` |

Sweep (running sum), keeping the first 5 cells:

| index | 0 | 1 | 2 | 3 | 4 | (5) |
|---|---|---|---|---|---|---|
| `diff` | 10 | 45 | −10 | −20 | 0 | −25 |
| running | **10** | **55** | **45** | **25** | **25** | 0 |

Answer `[10, 55, 45, 25, 25]`. Note cell 5: the running total returns to 0, which is the
arithmetic proof that every booking was closed — a free self-check you can assert in tests.

**f. Final code.**

```python
from itertools import accumulate

def corpFlightBookings(bookings, n):
    diff = [0] * (n + 1)                    # index n is a legal target (last == n)
    for first, last, seats in bookings:     # flights are 1-indexed
        diff[first - 1] += seats            # flight `first` is output index first-1
        diff[last] -= seats                 # (last-1) + 1 == last
    return list(accumulate(diff))[:n]

assert corpFlightBookings([[1, 2, 10], [2, 3, 20], [2, 5, 25]], 5) == [10, 55, 45, 25, 25]
assert corpFlightBookings([[1, 2, 10], [2, 2, 15]], 2) == [10, 25]
assert corpFlightBookings([[1, 1, 7]], 1) == [7]                  # last == n == 1
assert corpFlightBookings([], 3) == [0, 0, 0]
```

Cross-checked against the elementwise brute force on 3000 random instances (`n ≤ 10`, up to 6
bookings) — the naive loop and the difference array agree on every one.

**g. Complexity.** **Time O(n + m)** — `m` bookings × exactly 2 array writes each, then one
sweep of `n+1` cells (in C, via `accumulate`); no operation depends on the *length* of a
booking's range. **Space O(n)** — one array of `n+1` ints, reused as the output.

Measured, to make the asymptotics concrete: with `n = 20000` cells and `20000` random range
updates, the elementwise loop takes **4.6–4.8 s** across repeated runs on this machine and
the difference array **0.003 s** — a **~1700–1800×** gap, one that grows linearly with `n`.

```python
from itertools import accumulate
import random, time

def naive_apply(n, ups):
    a = [0] * n
    for l, r, v in ups:
        for i in range(l, r + 1):
            a[i] += v
    return a

def diff_apply(n, ups):
    d = [0] * (n + 1)
    for l, r, v in ups:
        d[l] += v
        d[r + 1] -= v
    return list(accumulate(d))[:n]

random.seed(7)
N = 20000
UPS = []
for _ in range(20000):
    l = random.randrange(N); r = random.randrange(l, N)
    UPS.append((l, r, 1))

t0 = time.perf_counter(); x = naive_apply(N, UPS)
t1 = time.perf_counter(); y = diff_apply(N, UPS)
t2 = time.perf_counter()
assert x == y                                   # same answer, ~1700x apart
print(f"naive {t1-t0:.3f}s   diff {t2-t1:.3f}s   ratio {(t1-t0)/(t2-t1):.0f}x")
```

### 5. Correctness / invariant proof

*Claim.* After applying `m` updates `(l_t, r_t, v_t)` to a zero `diff` array of length `n+1` and
sweeping, cell `i` holds `Σ_t v_t · [l_t ≤ i ≤ r_t]` — i.e. exactly the elementwise result.

*Proof.* The sweep computes `a[i] = Σ_{k ≤ i} diff[k]`. Because both the sweep and the updates
are linear, it suffices to prove it for a single update `(l, r, v)` and sum. For that single
update, `diff[k] = v·[k = l] - v·[k = r+1]`, so

```
a[i] = Σ_{k≤i} diff[k] = v·[l ≤ i] - v·[r+1 ≤ i] = v·( [i ≥ l] - [i ≥ r+1] ) = v·[l ≤ i ≤ r]
```

since `[i ≥ l] - [i ≥ r+1]` is 1 exactly when `i ≥ l` and `i ≤ r`. ∎

*Two corollaries worth remembering.*
- **Order-independence.** The updates commute — they are additions to independent cells — so
  they may be applied in any order, in parallel, or streamed. Nothing in the pattern needs the
  updates sorted. (Contrast the sweep-line form in Pattern 7, which *does* sort.)
- **The trailing cell must return to 0.** `Σ_k diff[k] = Σ_t (v_t - v_t) = 0`, so the running
  total after the last cell is 0. If your sweep does not end at zero, an update was opened and
  never closed — the fastest possible unit test for this pattern.

### 6. Common mistakes, each with a concrete counterexample

1. **`diff[r] -= v` instead of `diff[r+1] -= v`.** Closes the box one cell early, so the last
   element of every range is missed.

   ```python
   from itertools import accumulate
   def apply_bug(n, updates):
       diff = [0] * (n + 1)
       for l, r, v in updates:
           diff[l] += v
           diff[r] -= v                      # BUG: should be r + 1
       return list(accumulate(diff))[:n]
   assert apply_bug(5, [(1, 3, 2)]) == [0, 2, 2, 0, 0]      # true answer [0, 2, 2, 2, 0]
   ```

   Note how plausible the output is — the shape is right, only the last cell of the range is
   wrong. On a single-cell update `(2, 2, v)` the bug produces **all zeros**, which is the case
   to test first.

2. **Allocating `n` cells instead of `n+1`.** `IndexError: list assignment index out of range`
   the first time an update ends at the last element — or, if you "fixed" it with
   `if r + 1 < n:`, a silently wrong answer is avoided, but writing `diff[min(r+1, n-1)] -= v`
   *does* corrupt the last cell: `apply` with that fix on `n=3, [(0,2,5)]` gives `[5,5,0]`
   instead of `[5,5,5]`.

3. **Forgetting the sweep.** Returning `diff` instead of its prefix sums. On
   `n=5, [(1,3,2)]` you return `[0,2,0,0,-2]` instead of `[0,2,2,2,0]`. Easy to spot; easy to do
   when the sweep and the updates live in different functions.

4. **Half-open vs closed confusion.** See Pattern 7, mistake 1 — LC 1094's `to` is a drop-off
   point, so the passenger is *not* aboard at `to`, and the correct write is `diff[to] -= num`
   with **no** `+1`. Using `+1` on that problem returns `False` for
   `trips = [[2,1,5],[3,5,7]]`, `capacity = 4` where the answer is `True`.

5. **Applying updates to a non-zero base array without converting it first.** If `a` starts as
   `[1,2,3]` and you build `diff = [0,0,0,0]`, you get the *deltas* only, not the final array.
   Either start from `difference(a)` (the `Difference` class above) or add `a` back elementwise
   after the sweep — but do exactly one of the two.

### 7. Interview variations

**LC 370 *Range Addition*** (premium) — the naked version of the pattern: length `n`, updates
`[start, end, inc]`, 0-indexed, return the array.

```python
from itertools import accumulate

def getModifiedArray(length, updates):
    diff = [0] * (length + 1)
    for start, end, inc in updates:
        diff[start] += inc
        diff[end + 1] -= inc
    return list(accumulate(diff))[:length]

assert getModifiedArray(5, [[1, 3, 2], [2, 4, 3], [0, 2, -2]]) == [-2, 0, 3, 5, 3]
assert getModifiedArray(1, [[0, 0, 100]]) == [100]
```

**LC 2848 *Points That Intersect With Cars*** — count the **integer points** covered by at
least one closed interval `[start, end]`. The extra idea: after the sweep you do not want the
values, you want *how many cells are non-zero*.

```python
def numberOfPoints(nums):
    LIM = 102                                  # constraints: 1 <= start <= end <= 100
    diff = [0] * (LIM + 1)
    for s, e in nums:
        diff[s] += 1
        diff[e + 1] -= 1                       # closed interval -> +1 on the right end
    run = ans = 0
    for x in range(LIM):
        run += diff[x]
        if run > 0:                            # covered by at least one car
            ans += 1
    return ans

assert numberOfPoints([[3, 6], [1, 5], [4, 7]]) == 7
assert numberOfPoints([[1, 3], [5, 8]]) == 7
assert numberOfPoints([[1, 1]]) == 1
```

Cross-checked against `len(set().union(*[range(s, e+1) …]))` on 3000 random instances. Note
`run > 0` rather than `run == 1`: overlapping cars must not be counted twice, and `> 0` is the
"union" semantics. If the question had been "points covered by **exactly one** car", it would be
`run == 1` — that one-character change is a favourite follow-up.

**Second-order difference arrays — adding an arithmetic progression to a range.** Sometimes the
update is not "add `v` to `[l, r]`" but "add `s, s+d, s+2d, …` to `[l, r]`" (LC 2251-flavoured,
common in CP). A range-add on the array is a point-pair edit on its derivative; a *ramp*-add on
the array is a **range-add on its derivative**, which is itself a point-pair edit on the second
derivative. So apply the trick twice:

```python
from itertools import accumulate

def apply_ap_updates(n, updates):
    """updates: (l, r, s, d)  meaning  a[l + t] += s + t*d  for t = 0 .. r-l."""
    E = [0] * (n + 3)                    # second-difference array; needs r+2
    for l, r, s, d in updates:
        last = s + (r - l) * d           # the value added at index r
        E[l]     += s                    # D[l] += s
        E[l + 1] += d - s                # D[l+1..r] += d  (and undo the s spike)
        E[r + 1] -= d + last             # close the ramp, and drop D by `last`
        E[r + 2] += last                 # ...as a point edit, so undo it one cell later
    D = list(accumulate(E))              # first difference of the answer
    return list(accumulate(D))[:n]       # the answer

assert apply_ap_updates(6, [(1, 4, 10, 2)]) == [0, 10, 12, 14, 16, 0]
assert apply_ap_updates(4, [(0, 3, 1, 1), (1, 2, 5, 0)]) == [1, 7, 8, 4]
```

Verified against an elementwise loop on 5000 random instances (`n ≤ 10`, up to 4 updates, `s` in
`[-5,5]`, `d` in `[-3,3]`). The derivation to remember is not the four lines — it is the
sentence: *k-th order polynomial range updates need a (k+1)-th order difference array.*

**Other twists to expect.** "Return the maximum element after all updates" — sweep and take the
max, never materialise (LC 1109's follow-up shape). "Which index changed the most?" — same
sweep, track the argmax. "Updates arrive online but queries come only at the end" — still fine,
the pattern never needs the updates sorted. "Updates and queries interleave" — stop, that is a
BIT/segment tree, file **28**. "The array is 2-D" — Pattern 9.

### 8. Practice — no solutions

- **Entry:** 370 Range Addition · 1109 Corporate Flight Bookings · 2848 Points That Intersect With Cars
- **Core:** 1094 Car Pooling · 1893 Check if All Integers in a Range Are Covered · 1854 Maximum Population Year · 2381 Shifting Letters II · 1943 Describe the Painting
- **Stretch:** 2251 Number of Flowers in Full Bloom (and notice the two ways to do it) · 2158 Amount of New Area Painted Each Day · 3355 Zero Array Transformation I · 732 My Calendar III

---

## Pattern 7 — The sweep line: a difference array whose index set is sorted keys

### 1. Intuition, no code

A difference array is a sweep line. Look at what the sweep actually does:

```
for x in 0 .. n:            # positions, in increasing order
    running += diff[x]      # apply all events registered at x
    <use running>           # `running` is the value at x
```

That is a **sweep**: move a vertical line left to right, and at each coordinate apply the
deltas that live there. The array is just a *dense index* into the event list — one slot per
coordinate, most of them zero.

The moment coordinates become large (`0 ≤ t ≤ 10^9`) or non-integer (times, floats), the dense
index is impossible: you cannot allocate 10⁹ cells. But the *sweep* is fine — there are only
`2m` non-zero events, one per interval endpoint. So drop the array, keep the events, and sort
them:

```
difference array:   index = the coordinate itself         O(RANGE + m)
sweep line:         index = the sorted list of endpoints  O(m log m)
```

They compute the same numbers. Which one is faster depends on `RANGE` versus `m log m`:
1001 locations and 1000 trips (LC 1094) → the array wins on constants and simplicity;
10⁹ timestamps and 10⁵ intervals → only the sweep exists.

**The one thing the sweep adds that the array does not have to worry about: ties.** Two events
at the same coordinate must be processed in a defined order, and which order depends on whether
your intervals are closed or half-open. In the dense array that question never arises, because
"closed vs half-open" is baked into whether you wrote `r` or `r+1`. In the sorted version it
becomes a sort-key question. §3 derives both.

### 2. Recognition

Reach for the **array** form when:
- coordinates are small integers with an explicit bound in the constraints
  (`0 ≤ from < to ≤ 1000`, `1 ≤ start ≤ end ≤ 100`, `1 ≤ ranges[i][j] ≤ 50`);
- you want the value at *every* coordinate, not just at the interesting ones.

Reach for the **event-sort** form when:
- coordinates are up to 10⁹, or are real numbers, or are dates/timestamps;
- the number of intervals is far smaller than the coordinate range (the array would be ~all
  zeros);
- the answer is an extremum or a count over the interesting points only ("maximum number of
  overlapping meetings", "the first time capacity is exceeded");
- events are heterogeneous (starts, ends, *and* queries) — you can sort all three kinds
  together, which the dense array cannot express.

**Where it looks applicable and is not.** LC 218 *The Skyline Problem* is a sweep, but the
quantity being maintained is a **maximum over the currently-open intervals**, not a sum. A
running integer cannot represent it — removing a building does not "subtract" its height from
the max. You need a multiset/heap of active heights alongside the sweep. That is exactly the
non-invertible-aggregate wall from §2.2, met inside a sweep: *sums sweep with a counter, maxima
sweep with a heap.* Same for LC 1851 *Minimum Interval to Include Each Query*.

Also not this pattern: **merging** overlapping intervals into a union list (LC 56), and
"insert interval" (LC 57). Those are interval-list manipulations — file **14** — and while a
sweep can do them, sorting by start and merging is simpler and O(1) space beyond the output.

### 3. Minimal template, derived from the invariant

**Invariant (both forms):** just after processing every event with coordinate `≤ x`, `running`
equals the total weight of the intervals covering position `x`.

**Array form.** Index by coordinate. For a **closed** interval `[l, r]` write `+v` at `l` and
`-v` at `r+1`; for a **half-open** `[l, r)` write `+v` at `l` and `-v` at `r`. This is the only
decision, and it comes straight from "at which coordinate does the interval stop counting?".

**Event form.** Emit `(l, +v)` and `(end, -v)` where `end` is `r+1` for a closed interval and
`r` for a half-open one, then `events.sort()`. Now the tie rule falls out **for free**:

- Python sorts tuples lexicographically, so at equal `x` the event with the smaller **delta**
  comes first — and `-v < +v` for positive `v`. Ends are processed before starts.
- For a **half-open** interval that is exactly right: an interval ending at 10 and one starting
  at 10 do **not** overlap, so the first must close before the second opens.
- For a **closed** interval you already added `+1` to the end coordinate, so the two events are
  at different coordinates and the tie never occurs. Either convention works; do not mix them.

Never write a custom key that puts starts first — that is mistake 2 below, and it silently
inflates every overlap count by the number of touching intervals.

```python
def sweep_max_overlap(intervals):
    """Maximum number of simultaneously active HALF-OPEN intervals [l, r)."""
    events = []
    for l, r in intervals:
        events.append((l, +1))
        events.append((r, -1))
    events.sort()                    # (x, -1) sorts before (x, +1): close, then open
    run = best = 0
    for _, delta in events:
        run += delta
        best = max(best, run)
    return best

assert sweep_max_overlap([[0, 10], [10, 20]]) == 1        # touching, not overlapping
assert sweep_max_overlap([[0, 10], [5, 20]]) == 2
assert sweep_max_overlap([[1, 2], [1, 2], [1, 2]]) == 3
```

For **closed** integer intervals, the same routine with `+1` on the end:

```python
def sweep_max_overlap_closed(intervals):
    events = []
    for l, r in intervals:
        events.append((l, +1))
        events.append((r + 1, -1))       # closed: the interval still covers r
    events.sort()
    run = best = 0
    for _, delta in events:
        run += delta
        best = max(best, run)
    return best

assert sweep_max_overlap_closed([[0, 10], [10, 20]]) == 2   # they DO share the point 10
assert sweep_max_overlap_closed([[1, 1], [1, 1]]) == 2
```

Verified against a brute-force "count intervals containing each integer point" on 3000 random
instances with coordinates in `[0, 20]`.

### 4. Worked LeetCode example — LC 1094 *Car Pooling*

**a. Problem.** A car with `capacity` empty seats drives strictly east. `trips[i] =
[numPassengers, from, to]` — passengers board at `from` and get off at `to`. Return `True` iff
the car never exceeds `capacity`. Constraints: `1 ≤ len(trips) ≤ 1000`,
`1 ≤ numPassengers ≤ 100`, `0 ≤ from < to ≤ 1000`, `1 ≤ capacity ≤ 10^5`.

**Thought process — what actually goes through your head, in order:**

1. *"Never exceeds capacity" is a statement about every point on the road,* so my first job is
   to figure out the occupancy as a function of location. That is a range-sum-of-overlapping-
   intervals question, which is the difference-array shape.
2. *First idea: sort the trips by pickup and simulate with a heap of drop-offs.* This is the
   Meeting Rooms II reflex and it does work — pop everyone whose `to ≤ current from`, then add.
   O(m log m). I hold it as a fallback but it is more code than I want, and it makes me reason
   about the tie case (`to == from`) explicitly, which is where I would introduce a bug.
3. *Look at the constraints again: `to ≤ 1000`.* The road is only 1001 positions long. A dense
   array over locations costs 1001 ints — nothing. So the difference array is available, and it
   is strictly simpler than the heap. **Cue: an explicit small bound on the coordinate.**
4. *Now the semantics question, which is the whole problem.* Is a passenger in the car **at**
   location `to`? Re-read: "the locations to pick them up and drop them off are `from` and `to`".
   They are dropped off at `to`, so at `to` the seat is free. The occupied set is
   `[from, to)` — **half-open**. Therefore `diff[to] -= num`, with **no** `+1`.
   This is the opposite of LC 1109 (inclusive flights) and LC 2848 (inclusive points), and I
   have got it wrong before by pattern-matching on "difference array ⇒ `r+1`".
5. *Do I need to build the occupancy array at all?* No — the question is a yes/no about the
   running maximum, so I sweep and bail out the moment `running > capacity`. Trick 14.
6. *One more check: overlapping boarding at the same location.* Two trips both boarding at 3
   must both count at 3. The difference array adds their deltas into the same cell, so this
   works with no special handling — a small advantage over the event-sort form, where I would
   have to make sure equal coordinates are all applied before I test the condition.

**b. Brute force + complexity.** `occ = [0]*1001; for num, f, t in trips: for x in range(f, t):
occ[x] += num; return max(occ) <= capacity` — O(m · L) where `L` is the road length: 1000 trips
× 1000 positions = 10⁶ writes. Actually fast enough here, which is worth admitting; the point is
that it stops being fast enough the moment `to ≤ 10^9`.

**c. Key observation.** Occupancy changes only at `2m` locations. Represent the change, not the
value.

**d. Derivation.** §3, array form, half-open convention from thought-step 4.

**e. Dry run** on `trips = [[2,1,5],[3,3,7]]`, `capacity = 4`.

| trip | writes | `diff[0..8]` |
|---|---|---|
| — | — | `[0,0,0,0,0,0,0,0,0]` |
| `[2, 1, 5]` | `diff[1] += 2`, `diff[5] -= 2` | `[0,2,0,0,0,−2,0,0,0]` |
| `[3, 3, 7]` | `diff[3] += 3`, `diff[7] -= 3` | `[0,2,0,3,0,−2,0,−3,0]` |

Sweep:

| x | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|---|
| occupancy | 0 | 2 | 2 | **5** | 5 | 3 | 3 | 0 | 0 |

Maximum 5 > 4 ⇒ `False`. Note `x = 5`: the first trip's passengers leave *at* 5, so occupancy
drops to 3 there — with an inclusive convention it would still read 5 at `x = 5`, and
`trips = [[2,1,5],[3,5,7]]` with `capacity = 4` would wrongly report `False` (see mistake 1).

**f. Final code — both forms, side by side.** They are the same algorithm; only the index set
differs.

```python
def carPooling_diff(trips, capacity):
    """Dense difference array over locations 0..1000. O(L + m)."""
    diff = [0] * 1002
    for num, frm, to in trips:
        diff[frm] += num
        diff[to] -= num                 # HALF-OPEN: the seat is free at `to`
    run = 0
    for d in diff:
        run += d
        if run > capacity:
            return False
    return True

def carPooling_sweep(trips, capacity):
    """Sorted events. O(m log m) — works for any coordinate range."""
    events = []
    for num, frm, to in trips:
        events.append((frm, num))       # board
        events.append((to, -num))       # alight
    events.sort()                       # ties: (x, -num) precedes (x, +num)
    run = 0
    for _, delta in events:
        run += delta
        if run > capacity:
            return False
    return True

assert carPooling_diff([[2, 1, 5], [3, 3, 7]], 4) is False
assert carPooling_diff([[2, 1, 5], [3, 3, 7]], 5) is True
assert carPooling_sweep([[2, 1, 5], [3, 3, 7]], 4) is False
assert carPooling_sweep([[2, 1, 5], [3, 3, 7]], 5) is True
assert carPooling_diff([[2, 1, 5], [3, 5, 7]], 4) is True     # touching trips: no overlap
assert carPooling_sweep([[2, 1, 5], [3, 5, 7]], 4) is True
```

Both cross-checked against each other **and** against the elementwise occupancy brute force on
4000 random instances (up to 6 trips, coordinates ≤ 31, capacity ≤ 20). The equivalence is not
folklore — it is tested.

> **The tie subtlety in `carPooling_sweep`, spelled out.** At location 5 the events are
> `(5, -2)` and `(5, +3)`. Sorted, `(5, -2)` comes first, so `run` goes 2 → 0 → 3 and never
> reaches 5. That is correct for half-open intervals. If you sorted with a key that put boards
> first, `run` would touch 5 and the function would return `False` on
> `[[2,1,5],[3,5,7]]`, `capacity = 4`. **This is exactly the difference between `diff[to] -= num`
> and `diff[to+1] -= num` in the array form** — the same bug, wearing a different hat.

**g. Complexity.** `carPooling_diff`: **time O(L + m)** where `L = 1001` is the fixed coordinate
range — `2m` writes plus one sweep of `L` cells; **space O(L)**, independent of `m`.
`carPooling_sweep`: **time O(m log m)** — the sort dominates; the sweep is one pass over `2m`
events; **space O(m)**. Since `m ≤ 1000` and `L = 1001` here they are indistinguishable in
practice; the sweep is the one that survives `to ≤ 10^9`.

### 5. Correctness / invariant proof

*Invariant.* Let `f(x) = Σ { num : from ≤ x < to }` be the true occupancy at location `x`.
Claim: in `carPooling_diff`, after the loop body for index `x`, `run == f(x)`.

*Proof.* `run = Σ_{k ≤ x} diff[k] = Σ_trips num·([from ≤ x] - [to ≤ x]) = Σ_trips num·[from ≤ x < to]`,
which is `f(x)`. ✓ The car is over capacity somewhere iff `max_x f(x) > capacity`, and the loop
tests `f(x)` at every `x` in `[0, 1001]`, which covers every location any trip touches. ∎

*Equivalence of the two forms.* The sweep processes the same multiset of `(coordinate, delta)`
pairs in non-decreasing coordinate order, and within a coordinate in an order that applies **all**
negative deltas before any positive one. After all events with coordinate `≤ x` are applied,
`run = Σ_{k ≤ x} diff[k] = f(x)`. The only values `run` takes that the array form does not are
*intermediate* values within a single coordinate — and because the negatives are applied first,
those intermediates are never larger than `f(x)`. Hence "did `run` ever exceed capacity" agrees
between the two. (If positives were applied first, the intermediates could exceed `f(x)`, which
is precisely mistake 2.) ∎

### 6. Common mistakes, each with a concrete counterexample

1. **Adding `+1` to a half-open right endpoint.** The single most common difference-array bug,
   because `r+1` is drilled in as "the difference-array move".

   ```python
   def carPooling_bug(trips, capacity):
       diff = [0] * 1003
       for num, frm, to in trips:
           diff[frm] += num
           diff[to + 1] -= num          # BUG: `to` is a drop-off, not an occupied point
       run = 0
       for d in diff:
           run += d
           if run > capacity: return False
       return True

   assert carPooling_bug([[2, 1, 5], [3, 5, 7]], 4) is False    # true answer: True
   ```

   The two trips do not overlap: the first ends exactly where the second begins.

2. **Sorting events with an explicit key that puts starts before ends.**

   ```python
   def max_overlap_wrongorder(intervals):
       events = []
       for l, r in intervals:
           events.append((l, 0, +1))    # 0 sorts before 1 -> starts first: WRONG (half-open)
           events.append((r, 1, -1))
       events.sort()
       run = best = 0
       for _, _, d in events:
           run += d
           best = max(best, run)
       return best

   assert max_overlap_wrongorder([[0, 10], [10, 20]]) == 2      # true answer: 1
   ```

   Two back-to-back meetings are reported as needing two rooms. Leaving the tuples as plain
   `(x, delta)` fixes it, because `-1 < +1`.

3. **Sizing the dense array by `max(to)` instead of `max(to) + 1`** (or `+2` if you use the
   inclusive convention). `IndexError` on the last trip, or a silently dropped closing delta if
   you clamp.

4. **Using a dense array when the coordinate bound is not in the constraints.** "Timestamps up
   to 10⁹" and `[0] * (10**9 + 2)` is ~8 GB. Check the constraint line for the coordinate bound
   *before* choosing the array form — that bound is the licence.

5. **Materialising the whole occupancy array when only a running condition is needed.** Correct
   but wasteful; on a 10⁹ range it is also impossible. Trick 14.

6. **Mixing conventions inside one solution** — half-open for the starts, closed for the ends.
   The output looks nearly right and is off by exactly the number of touching pairs, which no
   small test catches.

### 7. Interview variations

**LC 1893 *Check if All Integers in a Range Are Covered*** — closed intervals, tiny coordinates
(`1..50`), and the question is "is the running count non-zero **everywhere** in `[left, right]`".

```python
def isCovered(ranges, left, right):
    diff = [0] * 53                      # coordinates 1..50, so index 51 must exist
    for s, e in ranges:
        diff[s] += 1
        diff[e + 1] -= 1                 # CLOSED interval -> +1 here
    run = 0
    for x in range(1, 52):
        run += diff[x]
        if left <= x <= right and run == 0:
            return False
    return True

assert isCovered([[1, 2], [3, 4], [5, 6]], 2, 5) is True
assert isCovered([[1, 10], [10, 20]], 21, 21) is False
assert isCovered([[1, 1]], 1, 1) is True
```

Verified against `all(any(s <= x <= e for s, e in ranges) for x in range(left, right+1))` on
3000 random instances. Note the two conventions living side by side in this file: LC 1893 and
LC 2848 are **closed** (`e + 1`), LC 1094 is **half-open** (`to`). Nothing about the code tells
you which; only the statement does.

**LC 253 *Meeting Rooms II*** — the canonical sweep. Meetings are half-open (`[start, end)`), so
plain tuples give the right tie behaviour with no thought:

```python
def minMeetingRooms(intervals):
    events = []
    for s, e in intervals:
        events.append((s, 1))
        events.append((e, -1))
    events.sort()                       # a room frees at `e` before another is taken at `e`
    run = best = 0
    for _, d in events:
        run += d
        best = max(best, run)
    return best

assert minMeetingRooms([[0, 30], [5, 10], [15, 20]]) == 2
assert minMeetingRooms([[7, 10], [2, 4]]) == 1
assert minMeetingRooms([[0, 10], [10, 20]]) == 1
```

Verified against a brute-force point-count on 3000 random instances. The heap solution in file
**14** computes the same number; this one is shorter and generalises to weights (`+num` instead
of `+1`), which the heap version does not do as directly.

**LC 732 *My Calendar III* — the difference array as a `dict`.** Bookings arrive online and
coordinates go to 10⁹, so neither a dense array nor a pre-sorted event list is available. Keep
the deltas in a dict and re-sweep the sorted keys on each query:

```python
from collections import defaultdict

class MyCalendarThree:
    def __init__(self):
        self.delta = defaultdict(int)      # coordinate -> net change; a sparse difference array
    def book(self, startTime, endTime):
        self.delta[startTime] += 1
        self.delta[endTime] -= 1           # half-open [start, end)
        run = best = 0
        for x in sorted(self.delta):       # sweep the sparse index set
            run += self.delta[x]
            best = max(best, run)
        return best

c = MyCalendarThree()
assert [c.book(10, 20), c.book(50, 60), c.book(10, 40),
        c.book(5, 15), c.book(5, 10), c.book(25, 55)] == [1, 1, 2, 3, 3, 3]
```

O(n² log n) over `n` bookings (a sort per call) — accepted, because `n ≤ 400`. With a balanced
BST / `SortedList` it is O(n log n); the *idea* is unchanged, and the idea is that a difference
array does not need to be an array. It needs an ordered index set.

**Coordinate compression — when you want a covered *length*, not a count.** Sort the distinct
endpoints, run the difference array over their *indices*, and weight each gap by its real width:

```python
def total_covered_length(intervals):
    """Total length of the union of half-open intervals [l, r). Coordinates may be huge."""
    xs = sorted({x for iv in intervals for x in iv})
    idx = {x: i for i, x in enumerate(xs)}
    diff = [0] * (len(xs) + 1)
    for l, r in intervals:
        diff[idx[l]] += 1
        diff[idx[r]] -= 1
    run = total = 0
    for i in range(len(xs) - 1):
        run += diff[i]
        if run > 0:
            total += xs[i + 1] - xs[i]      # weight the gap, not the cell
        # (the last coordinate opens no gap, hence range(len(xs) - 1))
    return total

assert total_covered_length([(1, 4), (2, 6), (8, 10)]) == 7
assert total_covered_length([(10**9, 2 * 10**9), (3 * 10**9, 4 * 10**9),
                             (10**9 + 5, 10**9 + 7)]) == 2 * 10**9
```

Verified against a set-of-integer-points brute force on 3000 random instances with small
coordinates. The compressed cells are **gaps between consecutive endpoints**, and within a gap
the coverage is constant — that is the fact that makes compression lossless.

**Other twists.** Heterogeneous events: put queries into the same sorted list as the interval
endpoints, tagged so they sort *after* the updates at the same coordinate; you then answer all
queries offline in one pass (this is how LC 2251 *Number of Flowers in Full Bloom* is usually
done, and it is the offline alternative to a BIT). Weighted sweeps: `+num` rather than `+1`.
Two-dimensional sweeps: sort by `x`, maintain a BIT over `y` — file **28**.

### 8. Practice — no solutions

- **Entry:** 1094 Car Pooling · 1893 Check if All Integers in a Range Are Covered · 252 Meeting Rooms
- **Core:** 253 Meeting Rooms II · 1854 Maximum Population Year · 2848 Points That Intersect With Cars · 731 My Calendar II · 1943 Describe the Painting
- **Stretch:** 732 My Calendar III · 2251 Number of Flowers in Full Bloom · 218 The Skyline Problem (notice why a counter is not enough) · 1851 Minimum Interval to Include Each Query · 850 Rectangle Area II

---

## Pattern 8 — 2-D prefix sums: inclusion–exclusion

### 1. Intuition, no code

In one dimension a range is what's left when you subtract a head from a longer head. In two
dimensions a **rectangle** is what's left when you take the big corner-anchored rectangle and
remove the strip above and the strip to the left — but those two strips overlap in the small
top-left rectangle, which you have now removed twice, so you add it back once.

```
   +---------+---------+                 P[r2+1][c2+1]  = everything up-left of the far corner
   |    A    |    B    |                 P[r1  ][c2+1]  = A + B     (the strip above)
   +---------+---------+                 P[r2+1][c1  ]  = A + C     (the strip to the left)
   |    C    |    D    |                 P[r1  ][c1  ]  = A         (counted twice, add back)
   +---------+---------+
                                         D = (A+B+C+D) - (A+B) - (A+C) + A
```

That is inclusion–exclusion on two sets, and it is the *only* new idea in two dimensions. The
build recurrence is the same identity read backwards: to extend `P` by one cell, add the cell,
add the strip above and the strip left, and remove the double-counted corner.

Everything about the `+1` sentinel carries over — and matters more, because now there are two
edges to fall off. `P` is `(m+1) × (n+1)` with a zero row **and** a zero column, so `r1 = 0` and
`c1 = 0` are not special cases.

### 2. Recognition

- a matrix plus **many** queries of the form "sum of the submatrix `(r1,c1)..(r2,c2)`";
- "immutable" / no update method (else → 2-D BIT, file **28**);
- a per-cell answer that depends on a **fixed-size neighbourhood** (LC 1314: "sum of everything
  within `k` rows and columns") — build `P` once and answer each cell in O(1);
- a 0/1 matrix and a question about counting/locating rectangles ("largest square of 1s" is DP,
  but "how many k×k blocks are all 1s" is a prefix-sum count);
- **any** 1-D prefix problem where the array has been replaced by a matrix and one dimension can
  be **fixed by brute force** — LC 1074 in §7 below.

**Where it looks applicable and is not.** LC 221 *Maximal Square*. It is a matrix, it is
rectangles, and a 2-D prefix sum lets you test "is this square all ones?" in O(1) — but you
would still enumerate O(mn·min(m,n)) squares. The DP `dp[i][j] = 1 + min(three neighbours)` is
O(mn) and does not need prefix sums at all. **Prefix sums make each test cheap; they do not
reduce the number of tests.** If the count of candidate rectangles is itself too large, you need
a different algorithm, not a faster test.

### 3. Minimal template, derived from the invariant

**Invariant:** `P[i][j] = Σ a[r][c] over 0 ≤ r < i, 0 ≤ c < j` — the sum of the first `i` rows
and first `j` columns. `P[0][*] = P[*][0] = 0` by definition (empty).

*Build.* `P[i+1][j+1]` covers rows `0..i` and columns `0..j`. Split it as (rows `0..i-1`, cols
`0..j`) + (row `i`, cols `0..j`). The first is `P[i][j+1]`. The second is the row-prefix
`Σ_{c≤j} a[i][c]`, which is `(P[i+1][j] - P[i][j]) + a[i][j]`. Adding:

```
P[i+1][j+1] = P[i][j+1] + P[i+1][j] - P[i][j] + a[i][j]
```

*Query.* By the picture in §1, with the same "inclusive endpoint → exclusive count" conversion
as 1-D applied to **both** coordinates:

```
sum(r1..r2, c1..c2) = P[r2+1][c2+1] - P[r1][c2+1] - P[r2+1][c1] + P[r1][c1]
```

Four reads, three additions. Every `+1` in it is the 1-D `+1`, once per axis.

```python
class NumMatrix:
    def __init__(self, matrix):
        m, n = len(matrix), len(matrix[0])
        self.P = [[0] * (n + 1) for _ in range(m + 1)]     # zero row and zero column
        for i in range(m):
            for j in range(n):
                self.P[i + 1][j + 1] = (self.P[i][j + 1] + self.P[i + 1][j]
                                        - self.P[i][j] + matrix[i][j])

    def sumRegion(self, r1, c1, r2, c2):
        P = self.P
        return P[r2 + 1][c2 + 1] - P[r1][c2 + 1] - P[r2 + 1][c1] + P[r1][c1]
```

### 4. Worked LeetCode example — LC 304 *Range Sum Query 2D — Immutable*

**a. Problem.** Given a fixed `m × n` matrix, answer many `sumRegion(row1, col1, row2, col2)`
queries returning the sum of that inclusive rectangle. Constraints: `1 ≤ m, n ≤ 200`,
`-10^4 ≤ matrix[i][j] ≤ 10^4`, up to `10^4` calls, and `sumRegion` must be **O(1)** (the problem
says so explicitly).

**Thought process — what actually goes through your head, in order:**

1. *The problem statement contains the complexity requirement.* "You must design an algorithm
   where `sumRegion` works on `O(1)` time complexity." That removes all searching: I am being
   told to precompute a table and do arithmetic. The only question is *which* table.
2. *First idea: precompute the answer for every rectangle.* There are `O(m²n²)` = 200⁴ = 1.6·10⁹
   of them. Dead on space. Rejected immediately, but useful: it says the table must be indexed by
   **one** corner, not two.
3. *Second idea: row-wise prefix sums only.* `R[i][j] = sum of row i up to column j`. Then a
   query is `Σ_{i=r1..r2} (R[i][c2] - R[i][c1-1])` — O(m) per query, not O(1). With `m ≤ 200`
   and 10⁴ queries that is 2·10⁶ operations and would actually pass — but it violates the stated
   O(1), and more importantly it leaves the second dimension un-prefixed for no reason. **This is
   the most useful wrong turn**, because *fixing one dimension and prefixing the other* is
   exactly the right move for LC 1074 below; here it is one step short.
4. *So prefix both dimensions.* Define `P[i][j]` = sum of the rectangle anchored at the origin.
   Now: can I get an arbitrary rectangle from four such corner-anchored ones? Draw the picture
   (§1). Yes — inclusion–exclusion, because the "strip above" and "strip left" overlap in the
   top-left block. **Cue: any time I subtract two overlapping regions, I owe an add-back.**
5. *Where do the `+1`s go?* Same discipline as 1-D, applied twice: `P` gets a zero row and a
   zero column so `r1 = 0` / `c1 = 0` need no branch, and inclusive `r2`, `c2` become `r2+1`,
   `c2+1`. I write one test — `sumRegion(0, 0, 0, 0) == matrix[0][0]` — because it exercises
   every one of the four terms at the boundary at once.
6. *Last check: the build order.* `P[i+1][j+1]` reads `P[i][j+1]`, `P[i+1][j]`, `P[i][j]` — all
   with smaller `i` or smaller `j`, so a straightforward row-major double loop is a valid order.
   (If I had written the recurrence in terms of `P[i+1][j+1]` on the right-hand side I would have
   needed a different traversal; checking the dependency directions costs five seconds.)

**b. Brute force + complexity.** Sum the rectangle per query: O(mn) per query — 4·10⁴ cell reads
each, 10⁴ queries → 4·10⁸. Too slow, and explicitly forbidden.

**c. Key observation.** Every rectangle is a signed combination of four origin-anchored
rectangles.

**d. Derivation.** §3.

**e. Dry run** on the LeetCode example matrix

```
3 0 1 4 2
5 6 3 2 1
1 2 0 1 5
4 1 0 1 7
1 0 3 0 5
```

The built `P` (6 × 6, first row and column zero):

```
        j=0  1   2   3   4   5
 i=0 [   0,  0,  0,  0,  0,  0 ]
 i=1 [   0,  3,  3,  4,  8, 10 ]
 i=2 [   0,  8, 14, 18, 24, 27 ]
 i=3 [   0,  9, 17, 21, 28, 36 ]
 i=4 [   0, 13, 22, 26, 34, 49 ]
 i=5 [   0, 14, 23, 30, 38, 58 ]
```

`sumRegion(2, 1, 4, 3)` = `P[5][4] - P[2][4] - P[5][1] + P[2][1]` = `38 - 24 - 14 + 8` = **8**.
Check by hand: rows 2–4, columns 1–3 are `2 0 1 / 1 0 1 / 0 3 0`, summing to 8. ✓

Read the four terms as the picture: `38` is everything up-left of `(4,3)`; `24` removes rows
0–1; `14` removes columns 0; `+8` restores the top-left block that both removals deleted.

**f. Final code.**

```python
class NumMatrix:
    def __init__(self, matrix):
        m, n = len(matrix), len(matrix[0])
        self.P = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(m):
            for j in range(n):
                self.P[i + 1][j + 1] = (self.P[i][j + 1] + self.P[i + 1][j]
                                        - self.P[i][j] + matrix[i][j])

    def sumRegion(self, row1, col1, row2, col2):
        P = self.P
        return P[row2 + 1][col2 + 1] - P[row1][col2 + 1] - P[row2 + 1][col1] + P[row1][col1]

mat = [[3, 0, 1, 4, 2], [5, 6, 3, 2, 1], [1, 2, 0, 1, 5], [4, 1, 0, 1, 7], [1, 0, 3, 0, 5]]
nm = NumMatrix(mat)
assert nm.sumRegion(2, 1, 4, 3) == 8
assert nm.sumRegion(1, 1, 2, 2) == 11
assert nm.sumRegion(1, 2, 2, 4) == 12
assert nm.sumRegion(0, 0, 0, 0) == 3        # exercises all four terms at the corner
assert nm.sumRegion(0, 0, 4, 4) == sum(map(sum, mat))
```

Cross-checked **exhaustively**: for 500 random matrices up to 6×6, every one of the `O(m²n²)`
possible query rectangles was compared against a direct double-loop sum. All agree.

**g. Complexity.** **Time:** build O(mn) — three additions per cell, one pass; query **O(1)** —
four table reads and three additions, independent of the rectangle's size. **Space O(mn)** —
one `(m+1)(n+1)` table.

### 5. Correctness / invariant proof

*Build.* Induction on `(i, j)` in row-major order. `P[0][j] = P[i][0] = 0` matches the empty-sum
definition. For the step, partition `{(r,c) : r ≤ i, c ≤ j}` into `{r < i, c ≤ j}` (which is
`P[i][j+1]` by hypothesis) and `{r = i, c ≤ j}`. The second set's sum is
`Σ_{c<j} a[i][c] + a[i][j]`, and `Σ_{c<j} a[i][c] = P[i+1][j] - P[i][j]` (again by hypothesis,
subtracting the rows above). Adding gives the recurrence. ✓

*Query.* Let `T(i,j)` denote `{(r,c) : r < i, c < j}`. Then

```
T(r2+1, c2+1) \ ( T(r1, c2+1) ∪ T(r2+1, c1) )  =  the query rectangle
T(r1, c2+1) ∩ T(r2+1, c1) = T(r1, c1)
```

Inclusion–exclusion on the two removed sets gives
`P[r2+1][c2+1] - P[r1][c2+1] - P[r2+1][c1] + P[r1][c1]`. Every set here is a set of *cells*, and
summation over disjoint cell-sets is additive, so the identity on sets lifts to sums. ∎

### 6. Common mistakes, each with a concrete counterexample

1. **Sign error: `- P[r1][c1]` instead of `+ P[r1][c1]`.** On the 5×5 matrix above,
   `sumRegion(2,1,4,3)` returns `38 - 24 - 14 - 8 = -8` instead of `8`. Sanity test: any query
   with `r1 = c1 = 0` is unaffected (that term is 0), so the bug **passes all origin-anchored
   tests** — always test an interior rectangle.
2. **Building `P` with dimensions `m × n` and indexing `P[r1-1][c1-1]`.** Same negative-index
   wrap as §0.2, now in two dimensions, and the wrapped value is some unrelated row's total.
3. **Reusing one row object: `P = [[0] * (n+1)] * (m+1)`.** All `m+1` rows are the *same list*;
   the build then produces nonsense (every row identical). Use a comprehension.

   ```python
   bad = [[0] * 3] * 3
   bad[0][0] = 5
   assert bad == [[5, 0, 0], [5, 0, 0], [5, 0, 0]]     # aliased rows
   good = [[0] * 3 for _ in range(3)]
   good[0][0] = 5
   assert good == [[5, 0, 0], [0, 0, 0], [0, 0, 0]]
   ```

4. **Assuming the matrix is square.** `m` and `n` are independent; `len(matrix[0])` is the column
   count and `len(matrix)` the row count. Swapping them gives an `IndexError` on non-square
   input and passes every square test.
5. **Building the prefix table inside `sumRegion`.** O(mn) per query — the exact thing the O(1)
   requirement forbids.

### 7. Interview variations

**LC 1314 *Matrix Block Sum*** — for every cell, the sum of the `(2k+1)×(2k+1)` block centred on
it, clipped at the borders. The clipping is `max(0, i-k)` / `min(m-1, i+k)`, applied *before*
the `+1` conversion.

```python
def matrixBlockSum(mat, k):
    m, n = len(mat), len(mat[0])
    P = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m):
        for j in range(n):
            P[i+1][j+1] = P[i][j+1] + P[i+1][j] - P[i][j] + mat[i][j]
    out = [[0] * n for _ in range(m)]
    for i in range(m):
        for j in range(n):
            r1, c1 = max(0, i - k), max(0, j - k)          # clip to the matrix
            r2, c2 = min(m - 1, i + k), min(n - 1, j + k)
            out[i][j] = P[r2+1][c2+1] - P[r1][c2+1] - P[r2+1][c1] + P[r1][c1]
    return out

assert matrixBlockSum([[1,2,3],[4,5,6],[7,8,9]], 1) == [[12,21,16],[27,45,33],[24,39,28]]
assert matrixBlockSum([[1]], 5) == [[1]]
```

Verified against the O(mnk²) direct block sum on 300 random matrices up to 5×5 with `k ≤ 3`.

**LC 1074 *Number of Submatrices That Sum to Target*** — the synthesis problem, and the one
worth doing after this section. Fix a **pair of columns**; then each row collapses to a single
number (the row's sum between those columns), and "submatrices with sum == target" becomes
"**subarrays** with sum == target" on that collapsed column — LC 560, verbatim.

```python
from collections import defaultdict

def numSubmatrixSumTarget(matrix, target):
    m, n = len(matrix), len(matrix[0])
    for row in matrix:                          # row-wise prefix, in place
        for j in range(1, n):
            row[j] += row[j - 1]
    ans = 0
    for c1 in range(n):
        for c2 in range(c1, n):
            seen = defaultdict(int)
            seen[0] = 1                         # the same empty-prefix seed as LC 560
            run = 0
            for i in range(m):
                run += matrix[i][c2] - (matrix[i][c1 - 1] if c1 else 0)
                ans += seen[run - target]
                seen[run] += 1
    return ans

assert numSubmatrixSumTarget([[0,1,0],[1,1,1],[0,1,0]], 0) == 4
assert numSubmatrixSumTarget([[1,-1],[-1,1]], 0) == 5
assert numSubmatrixSumTarget([[904]], 0) == 0
```

Verified against a four-nested-loop brute force on 300 random matrices up to 4×4.
**Time O(n² m)** — `n(n+1)/2` column pairs, each scanned in O(m) with O(1) hash work per row;
**space O(m)** for the map plus O(1) extra (the row prefixes are done in place). The move to
remember: *reduce a 2-D counting problem to O(n²) copies of the 1-D problem you already know.*
It is the same move as "fix one dimension by brute force, be clever in the other" that
underlies LC 85, LC 84's histogram reduction, and Kadane-based max-sum-rectangle.

**Other twists.** Counting instead of summing: prefix over a 0/1 indicator (`is this cell a
'1'?`) answers "how many obstacles in this rectangle" in O(1). Mutable 2-D → 2-D Fenwick, file
**28**. XOR instead of sum (LC 1738) — the same four terms with `^` in all four positions,
because each cell must be XOR-ed an odd number of times and `+ - - +` becomes `^ ^ ^ ^`.
Diagonal prefix sums exist too (index by `i-j` and `i+j`) and turn up in chessboard problems.

### 8. Practice — no solutions

- **Entry:** 304 Range Sum Query 2D — Immutable · 1314 Matrix Block Sum
- **Core:** 1074 Number of Submatrices That Sum to Target · 1292 Maximum Side Length of a Square with Sum Less than or Equal to Threshold · 1738 Find Kth Largest XOR Coordinate Value · 2132 Stamping the Grid
- **Stretch:** 363 Max Sum of Rectangle No Larger Than K · 85 Maximal Rectangle (notice it is *not* this) · 308 Range Sum Query 2D — Mutable

---

## Pattern 9 — 2-D difference arrays: four corners

### 1. Intuition, no code

Pattern 6 said: a range update on a line is two spikes on its derivative, because a **box
function's derivative is `+1` at the start and `−1` just past the end**.

In two dimensions the update is a rectangle, and a rectangle's indicator is a **product** of two
1-D box indicators: `[r1 ≤ i ≤ r2] · [c1 ≤ j ≤ c2]`. Differencing in each axis independently
therefore multiplies the two spike-pairs, giving `2 × 2 = 4` spikes with the sign pattern
`(+)(+) = +`, `(+)(−) = −`, `(−)(+) = −`, `(−)(−) = +`:

```
       c1        c2+1
  r1    +---------- -             D[r1][c1]     += v
        |                         D[r1][c2+1]   -= v
        |                         D[r2+1][c1]   -= v
 r2+1   -           +             D[r2+1][c2+1] += v
```

Then integrate twice — once along rows, once along columns — and you have the updated matrix.
The four corners are literally the inclusion–exclusion of Pattern 8, read in the opposite
direction: *prefix sums put the `+ − − +` in the query, difference arrays put it in the update.*

### 2. Recognition

- **many** rectangle updates, applied to a matrix, with the read happening only at the end;
- "increment every cell in the submatrix by one", "add `val` to the rectangle";
- `n ≤ 500` and `q ≤ 10^4` — 10⁴ updates × 2.5·10⁵ cells is 2.5·10⁹ elementwise writes, but only
  4·10⁴ corner writes;
- a grid version of any Pattern 6 problem.

**Where it looks applicable and is not.** "Set a rectangle to `v`" (assignment) again does not
compose. And "count how many rectangles cover each cell, then answer queries **between** the
updates" is a 2-D BIT with range-update/point-query, file **28**.

### 3. Minimal template, derived from the invariant

**Invariant:** `a[i][j] = Σ_{r ≤ i, c ≤ j} D[r][c]` — the matrix is the 2-D prefix sum of `D`.
So a write at `D[r][c]` raises the entire *lower-right quadrant* anchored at `(r, c)`.

Now build a rectangle out of quadrants. `+v` at `(r1, c1)` raises the whole quadrant
`[r1,∞)×[c1,∞)` — too much in three directions. Subtract the quadrant starting one column past
the right edge, `(r1, c2+1)`, and the quadrant starting one row past the bottom, `(r2+1, c1)`.
Those two subtractions overlap in the quadrant `(r2+1, c2+1)`, which has now been subtracted
twice, so add it back once. Same picture as Pattern 8, same reason.

`D` needs `(m+1) × (n+1)` cells so that `r2+1` and `c2+1` are always legal.

```python
def apply_2d(rows, cols, updates):
    """updates: (r1, c1, r2, c2, v), all inclusive. Returns the resulting matrix."""
    diff = [[0] * (cols + 1) for _ in range(rows + 1)]
    for r1, c1, r2, c2, v in updates:
        diff[r1][c1]         += v
        diff[r1][c2 + 1]     -= v
        diff[r2 + 1][c1]     -= v
        diff[r2 + 1][c2 + 1] += v
    for i in range(rows + 1):                       # integrate along rows
        for j in range(1, cols + 1):
            diff[i][j] += diff[i][j - 1]
    for j in range(cols + 1):                       # then along columns
        for i in range(1, rows + 1):
            diff[i][j] += diff[i - 1][j]
    return [row[:cols] for row in diff[:rows]]

assert apply_2d(3, 3, [(0, 0, 1, 1, 5)]) == [[5, 5, 0], [5, 5, 0], [0, 0, 0]]
assert apply_2d(2, 2, [(0, 0, 1, 1, 1), (1, 1, 1, 1, 9)]) == [[1, 1], [1, 10]]
```

Verified against elementwise application on 2000 random instances (up to 6×6, up to 5 updates,
values in `[-4, 4]`). The two integration passes commute — rows-then-columns and
columns-then-rows give the same matrix, because both compute `Σ_{r≤i, c≤j} D[r][c]`.

### 4. Worked LeetCode example — LC 2536 *Increment Submatrices by One*

**a. Problem.** Start with an `n × n` zero matrix. For each `queries[k] = [r1, c1, r2, c2]`, add
1 to every cell in that inclusive rectangle. Return the final matrix.
Constraints: `1 ≤ n ≤ 500`, `1 ≤ len(queries) ≤ 10^4`, `0 ≤ r1 ≤ r2 < n`, `0 ≤ c1 ≤ c2 < n`.

**Thought process — what actually goes through your head, in order:**

1. *Count the elementwise work.* A query can cover the whole matrix: 500 × 500 = 2.5·10⁵ cells,
   times 10⁴ queries = **2.5·10⁹ writes**. Python does ~10⁷/s. That is hours. So the work must
   not scale with the rectangle's *area*.
2. *First idea: for each query, update only the rows it touches, using a 1-D difference array
   per row.* That is 500 rows × 2 writes = 1000 writes per query, 10⁷ total — borderline but
   plausible in ~10 s. Rejected as too slow, but it is the right *half* of the answer: it shows
   that differencing along columns already removes one factor of 500. If I can do the same trick
   along rows, I remove the other.
3. *So difference in both dimensions.* The row-wise difference array turns "add to columns
   `c1..c2`" into two writes. Doing the same to the **rows of that difference array** turns "add
   to rows `r1..r2`" into two more. Two axes × two spikes = four writes. **Cue: the update is a
   rectangle, the read is at the end ⇒ difference array, once per axis.**
4. *Get the signs from the picture, not from memory.* I draw the quadrant argument (§3): `+` at
   the top-left, `−` at the two "one past the edge" corners, `+` at the far corner where the two
   subtractions overlapped. If I try to recall `+ − − +` without the picture I will eventually
   put the `+` in the wrong corner; the picture takes four seconds.
5. *Sizing.* `r2` can be `n-1`, so I need index `n` in both axes ⇒ `(n+1) × (n+1)`, and I slice
   off the last row and column at the end.
6. *Fuse the two integrations if I care about constants.* Instead of two passes I can carry a
   running row-sum and add the cell above in a single traversal — one pass, same result, and it
   avoids materialising the intermediate. I check this against the two-pass version rather than
   trusting it.

**b. Brute force + complexity.** Four nested loops: O(q · n²) = 2.5·10⁹ writes. Correct,
hopeless.

**c. Key observation.** A rectangle update is four point writes on the second difference.

**d. Derivation.** §3, plus the fused sweep from thought-step 6.

**e. Dry run** on `n = 3`, `queries = [[1,1,2,2],[0,0,1,1]]`. `diff` is 4×4.

After both queries (each writing four corners):

```
diff =  [ 1,  0, -1,  0]        query [0,0,1,1]: +1 at (0,0), -1 at (0,2), -1 at (2,0), +1 at (2,2)
        [ 0,  1,  0, -1]        query [1,1,2,2]: +1 at (1,1), -1 at (1,3), -1 at (3,1), +1 at (3,3)
        [-1,  0,  1,  0]
        [ 0, -1,  0,  1]
```

Row-wise running sums, then add the row above:

| | j=0 | j=1 | j=2 |
|---|---|---|---|
| **i=0** row-run: 1, 1, 0 → plus nothing | **1** | **1** | **0** |
| **i=1** row-run: 0, 1, 1 → plus row 0 | **1** | **2** | **1** |
| **i=2** row-run: −1, −1, 0 → plus row 1 | **0** | **1** | **1** |

Result `[[1,1,0],[1,2,1],[0,1,1]]`. Cell `(1,1)` is 2 because both rectangles cover it; the
corners `(0,2)` and `(2,0)` are 0 because neither does. ✓

**f. Final code.**

```python
def rangeAddQueries(n, queries):
    diff = [[0] * (n + 1) for _ in range(n + 1)]
    for r1, c1, r2, c2 in queries:
        diff[r1][c1]         += 1
        diff[r1][c2 + 1]     -= 1
        diff[r2 + 1][c1]     -= 1
        diff[r2 + 1][c2 + 1] += 1
    out = [[0] * n for _ in range(n)]
    for i in range(n):
        run = 0
        for j in range(n):
            run += diff[i][j]                                  # prefix along the row
            out[i][j] = run + (out[i - 1][j] if i else 0)       # plus the column above
    return out

assert rangeAddQueries(3, [[1, 1, 2, 2], [0, 0, 1, 1]]) == [[1, 1, 0], [1, 2, 1], [0, 1, 1]]
assert rangeAddQueries(2, [[0, 0, 1, 1]]) == [[1, 1], [1, 1]]
assert rangeAddQueries(1, [[0, 0, 0, 0], [0, 0, 0, 0]]) == [[2]]
```

Cross-checked against the four-nested-loop brute force on 2000 random instances (`n ≤ 6`, up to
5 queries). The fused sweep and the two-pass `apply_2d` above agree on all of them.

**g. Complexity.** **Time O(n² + q)** — `q` queries × 4 writes, then one pass over `n²` cells
doing two additions each; the rectangle's area never enters. **Space O(n²)** — the difference
matrix plus the output (which can be the same array if you slice in place).

### 5. Correctness / invariant proof

*Claim.* After the corner writes and the double integration, cell `(i, j)` holds
`Σ_k v_k · [r1_k ≤ i ≤ r2_k] · [c1_k ≤ j ≤ c2_k]`.

*Proof.* Both the writes and the integration are linear, so prove it for a single update
`(r1, c1, r2, c2, v)`. The double integration computes
`out[i][j] = Σ_{r ≤ i} Σ_{c ≤ j} diff[r][c]`. With only the four corners non-zero,

```
out[i][j] = v·[r1≤i][c1≤j] - v·[r1≤i][c2+1≤j] - v·[r2+1≤i][c1≤j] + v·[r2+1≤i][c2+1≤j]
          = v · ( [r1≤i] - [r2+1≤i] ) · ( [c1≤j] - [c2+1≤j] )        (it factors!)
          = v · [r1 ≤ i ≤ r2] · [c1 ≤ j ≤ c2]
```

The factorisation in the middle line is the formal content of "a rectangle is a product of two
boxes", and it is why the sign pattern is `+ − − +` rather than something you must memorise. ∎

*Commuting integrations.* Both orders compute the same double sum `Σ_{r≤i, c≤j}`, since finite
sums commute.

### 6. Common mistakes, each with a concrete counterexample

1. **Only three corners** (forgetting `diff[r2+1][c2+1] += v`). The update leaks into the entire
   lower-right quadrant beyond the rectangle.

   ```python
   def apply_2d_3corner(rows, cols, updates):
       diff = [[0] * (cols + 1) for _ in range(rows + 1)]
       for r1, c1, r2, c2, v in updates:
           diff[r1][c1]     += v
           diff[r1][c2 + 1] -= v
           diff[r2 + 1][c1] -= v                    # BUG: missing the fourth corner
       for i in range(rows + 1):
           for j in range(1, cols + 1):
               diff[i][j] += diff[i][j - 1]
       for j in range(cols + 1):
           for i in range(1, rows + 1):
               diff[i][j] += diff[i - 1][j]
       return [row[:cols] for row in diff[:rows]]

   assert apply_2d_3corner(3, 3, [(0, 0, 1, 1, 5)]) == [[5, 5, 0], [5, 5, 0], [0, 0, -5]]
   ```

   Correct answer `[[5,5,0],[5,5,0],[0,0,0]]` — the stray `−5` in the far corner is the missing
   add-back. On a 2×2 matrix the bug is invisible, which is how it survives testing.

2. **Sign flip on the two edge corners.** Produces values that are right on the rectangle and
   wrong outside; `assert` on a cell *outside* every update to catch it.
3. **Integrating along only one axis.** You get the *column*-differences of the answer, not the
   answer. On `apply_2d(3, 3, [(0,0,1,1,5)])` with the column pass omitted the result is
   `[[5,5,0],[0,0,0],[-5,-5,0]]` — row 0 is right, which is exactly why a one-row test passes.
4. **Sizing `diff` as `n × n`.** `IndexError` whenever a query touches the last row or column,
   which is most of them.
5. **`[[0] * (n+1)] * (n+1)`** — aliased rows again (Pattern 8, mistake 3). Here it corrupts
   every update rather than just the build, so it fails loudly; still worth the reflex.

### 7. Interview variations

- **Return only the maximum cell** — sweep and take the max, never materialise the output.
- **"How many cells are covered by at least `k` rectangles?"** — same array, count cells with
  value ≥ `k`. This is the 2-D version of LC 2848's `run > 0`.
- **Weighted updates** (`+val` rather than `+1`) — identical code; `apply_2d` above is already
  the general form.
- **LC 2132 *Stamping the Grid*** — the hard synthesis: a 2-D **prefix sum** to test in O(1)
  whether a stamp fits, and a 2-D **difference array** to record where stamps were placed, in
  one solution. If you want one problem that proves you own both halves of this file, it is
  this one.
- **Non-rectangular regions** — diagonal or triangular updates need a different difference
  operator (difference along the diagonal index); the principle survives, the offsets change.
- **3-D** — eight corners with signs `(−1)^(number of "+1" coordinates)`; the inclusion–exclusion
  generalises to `2^d` terms in `d` dimensions, which is why nobody does this past `d = 3`.

### 8. Practice — no solutions

- **Entry:** 2536 Increment Submatrices by One
- **Core:** 2132 Stamping the Grid · 304 Range Sum Query 2D — Immutable (the query-side twin) · 1109 Corporate Flight Bookings (do the 1-D one first if the 2-D signs feel arbitrary)
- **Stretch:** 850 Rectangle Area II · 2250 Count Number of Rectangles Containing Each Point · 391 Perfect Rectangle

---

## Pattern 10 — Precompute in one pass from each side: prefix/suffix pairs

### 1. Intuition, no code

Some per-index answers need to know two things at once: *something about everything to my left*
and *something about everything to my right*. Neither is available in a single left-to-right
scan — so do two scans and meet in the middle.

```
        i
  <-----|----->
  left[i]   right[i]           answer[i] = combine(left[i], right[i])
```

`left` is a prefix fold (of anything associative — sum, product, max, min, count); `right` is
the same fold from the other end. **Nothing here needs an inverse**, which is the key structural
difference from Patterns 1–9: because you never subtract, `max` and `min` and `product` are all
allowed. That is why LC 42 (prefix max) and LC 238 (prefix product, with zeros) live here and
not in Pattern 1: the answer for index `i` excludes `i` and uses only one-sided folds, so no
cancellation is required.

The other habit worth building: when the fold's result is only needed *at* the current index and
never re-read, you don't need the array at all — one variable does it (trick 26). LC 121 and
LC 238's second pass are both that.

### 2. Recognition

- the output is an **array of the same length**, one answer per index (not a single number);
- the answer at `i` is phrased as "of everything **except** `i`", "everything **before**", "the
  best on each **side**", "the water above column `i`";
- a naive solution is "for each `i`, scan the rest" = O(n²);
- **the fold is not invertible** (max, min, product-with-zeros) *and* the range is one-sided —
  that combination is this pattern's signature. If the range were arbitrary `[l, r]` you would
  be stuck (§2.2); one-sidedness is what saves you.

**Where it looks applicable and is not.** LC 84 *Largest Rectangle in Histogram* asks, for each
bar, "how far left and right can I extend while staying ≥ my height?" — that *sounds* like two
one-sided folds, but the answer is not a fold of the whole prefix; it depends on the nearest
smaller element, which prefix max/min cannot give you. That is a monotonic stack (file **11**).
Discriminator: **a fold summarises the entire side; "the nearest thing that…" does not.**

### 3. Minimal template, derived from the invariant

Two invariants, one per pass:

- Pass 1: when the loop reaches `i`, `run` is the fold of `a[0..i-1]` — *strictly* left of `i`.
  So **write `out[i] = run` before folding `a[i]` in**. That ordering is the whole trick, and it
  is the same "look up before insert" discipline as Pattern 2.
- Pass 2: symmetric from the right, combining into `out[i]` instead of overwriting.

```python
def prefix_suffix(a, fold, identity, combine):
    n = len(a)
    out = [identity] * n
    run = identity
    for i in range(n):              # left pass: out[i] = fold of everything strictly left
        out[i] = run
        run = fold(run, a[i])
    run = identity
    for i in range(n - 1, -1, -1):  # right pass: combine in everything strictly right
        out[i] = combine(out[i], run)
        run = fold(run, a[i])
    return out

import operator
assert prefix_suffix([1, 2, 3, 4], operator.mul, 1, operator.mul) == [24, 12, 8, 6]
assert prefix_suffix([3, 1, 4], operator.add, 0, operator.add) == [5, 7, 4]
```

### 4. Worked LeetCode example — LC 238 *Product of Array Except Self*

**a. Problem.** Return `answer` where `answer[i]` is the product of all elements of `nums`
except `nums[i]`. **Division is forbidden**, and the algorithm must run in O(n).
Constraints: `2 ≤ len(nums) ≤ 10^5`, `-30 ≤ nums[i] ≤ 30`, the full product fits in 32 bits.
Follow-up: O(1) extra space (the output array does not count).

**Thought process — what actually goes through your head, in order:**

1. *"Except self", output is an array.* One answer per index, each depending on everything else.
   Naive is a double loop, O(n²) = 10¹⁰. Out.
2. *First idea, and everyone's first idea: total product ÷ nums[i].* It is O(n) and two lines.
   It is also **banned by the statement** — but more usefully, it is *wrong* even without the
   ban, for two independent reasons:
   - a single zero makes `total == 0`, so every quotient is 0, but the answer at the zero's own
     index is the product of the others, which is generally non-zero;
   - two or more zeros make the answer all zeros, which the division version cannot distinguish;
   - and in Python it raises `ZeroDivisionError` rather than returning a wrong number, so at
     least it fails loudly. **Rejected: zeros, and the explicit prohibition.**
3. *Special-case the zeros?* Count them: 0 zeros → divide; 1 zero → all answers 0 except at the
   zero's index; ≥2 zeros → all zeros. This *works*, it is O(n), and it is a perfectly good
   interview answer — but it is three branches of case analysis and still uses division, which
   the problem forbids. Worth stating out loud as "here is the arithmetic solution and why I'm
   not using it", then moving on.
4. *The reframe that kills the division.* `answer[i] = (product of everything left of i) ×
   (product of everything right of i)`. No element is ever divided out, because it is never
   multiplied in. Zeros need no special handling: a zero to my left simply makes my left product
   0, which is correct. **Cue: "except self" ⇒ split into two one-sided folds.**
5. *Two arrays or one?* The left products can be written straight into `answer` in the first
   pass. The right products are consumed immediately in the second pass, so they only need a
   scalar. That is the O(1)-extra-space follow-up, and it falls out of noticing that `right` is
   never re-read after its own index.
6. *The off-by-one, which is the only place this goes wrong.* In the left pass I must write
   `answer[i] = run` **before** doing `run *= nums[i]`, so that `answer[i]` excludes `nums[i]`.
   If I fold first, `answer[i]` includes itself and every value is wrong by a factor of
   `nums[i]`. The one-element sanity check — `[1,2]` must give `[2,1]` — catches it instantly.

**b. Brute force + complexity.** For each `i`, multiply the other `n-1` elements: O(n²) — 10¹⁰
multiplications at `n = 10^5`.

**c. Key observation.** "Everything except `i`" factors as "everything before `i`" times
"everything after `i`", and each of those is a one-sided running product computable for all `i`
in a single pass.

**d. Derivation.** §3, with `fold = combine = *` and `identity = 1`, then the space
optimisation from thought-step 5.

**e. Dry run** on `nums = [1, 2, 3, 4]`.

Left pass (`out[i] = run`, *then* `run *= nums[i]`):

| i | `run` before | `out[i]` written | `run` after |
|---|---|---|---|
| 0 | 1 | **1** | 1 |
| 1 | 1 | **1** | 2 |
| 2 | 2 | **2** | 6 |
| 3 | 6 | **6** | 24 |

`out = [1, 1, 2, 6]` — the product of everything strictly left.

Right pass (`out[i] *= run`, *then* `run *= nums[i]`):

| i | `run` before | `out[i]` before | `out[i]` after | `run` after |
|---|---|---|---|---|
| 3 | 1 | 6 | **6** | 4 |
| 2 | 4 | 2 | **8** | 12 |
| 1 | 12 | 1 | **12** | 24 |
| 0 | 24 | 1 | **24** | 24 |

`out = [24, 12, 8, 6]`. ✓

**f. Final code.**

```python
def productExceptSelf(nums):
    n = len(nums)
    out = [1] * n
    run = 1
    for i in range(n):              # out[i] = product of everything strictly LEFT of i
        out[i] = run                # write BEFORE folding: excludes nums[i]
        run *= nums[i]
    run = 1
    for i in range(n - 1, -1, -1):  # multiply in everything strictly RIGHT of i
        out[i] *= run
        run *= nums[i]
    return out

assert productExceptSelf([1, 2, 3, 4]) == [24, 12, 8, 6]
assert productExceptSelf([-1, 1, 0, -3, 3]) == [0, 0, 9, 0, 0]     # one zero
assert productExceptSelf([0, 0]) == [0, 0]                          # two zeros
assert productExceptSelf([1, 2]) == [2, 1]                          # the off-by-one check
```

Cross-checked against `math.prod(nums[:i] + nums[i+1:])` on 4000 random arrays of length ≤ 8
with values in `[-5, 5]` — including plenty of zeros.

And the division approach, for the record:

```python
import math

def productExceptSelf_div(nums):
    total = math.prod(nums)
    return [total // v for v in nums]        # dies on any zero

try:
    productExceptSelf_div([1, 2, 0, 4])
    raise AssertionError("expected ZeroDivisionError")
except ZeroDivisionError:
    pass
```

**g. Complexity.** **Time O(n)** — two passes, one multiplication and one store each; no nested
loop. **Space O(1) extra** — `out` is the required output, and the only other storage is the
scalar `run` (this is exactly what the follow-up asks for).

### 5. Correctness / invariant proof

*Left pass invariant:* immediately before the assignment at index `i`, `run = Π_{t<i} nums[t]`.
Base `i = 0`: `run = 1`, the empty product. Step: after writing, `run *= nums[i]` makes it
`Π_{t<i+1} nums[t]`. So `out[i] = Π_{t<i} nums[t]` for all `i`. ✓

*Right pass invariant:* immediately before the update at index `i` (descending), `run =
Π_{t>i} nums[t]`, by the mirror argument. Hence after the update
`out[i] = Π_{t<i} nums[t] · Π_{t>i} nums[t] = Π_{t≠i} nums[t]`. ✓

*Why no zero handling is needed.* The proof never divides; it only multiplies over an index set
that excludes `i`. Whether any `nums[t]` is 0 is irrelevant to the argument's validity — it just
makes some products 0, correctly. ∎

### 6. Common mistakes, each with a concrete counterexample

1. **Folding before writing in the left pass.** `run *= nums[i]; out[i] = run` gives, on
   `[1,2,3,4]`, the left products `[1,2,6,24]` and a final answer of `[24, 24, 24, 24]` — every
   entry is the full product. `[1,2]` → `[2,2]` instead of `[2,1]`.
2. **Initialising `out = [0] * n`** and then `out[i] *= run` in the second pass. Everything stays
   0. (Use `[1] * n`, or write the left pass first, which sets every cell anyway.)
3. **Using `//` on the total product** — `ZeroDivisionError`, or on negative products a floor
   rather than a truncation: in Python `-7 // 2 == -4`, not `-3`, so even a zero-free division
   solution can be off by one on negative inputs. Verify: `assert -7 // 2 == -4`.
4. **Applying this shape to a two-sided *range* query.** `answer[i]` uses two *one-sided* folds;
   that does not generalise to "product of `a[l..r]`" for arbitrary `l, r` (§2.3).

### 7. Interview variations

**LC 42 *Trapping Rain Water*, the prefix-max/suffix-max solution.** Water above column `i` is
`min(tallest to the left including i, tallest to the right including i) - height[i]`. Two folds
with `max`, no inverse needed anywhere.

```python
def trap(height):
    n = len(height)
    if n == 0:
        return 0
    pre = [0] * n                      # pre[i] = max(height[0..i])
    suf = [0] * n                      # suf[i] = max(height[i..n-1])
    run = 0
    for i in range(n):
        run = max(run, height[i]); pre[i] = run
    run = 0
    for i in range(n - 1, -1, -1):
        run = max(run, height[i]); suf[i] = run
    return sum(min(pre[i], suf[i]) - height[i] for i in range(n))

assert trap([0,1,0,2,1,0,1,3,2,1,2,1]) == 6
assert trap([4,2,0,3,2,5]) == 9
assert trap([]) == 0
assert trap([5]) == 0
```

Verified against a per-column `min(max(h[:i+1]), max(h[i:])) - h[i]` brute force on 3000 random
histograms of length ≤ 12. Note the **inclusive** ends here (`pre[i]` includes `height[i]`),
which is the opposite convention from LC 238 — and it is right, because `min(pre, suf) ≥
height[i]` guarantees a non-negative term. Using exclusive ends would make the middle terms
negative on the peak columns. *The convention is chosen by the problem, not by habit.*
(The two-pointer version of LC 42 is O(1) space and lives in file **05**; this one is the DP
that makes the *reason* visible.)

**LC 121 *Best Time to Buy and Sell Stock*** — a prefix **min** with no array at all:

```python
def maxProfit(prices):
    best = 0
    lo = float('inf')
    for p in prices:
        lo = min(lo, p)                # lo == min(prices[0..i])
        best = max(best, p - lo)       # sell today, having bought at the best price so far
    return best

assert maxProfit([7, 1, 5, 3, 6, 4]) == 5
assert maxProfit([7, 6, 4, 3, 1]) == 0
assert maxProfit([]) == 0
```

Verified against `max(0, max(p[j]-p[i] for i<j))` on 3000 random price lists of length ≤ 10.
Note `lo = min(lo, p)` **before** the profit line: buying and selling on the same day yields 0,
which is allowed, so the inclusive order is harmless here — but flipping it would forbid a
same-day pair, and on `[1]` both give 0. Say which you meant.

**Running-count arrays — O(1) "how many X in `s[l..r]`".** A prefix per symbol:

```python
def char_counts(s):
    """pre[i][c] = occurrences of chr(97+c) in s[:i].  O(26n) build."""
    pre = [[0] * 26]
    for ch in s:
        row = pre[-1][:]
        row[ord(ch) - 97] += 1
        pre.append(row)
    return pre

def count_in(pre, c, l, r):                # inclusive s[l..r]
    k = ord(c) - 97
    return pre[r + 1][k] - pre[l][k]

s = "abracadabra"
pc = char_counts(s)
assert count_in(pc, 'a', 0, 10) == s.count('a') == 5
assert count_in(pc, 'a', 3, 7) == s[3:8].count('a') == 3
assert count_in(pc, 'z', 0, 10) == 0
```

O(26n) space, which is fine for `n ≤ 10^5`. The same idea with one prefix array per *predicate*
is LC 2559:

```python
def vowelStrings(words, queries):
    V = set('aeiou')
    pre = [0] * (len(words) + 1)
    for i, w in enumerate(words):
        pre[i + 1] = pre[i] + (1 if w and w[0] in V and w[-1] in V else 0)
    return [pre[r + 1] - pre[l] for l, r in queries]

assert vowelStrings(["aba","bcb","ece","aa","e"], [[0,2],[1,4],[1,1]]) == [2, 3, 0]
assert vowelStrings(["a","e","i"], [[0,2],[0,1],[2,2]]) == [3, 2, 1]
```

**LC 1685 *Sum of Absolute Differences in a Sorted Array*** — prefix sums on a **sorted** array,
where sortedness is what removes the absolute values:

```python
from itertools import accumulate

def getSumAbsoluteDifferences(nums):
    n = len(nums)
    pre = list(accumulate(nums, initial=0))
    out = []
    for i, v in enumerate(nums):
        left = v * i - pre[i]                             # Σ_{j<i} (v - nums[j]); all ≥ 0
        right = (pre[n] - pre[i + 1]) - v * (n - 1 - i)   # Σ_{j>i} (nums[j] - v); all ≥ 0
        out.append(left + right)
    return out

assert getSumAbsoluteDifferences([2, 3, 5]) == [4, 3, 5]
assert getSumAbsoluteDifferences([1, 4, 6, 8, 10]) == [24, 15, 13, 15, 21]
```

Verified against the O(n²) definition on 3000 random sorted arrays of length ≤ 9. The move —
*sort so that the sign of `a_i − a_j` is known from the index order, then split the sum in two* —
recurs constantly in "sum over all pairs" problems.

**Other twists.** "Maximum subarray sum" via prefix minima: `max_j (pre[j+1] - min_{i≤j} pre[i])`
— a running prefix min, one variable, and it is Kadane in disguise. "Best time to buy and sell
twice" (LC 123) — prefix best-profit-so-far and suffix best-profit-from-here, combined at each
split point: the same two-fold structure with a DP inside each fold. "Count of smaller elements
to the right" (LC 315) — a fold, but over a *dynamic multiset*, so it needs a BIT (file **28**).

### 8. Practice — no solutions

- **Entry:** 238 Product of Array Except Self · 121 Best Time to Buy and Sell Stock · 2559 Count Vowel Strings in Ranges
- **Core:** 42 Trapping Rain Water · 1685 Sum of Absolute Differences in a Sorted Array · 2256 Minimum Average Difference · 2270 Number of Ways to Split Array · 1732 Find the Highest Altitude
- **Stretch:** 123 Best Time to Buy and Sell Stock III · 2483 Minimum Penalty for a Shop · 1477 Find Two Non-overlapping Sub-arrays Each With Target Sum · 315 Count of Smaller Numbers After Self (notice why it is not this)

---

# Part 2 — Where prefix sums fail, and what replaces them

Four failure modes, in descending order of how often they decide an interview.

## 2.1 The array changes — point update, range query

Prefix sums are a **snapshot**. One write to `a[p]` invalidates every `pre[t]` with `t > p`:

```python
from itertools import accumulate

a = [1, 2, 3, 4, 5]
pre = list(accumulate(a, initial=0))
assert pre[4] - pre[1] == 9            # sum(a[1..3]) = 2+3+4 = 9

a[2] = 100                             # one point update
assert pre[4] - pre[1] == 9            # STALE: the prefix array still says 9
assert sum(a[1:4]) == 106              # the truth

pre = list(accumulate(a, initial=0))   # the only repair is a full O(n) rebuild
assert pre[4] - pre[1] == 106
```

So with `u` updates interleaved with `q` queries the cost is O(u·n + q). At `n = u = 10^5` that
is 10¹⁰.

**What replaces it.** A **Fenwick tree (BIT)** — O(log n) per update *and* per prefix query,
because it stores `O(log n)` partial sums that cover any prefix. Or a **segment tree** if the
aggregate is not invertible or you need range assignment. Both in file **28**.

**But check first — you may not need one.** Prefix sums survive if:
- all updates come **before** all queries (just build `pre` once, at the end);
- the queries can be **reordered** (offline): sort them, sweep, and answer as you go. Many
  "mutable" problems are secretly offline.
- the updates are **range-adds** and the queries are **point reads** — that is a difference
  array, Pattern 6, with O(1) updates. Only the *both-range* case needs a BIT.

The 2×2 table worth memorising:

| | point query | range query |
|---|---|---|
| **point update** | plain array | **Fenwick / segment tree** |
| **range update** | **difference array** (Pattern 6) | Fenwick with two BITs, or lazy segment tree |

## 2.2 The aggregate has no inverse — min, max, gcd, AND, OR

`pre[j+1] ⊖ pre[i]` needs `⊖`. `min` has none, and the failure is not subtle: **two different
arrays can have identical prefix-min arrays and different range minima.**

```python
from itertools import accumulate

u = [1, 5, 3]
w = [1, 5, 9]
assert list(accumulate(u, min)) == list(accumulate(w, min)) == [1, 1, 1]   # identical
assert min(u[1:3]) == 3
assert min(w[1:3]) == 5                                                     # different
```

The prefix-min arrays carry the same information, so **no formula** — not subtraction, not
division, not anything — can recover `min(a[1..2])` from them. This is a proof of impossibility,
not a statement that we haven't found the trick. The same argument works for `max`, `gcd`, `&`
and `|`.

**What replaces it, by situation:**

| Situation | Tool | Why it works | Cost |
|---|---|---|---|
| static array, arbitrary `[l, r]`, **idempotent** op (min/max/gcd/and/or) | **sparse table** | overlapping the two power-of-two blocks that cover `[l,r]` is harmless when `f(x,x) = x` | O(n log n) build, **O(1)** query |
| static array, non-idempotent op | segment tree | disjoint decomposition into O(log n) blocks | O(n) build, O(log n) query |
| **fixed-width sliding** window | monotonic deque | each index enters and leaves once | O(n) total |
| updates too | segment tree | recompute O(log n) ancestors | O(log n) per op |

The sparse table, since it is short and the idempotence argument is the interesting part:

```python
class SparseMin:
    """Static range-min in O(1) per query. Correct only because min(x, x) == x."""
    def __init__(self, a):
        n = len(a)
        self.tab = [list(a)]                     # tab[k][i] = min of a[i : i+2^k]
        k = 1
        while (1 << k) <= n:
            prev = self.tab[-1]
            span = 1 << (k - 1)
            self.tab.append([min(prev[i], prev[i + span])
                             for i in range(n - (1 << k) + 1)])
            k += 1

    def query(self, l, r):                       # inclusive a[l..r]
        k = (r - l + 1).bit_length() - 1         # largest k with 2^k <= length
        row = self.tab[k]
        return min(row[l], row[r - (1 << k) + 1])  # two blocks; they may OVERLAP

st = SparseMin([5, 2, 9, 1, 7, 7, 3])
assert st.query(0, 6) == 1
assert st.query(4, 5) == 7
assert st.query(2, 2) == 9
```

Verified exhaustively — every `(l, r)` pair for 400 random arrays of length ≤ 40 — against
`min(a[l:r+1])`. Full treatment in file **28**; the reason it is mentioned here is that
"prefix sums don't work — what does?" is a question you must be able to answer in one sentence:
*"min has no inverse, so I'd use a sparse table for a static array or a monotonic deque for a
window."*

## 2.3 Products, division, and zeros

Multiplication looks invertible ("just divide") and is not, over the integers:

```python
from itertools import accumulate
from operator import mul

pp = list(accumulate([2, 0, 3], mul, initial=1))
assert pp == [1, 2, 0, 0]
try:
    pp[3] // pp[2]              # "product of a[2..2]" = 3? no:
    raise AssertionError("expected ZeroDivisionError")
except ZeroDivisionError:
    pass

# and even without zeros, integer division is not the inverse of multiplication:
qq = list(accumulate([2, 3, 5], mul, initial=1))
assert qq == [1, 2, 6, 30]
assert qq[3] // qq[1] == 15     # this one happens to work (2 divides 30)...
assert (-7) // 2 == -4          # ...but floor division is not truncation, so signs bite
```

**What replaces it:** for "all except one index", the two-sided fold of Pattern 10 (LC 238) —
no division at all. For genuine range products, either a segment tree (file **28**), or —
if the modulus is a prime and no element is 0 mod p — prefix products with **modular inverses**
(`pow(x, p-2, p)`), which is a competitive-programming tool covered in file **27**.

## 2.4 The predicate is an inequality, so the prefix must be monotone

Binary search on `pre` is legal only if `pre` is sorted, which happens exactly when every
element is ≥ 0. LC 209 *Minimum Size Subarray Sum* promises `nums[i] > 0`, so this works:

```python
from bisect import bisect_left
from itertools import accumulate

def minSubArrayLen_bisect(target, nums):
    pre = list(accumulate(nums, initial=0))     # non-decreasing IFF all nums[i] >= 0
    n = len(nums)
    best = n + 1
    for i in range(n):
        j = bisect_left(pre, pre[i] + target, i + 1)   # first prefix that is big enough
        if j <= n:
            best = min(best, j - i)
    return best if best <= n else 0

assert minSubArrayLen_bisect(7, [2, 3, 1, 2, 4, 3]) == 2
assert minSubArrayLen_bisect(11, [1, 1, 1, 1, 1, 1, 1, 1]) == 0
```

Verified against brute force on 3000 random **positive** arrays. Introduce one negative value
and `bisect` searches an unsorted list, which is undefined behaviour in the "returns nonsense"
sense — no exception, just wrong answers:

```python
from bisect import bisect_left
from itertools import accumulate

def minSubArrayLen_bisect(target, nums):
    pre = list(accumulate(nums, initial=0))
    n = len(nums); best = n + 1
    for i in range(n):
        j = bisect_left(pre, pre[i] + target, i + 1)
        if j <= n:
            best = min(best, j - i)
    return best if best <= n else 0

assert list(accumulate([-2, 5, -2], initial=0)) == [0, -2, 3, 1]    # not sorted
assert minSubArrayLen_bisect(4, [-2, 5, -2]) == 0                   # claims "impossible"
# truth: the subarray [5] has sum 5 >= 4, so the answer is 1
assert minSubArrayLen_bisect(5, [5, -1, 1]) == 3                    # claims length 3
# truth: [5] again, so the answer is 1
```

**What replaces it:** LC 862 *Shortest Subarray with Sum at Least K*, where negatives are
allowed. Keep the prefix array, and replace the binary search with a **monotonic deque** of
candidate left endpoints, increasing in prefix value:

```python
from collections import deque
from itertools import accumulate

def shortestSubarray(nums, k):
    n = len(nums)
    pre = list(accumulate(nums, initial=0))
    dq = deque()                       # indices, with strictly increasing pre values
    best = n + 1
    for j in range(n + 1):
        # (1) any front index that already satisfies the target is answered NOW and dropped:
        #     a later j can only give a longer subarray with that same left endpoint.
        while dq and pre[j] - pre[dq[0]] >= k:
            best = min(best, j - dq.popleft())
        # (2) any back index with pre >= pre[j] is dominated: j is further right AND
        #     has a smaller prefix, so it is better as a left endpoint in every way.
        while dq and pre[dq[-1]] >= pre[j]:
            dq.pop()
        dq.append(j)
    return best if best <= n else -1

assert shortestSubarray([1], 1) == 1
assert shortestSubarray([1, 2], 4) == -1
assert shortestSubarray([2, -1, 2], 3) == 3
assert shortestSubarray([-2, 5, -2], 4) == 1        # the case bisect got wrong
assert shortestSubarray([5, -1, 1], 5) == 1
```

Verified against brute force on 3000 random arrays with values in `[-5, 5]`. **Time O(n)** —
each index is pushed once and popped at most once across the whole run, so the two inner
`while` loops do O(n) work in total, not O(n) each. **Space O(n)** for `pre` and the deque.

The pattern to carry away: *prefix sums are the substrate; the search structure on top of them
is a separate decision.* Hash map for equality, binary search for inequality **on a monotone
prefix**, monotonic deque for inequality on a non-monotone one, BIT for order statistics.

## 2.5 The query is not decomposable at all

"How many **distinct** values in `a[l..r]`?" cannot be written as any function of two prefix
summaries — the count of distinct values in a range is genuinely not a difference of prefix
quantities, because an element's contribution depends on whether its previous occurrence is
inside or outside the range. Tools: **Mo's algorithm** (offline, O((n+q)√n)) or the offline
"sort queries by right endpoint, BIT over previous-occurrence positions" trick. Files **28**
and **31**.

The same applies to "the k-th smallest in `a[l..r]`" (merge-sort tree / wavelet tree / persistent
segment tree) and "the most frequent element in `a[l..r]`". If you find yourself trying to invent
a prefix formula for one of these, stop: the obstruction is structural.

---

# Part 3 — Choosing, in ten seconds

A decision procedure you can run at the top of an unseen problem. Read it top to bottom; the
first line that matches wins.

```
Is the aggregate over a CONTIGUOUS stretch?           no  -> not this file (DP 23/24, window 06)
Does the aggregate have an INVERSE (+, ^, +mod)?      no  -> sparse table / deque / segtree (28, 11)
Are there UPDATES between queries?                    yes -> Fenwick / segment tree (28)
Are the updates RANGE-adds, reads only at the end?    yes -> DIFFERENCE ARRAY (Pattern 6)
    ...coordinates huge or real?                      yes -> SWEEP over sorted events (Pattern 7)
    ...two-dimensional?                               yes -> four corners (Pattern 9)
Is it "many [l,r] sum queries on a fixed array"?      yes -> PREFIX ARRAY (Pattern 1 / 8)
Is it "count / longest / shortest subarray with P"?
    ...does P rearrange to key(pre[i]) == want(pre[j+1])?
                                                      yes -> PREFIX + HASH MAP (Pattern 2)
                                                      no, it's an inequality:
                                                          all values >= 0 -> window (06) or bisect
                                                          negatives allowed -> monotonic deque (862)
Is P about counts/parities/residues rather than sums? yes -> TRANSFORM FIRST (Patterns 4, 5)
Is the answer per-index, "everything except me"?      yes -> PREFIX/SUFFIX PAIR (Pattern 10)
```

Two questions do most of the work and are worth asking *out loud* in an interview, because they
are what an interviewer is listening for:

1. **"Are the updates and the queries interleaved?"** — separates this file from file 28.
2. **"Does the aggregate have an inverse?"** — separates this file from sparse tables and
   monotonic structures.

---

# End of file

## Pattern → signal summary

| # | Pattern | Signal in the statement | Core operation | Cost |
|---|---|---|---|---|
| 1 | Static range aggregate | "immutable", "q queries `[l, r]`" | `pre[r+1] - pre[l]` | O(n) build, O(1) query |
| 2 | Prefix + hash map | "how many / longest / shortest subarray such that" | `seen[key(pre)]`, seeded `{0: …}` | O(n) time, O(n) space |
| 3 | Prefix XOR | "XOR of the subarray", "left XOR == right XOR" | `pre[r+1] ^ pre[l]` | O(n) build, O(1) query |
| 4 | Prefix parity / bitmask | "every X an even number of times", "equal counts" | `mask ^= 1 << id(c)`, first-index map | O(n), O(2^k) or O(n) space |
| 5 | Transform then prefix | "divisible by", "average", "equal number of", "count of" | pointwise `t(a[i])`, then Pattern 2 | O(n) |
| 6 | **Difference array** | "add val to every element in `[l, r]`", updates then read | `d[l] += v; d[r+1] -= v`; one sweep | O(n + m) |
| 7 | Sweep line | coordinates to 10⁹, "maximum overlap", intervals | sort `(x, ±v)`, running total | O(m log m) |
| 8 | 2-D prefix | "sum of the submatrix", many queries | `+ − − +` inclusion–exclusion | O(mn) build, O(1) query |
| 9 | **2-D difference** | "increment every cell of the submatrix" | four corners `+ − − +` | O(mn + q) |
| 10 | Prefix/suffix pair | "product except self", "water above column i" | two folds, meet in the middle | O(n), O(1) extra |

## The five mistakes most likely to cost points

1. **The missing `+1` — in either direction.** `pre[r] - pre[l]` drops the last element
   (`[1,2,3]`, `sumRange(0,2)` → 3 instead of 6). `diff[r] -= v` closes the box one cell early
   (`n=5, (1,3,2)` → `[0,2,2,0,0]` instead of `[0,2,2,2,0]`), and on a single-cell update it
   produces **all zeros**. Both are silent. Build `pre` with a leading 0 and `diff` with length
   `n+1`, and the `+1` positions become forced rather than remembered.

2. **Forgetting the empty-prefix seed.** `subarraySum([3], 3)` returns 0 without `{0: 1}`;
   `findTheLongestSubstring("aa")` returns 0 without `{0: -1}`. It is the same sentinel as
   mistake 1, in a hash map, and it always shows up as "misses answers that start at index 0".

3. **Earliest vs latest index, backwards.** Longest ⇒ store the **first** occurrence and never
   overwrite; shortest ⇒ **overwrite** every time. `checkSubarraySum([1,0,0], 2)` returns
   `False` instead of `True` when overwritten; `minSubarray([2,1], 2)` returns `-1` instead of
   `1` when not overwritten. Write "longest → earliest" on the pad before you type.

4. **Inclusive vs half-open, unexamined.** LC 1109 and LC 2848 are closed (`diff[r+1] -= v`);
   LC 1094 and LC 253 are half-open (`diff[to] -= v`). Getting it wrong on LC 1094 returns
   `False` for `trips = [[2,1,5],[3,5,7]]`, `capacity = 4` — two trips that merely touch. **Ask
   "is the entity present *at* the right endpoint?" every time; the code cannot tell you.**

5. **Reaching for a prefix sum where the operation has no inverse, or where the array mutates.**
   `min` cannot be recovered from prefix minima — `[1,5,3]` and `[1,5,9]` have identical
   prefix-min arrays and different range minima. And one point update makes every later prefix
   stale, so `u` interleaved updates cost O(un). Name the alternative immediately: sparse table,
   monotonic deque, or Fenwick tree.

Runner-up, and the one that actually costs the most time in practice: **enumerating pairs when
the problem only needs buckets.** If you have written two nested loops over `(i, j)` and the
inner body is O(1), stop and ask whether the condition rearranges into `key(pre[i]) ==
want(pre[j+1])`. It usually does.

## Related files

- **00** — the seven-step protocol; step 3 ("what is the redundancy?") is exactly what a prefix
  array exploits: overlapping ranges recompute the same head.
- **01** — where the `accumulate`-versus-loop and dict-cost numbers come from.
- **04** — hashing and counting; LC 560 / 974 / 523 / 303 are worked there as hash problems.
  This file states the *recipe* they instantiate (Pattern 2, §3).
- **05** / **06** — two pointers and sliding window: the alternative when the predicate is a
  monotone inequality and all values are non-negative. The discriminator is in Pattern 2, §2.
- **11** — monotonic stack and deque: what replaces prefix sums for "nearest smaller element"
  and for inequality searches over a non-monotone prefix (LC 862, §2.4).
- **14** — intervals: merging, and the heap form of the sweep in Pattern 7. LC 253 appears in
  both files, solved two ways on purpose.
- **15** — matrix/grid: Patterns 8 and 9 are its numeric half.
- **26** — bit manipulation: the XOR algebra that Patterns 3 and 4 stand on (self-inverse,
  associative), and the rolling fixed-width mask for *fixed* windows.
- **27** — modular arithmetic; modular inverses are what make prefix *products* work mod a prime.
- **28** — Fenwick trees, segment trees, sparse tables: everything Part 2 hands off to. The one
  sentence connecting the files: *a Fenwick tree is a prefix-sum array that survives updates; a
  sparse table is a prefix-sum array for operations with no inverse.*
- **31** — Mo's algorithm and offline query reordering, for §2.5.
