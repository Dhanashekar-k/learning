# Longest Valid Parentheses

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/longest-valid-parentheses
**Topics:** String, Dynamic Programming, Stack
**Main Pattern:** Stack of **indices** with a sentinel base marking the last unmatched position
**CSV Position:** 169
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given a string `s` made only of `'('` and `')'`, return the **length** of the longest
**contiguous** substring that is well-formed.

"Well-formed" is the usual definition, and it is worth writing down as two conditions on the
running balance (`+1` for `'('`, `-1` for `')'`):

1. the balance never drops below zero anywhere inside the substring, and
2. the balance is exactly zero at the end.

Details that matter:

- **Substring, not subsequence.** `")()())"` contains `"()()"` at indices 1–4 and that is the
  answer, 4. It also contains the *subsequence* `"()()()"` of length 6 — a completely different
  and much easier problem.
- The answer is always **even**, and `0` is a legal answer (`"("`, `")("`, `""`).
- The empty string is a valid input: `0 <= s.length <= 3 * 10^4`.
- `s[i]` is only `'('` or `')'` — no other bracket types, no other characters.

What makes this genuinely HARD rather than medium is one thing: **valid substrings merge**.
`"()"` followed immediately by `"(())"` is not two answers of length 2 and 4 — it is one answer
of length 6. So it is not enough to find matched pairs, or even to find maximal balanced
blocks in isolation. At every closing bracket you must know **how far back the unbroken run of
matched characters extends**, and that reach can jump backwards past many previously completed
pairs. Getting that "reach" cheaply is the whole problem.

---

# 2. What Should I Say First in an Interview?

1. Restate it, stressing **contiguous**.
2. Say the answer is even and can be 0, and that the empty string is allowed — three small
   facts that show you read the constraints.
3. Give the merging example immediately. It is the thing that separates people who have
   understood the problem from people who have not.
4. Name the O(n²) baseline, then say what you want.

Something you could actually say:

> "I need the longest *contiguous* stretch that's well-formed. `'(()'` gives 2 because only
> the inner `'()'` works; `')()())'` gives 4 from indices 1 to 4.
>
> The thing I want to flag early is that valid pieces glue together. If I have `'()'` and then
> `'(())'` right after it, that's a single valid substring of length 6, not a 2 and a 4. So any
> approach that just counts matched pairs, or finds balanced blocks independently, is going to
> under-report. On `'()(()'` there are two matched pairs, so 'count pairs times two' would say
> 4, but the real answer is 2 because those pairs aren't adjacent.
>
> Brute force is: for every start, walk right tracking balance, stop if it goes negative,
> record the length whenever it hits zero. That's O(n²), and with n up to 30,000 that's around
> 4.5×10⁸ steps in Python — far too slow. So I need a single pass, which means at each closing
> bracket I need to know instantly where the current unbroken matched run begins. A stack of
> **indices** gives me exactly that."

---

# 3. Clarifying Questions

Genuinely open here:

- **Length only, or the substring itself / its start index?** The statement says length.
  Asking flags that you know tracking the start is a one-line addition.
- **Is O(1) extra space required, or is O(n) acceptable?** This is the most useful question in
  the problem, because it selects the algorithm: the stack solution is O(n) space, and there is
  a genuinely different O(1)-space solution (section 21). Interviewers often ask for the O(1)
  one as a follow-up, so knowing both is the difference between "solved" and "solved well".
- **If several longest valid substrings exist, does it matter which one?** Only relevant if
  returning the substring; worth confirming rather than assuming leftmost.
- **Should I mutate or copy `s`?** Irrelevant to my solutions, but a one-second check.

Do **not** ask whether other bracket types appear (`s[i]` is stated to be `'('` or `')'`),
whether the string can be empty (the constraint says it can), or whether the answer can be 0.

**Which constraints decide the algorithm.** `n <= 3 * 10^4` is the deciding number. The
O(n²) brute force does about `n²/2 ≈ 4.5 × 10^8` iterations on the worst input, which in
Python is minutes, not seconds — so the constraint genuinely rules it out, unlike in many
easier problems where the naive solution sneaks through. That forces O(n) or O(n log n), and
since the input is a flat string with no ordering to exploit, O(n) single-pass is the target.
The alphabet being exactly two characters is also load-bearing: it means the "state" of the
scan is a single integer (the balance), which is what makes the O(1)-space variant possible at
all — with multiple bracket types it would not be.

---

# 4. What Should I Notice?

### "valid (well-formed) parentheses"

Matching brackets is the canonical stack problem. But notice *which* stack problem: the classic
one (*Valid Parentheses*, note 32 in this list — LeetCode 20) answers a **yes/no** question
about the whole string, and for that a stack of characters — or even just an integer counter —
suffices. Here we need **lengths of sub-ranges**, and that changes the data the stack carries.

### We need lengths, so the stack must hold **indices**

This is the single most important observation in the problem, and it is worth deriving rather
than remembering. A length is a difference of two positions. If the stack holds characters, you
can tell *that* a pair matched but not *where* the enclosing run started, so you cannot compute
any length. Push the **index** of every `'('`, and the moment a `')'` matches, the position you
need is sitting right there under it.

Whenever a problem upgrades from "is it valid?" to "how long / how many / where", the reflex is:
**store positions in the stack, not values.** The same upgrade turns a "is this histogram
increasing" scan into *Largest Rectangle in Histogram*, and a "is water trapped" check into
*Trapping Rain Water* (problem 4).

### "Substring" plus the merging property

Because valid pieces concatenate into valid pieces, the answer is *not* built up locally from
individual pairs. It is determined by where the **breaks** are — the characters that can never
be part of any valid substring that spans them. Reframed:

> The string is cut into blocks by its **unmatched** characters. Every block strictly between
> two consecutive unmatched characters is entirely matched, hence valid. The answer is the
> length of the largest such block.

That reframing converts "find the longest valid substring" into "find the largest gap between
consecutive barriers", which is a much easier thing to compute in one pass.

### Only two characters, so the running balance is the whole state

A single integer captures everything about a prefix that matters for validity. That is the
seed of the O(1)-space two-pass solution: instead of remembering *which* positions are
unmatched, just count opens and closes and detect the moments they coincide.

### `n` up to 3 × 10⁴

Rules out O(n²) outright (see section 3). Also rules out any solution that recursively descends
one level per nesting depth without care — a string of 15,000 nested `'('` would blow Python's
default recursion limit of 1000. Whatever we write must be iterative.

---

# 5. Brute-Force Approach

## Intuition

A valid substring is one whose running balance never goes negative and finishes at zero. So fix
a start, walk rightwards maintaining that balance, and record the length every time it returns
to zero. As soon as the balance goes negative we can stop: there is an unmatched `')'` at that
position, and extending further right can never repair it, because nothing to the right can
supply an opening bracket that comes *before* it.

## Algorithm

1. Set `best = 0`.
2. For each `start` in `0 .. n-1`:
   1. Set `balance = 0`.
   2. For each `end` from `start` to `n-1`:
      1. `balance += 1` if `s[end] == '('` else `balance -= 1`.
      2. If `balance < 0`, `break`.
      3. If `balance == 0`, update `best` with `end - start + 1`.
3. Return `best`.

## Python Code

```python
class Solution:
    def longestValidParentheses(self, s: str) -> int:
        n = len(s)
        best = 0

        for start in range(n):
            balance = 0
            for end in range(start, n):
                balance += 1 if s[end] == '(' else -1
                if balance < 0:
                    break  # every longer substring from `start` still has this deficit
                if balance == 0:
                    best = max(best, end - start + 1)

        return best
```

## Time Complexity

The outer loop runs `n` times. The inner loop runs until the balance goes negative — but on a
string with no closing brackets at all, such as `"((((((...("`, the balance only ever increases,
so it never breaks and runs the full `n - start` iterations. Summing gives
`n + (n-1) + ... + 1 = n(n+1)/2`, i.e. **O(n²)**. Each inner step is one character compare, one
addition, and two comparisons — all O(1).

At `n = 3 × 10^4` that is about `4.5 × 10^8` inner iterations. Python manages on the order of
`10^7`–`10^8` simple loop steps per second, so this is tens of seconds at best. Comfortably
TLE.

## Space Complexity

**O(1)**. Three integers, no auxiliary structure.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is precise and easy to name: **the running balance for every start is
recomputed from scratch, over ranges that overlap almost entirely.**

Write `P[0] = 0` and `P[i+1] = P[i] + (+1 if s[i] == '(' else -1)`. Then the balance of
`s[start..end]` is just `P[end+1] - P[start]`. The brute force computes that difference by
re-walking every character from `start` to `end`, for every `start` — so the value `P[j]` gets
recomputed roughly `j` times.

Concretely on `"(((((("`: the pass from `start = 0` walks all `n` characters and finds nothing.
The pass from `start = 1` walks `n - 1` of the same characters and finds nothing. And so on —
`n(n+1)/2` character reads producing the answer `0`.

There is a second, subtler waste: the brute force re-discovers the same **matching** over and
over. The pairing of brackets in a string is fixed — `s[3]` matches `s[8]` or it does not,
independent of where any scan started — yet nothing about that structure is remembered between
passes.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinct things, and separating them points at two different (both correct) solutions:

1. **Recomputing running balances.** The prefix-sum reframing above says every balance query is
   `P[end+1] - P[start]`, so the raw arithmetic is redundant.
2. **Re-deriving which brackets match which.** The matching is a fixed property of the string.
   Compute it once and every valid substring is implied by it.

Attack (1) and you get the counter-based two-pass scan of section 21. Attack (2) and you get
the stack solution, which is the one to present first because it makes the *structure* of the
answer explicit rather than detecting it as a coincidence of two counters colliding.

## What information do I wish I had?

Take the prefix-sum view: `s[l..r]` is valid **iff** `P[r+1] == P[l]` **and** `P[k] >= P[l]` for
every `k` in `[l, r+1]`. Geometrically, plot `P` as a path that steps up on `'('` and down on
`')'`: a valid substring is a stretch of the path that **returns to its starting height without
ever dipping below it**. We want the longest such stretch.

So, standing at position `i`:

> "I wish I knew, in O(1), the **leftmost** position `l` such that the path from `l` to `i+1`
> never dips below `P[l]` and comes back to it."

Equivalently, and this is the version that turns into code:

> "I wish I knew the index of the **most recent character that is unmatched**, because
> everything after it is fully matched."

## What data structure or technique provides that?

Let me establish the structure first, because the code is trivial once it is clear.

Run the standard greedy matching: scan left to right, keep a stack of unmatched `'('` positions,
and on each `')'` pop the top (that pair is matched) or, if the stack is empty, mark this `')'`
as **unmatched**. Anything left on the stack at the end is an unmatched `'('`.

**Fact A — no unmatched character lies strictly inside a matched pair.**
If `')'` at position `b` popped `'('` at position `a`, then everything pushed after `a` was
popped before `b` was processed, so `s[a+1..b-1]` is entirely matched. ∎

**Fact B — the unmatched characters, read left to right, form `)))...(((` — every unmatched
`')'` precedes every unmatched `'('`.**
An unmatched `')'` at position `q` means the stack was empty when we reached `q`, so every `'('`
before `q` had already been matched. Hence no unmatched `'('` can sit to the left of any
unmatched `')'`. ∎

**Fact C — the answer is the largest gap between consecutive unmatched positions.**
By Fact A, the unmatched positions cut the string into blocks, and each block consists only of
matched characters whose partners are also inside that block (a partner outside would require
the pair to straddle an unmatched position, contradicting Fact A). A contiguous run of complete,
non-crossing matched pairs is exactly a well-formed string. Conversely, any valid substring
contains no unmatched characters — a `')'` in it matching leftwards outside would force the
local balance negative, and a `'('` in it left unmatched would force the local total above zero
— so every valid substring fits inside one block. Hence the longest valid substring **is** the
longest block. ∎

So the whole problem reduces to: **track the position of the most recent unmatched character,
and at each successful match compute the distance back to it.** A stack of indices does exactly
this, because the stack *is* the set of currently-unmatched `'('` positions — and the one thing
it is missing, the most recent unmatched `')'`, we store at the bottom as a **base**.

Why the bottom of the stack can safely hold a `')'` index: by Fact B, once an unmatched `')'`
appears, everything relevant is to its right; no earlier position can ever participate in a
valid substring that reaches past it. So we only ever need the *latest* one, and it lives at the
bottom, below all the unmatched `'('` above it.

Why we initialise the stack to `[-1]` rather than empty: `-1` is a **virtual barrier just before
the string**, standing for "no unmatched `')'` has been seen yet". With it, the formula
`i - stack[-1]` is correct uniformly, including for a valid substring that starts at index 0.
Without it, the first match would have to be special-cased, and the stack could go empty in the
middle of a computation.

## What complexity does that remove?

The outer loop over starts vanishes. Every index is pushed at most once and popped at most once,
so total stack traffic is at most `2n`, and the scan itself is `n` steps: **O(n²) → O(n)**.

We pay **O(1) → O(n)** space for the stack (worst case `"((((...("`, where nothing is ever
popped). That trade is not forced — the two-pass counter scan in section 21 gets O(n) time with
O(1) space — but the stack version is the one that makes the structure visible, and the
structure is what an interviewer is probing.

---

# 7. Optimal Approach

## Core Idea

Scan left to right with a stack of indices whose bottom is always a **base**: the index of the
most recent character that cannot belong to any valid substring extending to the right.

- On `'('`: push its index (a new candidate for "unmatched open").
- On `')'`: pop. If the stack is now **empty**, this `')'` had nothing to match, so it becomes
  the new base — push its index. Otherwise the pop consumed a real `'('`, and the new top is the
  nearest barrier to the left, so the valid run ending here has length `i - stack[-1]`.

## Why This Works

By Fact C, the answer is the largest block between consecutive unmatched positions. Every block
ends either at the character just before an unmatched position, or at the end of the string —
and in both cases the block's last character is a `')'` that matched. So it suffices to measure,
at every successfully matched `')'`, the distance back to the most recent barrier. The stack
keeps that barrier permanently at `stack[-1]` after the pop.

## Invariant

**After processing `s[0..i]`, the stack contains, bottom to top:**

```
[ b , p₁ , p₂ , ... , p_m ]
```

**where `b` is the index of the most recent unmatched `')'` in `s[0..i]` (or `-1` if there is
none), and `p₁ < p₂ < ... < p_m` are the indices of all currently unmatched `'('` in `s[0..i]`,
all of them greater than `b`.**

Three consequences, and the third is the one the algorithm actually uses:

1. **The stack is never empty.** The base is only ever removed by a pop that is immediately
   followed by pushing a new base.
2. **`stack[-1]` is the index of the most recent unmatched character in `s[0..i]`** — it is `p_m`
   when some `'('` is unmatched, and `b` otherwise. (By Fact B, an unmatched `')'` can never
   appear after an unmatched `'('`, so this really is the latest of the two kinds.)
3. **`s[stack[-1] + 1 .. i]` is exactly the maximal valid substring ending at `i`,** whenever
   `s[i]` is a `')'` that matched. Everything after the last unmatched position is matched
   (Fact A + Fact C), so that range is valid; and it cannot be extended left, because
   `s[stack[-1]]` is unmatched by definition.

*Why the invariant is preserved.* On `'('` we push `i`, which is now an unmatched `'('` greater
than everything below — correct. On `')'` we pop: if the popped entry was some `p_m`, that `'('`
has just been matched and correctly leaves the set of unmatched opens, and `b` is untouched. If
instead the stack held only the base (`m = 0`), the pop removes `b` and the stack is empty —
which is precisely the signal that this `')'` is unmatched; pushing `i` installs it as the new,
more recent base, and the set of unmatched opens is still empty. Both branches restore the
shape. ∎

---

# 8. Step-by-Step Optimal Algorithm

1. Create `stack = [-1]`. The `-1` is a virtual barrier immediately before the string.
2. Set `best = 0`.
3. For each index `i` with character `ch = s[i]`:
   1. If `ch == '('`: push `i` onto the stack. Nothing else — an open bracket can never
      complete a valid substring, so `best` is not touched.
   2. Otherwise (`ch == ')'`):
      1. **Pop** unconditionally.
      2. If the stack is now empty, this `')'` matched nothing: push `i` as the new base. Do
         **not** update `best`.
      3. Otherwise a real `'('` was consumed. The nearest barrier to the left is now
         `stack[-1]`, so update `best = max(best, i - stack[-1])`.
4. Return `best`.

The unconditional pop in 3.2.1 is what makes the code short: rather than testing "is there
something to match?" before acting, we act and let an emptied stack *be* the answer to that
question. That is also why the base must be present from the start — without it, step 3.2.1
would fail on a leading `')'`.

---

# 9. Optimal Python Solution

```python
class Solution:
    def longestValidParentheses(self, s: str) -> int:
        # The stack holds indices. Its bottom is the "base": the index of the most
        # recent character that can never sit inside a valid substring ending later.
        stack = [-1]
        best = 0

        for i, ch in enumerate(s):
            if ch == '(':
                stack.append(i)
            else:
                stack.pop()
                if not stack:
                    # This ')' had nothing to match, so it becomes the new base.
                    stack.append(i)
                else:
                    best = max(best, i - stack[-1])

        return best
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).**

The loop body runs exactly `n` times. Inside it, every operation is O(1): a character
comparison, at most one `append`, at most one `pop`, one emptiness test, one subtraction, one
`max`. Python's list `append` is amortised O(1) (occasional reallocation is amortised over the
appends that caused it) and `pop()` from the end is worst-case O(1).

Counting stack traffic directly: each index `i` is pushed at most once (either as an open
bracket or as a new base) and popped at most once, so there are at most `n + 1` pushes
(including the initial `-1`) and at most `n` pops. Total work is bounded by `3n`, giving O(n).

## Space Complexity

**O(n).** The worst case is a string of all opening brackets, `"((((...("`, where nothing is
ever popped and the stack grows to `n + 1` entries. There is no recursion, so no call-stack
cost.

This is the honest cost of the approach, and it is worth naming as a trade-off rather than
glossing over: the two-pass counter scan in section 21 achieves the same O(n) time in **O(1)**
space.

---

# 11. Why Is This Optimal?

**In time, yes, with a lower-bound argument.** Any correct algorithm must read every character:
if it skipped `s[k]`, an adversary could flip that one character and change the answer without
the algorithm noticing. `"(())"` has answer 4 and `"(()("` has answer 2, and they differ in
exactly one position — index 3. So Ω(n) reads are necessary, and this algorithm is O(n).
Optimal up to constant factors.

**In space, no — and I should say so.** O(n) is not required. The two-pass counter scan
(section 21) runs in O(n) time with O(1) auxiliary space, which is strictly better on the space
axis and equal on time. So the correct claim is: *this is the standard interview-optimal
solution, chosen because it makes the matching structure explicit and generalises to multiple
bracket types; the two-pass version is the one to reach for if O(1) space is demanded.*

Naming that trade honestly is better than claiming the stack version is optimal on both axes,
because "can you do it in O(1) space?" is the single most likely follow-up on this problem.

---

# 12. Correctness Reasoning

**Every reported length is the length of a genuinely valid substring.** `best` is only updated
at step 3.2.3, i.e. when a `')'` at index `i` popped a real `'('` and the stack is non-empty
afterwards. By consequence (3) of the invariant, `s[stack[-1] + 1 .. i]` consists entirely of
matched characters whose partners lie inside it, so it is well-formed, and its length is
`i - stack[-1]`.

**No valid substring is missed.** Let `s[l..r]` be a longest valid substring. Its last character
is a `')'` (a valid string cannot end with `'('`), and that `')'` is matched — every character
of a valid substring is matched to a partner inside it, since a `')'` reaching left of `l` would
drive the local balance negative and a `'('` left unmatched would leave the local total above
zero. So iteration `i = r` takes the `else` branch at 3.2.3. At that moment `stack[-1]` is the
most recent unmatched position `u`, and since `s[l..r]` contains no unmatched positions, `u < l`.
Therefore the recorded value `r - u >= r - l + 1`, so `best` ends at least as large as the true
answer — and since every recorded value is itself the length of a valid substring, it cannot
exceed it. The two bounds pin `best` to the answer exactly.

**The stack is non-empty whenever `stack[-1]` is read.** The only read is in the `else` of the
emptiness test, so it is guarded. And the `pop()` at 3.2.1 never fails, because the invariant
guarantees at least the base is present at the top of every iteration.

**The base always holds a legitimate barrier.** Initially `-1`, a position before the string,
which correctly represents "no unmatched `')'` yet". It is replaced only when a `')'` empties the
stack — which happens exactly when that `')'` has no `'('` available to match, i.e. it is
genuinely unmatched.

**Termination.** A single bounded `for` loop over `n` characters with no back-jumps.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Empty string | `""` | Indexing `s[0]`, or `dp` array of size 0 mishandled | The loop body never runs, `best = 0` is returned |
| Single character | `"("` or `")"` | Popping an empty stack | `"("` pushes and never matches → 0. `")"` pops the base, stack empties, index 0 becomes the new base → 0 |
| Right characters, wrong order | `")("` | Any solution that just counts brackets: one of each looks balanced | The `')'` pops the base and re-bases at 0; the `'('` is never matched → 0 |
| No closing brackets at all | `"(((("` | Reporting the count of opens, or crashing on a stack left non-empty | Nothing is ever popped into the `else` branch, so `best` is never updated → 0 |
| Two blocks that must **merge** | `"()(())"` | Reporting 2 or 4 (treating the blocks separately) | The base stays at `-1` throughout, so at `i = 5` the length is `5 - (-1) = 6` |
| Valid pairs that must **not** merge | `"()(()"` | Counting matched pairs and doubling gives 4 | The unmatched `'('` at index 2 becomes the stack top and blocks the join → 2 |
| Answer at the very start, junk after | `"()(()))))"` | Resetting `best` on a later violation | `best` is only ever raised by `max`, never reset → 6 |
| Answer at the very end | `")))(())"` | A base that is never advanced past the leading junk | Each unmatched `')'` re-bases the stack, so the final block measures from index 2 → 4 |
| Unmatched `'('` in the middle | `"(()()"` | A single left-to-right counter pass returns 0 here | The stack version has no directional blind spot; index 0 sits under the matches → 4 |
| Maximum-depth nesting | `"(" * 15000 + ")" * 15000` | A recursive implementation blows Python's 1000-frame recursion limit | Fully iterative; the stack is a list, so depth 15,000 is fine → 30000 |

---

# 14. Dry Run the Optimal Solution

`s = ")()())"` — the official example 2, chosen because it exercises re-basing at both ends.

Start: `stack = [-1]`, `best = 0`.

| i | ch | stack before | action | stack after | best |
| - | -- | ------------ | ------ | ----------- | ---: |
| 0 | `)` | `[-1]` | pop → empty, so this `)` is unmatched: push 0 as the new base | `[0]` | 0 |
| 1 | `(` | `[0]` | push 1 | `[0, 1]` | 0 |
| 2 | `)` | `[0, 1]` | pop 1 (matched); top is 0 → length `2 - 0 = 2` | `[0]` | **2** |
| 3 | `(` | `[0]` | push 3 | `[0, 3]` | 2 |
| 4 | `)` | `[0, 3]` | pop 3 (matched); top is 0 → length `4 - 0 = 4` | `[0]` | **4** |
| 5 | `)` | `[0]` | pop → empty, so this `)` is unmatched: push 5 as the new base | `[5]` | 4 |

Result: **4**, the substring `s[1..4] = "()()"`.

Row 4 is where the merging is handled, and it happens without any special logic: the base at 0
never moved during the two matches, so measuring back to it automatically spans *both* pairs.
Nothing in the code knows that `"()"` and `"()"` were joined — the distance-to-barrier formula
just produces 4.

Row 5 is the re-base. Once that `')'` proves unmatched, index 5 becomes the barrier and any
future valid substring is measured from there — correctly, since nothing to the left of 5 can
ever join a run that crosses it.

---

# 15. How I Would Explain This While Coding

> "The insight I want to build the code around is that the string is cut into blocks by its
> *unmatched* characters, and each block between two unmatched characters is fully matched,
> so it's valid. That means the answer is the biggest gap between consecutive unmatched
> positions — I never have to check validity directly, I just have to track where the last
> unmatched character was.
>
> So: a stack of indices. Every `'('` pushes its index, because it's unmatched for now. Every
> `')'` pops, because it consumes the nearest unmatched `'('`. If the pop leaves the stack
> empty, that `')'` had nothing to match — it's a barrier — so I push *its* index as the new
> bottom.
>
> That bottom element is the important part. It's always the index of the most recent character
> that can't be inside a valid substring reaching to the right. I seed it with `-1`, a virtual
> barrier just before the string, so that a valid substring starting at index 0 measures
> correctly and so the stack is never empty when I read the top.
>
> Then the length is `i - stack[-1]`, using the top *after* the pop. Not `+1`: `stack[-1]` is
> the barrier position itself, which is not part of the run — the run starts at `stack[-1] + 1`,
> so `i - (stack[-1] + 1) + 1 = i - stack[-1]`.
>
> Merging falls out for free. On `'()(())'` the base stays at `-1` the whole way, so the last
> `')'` at index 5 gives `5 - (-1) = 6`. I never have to notice that two blocks joined.
>
> Each index is pushed once and popped at most once, so it's O(n) time and O(n) space — the
> space being worst case all-opens. If you want O(1) space I'd switch to a two-pass counter
> scan instead."

---

# 16. How I Should Code It in an Interview

1. Write `stack = [-1]` **first**, and say what the `-1` means before writing anything else.
   Every subsequent line depends on it, and explaining it up front prevents you from
   accidentally writing the empty-stack version.
2. `for i, ch in enumerate(s)` — you need both the index (for the arithmetic) and the character.
3. The `'('` branch is one line: `stack.append(i)`. Resist adding a `best` update there.
4. In the `')'` branch, **pop unconditionally first**, then test emptiness.
5. On empty, `stack.append(i)` — the **current** index, not the popped value, not `i + 1`.
6. On non-empty, `best = max(best, i - stack[-1])` — read `stack[-1]` **after** the pop.

Order-of-operations traps that actually bite here:

> **Pop before testing, not after.** If you write `if stack: ... else: ...` and pop inside the
> branches, you will either pop twice or read a stale top. The clean formulation is: pop, then
> ask what the pop revealed.

> **`i - stack[-1]`, not `i - stack[-1] + 1`.** The barrier index is *excluded* from the run.
> The `+1` version returns 3 on `"(()"` — and 3 is odd, which is impossible for a balanced
> string, so this bug is instantly recognisable if you sanity-check parity.

> **Seed with `[-1]`, not `[]`.** With an empty stack, `"()"` pops nothing meaningful, the
> emptiness test fires on the very first `')'`, and index 1 becomes a base instead of scoring 2.
> You would then need a separate "last unmatched index" variable — which is what `-1` already is.

> **Push the `')'` index as the new base, don't just skip it.** Skipping leaves the old base in
> place (or the stack empty), and a later match measures across a barrier it should not cross.

A parity self-check worth internalising: **the answer must always be even.** If your solution
ever returns an odd number, you have an off-by-one in the length formula, not a subtle logic
error. That single observation localises the bug in seconds.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = ")()())"
Expected: 4
Official example 2. Exercises re-basing at index 0 and at index 5, and requires two
adjacent pairs to be measured as one run of 4 rather than two runs of 2.
```

```text
s = "(()"
Expected: 2
Official example 1. The unmatched '(' sits at index 0 and must stop the answer from
reaching back to the start. Catches the off-by-one length formula (returns 3, an
impossible odd answer) and catches a single left-to-right counter pass (returns 0).
```

```text
s = ""
Expected: 0
Empty input is explicitly allowed. Catches s[0] indexing, a dp array of size 0, and any
loop written as range(1, n) without guarding n == 0.
```

```text
s = "()(())"
Expected: 6
The merging case. Catches every approach that finds balanced blocks independently and
reports max(2, 4) = 4 instead of joining them.
```

```text
s = "()(()"
Expected: 2
The anti-merging case: two matched pairs that must NOT be joined. Catches
"count matched pairs and double it", which returns 4 here.
```

```text
s = "((((" and s = "))))"
Expected: 0 and 0
Both degenerate directions. Catches popping an empty stack, and catches reporting the
count of brackets seen.
```

---

# 18. Common Interview Mistakes

- **Counting matched pairs and doubling.** The most common wrong idea, because it is correct on
  `")()())"` (4 — coincidentally right) and on every fully-balanced string. It fails on
  `"()(()"`: two pairs match, so it reports 4, but the pairs are separated by an unmatched
  `'('` and the true answer is 2. If you propose this, the interviewer will hand you exactly
  that string.
- **Initialising the stack empty** and then bolting on special cases for "stack became empty"
  and "valid substring starts at index 0". It can be made to work with a separate
  `last_unmatched = -1` variable, but that variable *is* the sentinel — putting it in the stack
  is strictly simpler.
- **Using `i - stack[-1] + 1`.** Off by one, and detectable instantly because it produces odd
  lengths.
- **Pushing characters instead of indices.** This gives you a perfectly good *validity* checker
  (note 32 in this list) and no way at all to compute a length. If you catch yourself writing
  `stack.append(ch)`, stop and ask what arithmetic you intend to do later.
- **Doing only the left-to-right counter pass** and forgetting the reverse one. It returns 0 on
  `"(()"`, because the balance never returns to zero after the excess `'('`. This is a real bug
  in an otherwise-correct O(1)-space solution, and it is the reason that solution needs two
  passes.
- **Resetting `best` when a violation is found.** `best` accumulates a maximum over the whole
  string; a later unmatched bracket does not invalidate an earlier run. `"()(()))))"` catches
  this.
- **Writing it recursively.** A string of 15,000 nested opens exceeds Python's default
  recursion limit long before it exceeds the time limit.
- **Reaching for a regex** or repeatedly deleting `"()"` from the string until nothing changes.
  The deletion idea is correct in spirit but O(n²) at best, and it destroys the positions you
  need to compute a *contiguous* length.
- **Shipping the O(n²) brute force** because "n is only 30,000". It is not — `n²/2` is
  `4.5 × 10^8`, which is the difference between a submission that passes and one that does not.

---

# 19. Pattern Recognition

## Main Pattern

**Stack of indices with a sentinel base** — the stack holds *unresolved positions*, and the
element beneath the current top is the left boundary of the resolved region.

## What clues should make me think of it?

- The problem is about **matching / nesting** structure (brackets, tags, pairs), so a stack is
  already indicated.
- The question asks for a **length, span, count, or area** rather than a yes/no — that is the
  upgrade from "stack of values" to "stack of indices". If you cannot answer "what will I
  subtract from what?", you have pushed the wrong thing.
- The answer can **merge across previously-completed regions**, so local information is
  insufficient and you need a boundary that survives many completed pairs.
- A **sentinel** is indicated whenever "the region starts at the very beginning of the input" is
  a legal case that would otherwise need special handling. Seeding with `-1` (or `0`, or `-inf`,
  depending on the arithmetic) removes a whole branch.

## When should I NOT use this pattern?

- **When only validity is needed.** *Valid Parentheses* (note 32) with a single bracket type
  needs one integer counter, not a stack. Do not carry structure you will not query.
- **When O(1) space is required.** The stack is inherently O(n) in the worst case. Here the
  two-pass counter scan replaces it; in general, look for a way to detect the same event with a
  running aggregate.
- **When the "pairs" can cross** rather than nest. A stack encodes nesting; if the matching is
  a general bipartite matching (interval scheduling, say), a stack is the wrong model entirely.
- **When you need the count of valid substrings rather than the longest.** The stack still
  helps, but the accumulation changes — you sum contributions per position rather than taking a
  max, and the sentinel arithmetic differs.

## Related pattern

*Valid Parentheses* (note 32 in this list, LeetCode 20 — not to be confused with this
problem's own LeetCode number, 32) is the yes/no ancestor of this problem; the instructive
comparison is exactly what has to change when the question becomes "how long".

*Trapping Rain Water* (problem 4) and *Largest Rectangle in Histogram* use the same
"index-under-the-top is the left boundary" trick — in the histogram problem, popping a bar tells
you its rectangle extends from `stack[-1] + 1` to `i - 1`, which is structurally the same
subtraction as `i - stack[-1]` here, sentinel included. *Asteroid Collision* (problem 45) is the
same stack shape without the index arithmetic, since it only needs survivors, not spans.

---

# 20. Interview Follow-Ups

**"Can you do it in O(1) space?"**
Yes — the two-pass counter scan in section 21. This is the most likely follow-up, so have it
ready, along with the reason two passes are needed: a single left-to-right pass misses any
valid substring preceded by an excess `'('` within its segment (`"(()"` → 0).

**"Return the substring, not the length."**
Track `best_end` alongside `best`: whenever `i - stack[-1] > best`, record `best = i - stack[-1]`
and `best_start = stack[-1] + 1`. Return `s[best_start:best_start + best]`.

**"Count how many valid substrings there are (not the longest)."**
Different accumulation on the same scan. When a `')'` at `i` matches a `'('` at `j`, the number
of valid substrings *ending* at `i` is `1 + (number ending at j - 1)`. Keep an array `ending[i]`
and sum it — O(n) time, O(n) space. This is the same recurrence the DP solution uses, read for a
sum instead of a max.

**"What if there are multiple bracket types — `()`, `[]`, `{}`?"**
The stack version generalises cleanly: push `(index, char)` and on a closer, check that the top
is the *matching* opener; if it is not, that closer is a barrier. The two-pass counter version
**does not generalise** — a single integer cannot distinguish `"([)]"` from `"()[]"`. That
asymmetry is a good thing to volunteer, because it is the real reason to prefer the stack as
your primary answer.

**"Longest valid *subsequence* instead of substring?"**
Much easier: greedily match, and the answer is twice the number of matched pairs. A single
counter pass suffices, and the merging problem disappears entirely — which is a nice way to
show you understand that contiguity is what made this hard.

**"What if the string arrives as a stream?"**
The stack solution is already online: it only ever looks at the current character and its own
stack, and `best` is correct after every character. The two-pass version is not, since it needs
to read the string backwards.

---

# 21. Alternative Optimal Approach

Two genuinely different solutions are worth knowing here.

## Alternative 1 — Two-pass counter scan, O(n) time and **O(1) space**

Forget the matching structure and just count. Sweep left to right keeping `opens` and `closes`.
Whenever they are equal, the stretch since the last reset is balanced, so record its length.
Whenever `closes` exceeds `opens`, the stretch is unrepairable — reset both counters to zero.
Then do the same sweep right to left, resetting when `opens` exceeds `closes`.

```python
class Solution:
    def longestValidParentheses(self, s: str) -> int:
        best = 0

        opens = closes = 0
        for ch in s:
            if ch == '(':
                opens += 1
            else:
                closes += 1
            if opens == closes:
                best = max(best, opens + closes)
            elif closes > opens:
                opens = closes = 0

        opens = closes = 0
        for ch in reversed(s):
            if ch == '(':
                opens += 1
            else:
                closes += 1
            if opens == closes:
                best = max(best, opens + closes)
            elif opens > closes:
                opens = closes = 0

        return best
```

**Why two passes are necessary.** The forward pass finds a maximal valid block only if its
segment (the stretch since the last reset) contains no *excess* `'('` before it — otherwise
`opens` never comes back down to meet `closes`. On `"(()"` the forward pass reports 0. The
backward pass has the mirrored blind spot: it misses blocks preceded (from the right) by an
excess `')'`.

**Why two passes are sufficient.** Take the longest valid substring, and let `u` be the
unmatched position just before it and `v` the unmatched position just after it (using the
string's boundaries if none exist). By Fact B in section 6, the unmatched characters read
`)))...(((`, so either `s[u]` is a `')'` or `s[v]` is a `'('` — they cannot be a `'('` followed
later by a `')'`, since that pair would have matched.

- If `s[u]` is `')'` (or `u` is before the string), the forward pass's counters are exactly zero
  entering the block, since a forward reset happens right after every unmatched `')'`. It
  detects the block.
- Otherwise `s[u]` is `'('`, which by Fact B forces every later unmatched character — `s[v]`
  included — to also be `'('`. The backward pass resets right after each unmatched `'('` read
  from the right, so its counters are zero entering the block from that side. It detects the
  block.

At least one pass always fires. ∎

- Time: **O(n)** — two linear sweeps.
- Space: **O(1)** — four integers.

This is the answer to give when asked for constant space. Its weaknesses: the correctness
argument is much less obvious than the stack's, it needs the reverse pass that people forget,
and it does not generalise to multiple bracket types.

## Alternative 2 — Dynamic programming on "longest valid substring ending at `i`"

Define `dp[i]` = length of the longest valid substring that ends exactly at index `i`. It is 0
for every `'('`. For a `')'` at `i` there are two shapes:

- `s[i-1] == '('` — a fresh `"()"` closes here, so `dp[i] = dp[i-2] + 2`, where `dp[i-2]`
  glues on whatever valid run ended just before the pair.
- `s[i-1] == ')'` — a nested close. The run ending at `i-1` has length `dp[i-1]`, so the
  character that would pair with `s[i]` sits at `start = i - dp[i-1] - 1`. If that character is
  `'('`, we get `dp[i] = dp[i-1] + 2 + dp[start-1]`, where the final term again glues on the run
  preceding the newly closed group.

```python
class Solution:
    def longestValidParentheses(self, s: str) -> int:
        n = len(s)
        dp = [0] * n  # dp[i] = length of the longest valid substring ENDING at i
        best = 0

        for i in range(1, n):
            if s[i] == ')':
                if s[i - 1] == '(':
                    dp[i] = (dp[i - 2] if i >= 2 else 0) + 2
                else:
                    start = i - dp[i - 1] - 1  # index just before the run ending at i-1
                    if start >= 0 and s[start] == '(':
                        dp[i] = dp[i - 1] + 2 + (dp[start - 1] if start >= 1 else 0)
                best = max(best, dp[i])

        return best
```

- Time: **O(n)** — one pass, O(1) per index.
- Space: **O(n)** for the `dp` array.

The `dp[i-2]` and `dp[start-1]` terms are exactly the merging that the stack handled implicitly,
made explicit as "glue on the run that ended just before this group". That makes the DP a good
thing to *understand*, but a poor thing to write under pressure: it has four separate index
guards (`i >= 2`, `start >= 0`, `start >= 1`, plus the `range(1, n)` start), and each one is a
chance to be off by one. The stack version has none of them.

**Which to present:** lead with the stack. It is the shortest, has no boundary guards, is online,
and generalises to multiple bracket types. Offer the two-pass scan the moment space is
mentioned, and keep the DP for "can you do it another way".

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Stack of indices with a sentinel base (`-1`)
**Brute Force:** For every start, walk right tracking balance; break on negative, record on zero
**Brute Time:** O(n²) — `n(n+1)/2` steps, ~4.5×10⁸ at `n = 3×10⁴`
**Bottleneck:** Re-walking overlapping suffixes to recompute balances, and re-deriving the same
bracket matching for every start
**Key Insight:** Unmatched characters cut the string into blocks; every block between two
consecutive unmatched positions is fully matched, hence valid — so the answer is the largest gap
between barriers, and the stack top after a pop *is* the nearest barrier
**Optimal Algorithm:** `stack = [-1]`; push index on `'('`; on `')'` pop, then if empty push `i`
as the new base else `best = max(best, i - stack[-1])`
**Optimal Time:** O(n) — each index pushed once, popped at most once
**Optimal Space:** O(n) — worst case all `'('` (the two-pass counter scan gets O(1))
**Invariant:** The stack is `[base, unmatched '(' indices ascending]`, so `stack[-1]` is always
the index of the most recent unmatched character, and everything after it is fully matched
**Main Edge Case:** `"()(()"` → 2, not 4 — matched pairs that are separated must not be joined
**Main Coding Trap:** `i - stack[-1]` with **no** `+1`, reading the top **after** the pop, and
seeding the stack with `[-1]` rather than `[]`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` or
other implementation files, no notebooks. Searching by title, by LeetCode slug
(`longest-valid-parentheses`), by number (32) and by normalised filename found nothing.

If an implementation appears later, the four checks that matter are: (a) is the stack seeded
with `-1` rather than empty; (b) is the length `i - stack[-1]` with no `+1` (verify by feeding
it `"(()"` — an odd result means the off-by-one is present); (c) does an unmatched `')'` push
its own index as a new base rather than being skipped; and (d) does it get 2 on `"()(()"` — the
merging test that separates a real solution from "count the matched pairs and double it".
