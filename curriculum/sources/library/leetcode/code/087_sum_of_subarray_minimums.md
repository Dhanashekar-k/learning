# Sum of Subarray Minimums

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/sum-of-subarray-minimums
**Topics:** Array, Stack, Monotonic Stack, Dynamic Programming
**Main Pattern:** Contribution counting with a monotonic stack (previous-less / next-less-or-equal spans)
**CSV Position:** 87
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Take every contiguous subarray of `arr`, compute the minimum of each one, and add all those
minima together. Return the total modulo `10^9 + 7`.

For `arr = [3, 1, 2, 4]` there are 10 subarrays:

```text
[3]        min 3        [3,1]      min 1        [3,1,2]    min 1
[1]        min 1        [1,2]      min 1        [1,2,4]    min 1
[2]        min 2        [2,4]      min 2        [3,1,2,4]  min 1
[4]        min 4
```

`3 + 1 + 2 + 4 + 1 + 1 + 2 + 1 + 1 + 1 = 17`.

Details that actually matter:

- **Contiguous.** Subarrays, not subsequences. A subarray is fixed by a pair `(l, r)` with
  `l <= r`, so there are exactly `n(n+1)/2` of them.
- **Every subarray contributes exactly one number** — its minimum. So the answer is a weighted
  count: for each distinct "minimum value at a given position", how many subarrays chose it.
- **Duplicates are allowed and are the whole difficulty.** `arr = [2, 2]` has three subarrays,
  all with minimum 2, so the answer is 6. If you count "subarrays where `arr[i]` is a minimum"
  independently for `i = 0` and `i = 1`, you count `[2, 2]` twice and get 8.
- Constraints: `1 <= arr.length <= 3 * 10^4` and `1 <= arr[i] <= 3 * 10^4`. The array is never
  empty, and every value is a positive integer.
- The modulus is `10^9 + 7`.

What makes it hard: the number of terms in the sum is `Θ(n²)` — about `4.5 * 10^8` for the
maximum `n` — so any solution that touches each subarray once is dead on arrival. You have to
find a way to add up `Θ(n²)` numbers without ever writing them down, and that means grouping
them into `O(n)` families you can count with arithmetic.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it and immediately count the terms out loud: `n(n+1)/2` subarrays, which at
   `n = 3 * 10^4` is around `4.5 * 10^8`. That number alone tells the interviewer you know the
   brute force is off the table before you have written it.
2. Say the reframe: instead of walking subarrays and asking "what is your minimum", walk
   elements and ask "how many subarrays are you the minimum of".
3. Ask about duplicates, because that is where the reframe gets subtle.
4. Only then write the brute force, to establish the baseline and to have something to
   differential-test against.

Something you could actually say:

> "The sum has `n(n+1)/2` terms, so with `n` up to thirty thousand there are hundreds of
> millions of subarrays. I can't enumerate them, so I need to reorganise the sum.
> The useful way to look at it: every subarray contributes its minimum, so instead of grouping
> the terms by subarray, group them by *which element supplied the minimum*. Then the answer is
> `sum over i of arr[i] times (number of subarrays whose minimum comes from position i)`.
> That's only `n` terms.
> The question that decides everything is what happens with equal values — if a subarray's
> minimum appears at two positions, both of them would claim it, and I'd double count. So I
> need an ownership rule, and I expect that rule to make the left and right boundary conditions
> asymmetric.
> To find how far position `i` can stretch, I need the nearest smaller element on each side,
> which is the standard monotonic stack. Let me start from the `O(n²)` version so I have
> something to check against."

---

# 3. Clarifying Questions

- **Can values repeat?** The statement does not forbid it, and the answer changes completely
  depending on how ties are handled. This is the one question that must be asked.
- **Are values guaranteed positive, or can they be zero or negative?** Stated as `>= 1` here.
  Worth confirming because it tells you whether any sign reasoning is safe — though as it turns
  out, the technique never uses positivity.
- **Is the modulus applied only to the final answer, or is the intermediate arithmetic expected
  to be modular?** Matters in a fixed-width language; see below.
- **Contiguous subarrays or subsequences?** The statement says "(contiguous)" explicitly, but
  the two readings differ by an exponential factor, so it is worth one sentence.
- **Can the array be empty?** Stated as `>= 1`, so no — which means no "what do I return for
  nothing" case.
- **Is `arr` mutable / can I sort it?** No — sorting destroys adjacency, and adjacency is the
  entire problem. Worth saying out loud precisely because it is the reflex to suppress.

**Which constraints actually decide the algorithm.** Three numbers do all the work:

1. **`n <= 3 * 10^4` with `Θ(n²)` terms.** `4.5 * 10^8` inner-loop steps is roughly a minute of
   pure-Python looping — comfortably over any time limit. That rules out the brute force and
   points at `O(n log n)` or `O(n)`. Since the problem is about adjacency and nearest-smaller
   relationships rather than order statistics, `O(n)` with a stack is the natural target.
2. **`arr[i] <= 3 * 10^4`.** This *looks* like an invitation to bucket by value, and it is a red
   herring — the answer depends on where elements sit relative to each other, not on their
   magnitudes. Recognising a constraint as decorative is worth as much as using one.
3. **The size of the answer.** At most `3 * 10^4` per subarray times `4.5 * 10^8` subarrays is
   about `1.35 * 10^13`, which fits in a signed 64-bit integer with four orders of magnitude to
   spare. So the modulus exists to normalise the output, not to prevent overflow: you can
   accumulate the true total and take the modulus once at the end, in any language. Saying that
   is much better than reflexively sprinkling `% MOD` everywhere.

---

# 4. What Should I Notice?

### The output is one number, but the definition has `Θ(n²)` terms

Whenever the *answer* is an aggregate and the *definition* enumerates a quadratic (or worse)
family, the intended solution almost always reorganises the sum rather than speeding up the
enumeration. There is nothing to prune and nothing to binary-search: you have to find a
coarser partition of the same terms.

### Each subarray contributes exactly one element's value

That is the hinge. The sum
`Σ over subarrays min(subarray)` can be rewritten as
`Σ over positions i of arr[i] × (number of subarrays that take their minimum from position i)`,
provided "takes its minimum from position i" assigns each subarray to exactly one `i`. This is
the **contribution technique**: stop iterating over the objects you are summing, start iterating
over the things that produce the values.

### "arr[i] is the minimum of arr[l..r]" is a containment condition, not a computation

A subarray containing index `i` has minimum `arr[i]` exactly when it contains **no element
smaller than `arr[i]`**. So the left endpoint must stay to the right of the nearest smaller
element on the left, and the right endpoint must stay to the left of the nearest smaller element
on the right. The two endpoints are then free and independent, so the count is a **product** of
two span lengths — pure arithmetic, no enumeration.

### "Nearest smaller element on each side" is the monotonic-stack signature

The moment you write "for every `i`, find the closest `j < i` with `arr[j] < arr[i]`", you have
written the definition of a previous-less-element query, and that family is solved in `O(n)`
total by a stack whose contents are kept monotonic. That is the specific clue that turns a
general "count the subarrays" idea into a linear algorithm.

### Duplicates make "the minimum" ambiguous, and the fix is asymmetric

If `arr = [2, 2]`, the subarray `[0, 1]` has minimum 2 attained at *both* positions. Any counting
scheme has to name exactly one owner. Whatever rule you pick will make one side's boundary test
strict and the other side's non-strict — and that asymmetry is not a memorised trick, it falls
straight out of the rule you chose. Section 6 derives it.

### Values are positive, but the method never needs that

The whole argument is about the *order* of elements, never their sign or magnitude. So this
solution works unchanged for zeros and negatives — useful to know for the follow-up, and useful
as a sanity check that you have not smuggled in an assumption.

---

# 5. Brute-Force Approach

## Intuition

The definition is constructive: enumerate every `(l, r)` pair, compute the minimum, add it.
The only immediate improvement worth making is not recomputing the minimum from scratch for
each `r`: fix the left endpoint, extend the right endpoint one step at a time, and keep a
running minimum that only ever decreases. That turns the obvious `O(n³)` into `O(n²)`.

## Algorithm

1. Set `total = 0`.
2. For each start index `start` from `0` to `n - 1`:
   1. Set `running_min = arr[start]`.
   2. For each end index `end` from `start` to `n - 1`:
      - If `arr[end] < running_min`, update `running_min`.
      - Add `running_min` to `total`.
3. Return `total % (10^9 + 7)`.

## Python Code

```python
from typing import List


class Solution:
    def sumSubarrayMins(self, arr: List[int]) -> int:
        MOD = 10 ** 9 + 7
        n = len(arr)

        total = 0
        for start in range(n):
            running_min = arr[start]
            for end in range(start, n):
                if arr[end] < running_min:
                    running_min = arr[end]
                total += running_min

        return total % MOD
```

## Time Complexity

The outer loop runs `n` times; for a fixed `start` the inner loop runs `n - start` times.
Summing gives `n + (n-1) + ... + 1 = n(n+1)/2` iterations, each doing one comparison, one
possible assignment and one addition. So **O(n²)**, and the constant is genuinely one iteration
per subarray — the algorithm's cost *equals* the number of terms in the mathematical definition.

At `n = 3 * 10^4` that is `4.50 * 10^8` inner iterations. Pure-Python loops run on the order of
`10^7` iterations per second, so this is roughly a minute. Even a C++ version would be doing
half a billion operations for a problem that has a linear solution.

## Space Complexity

**O(1)** auxiliary — two loop indices, a running minimum and an accumulator. Nothing scales
with `n`.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is not inside the inner loop — the running minimum is already optimal there.
The waste is **across** outer iterations, and it has a very concrete shape:

**The same value is re-added an enormous number of times.** In `arr = [9, 9, ..., 9, 1, 9, ..., 9]`
with the `1` in the middle, the value `1` is the minimum of roughly `n²/4` subarrays, and this
algorithm performs `n²/4` separate additions of `1`. Every one of those additions is the same
arithmetic fact discovered again. What we would rather do is compute the number `n²/4` once and
perform a single multiplication.

**Each element is re-compared in linearly many windows.** `arr[end]` is compared against a
running minimum once for every `start <= end`, that is `end + 1` times, and almost all of those
comparisons have the same outcome. The comparison "is `arr[end]` smaller than everything between
`start` and `end`?" only ever changes answer at a handful of positions — precisely the positions
of the smaller elements around it.

Both observations point the same way: the terms of the sum come in large families that share an
answer, and the algorithm is refusing to notice the families.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Group the `n(n+1)/2` additions by *which element supplied the value*. For a fixed element
`arr[i]`, the brute force performs one addition of `arr[i]` for each subarray whose minimum is
`arr[i]` — a family that can have `Θ(n²)` members (take an array with one small element in the
middle, or an array of all-equal values, where a single value supplies every one of the
`n(n+1)/2` terms).

So the repetition is: **`Θ(n²)` additions of `Θ(n)` distinct values.** Addition of the same
number many times is multiplication, and multiplication takes one step. The entire optimisation
is contained in that sentence — everything after it is working out how to compute the multiplier
without enumerating the family.

## What information do I wish I had?

> "For each index `i`, I wish I knew — in `O(1)` — the **number of subarrays whose minimum is
> supplied by position `i`**. Then the whole answer is `sum(arr[i] * count[i])`, which is `n`
> multiplications instead of `n²/2` additions."

Unpack "supplied by position `i`". A subarray `arr[l..r]` with `l <= i <= r` has minimum
`arr[i]` if and only if it contains nothing smaller than `arr[i]`. That splits cleanly:

- looking left from `i`, `l` may go as far as the first element **smaller** than `arr[i]`, but
  not past it;
- looking right from `i`, `r` may go as far as the first element **smaller** than `arr[i]`, but
  not past it.

and the two choices are independent, so `count[i]` is a *product*. So the wish refines to:

> "For each `i`, I wish I knew the index of the nearest smaller element on the left and the
> nearest smaller element on the right."

**And before any of that can be used, the tie-break has to be derived.**
Before reaching for a data structure, deal with duplicates — because the phrase "nothing
smaller" is ambiguous when two positions hold the *same* minimum. Concretely, `arr = [2, 2]`:

- The three subarrays are `[0,0]`, `[1,1]`, `[0,1]`, all with minimum 2, so the answer is 6.
- If we say "subarrays where `arr[0]` is a minimum" we get `[0,0]` and `[0,1]`: two.
- If we say "subarrays where `arr[1]` is a minimum" we get `[1,1]` and `[0,1]`: two.
- `2 * 2 + 2 * 2 = 8`. The subarray `[0,1]` was counted twice.

The fix is to make ownership a **function**, not a relation: every subarray must be assigned to
exactly one index. Pick a rule — any rule that always names a unique index will do — and then
*read the boundary conditions off the rule* instead of guessing them.

Take the rule: **the subarray belongs to the last (rightmost) position at which its minimum is
attained.** For index `i` to own `arr[l..r]`, two things must hold:

- Everything strictly to the left of `i` inside the subarray must be **greater than or equal
  to** `arr[i]`. Equal is fine: an equal value at `j < i` still leaves `i` as the rightmost
  attainer. A value strictly smaller would make `arr[i]` not the minimum at all.
  → `l` may range over `(P, i]` where `P` is the nearest index left of `i` with a **strictly
  smaller** value.
- Everything strictly to the right of `i` inside the subarray must be **strictly greater than**
  `arr[i]`. Equal is *not* fine here: an equal value at `j > i` would be a later attainer and
  would take ownership.
  → `r` may range over `[i, N)` where `N` is the nearest index right of `i` with a value
  **smaller than or equal to** `arr[i]`.

That is the asymmetry, and it is now not a rule to memorise but a consequence of the sentence
"the rightmost attainer owns it". Strict on the left, non-strict on the right. (Choosing the
*leftmost* attainer instead gives the mirror image — non-strict on the left, strict on the
right — and is equally correct. What is *not* correct is making both sides the same, and the
two ways of doing that fail in opposite directions: both-strict double counts `[2,2]` to 8,
both-non-strict undercounts it to 4.)

With `P = -1` when there is no smaller element to the left and `N = n` when there is none to the
right, the count is

```text
count[i] = (i - P) * (N - i)
```

and on `[2, 2]`: index 0 gives `(0 - (-1)) * (1 - 0) = 1`, index 1 gives
`(1 - (-1)) * (2 - 1) = 2`, total `2*1 + 2*2 = 6`. Correct.

## What data structure or technique provides that?

A **monotonic stack**. To get "nearest strictly smaller on the left" for every index in one
left-to-right pass, keep a stack of indices whose values are strictly increasing from bottom to
top. At index `i`, pop while the top's value is `>= arr[i]` — those popped elements can never be
the answer for `i` or for anything after `i`, because `arr[i]` is smaller and closer. Whatever
remains on top is the nearest strictly smaller element; then push `i`.

The right-hand query is the same pass run backwards, with the pop condition loosened by exactly
one character (`>` instead of `>=`) to implement the non-strict side of the tie-break.

Why a stack and not, say, a sparse table or a segment tree: those would answer range-minimum
queries in `O(log n)` or `O(1)` after preprocessing, but they answer a *harder* question than we
need. We do not want the minimum of an arbitrary range; we want the nearest smaller neighbour,
which has the "last in, first out" structure a stack captures for free.

## What complexity does that remove?

- **Time: `Θ(n²)` → `Θ(n)`.** The `n(n+1)/2` additions collapse into `n` multiplications, and
  the spans that supply the multipliers come from three linear passes. The `Θ(n²)` term does not
  reappear anywhere: the stack work is amortised linear because each index is pushed once and
  popped at most once.
- **Space: `O(1)` → `O(n)`.** This is the trade. We now store two span arrays and a stack. Given
  a strictly increasing input, nothing is ever popped and the stack really does reach length
  `n`, so the bound is tight rather than pessimistic.
- **What does *not* change:** the modulus. The true total is at most `1.35 * 10^13`, so the
  reorganisation does not introduce any overflow risk that was not already absent.

---

# 7. Optimal Approach

## Core Idea

For every index `i`, compute the half-open span of subarrays it owns under the
"rightmost attainer wins" rule:

- `prev_less[i]` = nearest index to the left with a **strictly smaller** value, or `-1`;
- `next_less_or_equal[i]` = nearest index to the right with a **smaller-or-equal** value, or `n`.

Then `arr[i]` contributes
`arr[i] * (i - prev_less[i]) * (next_less_or_equal[i] - i)` to the answer, and the total of
those `n` contributions, taken modulo `10^9 + 7`, is the result. Both span arrays are produced
by one monotonic-stack pass each.

## Why This Works

Because the ownership rule is a function from subarrays to indices, the sets it induces
partition the family of all `n(n+1)/2` subarrays. Summing `arr[i]` over the subarrays owned by
`i`, then summing over `i`, therefore visits every subarray exactly once and adds exactly its
minimum. That is the same number the brute force computes, arrived at by a different grouping of
the same terms — which is why differential testing against the brute force is the right way to
convince yourself.

The span formula is a counting argument, not an approximation: the left endpoint has
`i - prev_less[i]` legal choices, the right endpoint has `next_less_or_equal[i] - i` legal
choices, and the two choices constrain each other in no way, so the number of owned subarrays is
exactly the product.

## Invariant

**For the left pass**, just before index `i` is processed:

- the stack holds indices in increasing order from bottom to top, and their values are
  **strictly increasing** from bottom to top;
- an index `j < i` is on the stack exactly when no `k` with `j < k < i` has `arr[k] <= arr[j]`
  — that is, the stack holds precisely the "still relevant" candidates, the ones not yet
  shadowed by a later, smaller-or-equal element;
- consequently the topmost stack entry with value strictly less than `arr[i]` is the nearest
  such entry in the whole array, so popping down to it finds `prev_less[i]` correctly, and
  everything popped is discarded permanently because `i` shadows it for every future index.

**For the right pass**, the mirror statement holds with the scan running from `n - 1` down to
`0` and the pop condition `arr[stack[-1]] > arr[i]`, which leaves entries with values
**less than or equal to** `arr[i]` on the stack — the non-strict side of the tie-break.

**For the accumulation loop:** after processing indices `0..i`, `total` equals the sum of the
minima of exactly those subarrays owned by an index in `0..i`, un-reduced (the modulus is
applied once at the end).

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(arr)` and `MOD = 10^9 + 7`.
2. **Left pass — `prev_less`.** Create `prev_less` filled with `-1` and an empty stack.
   For `i` from `0` to `n - 1`:
   1. While the stack is non-empty and `arr[stack[-1]] >= arr[i]`, pop.
      (`>=`, so equal values are discarded and cannot become `i`'s "previous smaller".)
   2. Set `prev_less[i]` to `stack[-1]` if the stack is non-empty, else `-1`.
   3. Push `i`.
3. **Right pass — `next_less_or_equal`.** Create `next_less_or_equal` filled with `n` and a
   fresh empty stack. For `i` from `n - 1` down to `0`:
   1. While the stack is non-empty and `arr[stack[-1]] > arr[i]`, pop.
      (`>`, strictly, so equal values *survive* and can become `i`'s "next smaller-or-equal".)
   2. Set `next_less_or_equal[i]` to `stack[-1]` if the stack is non-empty, else `n`.
   3. Push `i`.
4. **Accumulate.** Set `total = 0`. For each `i`, add
   `arr[i] * (i - prev_less[i]) * (next_less_or_equal[i] - i)` to `total`.
5. Return `total % MOD`.

The only difference between steps 2.1 and 3.1 is one character. Write them adjacent to each
other and label them, because that character is the entire tie-break.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def sumSubarrayMins(self, arr: List[int]) -> int:
        MOD = 10 ** 9 + 7
        n = len(arr)

        # prev_less[i] = index of the nearest element to the LEFT that is
        # STRICTLY smaller than arr[i], or -1 if there is none.
        prev_less = [-1] * n
        stack = []
        for i in range(n):
            while stack and arr[stack[-1]] >= arr[i]:
                stack.pop()
            prev_less[i] = stack[-1] if stack else -1
            stack.append(i)

        # next_less_or_equal[i] = index of the nearest element to the RIGHT that
        # is smaller than OR EQUAL TO arr[i], or n if there is none.
        # Strict on one side, non-strict on the other: that is what makes a
        # block of equal values assign each subarray to exactly one owner.
        next_less_or_equal = [n] * n
        stack = []
        for i in range(n - 1, -1, -1):
            while stack and arr[stack[-1]] > arr[i]:
                stack.pop()
            next_less_or_equal[i] = stack[-1] if stack else n
            stack.append(i)

        total = 0
        for i in range(n):
            left_choices = i - prev_less[i]
            right_choices = next_less_or_equal[i] - i
            total += arr[i] * left_choices * right_choices

        return total % MOD
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).**

Derivation for one stack pass: the `for` loop body runs `n` times, and the only unbounded-looking
work is the inner `while`. Each iteration of that `while` performs one **pop**. An index can be
pushed at most once during the pass (there is exactly one `push` per outer iteration) and can
therefore be popped at most once. So across the entire pass the total number of `while`
iterations is at most `n`. Total work for the pass is `n` outer steps plus at most `n` pops, i.e.
at most `2n` constant-time operations — **amortised O(1) per index**, `O(n)` overall. This is an
amortised bound, not a per-step one: a single outer iteration can pop `n - 1` entries, but only
if the previous `n - 1` iterations pushed them and did nothing else.

There are two such passes plus one summation pass, so three linear scans: `O(n)` total, with a
small constant. At `n = 3 * 10^4` this is a few hundred thousand operations — milliseconds in
Python, versus roughly a minute for the brute force.

## Space Complexity

**O(n)** auxiliary: two arrays of `n` integers plus a stack.

The stack bound is tight, not pessimistic. On a strictly increasing input the pop condition
`arr[stack[-1]] >= arr[i]` never fires in the left pass, so the stack grows to length `n`.
Similarly, on a strictly decreasing input the right pass never pops. So `O(n)` is genuinely
required by this formulation.

You can shave the constant — the two span arrays can be replaced by computing contributions at
pop time in a single pass with a sentinel, and the DP formulation in section 21 needs only one
stack and one array — but the asymptotic bound stays `O(n)` because the stack itself can hold
`n` indices. I do not know of an `O(1)`-space method and would not claim one in an interview.

---

# 11. Why Is This Optimal?

**Time: yes, up to constant factors.** Any correct algorithm must read every element. If it
skipped `arr[k]`, an adversary could change `arr[k]` and change the answer — trivially so,
because the length-1 subarray `[k]` is itself one of the terms, so the answer moves by exactly
the change in `arr[k]` at minimum. Reading all `n` elements is therefore necessary, giving an
**Ω(n)** lower bound, and this algorithm is `O(n)`.

**Space: `O(n)`, and that is the standard interview-optimal rather than a proven floor.** The
tradeoff is explicit — we spend `O(n)` memory to buy the `Θ(n²) → Θ(n)` time reduction. The
one-pass and DP variants reduce the constant but not the asymptotics, because a strictly
monotone input keeps `n` indices live on the stack simultaneously.

Worth noting what *cannot* be improved: the answer depends on every element and on every
adjacency relation, so there is no sub-linear or output-sensitive shortcut. Three linear passes
with a stack is where this problem bottoms out.

---

# 12. Correctness Reasoning

**The ownership rule is well defined.** Every subarray is non-empty, so its minimum is attained
at at least one index; among those, "the largest index" exists and is unique. So each of the
`n(n+1)/2` subarrays is assigned to exactly one owner, and the owned sets partition the family.

**The span product counts exactly the owned set.** Fix `i`, write `P = prev_less[i]` and
`N = next_less_or_equal[i]`.

*Every pair `(l, r)` with `P < l <= i <= r < N` is owned by `i`.* By definition of `P`, no index
in `(P, i)` holds a value strictly smaller than `arr[i]`, so every element of `arr[l..i-1]` is
`>= arr[i]`. By definition of `N`, no index in `(i, N)` holds a value `<= arr[i]`, so every
element of `arr[i+1..r]` is `> arr[i]`. Hence `arr[i]` is the minimum of `arr[l..r]` and no
later index attains it — `i` is the rightmost attainer.

*Nothing outside that rectangle is owned by `i`.* If `l <= P` then the subarray contains
`arr[P] < arr[i]`, so `arr[i]` is not the minimum. If `r >= N` then the subarray contains
`arr[N] <= arr[i]`, so either the minimum is strictly smaller, or it ties and `N > i` is a later
attainer; either way `i` is not the owner.

Because `l` and `r` are chosen from disjoint ranges with no cross-constraint, the count is the
product `(i - P) * (N - i)`. Both factors are at least 1, since `l = i` and `r = i` are always
legal, so every index owns at least the singleton `[i, i]` — which is a good quick sanity check
on any implementation.

**The stack computes `P` and `N`.** From the invariant in section 7: during the left pass, when
we reach `i`, the stack holds exactly the indices `j < i` not shadowed by a later element with a
value `<= arr[j]`, with strictly increasing values. Popping while `arr[top] >= arr[i]` removes
exactly the entries that cannot be `prev_less[i]` (their values are not smaller) — and removing
them permanently is safe because any future index `k > i` that would want them would find `i`
closer and no larger. What remains on top, if anything, has value `< arr[i]` and is the closest
such index, which is `prev_less[i]` by definition. The right pass is the mirror argument with
`>` in place of `>=`, which keeps equal values alive and therefore returns the nearest
`<= arr[i]` neighbour.

**Termination.** Each pass performs `n` outer iterations, and the inner `while` strictly
decreases the stack size on each iteration, so it cannot loop forever.

**The modulus.** All arithmetic is exact in Python; the single `% MOD` at the end reduces a
value bounded by `1.35 * 10^13`. In a 64-bit language this is still exact, so the placement of
the modulus is a matter of the required output format, not of overflow safety.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single element | `[1]` | Empty-stack access; `prev_less` sentinel arithmetic off by one | `prev_less[0] = -1`, `next = 1`, so `(0 - (-1)) * (1 - 0) = 1` → answer `1` |
| Two equal values | `[2, 2]` | Double counting `[0,1]` → 8, or dropping it → 4 | Strict `>=` pop on the left plus strict `>` pop on the right gives spans `1*1` and `2*1` → 6 |
| All values equal | `[5, 5, 5, 5]` | The tie-break error scales: strict/strict gives 100 instead of 50 | Index `i` owns exactly `i + 1` subarrays; `Σ(i+1)*5 = 50` |
| Strictly increasing | `[1, 2, 3]` | Left pass never pops, stack grows to `n`; a `stack[-1]` without an emptiness guard crashes | `prev_less[i] = i - 1` for `i > 0`, `next = n` for all → `1*3 + 2*2 + 3*1 = 10` |
| Strictly decreasing | `[3, 2, 1]` | Right pass never pops; an unpopped stack left over between the two passes leaks state | Each pass uses a fresh stack; `prev_less` is `-1` everywhere → `3*1 + 2*2 + 1*3 = 10` |
| Minimum in the middle, large spans | `[9,...,9,1,9,...,9]` | Multiplying spans in a 32-bit type overflows at `n ~ 10^5`; here it is fine but worth stating | Spans multiply to at most `n²/4 ≈ 2.25 * 10^8`, times `3*10^4` still under `2^63` |
| Answer exceeds the modulus | `[30000] * 3000` | Forgetting `% MOD`, or applying it to the span counts | Raw total is `30000 * 3000*3001/2 ≈ 1.35 * 10^11 > 10^9 + 7`; the single final `% MOD` fixes it, and the counts are never reduced |
| Maximum constraints | `n = 3 * 10^4` random | An `O(n²)` "optimised" brute force still times out | Three linear passes; measured at a few milliseconds in the verification script |

---

# 14. Dry Run the Optimal Solution

`arr = [3, 1, 2, 4]`, `n = 4`.

**Left pass** (pop while `arr[top] >= arr[i]`, then read, then push):

| i | arr[i] | stack before | popped | `prev_less[i]` | stack after |
| - | -----: | ------------ | ------ | -------------: | ----------- |
| 0 | 3 | `[]` | – | `-1` | `[0]` |
| 1 | 1 | `[0]` | 0 (`3 >= 1`) | `-1` | `[1]` |
| 2 | 2 | `[1]` | – (`1 < 2`) | `1` | `[1, 2]` |
| 3 | 4 | `[1, 2]` | – (`2 < 4`) | `2` | `[1, 2, 3]` |

**Right pass** (scan backwards, pop while `arr[top] > arr[i]`):

| i | arr[i] | stack before | popped | `next_less_or_equal[i]` | stack after |
| - | -----: | ------------ | ------ | ----------------------: | ----------- |
| 3 | 4 | `[]` | – | `4` | `[3]` |
| 2 | 2 | `[3]` | 3 (`4 > 2`) | `4` | `[2]` |
| 1 | 1 | `[2]` | 2 (`2 > 1`) | `4` | `[1]` |
| 0 | 3 | `[1]` | – (`1 <= 3`) | `1` | `[1, 0]` |

**Contributions:**

| i | arr[i] | left = `i - prev` | right = `next - i` | subarrays owned | contribution |
| - | -----: | ----------------: | -----------------: | --------------: | -----------: |
| 0 | 3 | `0 - (-1) = 1` | `1 - 0 = 1` | `[0,0]` | 3 |
| 1 | 1 | `1 - (-1) = 2` | `4 - 1 = 3` | 6 subarrays containing index 1 | 6 |
| 2 | 2 | `2 - 1 = 1` | `4 - 2 = 2` | `[2,2]`, `[2,3]` | 4 |
| 3 | 4 | `3 - 2 = 1` | `4 - 3 = 1` | `[3,3]` | 4 |

Total `3 + 6 + 4 + 4 = 17`, matching the hand enumeration in section 1. The four owned sets have
sizes `1 + 6 + 2 + 1 = 10`, which is exactly `n(n+1)/2` — confirming the partition.

**The tie case, `arr = [2, 2]`:**

| i | `prev_less` (strict `<`) | `next_less_or_equal` (`<=`) | left | right | contribution |
| - | -----------------------: | --------------------------: | ---: | ----: | -----------: |
| 0 | `-1` | `1` (arr[1] == 2 counts) | 1 | 1 | 2 |
| 1 | `-1` (arr[0] == 2 does **not** count) | `2` | 2 | 1 | 4 |

Total 6. Index 1 owns `[0,1]` and `[1,1]`; index 0 owns only `[0,0]`. Exactly one owner each.

---

# 15. How I Would Explain This While Coding

> "I'm going to stop iterating over subarrays and start iterating over positions. Each subarray
> contributes exactly one value — its minimum — so if I can say, for each position, how many
> subarrays take their minimum from there, the answer is a dot product of `arr` with those
> counts. That's `n` terms instead of `n²/2`.
> For a fixed `i`, a subarray containing `i` has minimum `arr[i]` as long as it doesn't reach
> past a smaller element on either side. So the left endpoint has some number of legal choices
> and the right endpoint has some number, independently, and the count is the product.
> The one thing I have to be careful about is equal values, because then a subarray's minimum
> sits in two places and both would claim it. So I'll say the *rightmost* occurrence of the
> minimum owns the subarray. That immediately tells me the boundary conditions: to the left,
> equal values are allowed inside my span, so I stop at a strictly smaller element; to the
> right, equal values are not allowed, so I stop at a smaller-or-equal element. Strict on one
> side, non-strict on the other — and that's the difference between the right answer and
> counting `[2,2]` twice.
> To get nearest-smaller on each side, I keep a stack of indices with increasing values. Going
> left to right: pop everything that isn't smaller than me — it can never be anyone's answer
> again, since I'm closer and smaller — read the top as my previous-smaller, then push myself.
> Each index is pushed once and popped once, so both passes are linear.
> Then one loop multiplying value by left-span by right-span, and one modulus at the end. The
> true total is around `10^13` at most, so it fits in 64 bits and I don't need to reduce
> anything mid-flight."

---

# 16. How I Should Code It in an Interview

1. Write the two passes as two separate loops with two separate stacks, one directly under the
   other. Do not try to fuse them on the first attempt — the fused version is a real thing (see
   section 20) but it is much harder to narrate and to debug.
2. Put the two pop conditions on adjacent screen lines and *label them with a comment*:
   `>=` on the left, `>` on the right. This is the one place a reviewer should be able to check
   your tie-break at a glance.
3. Store **indices** on the stack, never values. You need distances, and distances need
   positions.
4. Use `-1` and `n` as the "nothing found" sentinels, and then do not special-case them: the
   arithmetic `i - (-1) = i + 1` and `n - i` are already the correct counts.
5. Name `left_choices` and `right_choices` rather than inlining the subtraction. It makes the
   `+1`/`-1` mistakes visible and makes the narration easy.

Order-of-operations traps that actually bite here:

> **Pop, then read the top, then push.** All three, in that order, every iteration. If you push
> before reading, `stack[-1]` is `i` itself and every element becomes its own previous-smaller
> (spans all become 1 and the answer collapses to `sum(arr)`). If you read before popping, you
> get whatever stale index happened to be on top.

> **Guard `stack[-1]` with a non-emptiness check in the same condition.** `while stack and
> arr[stack[-1]] >= arr[i]` — the `stack and` must come first. On a strictly increasing array
> the stack is never empty and you will not notice; on a strictly decreasing array it empties
> every iteration and you get an `IndexError`.

> **The right pass runs backwards.** `range(n - 1, -1, -1)`. Writing `range(n)` here silently
> computes something that is not "next smaller" at all, and on many small inputs it still
> produces a plausible-looking number.

> **Never take the modulus of the span counts.** `left_choices` and `right_choices` are
> cardinalities used in a product; reducing them mod `10^9 + 7` is meaningless (harmless at
> these sizes, since they are below the modulus, but it signals you do not know why the modulus
> is there). Reduce the accumulated total, once, at the end.

> **Reset the stack between passes.** Reusing the same list without clearing it leaks the first
> pass's leftovers into the second, and on many inputs the leftovers are "almost right", so the
> bug survives small tests.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
arr = [3, 1, 2, 4]
Expected: 17
The official example, small enough to enumerate by hand. Catches a reversed pass direction,
an off-by-one in the span arithmetic, and a stack that reads before it pops.
```

```text
arr = [2, 2]
Expected: 6
THE test for this problem. Both-sides-strict returns 8, both-sides-non-strict returns 4, and
the correct asymmetric rule returns 6. Three characters of source code separate the three
answers, and no other test in this list distinguishes them.
```

```text
arr = [5, 5, 5, 5]
Expected: 50
All values equal, so index i must own exactly i+1 subarrays: 1+2+3+4 = 10 subarrays, times 5.
Scales up the tie-break error so it is unmistakable (strict/strict gives 100).
```

```text
arr = [1, 2, 3, 4, 5, 6, 7, 8]  and  arr = [8, 7, 6, 5, 4, 3, 2, 1]
Expected: 120 and 120
The two monotone shapes. Increasing means the left pass never pops and the stack reaches
length n; decreasing means the right pass never pops. Between them they catch a missing
`stack and` guard and a stack accidentally shared between the passes.
```

```text
arr = [30000] * 3000
Expected: (30000 * 3000 * 3001 // 2) % (10**9 + 7) = 135045000000 % (10**9+7)
Catches a forgotten modulus - the raw total is about 1.35e11, two orders of magnitude past
the modulus, so an unreduced answer is obviously wrong rather than subtly wrong.
```

```text
arr = [11, 81, 94, 43, 3]
Expected: 444
The second official example. No duplicates, no monotonicity, minimum at the end - a plain
correctness check that the span product is right for an ordinary jagged array.
```

Beyond these, the test that actually earns confidence is **randomised differential testing**:
generate a few thousand arrays of length 1 to 12 with values drawn from `{1, 2, 3}` so that
ties are the common case, and assert the `O(n)` solution agrees with the `O(n²)` brute force on
every one. A tie-break bug shows up within the first handful of cases; without the tiny value
range, random arrays almost never have duplicates and the bug hides.

---

# 18. Common Interview Mistakes

- **Using the same comparison on both sides.** The headline error. `>=` in both passes double
  counts every subarray whose minimum ties; `>` in both passes drops them. Both are one
  character away from correct and both pass every test that has no duplicates.
- **Pushing before reading the stack top**, which makes every element its own previous-smaller
  and turns the answer into `sum(arr)`.
- **Pushing values instead of indices**, then having no way to compute a distance and
  reverse-engineering one from a parallel array — usually incorrectly when values repeat.
- **Forgetting that the right pass runs backwards.**
- **Reusing one stack across both passes without clearing it.**
- **`stack[-1]` without a `stack and` guard**, an `IndexError` on any strictly decreasing prefix.
- **Reducing the span counts modulo `10^9 + 7`.** Meaningless — they are counts, not values in
  a modular ring — and it shows the modulus was applied by reflex.
- **Forgetting the modulus entirely.** Cheap to catch: one test whose raw answer exceeds
  `10^9 + 7`.
- **Trying to make the brute force fast enough** with a deque, a sparse table, or NumPy
  vectorisation. All of those still touch `Θ(n²)` subarrays; the problem is the number of terms,
  not the cost per term. Say that out loud rather than optimising the constant.
- **Sorting the array.** Sorting is the reflex for "minimum" problems and it is fatal here:
  the answer depends entirely on adjacency, which sorting destroys.
- **Claiming the `while` loop makes the pass `O(n²)`.** It does not, and being able to give the
  amortised argument — each index pushed once, popped at most once — is part of what the
  problem is testing.

---

# 19. Pattern Recognition

## Main Pattern

**Contribution counting over a monotonic stack.** Rewrite a sum over `Θ(n²)` sub-objects as a
sum over `n` elements weighted by "how many sub-objects does this element decide", and compute
those weights from nearest-smaller (or nearest-greater) boundaries found by a monotonic stack.

## What clues should make me think of it?

- **The answer aggregates over all subarrays / all pairs, and `n` is far too large to enumerate
  them.** The mismatch between "quadratically many terms" and "linear-ish time budget" is the
  primary tell.
- **Each sub-object's value is decided by a single element of it** — its minimum, its maximum,
  its leftmost, its unique element. That is what makes the regrouping possible; if the value
  depended on all elements (a sum, say) you would use prefix sums instead.
- **The phrase "nearest smaller/greater element" appears once you unfold the definition.**
  Monotonic stack, always.
- **The problem mentions or implies duplicates.** Then expect an ownership rule and expect
  strict-versus-non-strict asymmetry to be the graded detail.

## When should I NOT use this pattern?

- When the aggregate over a subarray depends on **more than one element** — sum, product, count
  of distinct values. Prefix sums, sliding windows, or divide and conquer fit those.
- When there are **updates** to the array between queries. A monotonic stack is a one-shot
  offline structure; point updates push you toward a segment tree over spans, or a full rebuild.
- When you need **the subarrays themselves**, not an aggregate. The output would be `Θ(n²)` and
  no reorganisation can beat the output size.
- When the elements have **no total order** to be "smaller" with respect to.

## Related pattern

**Largest Rectangle in Histogram** is the same span computation — nearest smaller on each side —
with a different aggregate on top (`max` of `height * width` instead of a weighted sum), and it
is the problem to study next if this one clicks. **Sum of Subarray Ranges** (LC 2104) is exactly
this problem run twice: sum of maximums minus sum of minimums, with the comparisons flipped in
the second run. Within this repo, **Trapping Rain Water** (problem 4) and **Asteroid Collision**
(problem 45) are the other monotonic-stack members, and **Sliding Window Maximum** (problem 38)
is the deque cousin, where the same "pop what can never win again" idea is applied to a moving
window rather than to fixed spans.

---

# 20. Interview Follow-Ups

**"Now do the sum of subarray *maximums*."**
Flip every comparison: `prev_greater` with a strict rule on one side, `next_greater_or_equal` on
the other. Structurally identical; the tie-break derivation is the same sentence with "largest"
in place of "smallest".

**"Sum of subarray ranges — `max - min` summed over all subarrays."**
Run this algorithm twice and subtract: `sumSubarrayMaxes(arr) - sumSubarrayMins(arr)`. That is
LC 2104, and the fact that it decomposes so cleanly is a good argument for having written the
min version as a reusable shape rather than an inlined blob.

**"What if the values can be zero or negative?"**
Nothing changes. Every step of the derivation compares elements to each other; none of it uses
positivity or magnitude. Worth saying explicitly, because it demonstrates you know *why* the
algorithm works rather than that it passed.

**"Can you do it in one pass instead of three?"**
Yes. Process left to right with a single stack; when index `i` pops index `j`, the popper is
`j`'s next-smaller-or-equal and the new stack top is `j`'s previous-smaller, so `j`'s full
contribution is known at that instant and can be added immediately. Append a sentinel of value
`-infinity` (or `0`, since values are `>= 1`) at the end to force every remaining index to pop.
Same `O(n)` time, one array less, and considerably harder to get right under pressure — which
is why it is a follow-up and not the first answer.

**"Do it as a dynamic program instead."**
See section 21: `dp[i]` = sum of minimums over all subarrays ending at `i`, with the same stack
supplying the recurrence.

**"What if `arr` gets point updates between queries?"**
The stack is inherently offline. You would move to a segment tree storing, per node, enough
information to merge partial answers (typically the answer for the segment plus the
"contribution profile" along each edge), or accept `O(n)` per update by rebuilding. This is a
genuinely harder problem and it is fine to say so.

**"What if `n` were `10^9` and the array were generated by a formula?"**
Then you cannot even store `arr`, and you would need structure in the generator — for instance,
if the array is piecewise monotone with few pieces, the stack only ever holds the piece
boundaries. Worth naming as the point where this technique stops applying.

---

# 21. Alternative Optimal Approach

**One stack, one DP array: `dp[i]` = the sum of minimums over all subarrays that end at `i`.**

The recurrence comes from the same nearest-smaller idea, viewed one column at a time. Let
`j = prev_less[i]` be the nearest index to the left with a strictly smaller value.

- Every subarray ending at `i` that *starts after* `j` has all of its elements `>= arr[i]`, so
  its minimum is `arr[i]`. There are `i - j` such subarrays, contributing `arr[i] * (i - j)`.
- Every subarray ending at `i` that *starts at or before* `j` contains `arr[j] < arr[i]`, so
  `arr[i]` is irrelevant to its minimum — its minimum is the same as that of the corresponding
  subarray ending at `j`. Those contribute exactly `dp[j]`, unchanged.
- If no such `j` exists, all `i + 1` subarrays ending at `i` have minimum `arr[i]`.

So `dp[i] = dp[j] + arr[i] * (i - j)`, or `arr[i] * (i + 1)` when the stack is empty, and the
answer is `sum(dp)`.

```python
from typing import List


class Solution:
    def sumSubarrayMins(self, arr: List[int]) -> int:
        MOD = 10 ** 9 + 7
        n = len(arr)

        # dp[i] = sum of min(subarray) over all subarrays that END at index i.
        dp = [0] * n
        stack = []          # indices, values strictly increasing bottom to top
        total = 0

        for i, value in enumerate(arr):
            while stack and arr[stack[-1]] >= value:
                stack.pop()

            if stack:
                previous = stack[-1]
                # Subarrays ending at i that start after `previous` all have
                # minimum `value`; the rest reuse dp[previous] unchanged.
                dp[i] = dp[previous] + value * (i - previous)
            else:
                dp[i] = value * (i + 1)

            stack.append(i)
            total += dp[i]

        return total % MOD
```

- Time: **O(n)** — one pass, same amortised push-once/pop-once argument.
- Space: **O(n)** — one `dp` array and one stack, versus two span arrays and one stack.

**Which to prefer, and why.** The DP is shorter, single-pass, and touches memory once. But it
hides the tie-break: notice that the *only* place duplicates are handled is the `>=` in the pop
condition, and there is no second comparison to compare it against. If an interviewer asks "why
`>=` and not `>`?", the contribution version lets you point at two adjacent lines and explain
the asymmetry; the DP version requires you to reconstruct the argument from scratch. For
learning and for explaining, the two-pass contribution version wins. For writing quickly once
you understand it, the DP wins. Both are in the verification script and agree on every one of
the several thousand randomised duplicate-heavy cases.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Contribution counting — regroup a sum over `Θ(n²)` subarrays into `n` weighted
terms, with the weights coming from nearest-smaller spans found by a monotonic stack
**Brute Force:** Fix the start, extend the end, carry a running minimum, add it each step
**Brute Time:** O(n²) — exactly one iteration per subarray, `4.5 * 10^8` at `n = 3 * 10^4`
**Bottleneck:** The same value is added once per subarray it wins, which can be `Θ(n²)` times;
repeated addition of one number is a multiplication waiting to happen
**Key Insight:** A subarray containing `i` has minimum `arr[i]` iff it reaches no smaller
element on either side, so the endpoints vary independently and the count is a product of two
spans; duplicates are resolved by declaring the **rightmost** attainer the owner, which forces
**strictly smaller on the left, smaller-or-equal on the right**
**Optimal Algorithm:** Monotonic-stack pass for `prev_less` (pop while `>=`), backwards pass for
`next_less_or_equal` (pop while `>`), then
`Σ arr[i] * (i - prev_less[i]) * (next_less_or_equal[i] - i)`, one `% (10^9+7)` at the end
**Optimal Time:** O(n) — three linear passes; each index is pushed once and popped at most once
**Optimal Space:** O(n) — two span arrays plus a stack that really does reach length `n` on a
monotone input
**Invariant:** The stack holds indices with strictly increasing values — exactly those not yet
shadowed by a later smaller-or-equal element — so its top below `arr[i]` is the nearest one
**Main Edge Case:** `[2, 2]` → 6 (strict/strict gives 8, non-strict/non-strict gives 4)
**Main Coding Trap:** The two pop conditions differ by one character (`>=` left, `>` right);
also pop → read → push, in that order, and never reduce the span counts modulo anything

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no Python files,
no notebooks. A search by problem title, by LeetCode slug (`sum-of-subarray-minimums`), by
normalised filename and by folder name found no implementation to compare against.

If code turns up here later, check it in this order: (a) run it on `[2, 2]` and `[5, 5, 5, 5]` —
those two inputs alone separate the correct asymmetric tie-break from both symmetric mistakes,
and no duplicate-free test can; (b) confirm the two pop conditions really are `>=` on the
forward pass and `>` on the backward pass, and that the backward pass iterates in reverse;
(c) confirm the stack stores indices and is re-initialised between passes; (d) confirm the
modulus is applied to the accumulated total and not to the span counts; and (e) run a randomised
differential test against the `O(n²)` brute force with values drawn from `{1, 2, 3}`, which is
the only cheap way to be confident about the duplicate handling.
