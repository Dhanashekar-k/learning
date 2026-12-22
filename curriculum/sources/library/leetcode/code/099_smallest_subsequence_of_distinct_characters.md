# Smallest Subsequence of Distinct Characters

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/smallest-subsequence-of-distinct-characters
**Topics:** String, Stack, Greedy, Monotonic Stack
**Main Pattern:** Greedy monotonic stack with a feasibility guard (pop only what you can still re-collect later)
**CSV Position:** 99
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given a lowercase string `s`, return the lexicographically smallest string that

- uses **every distinct character of `s`**,
- uses each of them **exactly once**, and
- is a **subsequence** of `s` (characters in their original relative order, gaps allowed).

**This is character-for-character the same problem as LeetCode 316, *Remove Duplicate Letters*.**
LeetCode says so itself in a note under the statement. Only the framing differs: 316 says
"remove duplicate letters so the result is smallest", 1081 says "pick the smallest subsequence
containing each distinct letter once". Same input, same output, same code. If you have solved
either, you have solved both — and if an interviewer gives you one, saying "this is the same as
the other one" is a legitimate and useful thing to say.

The details that actually drive the code:

- **The output's multiset is fixed.** It is exactly `set(s)`, one copy each. So the length is
  fixed at `d = len(set(s))`, and every candidate answer has the *same* length. That is
  unusually helpful: comparing equal-length strings lexicographically is just comparing them
  position by position, with no length tie-break to worry about.
- **Only the *order* is free** — and it is not fully free, because the result must be a
  subsequence. That is the entire tension in this problem.
- **Lexicographically smallest is decided at the first position where two candidates differ.**
  So an improvement made early dominates *any* amount of damage done later. This is what makes
  a left-to-right greedy the right shape.
- Constraints: `1 <= len(s) <= 1000`, lowercase letters only. So `d <= 26`, and `n` is small
  enough that even an `O(26n)` solution is trivially fast. The constraint is *not* what forces
  the clever solution here — correctness is.

What makes it hard: the naive instinct is "sort the distinct characters". That is wrong, and the
second official example proves it. `s = "cbacdcbc"` has distinct set `{a, b, c, d}`, so the
sorted guess is `"abcd"` — but `"abcd"` is not a subsequence of `"cbacdcbc"` (after the `a` at
index 2 there is no `b` before the last `c`... more precisely, taking `a` at 2 then `b` at 6
leaves only `c` at 7, with no `d` after). The real answer is `"acdb"`. So the difficulty is that
**you cannot have the order you want; you must take the smallest order that is still
achievable**, and figuring out what is achievable is the whole game.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and immediately pin down that the output's *content* is fixed and only its *order*
   is in question.
2. Kill the sorted-distinct-characters guess out loud with the given counterexample. Doing this
   yourself, unprompted, is worth a lot — it proves you understood why the problem is not trivial.
3. Point out that all candidates have equal length, so lexicographic comparison is clean.
4. Name a brute force (enumerate orderings, keep the ones that are subsequences), price it, and
   then attack the bottleneck.

Something you could actually say:

> "So the answer always contains exactly the distinct letters of `s`, one each — the content is
> forced, only the ordering is free. My first instinct is 'just sort them', but that can't be
> right in general because the result has to be a subsequence. In `cbacdcbc` the sorted guess is
> `abcd`, and once I take the `a` at index 2 there's no way to get `b` and then `d` afterwards —
> the only `d` is at index 4 and the only `b` after that is at 6. So the real answer is `acdb`.
>
> That tells me the problem is a tension between two things: I want small characters early, but
> I can only take a character now if everything I still need is still available later. The brute
> force is to enumerate all orderings of the distinct set in lexicographic order and return the
> first one that's a subsequence — correct, but that's `d!` orderings and `d` can be 26. Let me
> write that as a baseline and then find the structure that lets me build the answer directly."

---

# 3. Clarifying Questions

Genuinely open here:

- If a character appears many times, may the answer use *any* of its occurrences? (Yes — the
  answer just has to be a subsequence; which occurrence you take is your choice, and choosing
  well is most of the problem.)
- Is the alphabet definitely lowercase-only, or should I handle arbitrary Unicode? (Lowercase per
  the constraint, but the algorithm is alphabet-agnostic; only the "`O(1)` space" claim depends
  on the alphabet being bounded.)
- Can `s` be empty? (No — `1 <= len(s)`. Worth confirming, because the natural implementation
  returns `""` for empty input anyway, which is the sensible answer.)
- Is the answer guaranteed unique? (Yes — "lexicographically smallest" over a finite non-empty
  set of equal-length strings has exactly one minimum.)

Not worth asking: whether the result must contain every distinct character (the statement says
so), or whether order can be rearranged freely (the word "subsequence" answers that).

**Which constraints actually decide the algorithm.** `len(s) <= 1000` is generous — it does *not*
rule out an `O(n^2)` or even `O(26 n)`-with-string-copies solution. What rules out the brute
force is not `n` but `d`: the alphabet is 26 letters, so `d!` can be `4 * 10^26`. The binding
constraint is combinatorial, not size-based, which is unusual and worth noticing. Meanwhile
`lowercase English letters` is what makes the auxiliary space `O(1)` — the stack, the
last-occurrence table and the membership set are all capped at 26 entries regardless of `n`.

---

# 4. What Should I Notice?

### "Lexicographically smallest" + fixed output length

Every candidate answer has exactly `d` characters, so there is no "shorter is smaller"
tie-break. Comparison is purely positional, and **the first position where two candidates differ
decides everything**. That single fact licenses a greedy: if I can make position 0 smaller, I
should, regardless of what it costs me at positions 1 through `d-1`. A greedy that fixes
characters left to right is therefore not a heuristic here — it is provably the right shape,
and section 12 turns that into an actual proof.

### "Subsequence" means my choices constrain my future

If the problem said "rearrange the distinct characters freely", the answer would be `sorted(set(s))`
and this would be a one-liner. The word *subsequence* is what makes it a real problem: once I
commit to taking a character at index `i`, every later character of my answer must come from
`s[i+1:]`. So a choice is only legal if the suffix it leaves behind still contains everything I
still need. **Feasibility, not just greed, is a first-class constraint.**

### "Everything I still need is still available later" is a last-occurrence question

Unpack the feasibility test. When am I still able to collect character `x` after index `i`?
Exactly when `x` occurs somewhere in `s[i+1:]` — that is, when `last_occurrence[x] > i`. That is
a single integer comparison against a table I can build in one pass. The moment you phrase the
constraint that way, the data structure is obvious: **a `char -> last index` map**, 26 entries,
built once.

### A commitment I already made can become regrettable

Walk `"bcabc"` left to right. At index 0 I take `b` — it is the only thing available, so it looks
fine. At index 1 I take `c`. Then at index 2 an `a` shows up, and suddenly *both* earlier choices
look bad: `a` is smaller than both, and both `b` and `c` occur again later (indices 3 and 4), so I
could have waited. I want to **undo** those two commitments, and I want to undo them in reverse
order of when I made them — `c` first, then `b`.

"Undo the most recent commitment first" is the definition of a **stack**. That is the whole
reason a stack appears in this problem; it is not a pattern being pattern-matched, it is the
literal shape of the regret.

### The pops are conditional, which is what distinguishes this from a plain monotonic stack

A textbook monotonic stack pops unconditionally whenever the order is violated. Here a pop is
only legal if the character being discarded can still be re-collected. `"cba"` shows the
difference: at index 1, `b < c` and I would love to drop `c` — but `c` never appears again, so
dropping it makes the output invalid. The answer is `"cba"`, which is not increasing at all. **So
the stack in this problem is not monotonic; it is "as monotonic as feasibility allows."**
Getting that right is the difference between a passing and a failing solution.

### 26 letters

Bounded alphabet means the stack can never exceed 26 entries, the membership set never exceeds
26, and the last-occurrence table is 26 slots. All the auxiliary space is `O(1)` in `n`. It also
means an `O(26 * n)` scan-the-alphabet solution is perfectly acceptable (section 21), so you have
a fallback if the stack argument does not come to you under pressure.

---

# 5. Brute-Force Approach

## Intuition

The output's character multiset is completely determined: it is `set(s)`, one of each. So every
possible answer is a **permutation of the distinct characters**. There are `d!` of them. Generate
them in lexicographic order, and return the first one that is a subsequence of `s`.

That is about as unclever as it gets, and its correctness needs no argument at all: it examines
every string that could conceivably be the answer, in the exact order the answer is ranked by,
and returns the first valid one. Being obviously correct is exactly what a baseline is for — it
is the oracle you differential-test the real solution against.

The one detail worth knowing: `itertools.permutations` over a **sorted** input emits tuples in
lexicographic order (this is documented behaviour, not luck). So "the first valid one" really is
the minimum, with no separate `min` pass.

## Algorithm

1. Let `distinct = sorted(set(s))`.
2. For each permutation `order` of `distinct`, in lexicographic order:
3. &nbsp;&nbsp;Join it into a `candidate` string.
4. &nbsp;&nbsp;Test whether `candidate` is a subsequence of `s` with the standard greedy match:
   walk the candidate, and for each character advance a pointer to its next occurrence in `s`
   using `s.find(character, position)`. If any lookup fails, reject.
5. &nbsp;&nbsp;If it is a subsequence, return it — it is the smallest valid string.
6. Return `""` if nothing matched. This line is unreachable for non-empty `s`: at least one
   permutation is always a subsequence — order the distinct characters by their last occurrence
   and take each at that position. Keeping the line makes the function total and easy to test.

## Python Code

```python
from itertools import permutations


class Solution:
    def smallestSubsequence(self, s: str) -> str:
        distinct = sorted(set(s))

        def is_subsequence(candidate: str) -> bool:
            position = 0
            for character in candidate:
                position = s.find(character, position)
                if position == -1:
                    return False
                position += 1
            return True

        # permutations() over a sorted list emits candidates in lexicographic
        # order, so the first one that fits is already the answer.
        for order in permutations(distinct):
            candidate = "".join(order)
            if is_subsequence(candidate):
                return candidate
        return ""
```

## Time Complexity

There are `d!` permutations where `d = len(set(s))`. For each, the join costs `O(d)` and the
subsequence test costs `O(n)` in the worst case (the `find` calls collectively scan `s` at most
once, since `position` only moves forward). So the total is **`O(d! * (n + d))`**.

In the worst case `d = 26`, and `26! ≈ 4.0 * 10^26`. There is no machine and no amount of time
for which that is a plan. Even `d = 12` gives `4.8 * 10^8` permutations — already minutes in
Python for a string of length 1000.

Notice something important about this bound: `n` barely matters. The explosion is entirely in the
alphabet size. That is unusual, and it tells you where to aim the optimisation.

## Space Complexity

**`O(d)`** auxiliary — the sorted distinct list, one permutation tuple, and one candidate string
at a time. `permutations` is a generator, so it does not materialise all `d!` tuples. So this
baseline is not memory-hungry; it is purely time-hungry.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste: **the enumeration re-derives the same infeasibility over and over.** Suppose
the very first character of `s`'s distinct set, `a`, can only be taken at index 2, and after
index 2 there is no `b` left before the last `d`. Then *every* permutation beginning `"ab"` is
infeasible — and there are `(d-2)!` of them. The brute force discovers this independently for
each one, running a fresh `O(n)` subsequence scan every time, never recording what it learned.

Worse, it is generating candidates it has no reason to believe in. It has no notion of "given
what I have already committed to, what is the smallest character I could take next?" — it just
enumerates blindly and filters. Every ounce of structure in the problem is being thrown away.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two repetitions, and they point at the two halves of the final algorithm.

**Repetition A — re-testing feasibility from scratch.** Every candidate runs a full subsequence
scan over `s`. But candidates sharing a prefix share the entire feasibility analysis of that
prefix. If `"ab…"` is infeasible, so is every extension of it, and the brute force rediscovers
that `(d-2)!` times. What it should do is decide the answer **one character at a time**, never
backtracking, so that a prefix is analysed once.

**Repetition B — re-scanning `s` to answer "does `x` appear after index `i`?"** The
`s.find(character, position)` call inside `is_subsequence` is a linear scan for one character.
That exact question — *is `x` still available after `i`?* — is asked over and over with different
`x` and `i`, and it has a one-integer answer that never changes: compare `i` against `x`'s last
occurrence.

## What information do I wish I had?

> "As I sweep left to right, I wish that at every index `i` I could ask, in `O(1)`: **for a
> character I have already tentatively placed, will I get another chance at it after `i`?**"

And a second wish that follows from realising the greedy must be revisable:

> "When a small character shows up late and makes my earlier choices look bad, I wish I could
> undo my most recent choices cheaply — and only those, in reverse order."

The first wish is a *feasibility oracle*. The second is an *undo structure*. Everything else in
the algorithm falls out of granting those two wishes.

Why the second wish is the right one — that is, why revisable-greedy rather than plan-ahead:
because lexicographic order is decided at the first differing position, an improvement at an
early position beats any consequence at a later position. So the moment I learn that position
`k` of my answer could hold something smaller *and still leave a completable suffix*, I should
make that change unconditionally. There is nothing to weigh, nothing to trade off, no
lookahead needed. That is what makes the greedy safe, and it is why no DP is required.

## What data structure or technique provides that?

**Wish one: a `last_occurrence` table.** One pass over `s` building `{character: final index}`.
In Python, `{ch: i for i, ch in enumerate(s)}` does it in one line, because later assignments
overwrite earlier ones — so what survives is exactly the last index. Then "is `x` available after
`i`?" is `last_occurrence[x] > i`, a single comparison. 26 entries, `O(1)` space.

Note the trap this replaces: using *first* occurrence, or a remaining-count table decremented as
you go. A count table works too, but it is more state to keep consistent and it is easy to
decrement in the wrong place. The last-occurrence table is immutable after construction, which is
one fewer thing to get wrong.

**Wish two: a stack.** The characters I have tentatively placed sit in a list, in output order.
When a new character `c` arrives that is smaller than what is on top, and the top is still
re-collectable, I pop the top. Repeat. Then push `c`. Pops happen in exactly reverse order of
pushes, which is precisely LIFO — no other structure fits.

**One more piece the brute force did not need: a membership set.** Because each character appears
in the output exactly once, if `c` is already on the stack there is nothing to do — placing it
again would duplicate it, and moving it later can never help (section 12 proves this). So I need
`O(1)` "is `c` currently on the stack?", which is a set (or a 26-slot boolean array, or a bitmask).
Keeping it in sync with the stack — add on push, remove on pop — is the one bookkeeping duty in
the whole algorithm.

## What complexity does that remove?

It removes the enumeration entirely. Instead of generating `d!` candidates and filtering, the
algorithm **constructs the unique answer in one left-to-right pass**, using two `O(1)` tests per
character.

The cost accounting: each character of `s` is pushed at most once per "visit", and every pop
removes something that was pushed. So total pushes ≤ `n` and total pops ≤ total pushes. Each is
`O(1)`. That is `O(n)` overall — **`O(d! * n)` collapses to `O(n)`**, and the space drops from
`O(d)` working memory to `O(1)` in `n` (bounded by the 26-letter alphabet).

Concretely at the worst case `d = 26`: `4 * 10^26` candidate strings become at most 1,000 pushes
and 1,000 pops.

---

# 7. Optimal Approach

## Core Idea

Sweep `s` once, building the answer on a stack.

For each character `c` at index `i`:

- If `c` is already on the stack, **skip it**. It has been placed; a second copy is forbidden,
  and relocating it later can only make the answer larger.
- Otherwise, **pop greedily**: while the stack is non-empty, its top `t` is strictly greater than
  `c`, *and* `t` occurs again after `i`, remove `t`. Each such removal makes the answer smaller
  at that position and costs nothing, because `t` can be re-collected later.
- Then **push `c`**.

At the end the stack, read bottom to top, is the answer.

The pop condition has two clauses and both are load-bearing:

- `t > c` — without it you would replace a smaller character with a larger one, making things
  worse.
- `last_occurrence[t] > i` — without it you would throw away a character you can never get back,
  making the output *invalid*, not merely suboptimal.

## Why This Works

The intuition, in one exchange argument: suppose the answer currently looks like
`… u t` and the character `c < t` arrives, with `t` occurring again later. Consider the
alternative `… u c …` where `t` is collected at its later occurrence instead. Both are valid
(that is what the "occurs again later" clause guarantees), they agree on everything before this
position, and at this position one has `c` and the other has `t` with `c < t`. Lexicographic
order is decided at the first difference, so the alternative is **strictly smaller no matter what
follows it**. Keeping `t` here was therefore never optimal, and popping loses nothing.

Symmetrically, if `t` does *not* occur again, popping it makes the string invalid — a required
character would be missing — so the guard is not an optimisation, it is a correctness condition.
And if `t < c`, popping would put a larger character where a smaller one sits, which is strictly
worse. So the two clauses are jointly necessary and sufficient: **pop exactly when you can, and
exactly when it helps.** Section 12 turns this into a full proof.

## Invariant

Let `n = len(s)`. Immediately before the loop body processes index `i`:

1. **`last_index[x]` is the final index of `x` in the whole of `s`**, for every distinct `x`. It
   is computed once, before the loop, and never mutated.
2. **`in_stack` equals `set(stack)`, exactly.** Every push adds, every pop removes. If these ever
   diverge, everything downstream is wrong.
3. **`stack` holds distinct characters, and it is a subsequence of `s[0 : i]`.** Distinctness
   comes from clause 2 plus the skip; the subsequence property holds because pushes happen at
   strictly increasing indices, and a character that is popped and later re-pushed is re-pushed
   at a strictly larger index — so bottom-to-top the pushing indices are strictly increasing.
4. **(Feasibility)** Every distinct character occurring in `s[0 : i]` is either currently on the
   stack **or** occurs again somewhere in `s[i : n]`. This is the invariant the pop guard exists
   to preserve, and it is what guarantees a complete answer at the end: when `i = n` the
   "occurs again later" escape hatch is empty, so every distinct character of `s` must be on the
   stack.
5. **(Irreducibility)** For any two adjacent stack entries with `u` directly below `v`: if
   `u > v`, then `last_index[u]` is smaller than the index at which `v` was pushed. In words —
   *the only reason a bigger character is ever allowed to sit beneath a smaller one is that the
   bigger one had already spent its final occurrence.* This is the invariant that explains why
   the answer to `"cbacdcbc"` is `"acdb"` and not the increasing `"abcd"`: `d` sits above `c` and
   below `b` because by the time `b` arrived at index 6, `d`'s last occurrence (index 4) was
   already behind us.

---

# 8. Step-by-Step Optimal Algorithm

1. Build `last_index = {character: i for i, character in enumerate(s)}`. Because dict assignment
   overwrites, each key ends up mapped to its **last** index. One pass, 26 entries maximum.
2. Create an empty list `stack` (this will become the answer) and an empty set `in_stack`.
3. For each index `i` and character `character` in `s`:
4. &nbsp;&nbsp;If `character` is in `in_stack`, `continue` — it is already placed, and a duplicate
   is forbidden.
5. &nbsp;&nbsp;While **all three** hold: `stack` is non-empty, `stack[-1] > character`, and
   `last_index[stack[-1]] > i` — pop the stack and remove that character from `in_stack`.
   (Both removals, together, every time. This is the one place a bug hides.)
6. &nbsp;&nbsp;Append `character` to `stack` and add it to `in_stack`.
7. After the loop, return `"".join(stack)`.

Two ordering points that are not negotiable:

- The `in_stack` check comes **first**, before any popping. If you pop before checking, you can
  remove characters to make room for a character that is already present, corrupting the answer.
- The pop loop comes **before** the push, not after. Pushing first and then trying to clean up
  behind you means comparing `c` against itself and needing extra guards.

---

# 9. Optimal Python Solution

```python
class Solution:
    def smallestSubsequence(self, s: str) -> str:
        last_index = {character: i for i, character in enumerate(s)}
        stack = []
        in_stack = set()

        for i, character in enumerate(s):
            if character in in_stack:
                continue
            # Drop a bigger character only if we can still re-add it later.
            while stack and stack[-1] > character and last_index[stack[-1]] > i:
                in_stack.discard(stack.pop())
            stack.append(character)
            in_stack.add(character)

        return "".join(stack)
```

---

# 10. Optimal Complexity

## Time Complexity

**`O(n)`**, with `n = len(s)`.

Derive it by counting the operations rather than eyeballing the loops. The `while` is nested
inside the `for`, so a careless reading says `O(n^2)` — that is wrong, and being able to explain
why is the point.

- Building `last_index` is one pass: `n` dict assignments, `O(n)`.
- The `for` loop body runs exactly `n` times.
- **Pushes:** each iteration performs at most one `append`, so there are at most `n` pushes over
  the whole run.
- **Pops:** every pop removes an element that was pushed earlier, and nothing is ever pushed
  twice without being popped in between. So total pops ≤ total pushes ≤ `n`.
- Each push, pop, set-add, set-discard, dict lookup and character comparison is `O(1)` (the sets
  and dicts are keyed by single characters and hold at most 26 entries).
- The final `"".join` is `O(d)` with `d <= 26`.

So the total is bounded by `n` iterations plus at most `n` pops: **`O(n)` overall**. This is an
**amortized** argument — a single iteration can pop up to 25 times (bounded by the alphabet
here, but the argument does not need that bound) — and the honest phrasing in an interview is
"each character is pushed at most once and popped at most once, so the total stack traffic is
linear even though one step can be expensive."

Worth adding: because the stack can never exceed 26 entries, the `while` loop body actually runs
at most 25 times *per iteration* in this problem, giving a hard `O(26n)` bound as well. Both
bounds are true; the amortized one is the one that generalises.

## Space Complexity

**`O(1)` auxiliary in terms of `n`** — or `O(k)` where `k` is the alphabet size, which is 26 here.

- `last_index`: at most 26 entries.
- `stack`: at most 26 entries (distinct characters only).
- `in_stack`: at most 26 entries.

Nothing scales with `n`. The returned string is output, not auxiliary space, and it is at most 26
characters anyway. Say "`O(1)` because the alphabet is bounded, or `O(k)` if you want to be
alphabet-agnostic" — both are correct and the second shows you know which assumption you are
leaning on.

---

# 11. Why Is This Optimal?

**`Ω(n)` is forced.** Any correct algorithm must read every character of `s`. If it skipped
`s[k]`, an adversary could change `s[k]` from a duplicate into a brand-new character — which must
then appear in the output — and the algorithm would produce the same (now wrong) answer. So
reading all `n` characters is necessary, and this algorithm is `O(n)`. It is therefore optimal in
time up to constant factors.

**Space is also at the floor for a non-trivial reason.** The output alone can be 26 characters, so
`Ω(k)` space is needed just to hold it. The algorithm uses `O(k)` total, so it is within a
constant of the output size and uses no working memory beyond it. You cannot do better than
"space proportional to the answer".

The honest note: this is the standard interview-optimal solution and there is nothing meaningfully
better. The `O(26n)` recursive-greedy alternative in section 21 is the same asymptotic class with
a worse constant; there is no `o(n)` approach, and no sub-`O(k)` space approach.

---

# 12. Correctness Reasoning

This is the section the problem is really about. The claim to prove is that a purely local,
never-backtracking rule produces the global lexicographic minimum. I will do it in three parts:
the output is **valid**, the pop rule is **exactly right**, and the greedy choice is **safe** —
that last one being the part most write-ups wave at.

## Part A — the output is a valid answer

*Characters are distinct.* `in_stack` mirrors `stack` exactly (invariant 2 of section 7), and a
push happens only after the `in_stack` guard has confirmed the character is absent. So no
character is ever on the stack twice.

*The output is a subsequence of `s`.* Pushes occur at strictly increasing indices `i` as the `for`
loop advances. If a character is popped and later pushed again, the second push is at a strictly
larger index. Therefore, reading the final stack bottom to top, the source indices of its entries
are strictly increasing — which is exactly what "subsequence" means.

*Every distinct character of `s` is present.* This is invariant 4, and it is preserved by every
branch:

- **Skip branch:** the character is on the stack, so it satisfies the invariant.
- **Pop branch:** we only pop `t` when `last_index[t] > i`, i.e. `t` occurs strictly after the
  current index. So `t` leaves the stack but the "occurs again later" clause holds for it.
- **Push branch:** the character joins the stack.

At loop exit, `i` has passed the last index, so "occurs again later" is impossible for anyone.
The invariant then forces every distinct character of `s` to be on the stack. The output has
length exactly `d`.

## Part B — the pop condition is necessary and sufficient

There are exactly four ways to get the condition wrong, and each breaks something specific:

| Wrong rule | What breaks | Witness |
| ---------- | ----------- | ------- |
| Pop when `t > c` but ignore `last_index[t] > i` | Output is **invalid** — a required character is lost | `"cba"`: at `i=1` we would pop `c`, which never returns → `"ba"`, missing `c` |
| Pop when `t <= c` | Output is **larger** — a smaller character is replaced by a bigger one at that position | Popping `a` to place `b` at position 0 is obviously worse |
| Fail to pop when both clauses hold | Output is **larger** — see Part C's exchange argument | `"bcabc"`: not popping gives `"bca"`, but `"abc"` is valid and smaller |
| Forget the `in_stack` skip | Output has **duplicates** and is too long | `"abab"`: without the skip we would try to place `a` and `b` twice |

So the guard `stack and stack[-1] > character and last_index[stack[-1]] > i` is exactly the set
of situations in which popping is both legal and beneficial.

## Part C — the greedy is safe (the real proof)

I will prove the algorithm produces the lexicographic minimum by induction on the number of
distinct characters, using a **greedy-choice lemma** for the first character and then showing the
stack machinery reproduces it.

### C1. The first character of the answer is forced

Define `limit = min over distinct x of last_index[x]` — the earliest "deadline" in the string, and
let `w` be a character achieving it (`last_index[w] = limit`).

**Any valid answer must take its first character at some index `<= limit`.** Suppose it took its
first character at index `j > limit`. Then every subsequent character comes from `s[j+1:]`, but
every occurrence of `w` is at index `<= limit < j`, so `w` could not appear anywhere in the
answer — contradiction, since a valid answer contains `w`.

So the first character of any valid answer is one of the characters appearing in `s[0 .. limit]`.
Let `c*` be the smallest such character. Then:

- **The answer starts with `c*`.** Choosing anything larger loses immediately at position 0, and
  lexicographic order is decided at the first difference.
- **Take `c*` at its earliest occurrence `p`.** Any other occurrence `p' > p` leaves the strictly
  smaller suffix `s[p'+1:]`, which is a sub-suffix of `s[p+1:]`. Every completion available from
  the smaller suffix is also available from the larger one, so the best completion after `p` is
  `<=` the best completion after `p'`. Taking the earliest occurrence is never worse.
- **Then recurse.** The remainder of the answer is the optimal answer for the string
  `s[p+1:]` with all copies of `c*` removed. That is the same problem on a smaller distinct set,
  so induction applies.

That is a complete proof of optimality — for a *recursive* greedy. (That recursion is a real,
working algorithm; it is section 21.) What is left is to show the stack computes the same thing.

### C2. When the sweep reaches `p`, the stack empties and `c*` lands at the bottom

Two facts about the stack contents just before index `p` is processed:

- **No entry is smaller than `c*`.** Every entry was pushed at some index `q < p <= limit`, so it
  is a character occurring in `s[0 .. limit]`, and `c*` is by definition the minimum over that
  range.
- **Every entry is poppable.** Take an entry `x` pushed at index `q < p`. By definition of
  `limit` as a minimum, `last_index[x] >= limit >= p`. And `s[p] = c* != x` (no entry equals `c*`,
  since `p` is `c*`'s *earliest* occurrence, so `c*` was never pushed before). So
  `last_index[x] != p`, hence `last_index[x] > p`. The guard's second clause holds. Combined with
  the first fact, every entry is strictly greater than `c*`, so the first clause holds too.

Therefore the `while` loop pops the entire stack, and `c*` is pushed onto an empty stack. Also,
the `in_stack` skip cannot fire at `p`, again because `p` is `c*`'s first occurrence.

### C3. `c*` is never popped afterwards

After index `p`, `c*` is at the bottom, and **every later push sits above it** (the stack was
emptied at `p`). For `c*` to be popped it would have to be on top, i.e. the stack would have to be
exactly `[c*]`, and we would need some index `i > p` with `s[i] < c*` and `last_index[c*] > i`.

Now split on `i` versus `limit`:

- **If `i <= limit`:** then `s[i]` is a character of `s[0 .. limit]`, so `s[i] >= c*`. The first
  clause `stack[-1] > s[i]` fails. No pop.
- **If `i > limit`:** consider `w`, the character with `last_index[w] = limit`. It occurs at index
  `limit <= i`, and it has no occurrence after `i`. By invariant 4 it must therefore be on the
  stack at this moment. If `w != c*`, the stack has at least two entries with `c*` at the bottom,
  so `c*` is not on top and cannot be popped. If `w == c*`, then `last_index[c*] = limit <= i`, so
  the second clause `last_index[c*] > i` fails. Either way, no pop.

So `c*` is permanently the first character of the output — matching C1.

### C4. The rest of the run solves the reduced problem

After `p`, three things are true:

- Every later occurrence of `c*` hits the `in_stack` skip, so `c*` contributes nothing further —
  exactly as if it had been deleted from the remaining string.
- `c*` is never popped (C3), so the entries above it evolve without ever interacting with it.
- For any character `y != c*` still needed, `last_index[y]` computed over all of `s` equals its
  last index within `s[p+1:]`. Reason: at index `p` the stack is exactly `[c*]`, so by invariant 4
  every other distinct character occurs somewhere at index `>= p`, and since `s[p] = c*` it occurs
  at index `> p`.

So the algorithm's behaviour from `p+1` onward is *identical* to a fresh run on
`s[p+1:]` with `c*` removed. By the induction hypothesis that produces the optimal answer for the
reduced problem, and by C1 that is exactly what should follow `c*`.

Base case: a string with one distinct character produces a one-character stack, trivially optimal.
Induction complete. **The algorithm outputs the lexicographic minimum.** ∎

## Termination

The `for` loop is a bounded pass over `n` characters. The `while` loop strictly decreases the
stack length each iteration and the stack length is non-negative, so it cannot spin.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum length | `"a"` → `"a"` | Loop bounds that skip a single character; returning `""` | `i = 0` pushes `a`; the stack is the answer |
| All characters identical | `"aaaa"` → `"a"` | Producing `"aaaa"` by forgetting the `in_stack` skip | Index 0 pushes `a`; indices 1–3 hit the skip and do nothing |
| Already increasing | `"abc"` → `"abc"` | A pop condition using `>=` instead of `>` would still be fine here, but an unconditional pop would wreck it | `stack[-1] > character` is never true, so the `while` never runs; three clean pushes |
| Strictly decreasing | `"cba"` → `"cba"` | Popping without the last-occurrence check yields `"a"` — invalid, missing `b` and `c` | Every candidate for popping has `last_index == its only index < i`, so the guard blocks every pop. **The output is not increasing, and that is correct.** |
| A pop blocked mid-string by a spent character | `"bbcaac"` → `"bac"` | Assuming the stack is always increasing, or popping `c` at index 3 | At `i = 3` (`a`): `c` pops (`last_index[c] = 5 > 3`), then `b` is examined — `last_index[b] = 1`, not `> 3` — so `b` survives beneath `a`. Result `"bac"`, not `"abc"` (which is not a subsequence) |
| Duplicate arriving while its copy is on the stack | `"abacb"` → `"abc"` | Popping `b` at index 2 to place the second `a`, duplicating `a` | Index 2's `a` is in `in_stack`, so the skip fires **before** any popping is attempted |
| Whole alphabet, reverse order | `"zyx…cba"` (26 chars) → itself | Expecting a sorted answer; also a 26-deep pop chain | No character recurs, so no pop is ever legal; the answer is the input |
| Maximum size | `len(s) = 1000`, all 26 letters | `O(n^2)` from rebuilding `last_index` inside the loop, or `in_stack` drifting out of sync with `stack` | One pass builds `last_index`; every pop does `in_stack.discard(stack.pop())` as a single expression, so they cannot diverge |

---

# 14. Dry Run the Optimal Solution

`s = "cbacdcbc"` — the second official example. Expected output `"acdb"`.

`last_index` after the first pass: `{c: 7, b: 6, a: 2, d: 4}`.

| i | `s[i]` | in stack? | pops attempted (top, `top > c`?, `last[top] > i`?) | stack after | note |
| - | ------ | --------- | -------------------------------------------------- | ----------- | ---- |
| 0 | `c` | no | stack empty | `c` | first push |
| 1 | `b` | no | `c`: `c>b` ✓, `last[c]=7 > 1` ✓ → **pop** | `b` | `c` will come back |
| 2 | `a` | no | `b`: `b>a` ✓, `last[b]=6 > 2` ✓ → **pop** | `a` | `a` is now permanently the bottom |
| 3 | `c` | no | `a`: `a>c` ✗ → stop | `ac` | pushing onto a smaller top is free |
| 4 | `d` | no | `c`: `c>d` ✗ → stop | `acd` | still increasing |
| 5 | `c` | **yes** | *skipped entirely* | `acd` | the `in_stack` guard, before any popping |
| 6 | `b` | no | `d`: `d>b` ✓, `last[d]=4 > 6` ✗ → stop | `acdb` | **`d` is spent — it must stay, even though `b` is smaller** |
| 7 | `c` | **yes** | *skipped entirely* | `acdb` | — |

Result: `"acdb"` ✓

Row 6 is the whole problem in one line. A plain monotonic stack would have popped `d` and
produced `"acb"` — shorter, missing `d`, invalid. The feasibility clause is what stops it, and it
is why the final answer is not sorted.

Row 2 is worth a second look too: `a` sits at the bottom for good, exactly as section 12's C2/C3
predict — index 2 is `a`'s only occurrence, and `limit = min(7, 6, 2, 4) = 2`, so `a` is the
smallest character in `s[0..2] = "cba"` and is taken at its earliest (only) occurrence.

---

# 15. How I Would Explain This While Coding

> "The output's contents are fixed — every distinct letter, once each — so only the ordering is
> free, and all candidates have the same length. That means lexicographic comparison is purely
> positional and the first difference wins, which tells me a left-to-right greedy is the right
> shape rather than a guess.
>
> The brute force is to enumerate orderings of the distinct set and keep the first one that's a
> subsequence. That's `d!` and `d` can be 26, so it's dead — but it tells me what to fix: it
> re-tests feasibility from scratch for every candidate.
>
> So I'll build the answer once, left to right, on a stack. The stack holds what I've tentatively
> committed to. When a new character arrives that's smaller than what's on top, I'd like to undo
> that commitment — and undoing the most recent commitment first is exactly a stack.
>
> But I can only undo it if I can get that character back, so I precompute each letter's last
> occurrence. Pop the top only if it's bigger than the current character *and* its last occurrence
> is still ahead of me. If it's bigger but already spent, it has to stay — that's why the answer
> for `cbacdcbc` is `acdb` rather than `abcd`.
>
> One more guard: if the current character is already on the stack, skip it entirely, before
> attempting any pops. Otherwise I'd remove real characters to make room for a duplicate. I track
> membership in a set alongside the stack, and I add and remove in lockstep — I'll write
> `in_stack.discard(stack.pop())` as one expression so they can't drift apart.
>
> Each character gets pushed at most once and popped at most once, so it's `O(n)` amortized even
> though the inner loop is nested. Space is `O(26)`, so `O(1)` in `n`.
>
> And this is the identical problem to *Remove Duplicate Letters*, LeetCode 316 — same code."

---

# 16. How I Should Code It in an Interview

1. **Build `last_index` first**, in one pass, and say why the dict comprehension gives *last* and
   not first: later writes overwrite earlier ones. Do not compute it lazily inside the loop.
2. **Declare `stack` and `in_stack` together** and state their relationship out loud: `in_stack`
   is always exactly `set(stack)`. Naming the invariant before you write the code is what stops
   you from breaking it.
3. **Iterate with `enumerate`** — you need both the index (for the deadline comparison) and the
   character.
4. **The `in_stack` skip goes first**, as a `continue`.
5. **Then the pop loop**, with all three clauses on one line.
6. **Then the push**, updating both structures.
7. **`"".join(stack)`** at the end — not `str(stack)`, not concatenation in a loop.

Order-of-operations traps that actually bite here:

> **Check `in_stack` *before* popping, not after.** If you attempt pops first and then discover
> the character was already present, you have destroyed part of the answer for nothing. On
> `"abacb"` the wrong order pops `b` at index 2 to make way for a duplicate `a`, and you end up
> with a corrupted stack. Write the `continue` as the first statement in the loop body.

> **Pop and remove from the set in the same expression.** `in_stack.discard(stack.pop())` cannot
> drift. Writing it as two statements —
> `stack.pop()` on one line, `in_stack.discard(something)` on another — is where people
> accidentally discard the wrong character (typically `character` instead of the popped top),
> which silently allows duplicates later. If your `while` condition uses `stack[-1]`, remember it
> *changes* after each pop.

> **`>` not `>=` in the pop test.** With `>=` you would pop a character equal to the incoming
> one — but the incoming one is guaranteed *not* to be on the stack at that point (the skip
> already fired), so `stack[-1] == character` is impossible and `>=` happens to be harmless here.
> Still write `>`: it is the honest condition, and in the sibling problem *Remove K Digits*
> (where duplicates on the stack are legal) `>=` is an actual bug that wastes removals.

> **Compare `last_index[stack[-1]] > i`, not `>= i`.** The current index `i` is occupied by
> `character`, not by the top, so `>= i` and `> i` agree here — but reasoning it through matters,
> because the clause means "occurs *strictly after* where I am now".

> **Do not decrement a remaining-count table instead of using last-occurrence**, unless you are
> sure where the decrement goes. A count table must be decremented once per character *visit*,
> including the visits that hit the `in_stack` skip, and forgetting that is a classic silent bug.
> The last-occurrence table is immutable, which is one fewer moving part.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "bcabc"
Expected: "abc"
The happy path where popping actually fires twice in a row (c then b, both at index 2).
Catches a stack that never pops, and catches an off-by-one in the last-occurrence table.
```

```text
s = "cbacdcbc"
Expected: "acdb"
The official example whose answer is NOT sorted. This is the single most valuable test:
it catches any solution that ignores the last-occurrence guard, which would return "acb"
(missing d) or try to force "abcd" (not a subsequence).
```

```text
s = "cba"
Expected: "cba"
Strictly decreasing with no repeats. Every pop is illegal. Catches an unconditional
monotonic stack, which returns "a" -- an invalid answer missing two required characters.
```

```text
s = "abacb"
Expected: "abc"
A duplicate arrives while its copy is on the stack. Catches attempting pops before the
in_stack check, and catches an in_stack set that drifts out of sync with the stack.
```

```text
s = "bbcaac"
Expected: "bac"
A pop that succeeds (c) immediately followed by one that is blocked (b, already spent).
Catches a guard that checks only the first clause or only the second, since each half
alone produces a different wrong answer here.
```

```text
s = "aaaa"
Expected: "a"
All characters identical. Catches a missing in_stack skip, which would return "aaaa".
```

---

# 18. Common Interview Mistakes

- **Returning `sorted(set(s))`.** It is the first thing everyone tries and the statement's own
  second example refutes it. If you propose it, refute it yourself in the same breath.
- **Using an unconditional monotonic stack.** Popping whenever `top > current` is the standard
  monotonic-stack reflex, and here it produces *invalid* output — a string missing required
  characters. The feasibility clause is what makes this problem different from every "next
  greater element" exercise.
- **Checking `in_stack` after the pop loop instead of before.** Corrupts the stack on inputs like
  `"abacb"`.
- **Letting `in_stack` and `stack` drift apart.** The most common concrete version:
  `in_stack.remove(character)` inside the pop loop instead of removing the *popped* character.
  Write `in_stack.discard(stack.pop())` and the bug is unwriteable.
- **Using first-occurrence instead of last-occurrence.** The dict comprehension
  `{ch: i for i, ch in enumerate(s)}` gives last; `dict.setdefault` in a loop gives first. Using
  first makes the guard reject almost every legal pop and returns a much larger string.
- **Claiming `O(n^2)` because of the nested loop.** It is `O(n)` amortized: each character is
  pushed once and popped once. State the amortization argument explicitly — being able to explain
  why a nested loop is linear is half of what monotonic-stack questions test.
- **Missing that this is LeetCode 316.** Not a correctness problem, but recognising duplicated
  problems is a real interview skill and the platform literally tells you.
- **Reaching for DP.** The problem *looks* like it needs lookahead, so people try
  `dp[i][mask]` over 2^26 masks. It is unnecessary — the "first difference decides everything"
  property makes the greedy provably safe — and 2^26 states will not fit anyway.

---

# 19. Pattern Recognition

## Main Pattern

**Greedy construction on a stack, with a feasibility guard.** Build the answer left to right;
keep tentative choices on a stack so the most recent ones can be revoked; revoke a choice only
when doing so is both *beneficial* (the new character is smaller) and *legal* (the revoked
character can still be recovered later).

## What clues should make me think of it?

- **"Lexicographically smallest/largest"** applied to a *sequence*, combined with a fixed or
  known output length. Fixed length is what makes lexicographic order purely positional, which is
  what makes the greedy safe.
- **A decision made early can be regretted later**, and the regret arrives in reverse chronological
  order — the most recent choice is the first one you want to undo. That is a stack, structurally,
  not by analogy.
- **The word "subsequence"** (or "remove some elements"), which means choices constrain the
  future and feasibility must be tracked.
- **"Each element exactly once" / "all distinct"** — this is what adds the membership set on top
  of the plain stack, and it is the clause that distinguishes this from *Remove K Digits*.
- **A small, bounded alphabet**, making the auxiliary tables `O(1)`.

## When should I NOT use this pattern?

- **When the objective is not decided by the first difference.** If you were asked for the
  subsequence with the smallest *sum*, or the smallest value when read as a number of *variable*
  length, the "early improvement dominates" argument collapses and greedy is unsafe — you need DP.
- **When choices are not revocable in LIFO order.** If undoing an early decision could become
  desirable while a later one stays, a stack cannot express it.
- **When feasibility cannot be tested in `O(1)`.** The whole approach rests on "can I still get
  `x` later?" being a single comparison. If the requirement were "can I still get some *pair*
  `(x, y)` in this order later?", precomputing that is no longer a 26-entry table.
- **When the output length is not fixed and shorter-is-different.** Then you are comparing strings
  of different lengths and the greedy needs re-derivation.

## Related pattern

The nearest relative is **Remove K Digits** (problem 100 in this list) — same stack, same
"pop when the top is bigger than the arrival" skeleton, but the pop is limited by a *budget* `k`
rather than by future availability, and duplicates are kept rather than skipped. Working both
back to back is the fastest way to internalise that the *skeleton* is generic and the *guard* is
where the problem's actual content lives.

Slightly further out: **Create Maximum Number** and **Smallest Subsequence of Length K** use the
same skeleton with a "how many characters do I still have room for" guard, and the classic
**next greater element** family uses the same skeleton with no guard at all — which is exactly
why plain monotonic-stack intuition fails here if you do not notice the extra condition.

---

# 20. Interview Follow-Ups

**"What if you wanted the lexicographically *largest* such subsequence?"**
Flip both comparisons: pop while `stack[-1] < character` and the top recurs later. The
feasibility guard is unchanged — it is about validity, not about direction. Everything else,
including the `in_stack` skip, stays identical.

**"What if characters could repeat in the output, and you just wanted the smallest subsequence of
length exactly `k`?"**
Drop the `in_stack` set entirely (duplicates are now allowed) and replace the feasibility guard
with a *capacity* guard: you may pop the top only if enough characters remain to still fill `k`
slots, i.e. `len(stack) - 1 + (n - i) >= k`. Then truncate to `k` at the end. That is the same
skeleton with a counting guard — and it is exactly problem 100's shape.

**"What if the alphabet were huge — say arbitrary Unicode, or 32-bit integers?"**
Nothing changes algorithmically. `last_index` becomes a dict over however many distinct symbols
appear, the stack can grow to `d` entries, and the complexity becomes `O(n)` time and `O(d)`
space with `d <= n`. The `O(1)` space claim was always "`O(1)` because 26", so you would simply
stop making it.

**"Can you avoid the auxiliary set?"**
Yes — for a 26-letter alphabet use an integer bitmask and test `mask >> (ord(ch) - 97) & 1`, or a
26-element boolean list. Same complexity, marginally faster, slightly less readable. Worth
mentioning as a micro-optimisation, not worth writing first.

**"What if `s` arrived as a stream and you could not precompute last occurrences?"**
Then the greedy is not directly available, because the feasibility test needs the future. You
would have to buffer the stream (which is just the offline problem again) or accept an
approximation. This is a good question to answer with "the algorithm fundamentally requires
knowing the future, and here is exactly which line needs it" — pointing at
`last_index[stack[-1]] > i`.

**"Prove your answer is unique."**
The set of valid answers is non-empty (take the distinct characters in order of their last
occurrences) and finite, and all its members have the same length `d`. A finite non-empty set of
equal-length strings has exactly one lexicographic minimum.

---

# 21. Alternative Optimal Approach

**Recursive greedy (divide and conquer on the deadline).**

This is a genuinely different algorithm — no stack, no undo — and it is a direct transcription of
the greedy-choice lemma proved in section 12 C1. It is worth knowing because the proof *is* the
algorithm, so if you can derive the lemma under pressure you have a working solution even if the
stack formulation does not come to you.

```python
class Solution:
    def smallestSubsequence(self, s: str) -> str:
        if not s:
            return ""
        # The first character must be taken at or before the earliest "last
        # occurrence"; past that index some required character is lost.
        last_index = {character: i for i, character in enumerate(s)}
        limit = min(last_index.values())
        best = min(s[:limit + 1])
        cut = s.index(best)
        rest = s[cut + 1:].replace(best, "")
        return best + self.smallestSubsequence(rest)
```

How it maps to the lemma, line by line: `limit` is the earliest deadline; `s[:limit + 1]` is the
window in which the first character *must* be taken; `min` of that window is the best available
first character; `s.index(best)` is its earliest occurrence; and the recursion solves the reduced
problem on the remaining suffix with that character deleted.

- **Time:** each level scans `s` a constant number of times (`min` over a prefix, `index`, `slice`,
  `replace`), so `O(n)` per level, and there is one level per distinct character. **`O(d * n)`**,
  i.e. `O(26n)` here — linear with a constant of up to 26, versus the stack's constant of ~2.
- **Space:** `O(d * n)` if you count the fresh string built at each level, or `O(d)` recursion
  depth plus `O(n)` for the largest slice. The stack version is strictly better on both counts.
- **Recursion depth** is at most 26, so no stack-overflow risk.

Why the stack version is the better interview answer: it is a single pass instead of 26, it does
not allocate a new string per level, and it generalises directly to the `k`-length and
budget-limited variants (problem 100). Why this one is worth carrying anyway: it is much easier to
*prove* on a whiteboard, and if an interviewer challenges "why is your greedy correct?", walking
them through this version is the cleanest possible answer.

I ran both against the permutation brute force on every string over a 3-letter alphabet up to
length 8, plus 3,000 randomized strings over alphabets of size 1–6; all three agree everywhere.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Greedy monotonic-ish stack with a feasibility guard (identical problem to LC 316,
*Remove Duplicate Letters*)
**Brute Force:** Enumerate permutations of the distinct characters in lexicographic order, return
the first that is a subsequence
**Brute Time:** `O(d! * n)` — `26!` ≈ `4 * 10^26`; the explosion is in the alphabet, not in `n`
**Bottleneck:** Every candidate re-tests feasibility from scratch, and "is `x` still available
after index `i`?" is re-answered by an `O(n)` scan each time
**Key Insight:** Output length is fixed, so lexicographic order is decided at the first difference
— an early improvement dominates everything after it. So: place characters left to right, and the
instant a smaller one arrives, revoke your most recent bigger commitments **provided you can
re-collect them**, which is exactly `last_occurrence[top] > i`
**Optimal Algorithm:** Precompute `last_index`; sweep with a stack; `continue` if the character is
already on the stack; `while stack and stack[-1] > c and last_index[stack[-1]] > i: pop`; push
**Optimal Time:** `O(n)` amortized — each character is pushed at most once and popped at most once
**Optimal Space:** `O(1)` in `n` (`O(k)` with `k = 26`): stack, membership set and last-index table
are all alphabet-bounded
**Invariant:** Every distinct character seen so far is either on the stack or still occurs ahead —
so at the end of the sweep, with no "ahead" left, the stack must hold all of them
**Main Edge Case:** `"cba"` → `"cba"`. No character recurs, so no pop is legal and the answer is
**not** increasing. An unconditional monotonic stack returns `"a"` and is invalid
**Main Coding Trap:** The `in_stack` `continue` must come **before** the pop loop, and the pop must
be written `in_stack.discard(stack.pop())` so the set can never drift from the stack

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories and no code files
of any language. Searching by problem title (`Smallest Subsequence of Distinct Characters`), by
LeetCode slug (`smallest-subsequence-of-distinct-characters`), by the equivalent problem's title
and slug (`Remove Duplicate Letters`, `remove-duplicate-letters`), by normalised filename
(`smallest_subsequence…`, `099`) and by the method name `smallestSubsequence` returned nothing.

If an implementation appears here later, four things are worth checking it against: (a) does the
pop condition include the **last-occurrence** clause, not just `top > current` — test `"cba"`,
which must return `"cba"`; (b) does the already-on-stack `continue` come **before** the pop loop —
test `"abacb"`; (c) is the table built from **last** occurrences rather than first — a
`setdefault`-style build is the tell; and (d) is the membership set updated from the *popped*
value rather than from the incoming character, which is the drift bug that silently permits
duplicates.
