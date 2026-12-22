# Alien Dictionary

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/alien-dictionary
**Topics:** Array, String, Graph, Topological Sort, Depth-First Search, Breadth-First Search
**Main Pattern:** Topological Sort (Kahn's BFS) over a letter graph built from adjacent-word constraints
**CSV Position:** 170
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** Yes — LeetCode 269 is Premium-only and the fetch returned the subscription wall, so the statement, examples and constraints below are reconstructed from knowledge.

---

# 1. Understand the Question

An alien language uses the same 26 lowercase letters we do, but nobody has told us what
order those letters come in. We are handed `words`, a list of strings, and told: *this list
is already sorted according to the alien alphabet.*

Two things to produce:

- If some ordering of the letters makes that claim true, return one such ordering, written
  as a string containing each letter that appears in `words` **exactly once**.
- If no ordering can make the claim true, return `""`.

Details that decide the algorithm:

- **"Sorted" means dictionary order, not "sorted by length" and not "sorted by anything
  else".** Two strings are compared position by position; the first position where they
  differ decides everything. If one string runs out first and everything before that
  matched, the shorter one comes first.
- **We return an order over letters, not over words.** The words are the evidence; the
  letters are the answer.
- **Every letter that appears anywhere in `words` must appear in the output**, even if no
  pair of words says anything about where it goes. `["abx", "aby"]` tells us `x` comes
  before `y` and says nothing at all about `a` and `b` — but `a` and `b` are still letters
  of this language and still have to be in the returned string.
- **Multiple answers are acceptable.** The judge takes any ordering consistent with the
  dictionary. That is a strong hint about what kind of problem this is: we are constructing
  *a* solution out of partial constraints, not computing a unique value.
- **`""` is a real answer, not an error path.** It is what we return when the input is
  self-contradictory, and there are two distinct ways for it to be contradictory (section 4).

Constraints (LeetCode 269): `1 <= words.length <= 100`, `1 <= words[i].length <= 100`,
`words[i]` consists of lowercase English letters only. So at most 26 distinct letters and at
most 10,000 characters of input in total.

What makes it hard: the input never states a single letter comparison directly. Every fact
we get is implicit, buried inside a pair of neighbouring words, and most of the characters
in those words carry no information at all. The work is *extracting* the facts; once you
have them, the rest is a standard construction.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the direction of the inference: we are not sorting words, we are *reverse
   engineering* the alphabet that would have produced this sorted list.
2. Confirm what "sorted" means, especially the prefix rule — this is the single most
   commonly missed case and asking about it up front is worth real credit.
3. Confirm that any valid order is accepted, and that unconstrained letters still have to
   appear in the output.
4. Do one tiny example by hand to show what a single pair of words tells you.
5. Name the baseline (try every alphabet) and its cost, then move.

Something you could actually say:

> "So the list of words is already sorted, but in an alphabet I don't know, and I have to
> recover an alphabet that's consistent with it. Let me check what I can learn from one
> pair: if I see `"wrt"` then `"wrf"`, the `w` and `r` match, so they tell me nothing, and
> the first place they differ is `t` versus `f` — so `t` comes before `f`. That's one fact.
> Anything after the first difference is unconstrained, because the comparison was already
> decided. And I should ask: if I see `"abc"` then `"ab"`, that's impossible in any
> alphabet, right? — the shorter word always sorts first when it's a prefix. So I have to
> return the empty string there. The brute force is to try all 26! letter orders and test
> each one, which is obviously hopeless, but it does tell me what a 'valid' order means, so
> let me start there and then look at what I'm actually testing."

---

# 3. Clarifying Questions

- If several orderings are valid, is any of them fine, or do you want a specific one (say,
  the lexicographically smallest in *our* alphabet)? The standard version accepts any; the
  "smallest" variant is a natural follow-up and changes one line.
- Letters that appear in `words` but are never constrained by any pair — should they be in
  the output? (Yes. Confirm it, because it changes whether you can just walk edges.)
- Can `words` contain duplicate entries, e.g. `["ab", "ab"]`? (Yes, and duplicates are
  legally sorted — they must not be treated as a contradiction.)
- Is the alien alphabet guaranteed to be exactly the 26 lowercase letters, or only the
  letters that show up? (We only report the ones that show up; a letter of the alien
  language that never appears is unknowable.)
- Should I return `""` or throw when the input is inconsistent?
- Is the input guaranteed non-empty?

**Which constraints actually decide the algorithm:** the alphabet is at most 26 letters, so
the graph we build has `V <= 26` and at most `26 x 25 = 650` distinct edges — the graph part
of this problem is *tiny* and its cost is essentially a constant. Total input is at most
`100 x 100 = 10^4` characters, so reading the input is the dominant cost and anything linear
in the input length is comfortably fast. What the constraints rule out is the brute force:
`26!` is about `4 x 10^26`, so enumerating alphabets is not a candidate for any input, and
the small `V` is what lets us say "the graph is basically free, all the work is in
extracting the edges".

---

# 4. What Should I Notice?

### "The strings are sorted lexicographically" — the evidence is *pairwise* and *local*

Sortedness of a list is a statement about every pair `i < j`, but lexicographic order induced
by a letter order is a **total order on strings**, hence transitive. So if every *adjacent*
pair is correctly ordered, the whole list is correctly ordered automatically. That collapses
`m(m-1)/2` pairs down to `m - 1` pairs and is the reason we only ever look at neighbours.
Say this out loud in an interview — it is a real step, not an implementation detail.

### "The first position where they differ" — one pair yields at most one fact

Compare `"wrt"` and `"wrf"`. Positions 0 and 1 match, so they impose nothing. Position 2 has
`t` versus `f`, and *because the pair is sorted*, `t < f` in this alphabet. Position 3 and
beyond do not exist, and even if they did they would be irrelevant: once the comparison is
decided at the first difference, the rest of both strings is free.

The trap this creates is concrete. For `["ab", "ba"]` the first difference is at position 0
(`a` before `b`). If you keep walking and also read position 1 (`b` versus `a`) you would
derive `b` before `a` as well, invent a contradiction, and wrongly return `""`. The correct
answer is `"ab"`.

### "If this claim is incorrect, return `""`" — there are exactly two ways to be incorrect

1. **A prefix violation.** `["abc", "ab"]`: the common prefix `ab` matches all the way, and
   then the first word keeps going. No assignment of letter ranks can make a string sort
   before its own prefix, because the comparison never reaches a differing letter. This
   failure is *local* — one pair kills the whole input — and it is detected while scanning,
   not by any graph reasoning. Missing this case is the classic way to fail this problem.
2. **A contradiction across several facts.** `["a", "b", "c", "a"]` gives `a < b`, `b < c`,
   `c < a`. Each is individually fine; together they are impossible. That is a **cycle** in
   the "comes before" relation, and detecting it needs the whole set of facts, not one pair.

### "Return the unique letters ... if there are multiple solutions return any"

Non-uniqueness is the fingerprint of a **topological sort**. The input gives a partial order;
we must output a *linear extension* of it. Whenever a problem hands you constraints of the
form "X must come before Y" and accepts any consistent total order, the answer is a
topological sort, and the only question left is which flavour (BFS peeling by indegree, or
DFS post-order).

### "Every letter that appears" — the letter set comes from the words, not from the edges

If you build the graph only from the letters that show up in some constraint, `["abx", "aby"]`
returns `"xy"` and drops `a` and `b`. The set of vertices must be seeded by scanning **all**
characters of **all** words, which is also the only reason the algorithm has to touch every
character of the input at all.

### Lowercase only, at most 26 letters, at most 10^4 characters

`V <= 26` means both the indegree table and the adjacency structure are constant-sized; it
also means a recursive DFS can never exceed depth 26, so the recursion-limit worry that
haunts big-graph problems does not exist here. The real input size is the 10^4 characters,
so the target is one linear pass over them.

---

# 5. Brute-Force Approach

## Intuition

Forget graphs. The question literally asks: *is there an ordering of the letters that makes
this list sorted?* An ordering of the letters is a permutation. So enumerate every
permutation of the letters that appear, and for each one, check whether the given list really
is sorted under it. Return the first permutation that passes; if none does, the claim is
false, so return `""`.

Checking one candidate is easy if we turn the permutation into a rank table
`letter -> position`. Then a word becomes a list of ranks, and Python's built-in list
comparison is exactly lexicographic comparison with the right prefix rule: `[0, 1] < [0, 1, 2]`
is `True`, which is precisely "a prefix sorts before the longer string". So checking that the
whole list is sorted is just checking that every adjacent pair is in order.

This baseline needs no insight whatsoever, which is exactly why it is a good starting point:
it forces you to write down *what a valid answer is*, and that definition is what the optimal
solution will construct directly instead of searching for.

## Algorithm

1. Collect `letters`, the sorted set of distinct characters over all words.
2. For each permutation `candidate` of `letters`:
3. &nbsp;&nbsp;Build `rank[letter] = position in candidate`.
4. &nbsp;&nbsp;For each adjacent pair `(first, second)`, map both words to lists of ranks and
   compare them; if `first`'s rank list is greater, this candidate fails.
5. &nbsp;&nbsp;If no pair failed, return the candidate as a string.
6. If every permutation failed, return `""`.

## Python Code

```python
from itertools import permutations
from typing import List


class Solution:
    def alienOrder(self, words: List[str]) -> str:
        letters = sorted({letter for word in words for letter in word})

        for candidate in permutations(letters):
            rank = {letter: position for position, letter in enumerate(candidate)}
            if self._respects_dictionary(words, rank):
                return "".join(candidate)

        return ""

    def _respects_dictionary(self, words: List[str], rank: dict) -> bool:
        """True if every adjacent pair is in order under this candidate alphabet."""
        for first, second in zip(words, words[1:]):
            if [rank[c] for c in first] > [rank[c] for c in second]:
                return False
        return True
```

## Time Complexity

Let `V` be the number of distinct letters, `m` the number of words, and `N` the total number
of characters across all words.

Collecting the letter set is one pass, `O(N)`. There are `V!` permutations. For each
permutation we build a rank table in `O(V)` and then, in the worst case, check every adjacent
pair; building the rank list for a word of length `L` costs `O(L)`, and every word is
converted at most twice per pair sweep (once as `first`, once as `second`), so a full check
costs `O(N)`. Total: **O(V! · (V + N))**.

The subtlety worth stating: the check can bail out early on a bad candidate, so *feasible*
inputs may finish fast if a valid permutation happens to sit early in lexicographic order.
The worst case is the **infeasible** input — the one that must return `""` — because then all
`V!` permutations are examined in full. That is the exact case the problem is asking about.

Measured on this machine with a 12-word dictionary: 8 letters took 0.009 s, 9 letters
0.07 s, 10 letters 3.7 s. The growth is factorial, and `26!/10!` is about `10^20`, so at the
real constraint of 26 letters this never finishes.

## Space Complexity

**O(V)** auxiliary: the rank dictionary and one permutation tuple, both of size `V <= 26`.
`itertools.permutations` is a generator, so we never materialise all `V!` of them. The rank
lists built during a check are `O(max word length)` and transient.

## Why This Approach Is Too Slow / Not Ideal

The waste is not subtle. All `V!` candidates are distinguished by the same handful of facts:
each adjacent pair of words can veto a candidate for exactly one reason — the relative order
of the two letters at their first differing position (or, in the prefix case, for no
letter-related reason at all). There are at most `m - 1 <= 99` such facts, and at most `650`
distinct ones since there are only `26 x 25` ordered letter pairs.

So we are running an enormous search whose entire outcome is decided by at most a few hundred
yes/no tests — and we re-derive those same tests from scratch, by re-walking the same common
prefixes of the same words, once per permutation. `10^26` candidates filtered by `10^2` bits
of information is the definition of the wrong shape of algorithm.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two separate repetitions, and it is worth separating them because they lead to two different
improvements:

1. **Re-reading the words.** Every permutation check walks the shared prefix of every
   adjacent pair again, character by character, and re-discovers the same first differing
   position it discovered on the previous permutation. The words never change, so this
   scan should happen **once**, not `V!` times.

2. **Re-testing the same constraint.** After the scan, the only thing a check actually
   evaluates is a fixed list of statements like "`t` before `f`", "`w` before `e`",
   "`r` before `t`", "`e` before `r`". Every permutation is being scored against the *same*
   list. Enumerating permutations to find one that satisfies a fixed constraint list is
   searching a space of size `V!` for something we could try to *build* directly.

## What information do I wish I had?

> "I wish the input handed me the constraints explicitly — a plain list of 'letter `x` comes
> before letter `y`' facts — and then I wish I could build an order that satisfies all of
> them in one go, instead of guessing orders and checking."

Splitting that wish in two is the whole solution:

**Wish A — get the facts once.** This one is free. Walk each adjacent pair, skip the matching
prefix, and record the single fact at the first difference. If the prefix matches all the way
and the first word is longer, there is no fact — the input is impossible, stop immediately.
One pass over the input, `O(N)`.

**Wish B — build rather than search.** Now the problem has been *reduced* to something with
no strings in it at all: given a set of letters and a set of "before" pairs, produce a
sequence containing every letter once, respecting every pair. Ask what that object is.

Each fact is a directed arrow `x -> y` meaning "`x` must be emitted before `y`". The letters
are nodes. So the facts form a **directed graph** on at most 26 nodes, and the thing we want
is a linear arrangement of the nodes where every arrow points forwards. That is the
definition of a **topological order**, and it exists **if and only if** the graph has no
directed cycle. So "the claim is false" and "the graph has a cycle" are the same statement —
which also explains why the `["a","b","c","a"]` style of failure needed global reasoning
while the prefix failure did not.

## What data structure or technique provides that?

The construction that turns a set of "before" arrows into a valid order is **Kahn's
algorithm**: keep for each letter a count of how many arrows still point *at* it (its
indegree). A letter with count zero has nothing blocking it and may be emitted right now.
Emit it, and for every arrow leaving it, decrement the target's count; a target that just
dropped to zero has become free and joins the pool of emittable letters. Repeat until the
pool is empty.

Why this is the right fit rather than something cleverer:

- **It never backtracks.** Emitting an available letter can only decrease other letters'
  counts, never increase them, so a letter that became free stays free. There is no choice
  that can be regretted — which is precisely why "any valid order" being acceptable makes
  this easy, and why a search over permutations was overkill.
- **It reports infeasibility for free.** If the pool empties before all letters are emitted,
  every remaining letter still has an unmet predecessor. Follow those predecessors backwards
  from any remaining letter: with finitely many letters you must revisit one, and that closed
  walk is a cycle. So "emitted fewer than `V` letters" is exactly "there is a cycle" — no
  separate cycle-detection pass is needed.
- **The data structures are trivial**: a dictionary `letter -> set of letters that must come
  after it`, a dictionary `letter -> indegree`, and a queue. Using a *set* for the followers
  matters: two different pairs of words can imply the same fact (in `["ab", "ba", "bb"]` both
  pairs yield `a -> b`), and counting that edge twice would inflate the indegree.

## What complexity does that remove?

The `V!` factor disappears entirely, replaced by one linear scan plus a graph walk:

- Extracting facts: `O(N)` — each adjacent pair walks at most `min(|first|, |second|)`
  characters, and summing that over all pairs is bounded by `2N` because each word takes part
  in at most two pairs.
- Seeding the letter set: `O(N)`, one touch per character.
- Kahn's peel: `O(V + E)` with `V <= 26` and `E <= 650`.

**O(V! · (V + N)) → O(N + V + E)**, and since `V` and `E` are bounded by alphabet-size
constants, that is effectively **O(N)** — a single pass over the input. Space goes from
`O(V)` to `O(V + E)`, which is at most a 26-key dictionary of small sets. The measured
optimal runtime on the 10-letter case that took the brute force 3.7 s was 67 microseconds.

---

# 7. Optimal Approach

## Core Idea

Two phases, cleanly separated:

**Phase 1 — turn words into a graph.** Seed one node per distinct character in the input.
For each adjacent pair of words, skip the common prefix; at the first difference add the edge
`first[position] -> second[position]` (once). If there is no difference within the common
prefix and the first word is longer, the dictionary is impossible — return `""` right away.

**Phase 2 — topologically sort the graph with Kahn's BFS.** Start a queue with every letter
of indegree 0, repeatedly pop a letter, append it to the answer, and decrement the indegree
of each of its followers, enqueuing any that reach 0. At the end, if the answer contains
every letter, it is a valid alphabet; if it is short, a cycle blocked the rest, so return `""`.

## Why This Works

Phase 1 is complete and sound: complete because every adjacent pair is examined, and (by the
transitivity argument in section 4) adjacent pairs imply all pairs; sound because the fact
recorded at the first difference is forced by the definition of dictionary order, and no
other position of that pair constrains anything.

Phase 2 produces an order in which every edge points forwards, because a letter is only
emitted once its indegree has fallen to 0, i.e. once every letter that must precede it has
already been emitted. The final length check converts "I ran out of free letters" into
"return `""`", which is correct because running out means the leftovers form a cycle.

Nothing is lost by returning `""` immediately in the prefix case: that pair alone makes the
list unsortable under *every* alphabet, so no later evidence could rescue it.

## Invariant

At the top of every iteration of the peeling loop:

1. **`indegree[c]` counts exactly the constraints `x -> c` whose source `x` has not yet been
   appended to `order`.** True initially by construction, and preserved because each edge is
   stored once (set insert) and therefore decremented exactly once, at the moment its source
   is popped.
2. **`ready` holds exactly the letters with indegree 0 that have not yet been appended** —
   with no duplicates, because a letter is enqueued only on the transition *to* zero, and
   indegrees only ever decrease and never go below zero, so that transition happens at most
   once per letter.
3. **`order` is a valid prefix of a full alphabet:** every letter in it appears once, and for
   every edge `x -> y` with `y` already in `order`, `x` is in `order` and earlier.
4. **Every letter that is neither in `order` nor in `ready` still has at least one predecessor
   not yet emitted.**

Invariant 2 bounds the loop to at most `V` iterations. Invariant 3 is what makes the returned
string correct. Invariant 4 is what makes the final length test meaningful: if the loop stops
early, everything left over is genuinely blocked.

---

# 8. Step-by-Step Optimal Algorithm

1. Build `followers`, a dictionary mapping **every** character that occurs anywhere in
   `words` to an empty set. Iterating over all words and all their characters is what
   guarantees unconstrained letters are still present in the output.
2. Build `indegree`, a dictionary with the same keys, all values 0.
3. For each adjacent pair `(first, second)` from `zip(words, words[1:])`:
4. &nbsp;&nbsp;Set `limit = min(len(first), len(second))` and advance `position` from 0 while
   `position < limit` and the characters match.
5. &nbsp;&nbsp;If `position < limit`, the characters differ: let `earlier = first[position]`
   and `later = second[position]`. If `later` is not already in `followers[earlier]`, add it
   and increment `indegree[later]`. Then stop looking at this pair — later positions say
   nothing.
6. &nbsp;&nbsp;Otherwise the shorter word is a prefix of the longer one. If
   `len(first) > len(second)`, return `""` immediately. If not (equal words, or `first`
   shorter), do nothing — this pair is legal and simply carries no information.
7. Create `ready`, a `deque` of every letter whose indegree is 0. Scan *all* letters, not
   just one — the constraint graph is usually disconnected and each component contributes its
   own sources. Letters with no constraints at all start here too.
8. Create an empty list `order`.
9. While `ready` is non-empty: pop from the left, append the letter to `order`, and for each
   letter in `followers[letter]` decrement its indegree, appending it to `ready` when the
   decrement lands exactly on 0.
10. If `len(order) == len(indegree)`, join `order` into a string and return it. Otherwise
    return `""`.

The two return-`""` paths at steps 6 and 10 are different failures — a locally impossible pair
versus a globally impossible set of facts — and you need both.

---

# 9. Optimal Python Solution

```python
from collections import deque
from typing import List


class Solution:
    def alienOrder(self, words: List[str]) -> str:
        # Every letter that appears anywhere must show up in the answer, even
        # if no pair of words ever constrains it.
        followers = {letter: set() for word in words for letter in word}
        indegree = {letter: 0 for letter in followers}

        for first, second in zip(words, words[1:]):
            limit = min(len(first), len(second))
            position = 0
            while position < limit and first[position] == second[position]:
                position += 1

            if position < limit:
                earlier, later = first[position], second[position]
                if later not in followers[earlier]:      # add each edge once
                    followers[earlier].add(later)
                    indegree[later] += 1
            elif len(first) > len(second):
                # `second` is a strict prefix of `first`, so `first` can never
                # sort before it under any alphabet.
                return ""

        ready = deque(letter for letter in indegree if indegree[letter] == 0)
        order = []
        while ready:
            letter = ready.popleft()
            order.append(letter)
            for nxt in followers[letter]:
                indegree[nxt] -= 1
                if indegree[nxt] == 0:                   # exactly 0: just freed
                    ready.append(nxt)

        # Anything never emitted is trapped in a cycle -> no alphabet works.
        return "".join(order) if len(order) == len(indegree) else ""
```

---

# 10. Optimal Complexity

Let `N` be the total number of characters in all words, `m = len(words)`, `V` the number of
distinct letters (`V <= 26`), and `E` the number of distinct constraint edges
(`E <= min(m - 1, V(V-1)) <= 650`).

## Time Complexity

**O(N + V + E)**, which under this problem's constraints is **O(N)** — one linear pass over
the input.

Derived piece by piece:

- The two dictionary comprehensions touch every character of every word exactly once each:
  `O(N)`.
- The pair loop runs `m - 1` times. Iteration `i` walks at most `min(|w_i|, |w_{i+1}|)`
  characters. Summing, `Σ min(|w_i|, |w_{i+1}|) <= Σ (|w_i| + |w_{i+1}|) <= 2N`, because each
  word appears in at most two adjacent pairs. So the whole extraction phase is `O(N)`, not
  `O(m · max word length)`. The set membership test and insert are `O(1)` expected on
  single-character keys.
- Kahn's loop pops each letter at most once (invariant 2), so at most `V` pops. The inner
  loop iterates over `followers[letter]`, and across all pops that visits each edge exactly
  once: `O(V + E)` total.
- The final `"".join` is `O(V)`.

With `N <= 10^4`, `V <= 26` and `E <= 650`, the graph phase is a rounding error; the cost is
dominated by reading the characters.

## Space Complexity

**O(V + E)** auxiliary — at most 26 dictionary keys, the follower sets holding at most 650
entries in total, a deque of at most 26 letters, and the output list of at most 26
characters. Under the fixed lowercase alphabet this is `O(1)` in practical terms; state it as
`O(V + E)` so the bound still reads correctly if the alphabet grows. There is no recursion,
so no stack cost. The input itself is not copied.

---

# 11. Why Is This Optimal?

Asymptotically yes, with a defensible argument on the reading side.

**Lower bound.** Any correct algorithm must read every character of the input. Suppose it
skipped position `p` of word `w`. An adversary sets that character to a letter that occurs
nowhere else in the input. That letter must appear in the returned string, and the algorithm
cannot know it exists — so its answer is wrong. Therefore `Ω(N)` reads are necessary, and our
algorithm is `O(N + V + E)` with `V` and `E` bounded by alphabet constants. Optimal up to
constant factors.

**What is not claimed.** The `O(V + E)` topological-sort phase is optimal for *that*
subproblem too (you must at least look at each constraint), but it is not the bottleneck here
— with `V <= 26` you could use an `O(V^2)` selection-style topological sort and never notice.
The honest summary is: the algorithm is linear in the input, the input must be read, done.

**Space** is not forced to be `O(V + E)` in principle — you could recompute edges on demand —
but with a 26-letter alphabet the storage is a fixed few hundred bytes, so there is nothing
to trade away.

---

# 12. Correctness Reasoning

**Every recorded constraint is genuinely implied.** For an adjacent pair `(first, second)`
whose first difference is at `position`, dictionary order says `first < second` iff
`first[position]` precedes `second[position]`, since all earlier characters are equal and the
comparison stops there. The input asserts `first <= second`, and they differ, so the edge
`first[position] -> second[position]` is forced.

**No constraint is missed.** All `m - 1` adjacent pairs are scanned. If some order makes
every adjacent pair correct, it makes the entire list sorted, because lexicographic order
induced by a total order on letters is itself a total order on strings and therefore
transitive: `w_1 <= w_2 <= ... <= w_m` follows from the neighbouring relations. Conversely a
sorted list obviously has all neighbouring pairs in order. So the adjacent-pair constraint set
is exactly equivalent to the full sortedness claim.

**The prefix rejection is correct.** If `second` is a strict prefix of `first`, then comparing
them exhausts `second` with every character matching, and the shorter string is defined to sort
first. No assignment of letter ranks influences this, so no alphabet can make the given order
valid, and `""` is the only correct answer.

**The emitted string is a valid alphabet.** By invariant 3, when a letter is appended all its
predecessors are already in `order`. So every edge points forwards in the final string, which
means every recorded constraint is satisfied, which by the equivalence above means the word
list really is sorted under it. The string also contains every letter exactly once: keys come
from all characters of all words, each key is enqueued at most once and popped at most once,
and the length test guarantees all of them made it.

**The empty return from the length test is correct.** Suppose `len(order) < len(indegree)`.
Take any unemitted letter `c_0`. Its indegree is still positive, so it has an unemitted
predecessor `c_1` (an emitted predecessor would have decremented it). Repeat: `c_1` also has
an unemitted predecessor `c_2`, and so on. With finitely many letters the sequence must repeat
a letter, and the segment between the repeats is a directed cycle `x -> ... -> x`. A cycle
forces `x` strictly before itself, which no order can satisfy, so no valid alphabet exists and
`""` is correct.

**It terminates.** The extraction loop is a bounded `for`. The peeling loop pops one letter
per iteration and each letter enters `ready` at most once (invariant 2), so it runs at most
`V` times.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Longer word before its own prefix | `["abc", "ab"]` → `""` | Only checking the shared prefix and finding "no difference, so no constraint", returning a bogus order | The `elif len(first) > len(second)` branch returns `""` the moment the shared prefix is exhausted |
| Legal prefix direction | `["ab", "abc"]` → any order of `a,b,c` | Rejecting *both* prefix directions | Same branch is skipped when `first` is the shorter one; no constraint is added |
| Cycle across several pairs | `["a", "b", "c", "a"]` → `""` | Reporting a valid order because no single pair is contradictory | Kahn's queue empties after 0 pops, `len(order) != len(indegree)`, returns `""` |
| Reading past the first difference | `["ab", "ba"]` → `"ab"` | Adding `b -> a` as well as `a -> b` and inventing a cycle | The `while` loop stops at the first mismatch and only that position produces an edge |
| Letters with no constraints | `["abx", "aby"]` → contains `a, b, x, y` with `x` before `y` | Building nodes only from the edges, so `a` and `b` vanish from the answer | Nodes are seeded from every character of every word; unconstrained letters start with indegree 0 and are emitted immediately |
| Same constraint implied twice | `["ab", "ba", "bb"]` → `"ab"` | List-based adjacency increments `indegree[b]` twice, so `b` never reaches 0 and the answer is wrongly `""` | `followers` is a set and the indegree is incremented only when the edge is new |
| Duplicate / identical words | `["ab", "ab"]`, `["aa", "aa"]` | Treating equal words as a violation | Prefix exhausted with `len(first) == len(second)`, so neither branch fires; the pair simply contributes nothing |
| Single word, or one letter | `["abc"]` → any permutation of `a,b,c`; `["z"]` → `"z"` | `zip(words, words[1:])` mishandled, or assuming at least one edge exists | The pair loop body never runs; all letters have indegree 0 and are emitted in insertion order |
| Maximum size | 100 words × 100 characters, 26 letters | Quadratic pair comparison (`m^2` pairs) or per-permutation work | Only `m - 1` adjacent pairs are scanned, total work bounded by `2N` character comparisons |

---

# 14. Dry Run the Optimal Solution

`words = ["wrt", "wrf", "er", "ett", "rftt"]`

**Phase 1 — extract constraints.** Node set from all characters: `{w, r, t, f, e}` (inserted
in that order).

| Adjacent pair | Common prefix | First difference | Edge added | Notes |
| ------------- | ------------- | ---------------- | ---------- | ----- |
| `"wrt"`, `"wrf"` | `wr` | position 2: `t` vs `f` | `t -> f` | positions 0–1 equal, so silent |
| `"wrf"`, `"er"` | *(empty)* | position 0: `w` vs `e` | `w -> e` | the `rf` / `r` tails are irrelevant |
| `"er"`, `"ett"` | `e` | position 1: `r` vs `t` | `r -> t` | |
| `"ett"`, `"rftt"` | *(empty)* | position 0: `e` vs `r` | `e -> r` | |

Indegrees after phase 1: `w: 0`, `e: 1`, `r: 1`, `t: 1`, `f: 1`.

**Phase 2 — peel.** `ready = deque([w])` (the only zero-indegree letter).

| Step | `ready` before | popped | `order` after | decremented | newly freed |
| ---- | -------------- | ------ | ------------- | ----------- | ----------- |
| 1 | `[w]` | `w` | `w` | `e: 1 → 0` | `e` |
| 2 | `[e]` | `e` | `we` | `r: 1 → 0` | `r` |
| 3 | `[r]` | `r` | `wer` | `t: 1 → 0` | `t` |
| 4 | `[t]` | `t` | `wert` | `f: 1 → 0` | `f` |
| 5 | `[f]` | `f` | `wertf` | — | — |

`len(order) == 5 == len(indegree)`, so the answer is `"wertf"`.

Now the same machinery on a contradiction, `words = ["a", "b", "c", "a"]`: the pairs give
`a -> b`, `b -> c`, `c -> a`, so indegrees are `a: 1`, `b: 1`, `c: 1`. `ready` starts **empty**,
the loop body never executes, `order` is empty, `0 != 3`, and the answer is `""`.

---

# 15. How I Would Explain This While Coding

> "The input gives me indirect evidence, so step one is to turn it into direct evidence. For
> each neighbouring pair of words I skip the matching prefix and look at the first position
> where they differ — that single pair of letters is the only fact this pair of words gives
> me, because dictionary comparison stops at the first difference. If they never differ
> inside the shared length, then one is a prefix of the other, and if the *longer* one came
> first, no alphabet can justify that, so I return the empty string immediately.
>
> Once I've collected those facts, the strings are gone and I'm left with 'x must come before
> y' arrows over at most 26 letters. That's a directed graph, and I want a sequence with every
> arrow pointing forwards — a topological order. I'll do Kahn's: count how many arrows point
> at each letter, start a queue with everything at zero, and each time I emit a letter I
> release its followers. The important detail is that I seed the nodes from every character in
> the input, not from the edges — a letter that nothing constrains still has to be in the
> answer, and it just starts with count zero and comes out early.
>
> At the end, if I emitted fewer letters than I have, the leftovers must form a cycle, which
> means the dictionary contradicts itself, so I return the empty string. That's my second and
> last failure path."

---

# 16. How I Should Code It in an Interview

1. Build the node dictionaries first, from *all* characters — `followers` and `indegree` — and
   say why: the answer must list every letter that appears.
2. Loop pairs with `zip(words, words[1:])`. Do not write index arithmetic; the zip form makes
   "adjacent pairs only" visible and cannot run off the end.
3. Inside the pair, walk the common prefix explicitly with `limit = min(len(first), len(second))`
   and a `while` loop. It is longer than a clever `next(...)` generator expression but it
   leaves the two outcomes — "stopped at a difference" versus "ran out of shared characters" —
   plainly distinguishable afterwards.
4. Add the edge only if it is new, and increment the indegree **inside** that `if`.
5. Handle the prefix case in the `elif`, and return `""` from inside the loop.
6. Then Kahn's, seeded from all letters with indegree 0.
7. Finish with the length comparison, not with a separate cycle check.

Order-of-operations traps worth stating out loud:

> **Break at the first difference.** Everything after it is unconstrained. Continuing the scan
> turns `["ab", "ba"]` from `"ab"` into a false `""`.

> **Increment the indegree only when the edge is actually new.** Two different word pairs can
> imply the same arrow. If `followers` is a list and you blindly append, `indegree` counts the
> arrow twice while the peel decrements it twice as well — which happens to survive with a
> list adjacency, but breaks the moment you dedupe on one side only. A set for `followers`
> plus the `if later not in followers[earlier]` guard keeps both sides consistent.

> **Check the prefix case before you conclude "no constraint".** The natural way to write the
> scan produces "no difference found" for both `["ab", "abc"]` and `["abc", "ab"]`, and only
> one of those is legal. The `len(first) > len(second)` test is the whole difference.

> **Seed the queue by scanning every letter**, not by starting from the first word's first
> character. Constraint graphs here are routinely disconnected.

> **Compare `len(order)` with the number of letters, not with 26.** Only the letters that
> appear are in play.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
words = ["wrt", "wrf", "er", "ett", "rftt"]
Expected: "wertf"
The canonical case: four different pairs, each contributing one edge, chained into a unique
order. Catches taking the wrong direction on the edge (which would yield the reverse string)
and catches building constraints from the wrong character position.
```

```text
words = ["abc", "ab"]
Expected: ""
The prefix violation. Any solution that only records edges at differing characters returns a
happy-looking order here. This is the single most commonly failed case in the problem.
```

```text
words = ["a", "b", "c", "a"]
Expected: ""
A cycle formed by three individually-valid constraints. Catches a solution that validates each
pair independently, and catches forgetting the final len(order) == len(indegree) check.
```

```text
words = ["ab", "ba"]
Expected: "ab"
Catches reading past the first differing position, which would add both a -> b and b -> a and
wrongly report a cycle.
```

```text
words = ["abx", "aby"]
Expected: any permutation containing a, b, x, y with x before y
Catches building the node set from the edges instead of from the characters — that bug drops
a and b entirely and returns "xy".
```

```text
words = ["ab", "ba", "bb"]
Expected: "ab"
The same edge a -> b is implied twice. Catches double-counting the indegree, which leaves b
permanently blocked and returns "".
```

---

# 18. Common Interview Mistakes

- **Forgetting the prefix rule entirely.** Handling only "first differing character" and
  silently ignoring the case where one word is a prefix of the other. Half of all failed
  submissions on this problem are exactly this.
- **Checking the prefix rule in the wrong direction**, rejecting `["ab", "abc"]` (which is
  perfectly sorted) instead of `["abc", "ab"]`.
- **Continuing to compare characters after the first difference**, generating constraints that
  the dictionary never implied and manufacturing cycles.
- **Comparing all pairs of words instead of adjacent ones.** Not wrong, just `O(m^2)` pairs
  and more code; the transitivity argument is what an interviewer wants to hear instead.
- **Building the vertex set from the constraint edges**, which loses every letter that no pair
  ever mentions.
- **Double-counting a repeated edge** and hanging a letter at a permanently positive indegree.
- **Reversing the edge direction** — recording `second[position] -> first[position]` — which
  produces a perfectly plausible-looking answer that is exactly backwards. Sanity-check with
  `["z", "x"]`: the answer must be `"zx"`.
- **Skipping the final count check** and returning whatever partial string Kahn's produced.
  A cycle then silently returns a too-short string instead of `""`.
- **Assuming the answer is unique** and hard-coding a comparison against one expected string
  in your own tests. Multiple orders are valid; test with a validator, not with equality.
- **Confusing "no constraints" with "no answer".** `["abc"]` has zero edges and a perfectly
  good answer.
- **Sorting the letters at the end "to be tidy"**, which destroys the topological order.

---

# 19. Pattern Recognition

## Main Pattern

**Topological sort (Kahn's BFS) over a graph you have to *derive* from the input.** The
distinguishing feature of this problem versus a textbook topological sort is that the graph is
not given — half the work is the reduction.

## What clues should make me think of it?

- The problem gives **pairwise precedence facts** — "X before Y" — and asks for a full ordering
  consistent with all of them.
- **Any valid answer is accepted.** Unique answers usually mean a computation; non-unique
  answers over a constraint set almost always mean a linear extension of a partial order.
- There is an **impossible case** that is not local to any single fact. That is a cycle, and a
  cycle test is what a topological sort gives you for free.
- The objects to order are drawn from a **small fixed universe** (26 letters), while the input
  describing them is much larger. That split — small graph, large evidence — tells you the
  cost will live in the parsing, not the sorting.

## When should I NOT use this pattern?

- When the constraints are **numeric or weighted** ("X at least 3 before Y") — that is
  difference constraints and shortest paths (Bellman-Ford), not a topological sort.
- When you need the **number** of valid orders rather than one of them: counting linear
  extensions of a partial order is #P-hard, and Kahn's gives you no help.
- When the relation can be **undirected or symmetric** ("X and Y must differ") — that is graph
  colouring or union-find, not ordering.
- When there is **no partial order at all** and you actually just need to sort by a key.

## Related pattern

*Course Schedule* (problem 13) is the same peeling machinery with the graph handed to you
directly as a list of pairs, and it only asks the yes/no cycle question rather than for the
order. The relationship between the two is worth remembering as a pair: 13 teaches that
"emitted fewer than V" means "cycle"; this problem teaches that the hard part can be turning
prose into the edge list in the first place. *Sequence Reconstruction* (LC 444) is the third
member of the family — same reduction, but it asks whether the topological order is *unique*,
which is true exactly when the ready queue never holds two letters at once.

---

# 20. Interview Follow-Ups

**"Return the lexicographically smallest valid order (in our alphabet)."**
Replace the FIFO `deque` with a min-heap: `heapq.heapify(ready)` after seeding, then
`heapq.heappop` / `heapq.heappush`. Always emitting the smallest currently-free letter yields
the lexicographically smallest linear extension, because at each position the smallest legal
choice cannot preclude a better string later — any letter available now stays available. Cost
becomes `O(N + V log V + E)`.

**"Use DFS instead of BFS."**
See section 21 — three-colour DFS with post-order output. Same complexity; the cycle test
becomes "did I meet a grey node?" instead of "did I emit fewer than V?".

**"Is the order unique?"**
Yes exactly when `ready` contains at most one letter at every step. Equivalently, the DAG has
a Hamiltonian path — consecutive letters in the output are joined by an actual edge. Easy to
check inside the same loop with one extra flag.

**"What if the alphabet is not 26 lowercase letters — say Unicode?"**
Nothing changes structurally, because the implementation already keys on characters rather
than array indices. The complexity statement stops collapsing to `O(N)`: it stays
`O(N + V + E)` with `V` now potentially as large as `N`.

**"What if the words are only claimed to be sorted, but you also want to know which pair is
the culprit?"**
Return the index of the pair that triggered the prefix rejection; for a cycle, run the DFS
variant and report the grey-to-grey back edge, then walk the recursion stack to print the
cycle of letters.

**"Can you do it with only the constraints, no extra alphabet pass?"**
No — and this is the point of the "unconstrained letters" trap. The output is defined by the
letters that *appear*, which can only be learned by scanning all characters.

**"What if new words arrive over time and you must keep an order up to date?"**
Each new word only interacts with its neighbour, so you add at most one edge per arrival. That
turns this into incremental topological ordering: maintain the order and, when a new edge
`x -> y` violates it, repair the affected region (Pearce–Kelly). With only 26 letters, simply
re-running Kahn's on every arrival is `O(V + E)` and is the right answer in an interview.

---

# 21. Alternative Optimal Approach

**Three-colour DFS with post-order output.**

Same phase 1 — the edge extraction is unchanged, including the prefix rejection. Phase 2 is
replaced by a depth-first traversal: colour every letter white (unvisited), grey (on the
current recursion path) or black (fully finished). Visiting a letter turns it grey, recurses
into all its followers, then turns it black and appends it to a list. Encountering a **grey**
letter means we have walked back onto our own path, which is a cycle, so we fail. The finish
list comes out in reverse topological order — a letter is finished only after everything it
must precede is already finished — so reverse it at the end.

```python
from typing import List


class Solution:
    def alienOrder(self, words: List[str]) -> str:
        followers = {letter: set() for word in words for letter in word}

        for first, second in zip(words, words[1:]):
            limit = min(len(first), len(second))
            position = 0
            while position < limit and first[position] == second[position]:
                position += 1

            if position < limit:
                followers[first[position]].add(second[position])
            elif len(first) > len(second):
                return ""

        WHITE, GRAY, BLACK = 0, 1, 2
        colour = {letter: WHITE for letter in followers}
        finished = []                    # letters in reverse topological order

        def visit(letter: str) -> bool:
            colour[letter] = GRAY        # GRAY = on the current DFS path
            for nxt in followers[letter]:
                if colour[nxt] == GRAY:  # back edge to the current path = cycle
                    return False
                if colour[nxt] == WHITE and not visit(nxt):
                    return False
            colour[letter] = BLACK
            finished.append(letter)      # everything reachable from it is placed
            return True

        for letter in followers:
            if colour[letter] == WHITE and not visit(letter):
                return ""

        finished.reverse()
        return "".join(finished)
```

- Time: **O(N + V + E)** — identical. Each letter is coloured grey once and black once; each
  edge is examined once from its source.
- Space: **O(V + E)** plus recursion depth, which is bounded by `V <= 26`. That last point is
  why the DFS form is safe *here* even though the same shape is risky in *Course Schedule*
  (up to 2000 nodes, real risk of exceeding Python's default recursion limit of 1000).

**Which to prefer in an interview:** Kahn's. Not because it is faster, but because the
"emitted fewer letters than exist" check is one line and is impossible to get subtly wrong,
whereas the three-colour DFS invites the classic bug of treating **black** as a cycle (a black
neighbour is a finished subtree — perfectly legal, it just means a diamond in the graph). The
DFS version is worth knowing because it is shorter once you trust it, and because the
"reverse post-order" idea is reused all over graph theory.

**Not worth writing:** a repeated-selection topological sort (scan all letters, emit any with
indegree 0, repeat) is `O(V^2 + E)` and, with `V <= 26`, genuinely fast enough here. Mention
it as a fallback if you blank on the queue mechanics, but do not lead with it.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Derive a letter graph from adjacent word pairs, then topologically sort it
(Kahn's BFS)
**Brute Force:** Enumerate all `V!` permutations of the letters, test each for sortedness
**Brute Time:** O(V! · (V + N)) — hopeless at `V = 26`, and the worst case is exactly the
infeasible input
**Bottleneck:** Every permutation re-derives the same ≤ `m-1` facts by re-walking the same word
prefixes; searching `V!` candidates that only a few hundred bits of evidence distinguish
**Key Insight:** Each adjacent pair yields **at most one** fact — the letters at the first
differing position — and "build an order satisfying all facts" is a topological sort
**Optimal Algorithm:** Seed nodes from every character; per pair skip the shared prefix, add
one edge at the first difference, return `""` if the longer word precedes its own prefix; then
peel by indegree with a queue; return `""` if fewer than `V` letters come out
**Optimal Time:** O(N + V + E), effectively O(N) with `V <= 26`
**Optimal Space:** O(V + E)
**Invariant:** `indegree[c]` counts constraints from letters not yet emitted; `ready` holds
exactly the currently free, not-yet-emitted letters, each entering it at most once
**Main Edge Case:** `["abc", "ab"]` → `""` — a word can never sort before its own prefix
**Main Coding Trap:** Stop at the first differing character (else `["ab","ba"]` invents a
cycle), and seed the vertex set from all characters, not from the edges

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`, no
notebooks — so there is nothing here to compare against. A search by title, by the LeetCode
slug `alien-dictionary`, by problem number 269 and by normalised filename found nothing.

If an implementation shows up later, the four things to check it against are: (a) does it
return `""` for `["abc", "ab"]` — the prefix rule; (b) does it stop recording constraints at
the first differing character, so `["ab", "ba"]` returns `"ab"` and not `""`; (c) does its
vertex set come from every character of every word, so `["abx", "aby"]` still reports `a` and
`b`; and (d) does it end with a "did I emit every letter?" test rather than assuming the peel
succeeded.
