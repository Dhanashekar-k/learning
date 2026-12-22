# Word Ladder

**Difficulty:** HARD
**LeetCode Link:** https://leetcode.com/problems/word-ladder
**Topics:** Hash Table, String, Breadth-First Search, Bidirectional Search
**Main Pattern:** BFS for shortest path on an implicit graph, with wildcard-bucket adjacency
**CSV Position:** 37
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given a start word, a target word, and a dictionary. A legal move changes **exactly one
letter** of the current word, and the word you land on must be in the dictionary. We must
return the **number of words** in the shortest chain from start to target, or `0` if no chain
exists.

The details that shape the algorithm:

- **All words have the same length.** `endWord.length == beginWord.length == wordList[i].length`.
  So a move is a *substitution*, never an insertion or deletion. That keeps every word in the
  problem on a single "layer" and makes the neighbour relation trivially symmetric.
- **We return a count of words, not a count of edits.** `"hit" -> "hot" -> "dot" -> "dog" -> "cog"`
  is **5**, not 4. This is the single most common off-by-one in the problem: BFS naturally
  computes edges, and the answer is edges + 1. Start your level counter at 1, not 0.
- **`beginWord` need not be in `wordList`; `endWord` must be.** Read the rules carefully: every
  `s_i` for `1 <= i <= k` must be in `wordList`, and `s_k == endWord`. `s_0 = beginWord` is
  exempt. So `endWord not in wordList` is an immediate `0` — and it is example 2 on the page.
  `beginWord` being *present* in `wordList` is also allowed and must not change the answer.
- **The chain is undirected.** If `u` can become `v` in one edit, `v` can become `u`. That is
  what makes bidirectional search legal later.
- **Constraints:** `1 <= L <= 10` (word length), `1 <= N <= 5000` (dictionary size), lowercase
  letters only (alphabet `A = 26`), `beginWord != endWord`, all dictionary words distinct.

What makes it Hard is not the search — it is that **the graph is not given to you**. You are
handed a bag of words and told what "adjacent" means; turning that definition into a usable
adjacency structure without paying `O(N^2)` is the actual problem. Once the graph exists,
"shortest path in an unweighted graph" is textbook BFS.

Throughout, `N` is the dictionary size, `L` the word length, `A = 26` the alphabet size,
`V` the number of graph nodes (`N` or `N + 1`) and `E` the number of edges.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Reframe it as a graph problem out loud — nodes are words, edges join words at Hamming
   distance 1 — and say that "shortest" plus "unweighted" means BFS, not DFS and not Dijkstra.
2. Nail the return value: number of *words*, so the answer is one more than the number of edits.
3. Point out the two immediate exits: `endWord` missing from the dictionary, and `beginWord`
   possibly being in it.
4. Say that the interesting cost is building adjacency, and give the `O(N^2 * L)` figure for the
   obvious way.

Something you could actually say:

> "This is a shortest-path problem in disguise. Each word is a node, and two words are joined
> if they differ in exactly one position. The edges are unweighted, so BFS gives me the shortest
> chain and I should not reach for Dijkstra or DFS. One thing to fix up front: they want the
> number of words in the sequence, so with `hit -> hot -> dot -> dog -> cog` the answer is 5
> even though that's 4 edits — I'll start my level counter at 1.
>
> Two quick exits: if `endWord` isn't in the dictionary the answer is 0, and `beginWord` doesn't
> have to be in the dictionary, so it's an extra node I add to the graph myself.
>
> The part I actually need to think about is building the adjacency. The obvious way is to
> compare every pair of words, which is about 5000 squared over two — 12.5 million pairs times
> up to 10 character comparisons. That's over a hundred million operations in Python just to
> discover that almost every pair is *not* an edge. Let me start there so we agree it's correct,
> then find a way to get the neighbours of a word without touching the words that aren't
> neighbours."

---

# 3. Clarifying Questions

- **Is the answer the number of words or the number of transformations?** Confirm this even
  though the statement says "number of words" — it costs one sentence and it is the difference
  between passing and failing.
- **Does `beginWord` have to be in `wordList`?** The statement says no; restating it confirms
  you read the rules and prompts you to handle the case where it *is* present.
- **Can `wordList` contain duplicates?** LeetCode guarantees uniqueness. If it did not, a `set`
  handles it for free — worth saying, since it is why converting to a set is the first line.
- **Is the alphabet really just lowercase English?** This decides whether the 26-letter mutation
  approach is viable at all; over a large or unknown alphabet only the bucket approach works.
- **Do I need the path itself, or just its length?** Length here. If they want the path, I keep
  parent pointers; if they want *all* shortest paths, that is a materially harder problem
  (LeetCode 126) and I would want to know before I start.

Do *not* ask whether all words are the same length — the constraint block states it three times.
Instead, *use* it: say that equal lengths mean substitution-only moves, hence a symmetric
neighbour relation and an undirected graph.

**Which constraints actually decide the algorithm:** `N <= 5000` with `L <= 10` is the whole
design brief. The graph has at most 5001 nodes, so BFS itself is nothing. But all-pairs
adjacency is `N^2 * L / 2 ≈ 1.25 * 10^8` character comparisons in interpreted Python — a minute
or so, comfortably a TLE. The wildcard-bucket construction is `N * L^2 = 5 * 10^5`, about 250
times less. Meanwhile `A = 26` and `L <= 10` mean each word has at most `25 * 10 = 250`
neighbours, so `E <= N * 250 / 2 = 625,000` — the graph is sparse and BFS is cheap. The pressure
is entirely on graph *construction*, which is exactly where interviewers expect candidates to
stall.

---

# 4. What Should I Notice?

### "Shortest transformation sequence" over unweighted moves

Every move costs the same — one edit. The moment all edge weights are equal, Dijkstra collapses
into BFS, and BFS is what you should say. DFS is actively wrong here: it will happily find a
900-word path to `cog` and report it, because depth-first search has no notion of "closest".
The words "shortest" and "each step costs one" together are the BFS signature.

### The graph is implicit

Nobody hands you an adjacency list. You get a vertex set (`wordList` plus `beginWord`) and a
*predicate* — `differ in exactly one position`. Implicit-graph problems always split into two
sub-problems: (a) how do I enumerate a node's neighbours, and (b) how do I search. Part (b) is
BFS and takes thirty seconds. Part (a) is the problem. Whenever you see "nodes are defined by a
rule rather than a list", budget your thinking for the neighbour function.

### "Differ by exactly one letter" is a pairwise predicate — and pairwise predicates are the
### enemy

Any relation you can only evaluate on a *pair* forces you to enumerate pairs, which is `O(N^2)`.
The escape hatch is always the same: find a **canonical key** such that two items are related
exactly when they share a key, then group by that key with a hash map in linear time. Group
Anagrams (problem 5 in this list) does it with "sorted letters" as the key. Here the key is the
word with one position blanked out: `hot` and `hat` are neighbours because both map to `h*t`.
Recognising that this is the *same move* as Group Anagrams is worth more than memorising the
`h*t` trick.

### `L <= 10` and `A = 26` are both small, and that gives two different neighbour functions

- Blank out each of the `L` positions → `L` keys per word → group into buckets.
- Or, for each of the `L` positions try all `A` letters → `A * L = 260` candidate strings per
  word → test each for dictionary membership.

Both are linear in `N`. The first costs `O(N * L^2)`, the second `O(A * N * L^2)`. The first is
26× faster and the second uses less memory. Knowing that both exist, and why you picked one,
is a better answer than knowing only one.

### `endWord` must be in `wordList`, and `beginWord` need not be

Two lines of code, both worth stating before you write anything else: an early `return 0`, and
an understanding that `beginWord` is the BFS source whether or not it appears in the dictionary.

---

# 5. Brute-Force Approach

## Intuition

Make the graph explicit, then run the standard algorithm on it. Compare every pair of words; if
they differ in exactly one position, record an edge both ways. Add `beginWord` as an extra node
if it is not already in the list. Then BFS from the start node and return the level at which the
target is dequeued.

(An even more naive first thought is to enumerate *all* transformation sequences by DFS and take
the shortest. That is exponential in the number of simple paths and will not finish on the
official example's bigger siblings. Say it, discard it, and move to the version below — it is a
better baseline because it is at least polynomial and it isolates the real bottleneck.)

## Algorithm

1. If `endWord` is not in `wordList`, return `0`.
2. Build a node list: `wordList`, plus `beginWord` if it is absent.
3. For every pair `(i, j)` with `i < j`, compare the two words position by position and count
   mismatches; if the count is exactly 1, add `j` to `adjacency[i]` and `i` to `adjacency[j]`.
4. BFS from the index of `beginWord` with a level counter starting at 1, marking nodes visited
   as they are enqueued.
5. Return the level when the target index is dequeued; return `0` if the queue drains first.

## Python Code

```python
from collections import deque
from typing import List


class SolutionBrute:
    def ladderLength(self, beginWord: str, endWord: str, wordList: List[str]) -> int:
        if endWord not in wordList:
            return 0

        words = list(wordList)
        if beginWord not in words:
            words.append(beginWord)
        n = len(words)
        position = {word: i for i, word in enumerate(words)}

        def differs_by_one(a: str, b: str) -> bool:
            diff = 0
            for ca, cb in zip(a, b):
                if ca != cb:
                    diff += 1
                    if diff > 1:
                        return False
            return diff == 1

        # Explicit adjacency list built by comparing every pair of words.
        adjacency = [[] for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                if differs_by_one(words[i], words[j]):
                    adjacency[i].append(j)
                    adjacency[j].append(i)

        start, goal = position[beginWord], position[endWord]
        queue = deque([(start, 1)])
        visited = {start}
        while queue:
            node, steps = queue.popleft()
            if node == goal:
                return steps
            for nxt in adjacency[node]:
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append((nxt, steps + 1))

        return 0
```

## Time Complexity

Two phases, and they are wildly unbalanced.

**Construction.** The double loop runs `n(n-1)/2` times with `n = N + 1`. Each `differs_by_one`
call walks the two words in lockstep, doing up to `L` character comparisons before it either
exhausts the word or bails out at the second mismatch. So construction is `O(N^2 * L)`. With
`N = 5000` and `L = 10` that is about `1.25 * 10^8` character comparisons executed by the Python
interpreter — on the order of a minute.

**Search.** Standard BFS: each node is enqueued at most once (visited is set at enqueue time)
and each adjacency entry is scanned once, so `O(V + E)`. Here `V = N + 1 <= 5001` and, since a
word has at most `(A - 1) * L = 250` neighbours, `E <= N * 250 / 2 = 625,000`. That phase runs in
well under a second.

**Total: `O(N^2 * L + V + E)`, dominated entirely by `O(N^2 * L)`.**

## Space Complexity

**O(V + E)** = `O(N * A * L)` in the worst case for the adjacency lists, plus `O(N)` for the
index map, the visited set and the queue. With the bounds above that is at most a few hundred
thousand integers — memory is not the problem here; time is.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is very specific and very large: **we compute, and then discard, the fact that
12.4 of those 12.5 million pairs are not edges.**

In a dictionary of 5000 ten-letter words, a randomly chosen pair almost never differs in exactly
one position — it differs in nine or ten. `differs_by_one` bails out after two mismatches, so it
is fast per call, but it is called `1.25 * 10^8` times to produce at most `625,000` edges. Over
99.5% of the work produces the answer "no".

There is a second, subtler waste inside those comparisons. When we test `hot` against `hat`,
`hit`, `hut`, `hbt`, ... we re-verify that position 0 is `h` and position 2 is `t` every single
time. The same prefix and suffix agreement is re-established once per candidate rather than once,
period. That repetition is the thread to pull on.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Frame it as a question the brute force keeps asking: *"is `u` a neighbour of `v`?"* It asks this
`Θ(N^2)` times and gets "no" almost every time. Each individual answer is cheap; the problem is
the sheer number of questions.

Underneath that, the repetition is structural. Consider the bucket of words that all look like
`h?t`: `hat`, `hit`, `hot`, `hut`. The brute force discovers this group by testing all six pairs
among them, and in each test it re-checks that position 0 matches and position 2 matches. The
shared structure — "these words agree everywhere except position 1" — is a property of the
*group*, discovered once per *pair*.

That is exactly the signature of a problem that wants grouping instead of pairing.

## What information do I wish I had?

> "Given a word `w` and a position `i`, I wish I could ask directly: *which dictionary words
> agree with `w` everywhere except at position `i`?* — and get an answer whose cost is
> proportional to how many such words there are, not to how many words exist."

Notice how much stronger that wish is than "I wish comparison were faster". It asks for a
*lookup*, not a *scan*. And whenever a wish is phrased as "give me the group that matches this
description", the granting mechanism is a hash map keyed by the description.

## What data structure or technique provides that?

**Rewrite the pairwise predicate as a shared key.**

Define `pattern(w, i)` = the word `w` with position `i` replaced by `*`. Then:

> `u` and `v` differ in exactly one position **iff** there exists an `i` with
> `pattern(u, i) == pattern(v, i)` and `u != v`.

Both directions are immediate. If they differ only at position `i`, blanking that position makes
them identical. Conversely, if blanking position `i` makes them identical, they agree at every
other position, so they differ at most at `i` — either in exactly one position, or nowhere at
all (in which case `u == v`). That `u == v` case is a self-loop and is harmless: a word is
always in its own buckets, and BFS skips it because it is already visited.

So build a hash map:

```
buckets["h*t"] = ["hat", "hit", "hot", "hut"]
buckets["*ot"] = ["hot", "dot", "lot"]
...
```

by walking each word once and appending it to its `L` buckets. Then the neighbours of `w` are
exactly the union of `buckets[pattern(w, i)]` over `i = 0 .. L-1`.

This is the same manoeuvre as Group Anagrams: a relation you could only test pairwise becomes an
equality of derived keys, and grouping by a key is linear. The difference is that here each item
belongs to `L` groups instead of one, because there are `L` different ways to be a neighbour.

**Why this is cheap, in numbers.** Building the map touches each word `L` times, and each touch
constructs and hashes a length-`L` string: `O(N * L^2)` = `5000 * 100 = 5 * 10^5` character
operations. Compare with the brute force's `N^2 * L / 2 ≈ 1.25 * 10^8`. That is a factor of
**250** on the stated constraints — and unlike the brute force, the factor grows with `N`:
`N^2 * L` versus `N * L^2` means the gap widens linearly in `N`.

**A bound worth knowing:** every bucket holds at most `A = 26` words, because a pattern fixes
`L - 1` positions and only the starred one can vary. So no bucket can ever degenerate into a
giant list, and scanning a bucket is `O(26)` = `O(1)` for this alphabet.

**The alternative granting mechanism**, worth naming in the interview: instead of grouping, *
generate*. For each word, for each position, for each of the 26 letters, form the mutated string
and test it against a `set` of dictionary words. That is `A * L` candidates per word, each
costing `O(L)` to build and hash, so `O(A * N * L^2)`. It needs no extra map beyond the word set,
so its memory is `O(N * L)` rather than `O(N * L^2)`. It is 26× slower in theory and often fine
in practice. Pick buckets when the alphabet is large or unknown; pick mutation when memory is
tight. (The bidirectional solution in section 21 uses mutation, for reasons explained there.)

## What complexity does that remove?

- **Construction drops from `O(N^2 * L)` to `O(N * L^2)`** — the quadratic in `N` is gone
  entirely, replaced by a quadratic in `L`, and `L <= 10`.
- **Neighbour enumeration becomes output-sensitive.** Instead of scanning all `N` words to find
  the ≤250 neighbours of a word, we do `L` hash lookups and read only actual neighbours.
- **BFS itself is unchanged** — it was never the bottleneck. `O(V + E)` with `V <= 5001` and
  `E <= 625,000`.

Total: `O(N^2 * L)` → `O(N * L^2)`. On the constraints, roughly a minute → a few milliseconds.

One extra constant-factor trick falls out of the structure. After BFS has scanned
`buckets[pattern]` once, every word in that bucket is either visited or was the target we
returned on. So the bucket can never produce a new word again, and we can empty it. That does
not change the asymptotics — bucket sizes are already bounded by 26 — but it means the total
bucket-scanning work across the whole BFS is bounded by the total bucket *content*, `N * L`,
rather than by `26 * N * L`. It is worth a line of code and one sentence of justification;
it is not worth claiming as an asymptotic improvement.

---

# 7. Optimal Approach

## Core Idea

Do not build a graph. Build an **index** — `pattern -> words` — and let BFS query it on demand.
Then run textbook BFS from `beginWord` with a level counter that starts at 1 (because the answer
counts words, and `beginWord` is the first word). Mark words visited **when you enqueue them**,
not when you dequeue them. Return the counter when `endWord` comes off the queue; return `0` if
the queue empties.

## Why This Works

Two independent facts, and it helps to keep them separate.

**The index describes the right graph.** By the equivalence in section 6, the union of a word's
`L` buckets is exactly its neighbour set (plus itself, which BFS filters out via `visited`). So
querying the index is indistinguishable from consulting a correctly built adjacency list — we
have only changed *when* the adjacency is computed, not *what* it is.

**BFS on an unweighted graph yields shortest paths.** The queue processes nodes in
non-decreasing order of distance from the source; the first time a node is enqueued is
necessarily along a shortest path, because any shorter path would have reached it from an
earlier level. Since every edge here costs exactly one word, "fewest edges" is "fewest words
minus one", which is what we report.

`beginWord` needs no special treatment either way. If it is absent from `wordList` it is simply
the source of the search and never appears in a bucket — fine, because we never need to *find*
it. If it is present, it appears in its own buckets, but it is in `visited` before the loop
starts, so it is skipped. Both cases produce the same answer.

## Invariant

**At the top of every iteration of the `while queue:` loop:**

- `visited` is exactly the set of words that have ever been enqueued, and for each of them the
  `steps` value stored alongside is the true minimum number of words in a transformation
  sequence from `beginWord` to that word.
- The queue holds words in non-decreasing order of `steps`, and contains at most two distinct
  `steps` values, which differ by 1. (This is what makes the "first dequeue is the shortest"
  claim true.)
- Every word that has been dequeued has had all `L` of its patterns processed, so every one of
  its neighbours is already in `visited`.
- For every pattern `p` already processed, `buckets[p]` is empty and every word that was in it
  is in `visited`.

That last clause is the justification for emptying buckets: an emptied bucket can never withhold
an unvisited word, because it had none left to withhold.

---

# 8. Step-by-Step Optimal Algorithm

1. Convert `wordList` to a `set` called `word_set`. Do this first — membership tests on a list
   are `O(N)` and would silently reintroduce a quadratic factor.
2. If `endWord` is not in `word_set`, return `0`. Every word of the sequence after the first must
   be in the dictionary, and the last one is `endWord`.
3. Let `length = len(beginWord)`.
4. Build `buckets`, a `defaultdict(list)`. For every `word` in `word_set` and every position `i`
   in `0 .. length-1`, append `word` to `buckets[word[:i] + "*" + word[i+1:]]`.
5. Initialise a `deque` containing the single pair `(beginWord, 1)` — the counter starts at 1
   because `beginWord` itself is the first word of the sequence. Initialise
   `visited = {beginWord}`.
6. While the queue is non-empty:
   1. Pop `(word, steps)` from the **left**.
   2. If `word == endWord`, return `steps`.
   3. For each position `i` in `0 .. length-1`:
      1. Form `pattern = word[:i] + "*" + word[i+1:]`.
      2. For each `neighbour` in `buckets[pattern]`: if it is not in `visited`, add it to
         `visited` and append `(neighbour, steps + 1)` to the queue.
      3. Set `buckets[pattern] = []` — every word in it is now visited, so it can never
         contribute again.
7. If the loop ends, no chain exists: return `0`.

---

# 9. Optimal Python Solution

```python
from collections import defaultdict, deque
from typing import List


class Solution:
    def ladderLength(self, beginWord: str, endWord: str, wordList: List[str]) -> int:
        word_set = set(wordList)
        if endWord not in word_set:
            return 0

        length = len(beginWord)

        # pattern "h*t" -> every dictionary word matching it. Two words are
        # neighbours exactly when they share at least one pattern.
        buckets = defaultdict(list)
        for word in word_set:
            for i in range(length):
                buckets[word[:i] + "*" + word[i + 1:]].append(word)

        queue = deque([(beginWord, 1)])
        visited = {beginWord}

        while queue:
            word, steps = queue.popleft()
            if word == endWord:
                return steps
            for i in range(length):
                pattern = word[:i] + "*" + word[i + 1:]
                for neighbour in buckets[pattern]:
                    if neighbour not in visited:
                        visited.add(neighbour)
                        queue.append((neighbour, steps + 1))
                # Everything in this bucket is now visited, so it will never
                # produce a new word again. Emptying it keeps the total work linear.
                buckets[pattern] = []

        return 0
```

---

# 10. Optimal Complexity

## Time Complexity

**O(N * L^2)**, where `N = len(wordList)` and `L` is the common word length.

Derived:

- **Building the index.** The outer loop runs `N` times, the inner `L` times. Each iteration
  builds a string of length `L` by slicing and concatenation (`O(L)`), hashes it (`O(L)`), and
  appends a reference (`O(1)` amortized). So `N * L * O(L) = O(N * L^2)`. With
  `N = 5000, L = 10` that is `5 * 10^5` character operations.
- **BFS node work.** Each word is enqueued at most once — `visited` is set at enqueue time — so
  each is dequeued at most once. `V = N + 1`. For each dequeued word we build `L` patterns at
  `O(L)` each: `O(L^2)` per word, `O(N * L^2)` overall.
- **BFS bucket scanning.** The total content across all buckets is exactly `N * L` word
  references. Because a bucket is emptied immediately after it is scanned, each reference is
  examined at most once across the whole run: `O(N * L)`. (Without emptying, a bucket of size
  `b` could be scanned `b` times, but `b <= A = 26`, so the bound would be `O(A * N * L)` — worse
  by a constant, not asymptotically.)

**Total: `O(N * L^2)`**, roughly `5 * 10^5` operations at the stated limits.

Note what the customary "`O(V + E)`" answer hides here. `V = N + 1` and `E <= N * (A-1) * L / 2`,
so `O(V + E)` is `O(N * A * L)` — but that shorthand ignores the cost of *constructing* the
implicit graph and the fact that each "vertex" is an `L`-character string that must be hashed.
Saying `O(N * L^2)` and explaining where each factor comes from is the answer that shows you
understand which phase dominates.

## Space Complexity

**O(N * L^2)**, dominated by the index. There are at most `N * L` distinct pattern keys, and
each key is a string of `L` characters, so the keys alone hold `O(N * L^2)` characters. The
bucket *values* are `N * L` references to existing strings, `O(N * L)`. On top of that:
`word_set` and `visited` are `O(N)` references, and the queue holds at most `O(N)` pairs.

With `N = 5000, L = 10` the index has up to 50,000 keys of 10 characters — a few megabytes in
CPython, comfortably fine. If memory were the binding constraint, the 26-letter mutation variant
gets the same time bound up to a 26× constant with only `O(N * L)` space.

---

# 11. Why Is This Optimal?

**BFS is optimal for the search itself.** For unweighted shortest path you cannot do better than
looking at each vertex and edge a constant number of times: `Ω(V + E)`. Any algorithm that
skipped an edge could be fooled by an adversary who routes the shortest path through it. BFS is
`O(V + E)`, so the search phase is optimal up to constants.

**Construction is close to optimal, but not provably tight — and it would be overclaiming to say
otherwise.** The input itself is `Θ(N * L)` characters, so `Ω(N * L)` is a floor. We spend
`O(N * L^2)`, a factor of `L` above it. That factor is real: we build `L` distinct length-`L`
keys per word and hash each one. It can be shaved — rolling hashes let all `L` patterns of a word
be derived in `O(L)` total instead of `O(L^2)` — but that is a constant-factor engineering
optimisation with hash-collision correctness caveats, not interview material, and with `L <= 10`
it buys nothing measurable.

So the honest statement is: **this is the standard interview-optimal solution.** It removes the
`N^2` term, which is the thing the constraints actually punish, and the remaining `L^2` is
bounded by 100. The named tradeoff is memory: `O(N * L^2)` for the index, which the mutation
variant avoids at a 26× time cost, and which bidirectional search (section 21) does not reduce
but does make the *search* dramatically cheaper.

---

# 12. Correctness Reasoning

**The neighbour relation is computed exactly.** Proved in section 6: `u` and `v` share a pattern
iff they agree on all but at most one position. The "at most" admits `u == v`, which produces a
self-loop; BFS ignores it because `u` is already in `visited` when its own buckets are scanned.
No genuine edge is missed, because every pair differing at position `i` lands in the same
`pattern(·, i)` bucket by construction.

**BFS reports the true minimum.** By the invariant in section 7, the queue is ordered by
non-decreasing `steps` and holds at most two adjacent levels. A word is enqueued the first time
any already-dequeued word reaches it, i.e. at the smallest possible level; enqueuing it again
later is prevented by `visited`. Hence when `endWord` is dequeued, its `steps` is the minimum
over all transformation sequences. Since `steps` starts at 1 for `beginWord` and increases by 1
per edge, `steps` counts *words*, which is what the problem asks for.

**The early exit is sound.** If `endWord` is not in `word_set`, then no valid sequence exists,
because the rules require `s_k = endWord` and every `s_i` with `i >= 1` to be in `wordList`.
Returning `0` is correct without any search.

**Emptying buckets loses nothing.** Immediately after the inner `for` over `buckets[pattern]`
completes, every word that was in it has been added to `visited` (or the function already
returned). A later scan of that same bucket would therefore find only visited words and enqueue
nothing. Setting it to `[]` is observationally equivalent and strictly cheaper.

**`beginWord` is handled in both cases.** If it is absent from `wordList`, it appears in no
bucket, which is harmless: we only ever look words *up*, and `beginWord` is the source we start
from. If it is present, it appears in its own buckets but is in `visited` before the loop, so it
is never re-enqueued and never inflates a level count.

**It terminates.** `visited` only grows and is bounded by `N + 1`. A word is appended to the
queue only at the moment it is added to `visited`, so at most `N + 1` items are ever enqueued and
each is dequeued once. The `while` therefore runs at most `N + 1` times.

**Unreachable targets return 0.** If no chain exists, the BFS exhausts the connected component
containing `beginWord` without ever dequeuing `endWord`, the queue empties, and the final
`return 0` fires.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `endWord` absent from `wordList` | `begin="hit"`, `end="cog"`, list `["hot","dot","dog","lot","log"]` → `0` | Running a full BFS and then returning the level of a word that was never a legal destination | Explicit `endWord not in word_set` check before anything else |
| `endWord` one edit from `beginWord` | `begin="hit"`, `end="hot"`, list `["hot"]` → `2` | Returning `1` — the edit count instead of the word count | `steps` starts at 1 for `beginWord` and is incremented on enqueue, so `hot` carries 2 |
| `beginWord` present in `wordList` | list `["hit","hot","dot","dog","lot","log","cog"]` → still `5` | Enqueuing `beginWord` a second time from its own bucket, or adding a phantom level | `visited = {beginWord}` before the loop, so its own bucket entry is skipped |
| `endWord` present but unreachable | `begin="hit"`, `end="cog"`, list `["hot","cog"]` → `0` | Returning a number just because `endWord` is in the dictionary | BFS exhausts the component, queue drains, `return 0` |
| Word length 1 | `begin="a"`, `end="c"`, list `["a","b","c"]` → `2` | Pattern construction that assumes `L >= 2`; or assuming a bucket must be small | Every word maps to the single pattern `"*"`, so one bucket holds all of them — still correct, and still ≤26 entries |
| Several chains of different lengths | `begin="hot"`, `end="dog"`, list `["hot","dog","dot"]` → `3` | DFS returning the first path found rather than the shortest | BFS explores level by level; the first time `endWord` is dequeued is via a shortest chain |
| Dead-end branches | `begin="red"`, `end="tax"`, list `["ted","tex","red","tax","tad","den","rex","pee"]` → `4` | Marking visited at dequeue instead of enqueue, so words are enqueued once per incoming edge | `visited.add` happens at enqueue, so each word enters the queue at most once |
| Maximum size | `N = 5000`, `L = 10` | `O(N^2 * L)` all-pairs adjacency — about `1.25 * 10^8` comparisons, a guaranteed TLE | Index build is `O(N * L^2) = 5 * 10^5` |
| `beginWord == endWord` | Excluded by the constraints | The "return `steps + 1` the moment you generate `endWord`" variant reports `2` instead of `1` | This formulation tests on *dequeue*, so it would report `1` if `endWord` is in the list and `0` otherwise. Off-spec either way — state the assumption rather than coding around it |

---

# 14. Dry Run the Optimal Solution

`beginWord = "hit"`, `endWord = "cog"`,
`wordList = ["hot","dot","dog","lot","log","cog"]`.

The index built in step 4 (bucket order within a list depends on set iteration order; it does not
affect the result):

```
*ot -> [hot, dot, lot]      *og -> [dog, log, cog]
h*t -> [hot]                d*t -> [dot]        d*g -> [dog]
ho* -> [hot]                do* -> [dot, dog]
l*t -> [lot]                l*g -> [log]
lo* -> [lot, log]           c*g -> [cog]        co* -> [cog]
```

BFS, starting from `("hit", 1)` with `visited = {hit}`:

| dequeued | steps | patterns queried | new words enqueued | queue after |
| -------- | ----: | ---------------- | ------------------ | ----------- |
| hit | 1 | `*it` (empty), `h*t` → [hot], `hi*` (empty) | hot @ 2 | (hot, 2) |
| hot | 2 | `*ot` → [hot, dot, lot], `h*t` (emptied), `ho*` → [hot] | dot @ 3, lot @ 3 | (dot, 3), (lot, 3) |
| dot | 3 | `*ot` (emptied), `d*t` → [dot], `do*` → [dot, dog] | dog @ 4 | (lot, 3), (dog, 4) |
| lot | 3 | `*ot` (emptied), `l*t` → [lot], `lo*` → [lot, log] | log @ 4 | (dog, 4), (log, 4) |
| dog | 4 | `*og` → [dog, log, cog], `d*g` → [dog], `do*` (emptied) | cog @ 5 | (log, 4), (cog, 5) |
| log | 4 | `*og` (emptied), `l*g` → [log], `lo*` (emptied) | — | (cog, 5) |
| cog | 5 | — (`word == endWord`, return immediately) | — | — |

Return **5**, matching `hit -> hot -> dot -> dog -> cog`.

Three things the trace makes visible. `hit` is not in the dictionary, so no bucket contains it —
that costs nothing, because we only ever *look up* neighbours. When `log` is processed at level
4, both `*og` and `lo*` are already empty, so it does almost no work — that is the bucket
emptying paying off. And `cog` is discovered at level 4 (while expanding `dog`) but reported at
level 5 when it is dequeued; the level it was *enqueued* with is what carries the answer.

---

# 15. How I Would Explain This While Coding

> "First I turn `wordList` into a set, because I'm about to do a lot of membership tests and
> `in` on a list is linear. Then the cheap exit: if `endWord` isn't in the set, there's no legal
> final word, so return 0.
>
> Now the part that matters. I need neighbours, and 'differs by one letter' is a pairwise test —
> testing all pairs is 5000 squared times the word length, over a hundred million operations, so
> that's out. Instead I turn the pairwise relation into a shared key: for each word I blank out
> each position in turn, so `hot` gives me `*ot`, `h*t`, `ho*`, and I file the word under each of
> those. Two words are neighbours exactly when they land in the same bucket. That's `N` times `L`
> keys, each costing `L` to build and hash — five hundred thousand operations instead of a
> hundred million.
>
> Then it's ordinary BFS. Queue of `(word, level)` starting at level 1, because they want the
> number of words and `beginWord` is the first one. I mark words visited when I *enqueue* them,
> not when I dequeue — otherwise the same word gets pushed once per incoming edge and the queue
> blows up. For each word I regenerate its `L` patterns, look each one up, and push whatever's
> unvisited at level plus one. Once I've read a bucket I empty it: everything in it is visited
> now, so it can never give me anything new, and that keeps the total scanning work linear.
>
> When `cog` comes off the queue I return its level. If the queue drains first, there's no chain
> and I return 0. That's `O(N * L^2)` time and `O(N * L^2)` space for the index."

---

# 16. How I Should Code It in an Interview

1. `word_set = set(wordList)` on line one, and say why: `in` on a list is `O(N)`.
2. The `endWord not in word_set` guard on line two.
3. Build the index in a plain double loop into a `defaultdict(list)`. Write
   `word[:i] + "*" + word[i + 1:]` and do not try to be clever about it — a `bytearray` or a
   `list` of characters is more code, more bugs, and no faster at `L = 10`.
4. `queue = deque([(beginWord, 1)])` and `visited = {beginWord}` on adjacent lines, so the
   "counter starts at 1" and "source is pre-visited" decisions are visible together.
5. The BFS loop: `popleft`, target test, pattern loop, neighbour loop, empty the bucket.
6. `return 0` after the loop.

Order-of-operations traps that actually bite here:

> **Mark words visited when you *enqueue*, not when you *dequeue*.** This is the classic BFS bug
> and it is worse than it looks. With dequeue-marking, a word with `k` unvisited predecessors in
> the same level gets pushed `k` times; on a dense dictionary the queue grows by a large constant
> factor per level and the run degenerates badly. Enqueue-marking guarantees each word enters the
> queue exactly once.

> **Start the level counter at 1, not 0.** The answer is the number of *words*. If you start at 0
> you will return 4 for the official example and spend five minutes hunting a "logic bug" that is
> really a reading bug.

> **Convert `wordList` to a set before the loop, not inside it.** `if candidate in wordList` on a
> list is `O(N)`, and putting it inside a loop that already runs `O(N * L)` times restores the
> quadratic you just worked to remove — while still *looking* linear.

> **Do not add `beginWord` to the buckets "just to be safe".** It is the source; you never need
> to look it up. It is harmless if it is there naturally (because it was in `wordList`), but
> adding it deliberately signals you have not thought about which direction the lookups go.

> **Empty the bucket *after* the inner loop finishes, not during it.** Mutating a list while
> iterating over it in Python skips elements silently.

> **Return `steps`, not `steps + 1`, when you test on dequeue.** Whichever convention you pick —
> test on dequeue and return `steps`, or test at generation time and return `steps + 1` — pick
> one and be consistent. Mixing them is how you end up off by one in only some cases.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
beginWord = "hit", endWord = "cog", wordList = ["hot","dot","dog","lot","log","cog"]
Expected: 5
The official happy path with two symmetric routes (via dot/dog and via lot/log). Catches the
off-by-one (returning 4) and catches DFS-style search that reports a longer path.
```

```text
beginWord = "hit", endWord = "cog", wordList = ["hot","dot","dog","lot","log"]
Expected: 0
endWord missing from the dictionary. Catches a missing early-exit that would otherwise BFS the
whole component and return whatever level it happened to reach.
```

```text
beginWord = "hit", endWord = "hot", wordList = ["hot"]
Expected: 2
Single edit, and beginWord is NOT in wordList. Catches returning 1 (edge count), and catches an
implementation that requires beginWord to be a dictionary node.
```

```text
beginWord = "hit", endWord = "cog", wordList = ["hit","hot","dot","dog","lot","log","cog"]
Expected: 5
Same as test 1 but with beginWord present in the dictionary. Catches enqueueing the source twice
or inserting a phantom level, both of which would return 6.
```

```text
beginWord = "hit", endWord = "cog", wordList = ["hot","cog"]
Expected: 0
endWord is present but unreachable — "hot" and "cog" differ in all three positions. Catches an
implementation that treats "endWord is in the list" as "endWord is reachable".
```

```text
beginWord = "a", endWord = "c", wordList = ["a","b","c"]
Expected: 2
Word length 1, so every word maps to the single pattern "*". Catches pattern construction that
assumes L >= 2, and confirms the algorithm survives a bucket containing every word.
```

---

# 18. Common Interview Mistakes

- **Returning the number of edits instead of the number of words.** Four out of five wrong
  submissions on this problem are off by exactly one.
- **Using DFS.** It finds *a* transformation sequence, not the shortest, and on a dense
  dictionary it will not finish. If you say "DFS with memoisation", note that shortest-path
  memoisation over a cyclic graph is not straightforward — BFS is the right tool and it is
  shorter to write.
- **Marking visited on dequeue rather than enqueue**, causing the same word to be queued once per
  incoming edge.
- **Building all-pairs adjacency** and being surprised by the TLE. It is correct; it is just
  `1.25 * 10^8` comparisons.
- **Leaving `wordList` as a list and calling `in` on it** inside the search. This is the sneaky
  one: the code looks linear and runs quadratic.
- **Forgetting the `endWord in wordList` check.** Example 2 exists precisely to catch this.
- **Assuming `beginWord` is in `wordList`** and indexing into a structure that does not contain
  it, or refusing to start the search.
- **Removing words from the dictionary as you visit them, but doing it at the wrong time.**
  Deleting on dequeue rather than on enqueue reintroduces the duplicate-enqueue bug in a
  different costume.
- **Generating neighbours by mutating letters but forgetting to skip the original letter.** Not a
  correctness bug (the word is already visited) but it wastes `L` lookups per word and confuses
  the complexity discussion.
- **Claiming `O(V + E)` and stopping there.** It is not wrong, but it hides the dominant cost —
  building the implicit graph — and hides the fact that "comparing two vertices" is `O(L)`, not
  `O(1)`. Name the phases.
- **Reaching for Dijkstra or A\* unprompted.** All edges cost 1, so Dijkstra degenerates to BFS
  with an unnecessary heap and a `log` factor. (A\* with Hamming distance to `endWord` is
  actually admissible and is a good *follow-up* answer — just not the first answer.)

---

# 19. Pattern Recognition

## Main Pattern

**BFS for shortest path on an implicit graph, with adjacency supplied by a hash index of
wildcard patterns** — a pairwise "differs by one" predicate rewritten as a shared canonical key.

## What clues should make me think of it?

- **"Shortest" plus "each move costs the same".** Equal-cost moves means BFS. The moment moves
  have different costs it becomes Dijkstra; the moment there are negative costs it becomes
  Bellman-Ford. Read the cost model first.
- **The nodes are described by a rule, not listed as a graph.** "States reachable in one move",
  "configurations one swap apart", "words one letter apart" — all implicit graphs. Split the
  problem into *neighbour function* and *search*, and expect the neighbour function to be the
  hard half.
- **A relation you can only evaluate on a pair.** That forces `O(N^2)` unless you can turn it
  into a key that related items share. "Differs in one position" → blank that position.
  "Is an anagram of" → sort the letters. "Has the same remainder" → the remainder itself. This
  key-canonicalisation move is the single most reusable idea in the file.
- **A small alphabet and a short item length.** `A * L` or `L^2` per item is affordable, which is
  what makes generating or grouping neighbours viable at all.

## When should I NOT use this pattern?

- **When moves have unequal costs** — use Dijkstra. BFS's whole correctness argument is that all
  edges are the same length.
- **When you need every shortest path, not one length.** BFS gives you the distance; enumerating
  all shortest paths requires building the level DAG and backtracking through it (LeetCode 126).
  Naively reusing a global `visited` will prune away alternate shortest paths.
- **When the state space is huge or infinite** — plain BFS runs out of memory before it runs out
  of time. Then you want bidirectional search, A\* with an admissible heuristic, or iterative
  deepening.
- **When the graph is dense enough that `E ≈ N^2`** — then all-pairs adjacency is not wasteful,
  because you genuinely need all those edges, and the bucket index just adds overhead.
- **When neighbours cannot be canonicalised.** If "adjacent" meant "edit distance ≤ 2", there are
  `O(L^2)` blanking patterns per word and the index grows accordingly; at edit distance `k` the
  trick stops paying.

## Related pattern

**Group Anagrams** (problem 5 in this list) is the same key-canonicalisation move without the
graph: a pairwise relation becomes a hash key and grouping becomes linear. **Rotting Oranges**
(problem 8) and **Course Schedule** (problem 13) are the same BFS machinery on graphs you are
handed explicitly — worth comparing, because they show how little of this problem is actually the
search. The closest sibling is **Open the Lock** (LeetCode 752), which is Word Ladder with
`L = 4` and a digit alphabet, and where the neighbour function is generated rather than indexed
because the state space is enumerable but the "dictionary" is not.

---

# 20. Interview Follow-Ups

**"Can you make the search faster?"**
Bidirectional BFS — expand from both ends and stop when the frontiers touch. Same worst-case
bound, but the practical saving is large. Full treatment and code in section 21.

**"Return the actual sequence, not just its length."**
Store a `parent` map alongside `visited`, writing `parent[neighbour] = word` at enqueue time,
then walk backwards from `endWord` and reverse. Cost is an extra `O(N)` map and an `O(answer)`
reconstruction — the search is unchanged.

**"Return *all* shortest sequences."**
That is LeetCode 126, and it is genuinely harder. Run BFS level by level to compute each word's
distance, but instead of a single parent keep a list of *all* predecessors at distance `d-1`;
crucially, only remove a level's words from the dictionary after the entire level is processed,
otherwise you destroy alternate shortest paths. Then DFS backwards through that predecessor DAG.
The output can be exponentially large, so the complexity is `O(N * L^2 + output)`.

**"What if insertions and deletions were allowed too?"**
Words would no longer share a length, and the neighbour relation becomes edit distance 1. The
pattern trick still works but you need deletion masks as well as substitution masks — for a word
of length `L` that is `L` substitution patterns plus `L` deletion patterns, and a word of length
`L` is adjacent to a word of length `L+1` when one of its deletion patterns matches. Index size
roughly doubles; the search is unchanged.

**"What if the dictionary had a million words?"**
The index becomes the memory bottleneck (`N * L` keys of length `L`). Switch to the 26-letter
mutation variant: `O(A * N * L^2)` time but only `O(N * L)` memory, since it needs nothing beyond
the word set. Combine it with bidirectional search so that the number of words actually expanded
stays small.

**"Could you use A\*?"**
Yes, and it is a genuinely good answer here. The Hamming distance from the current word to
`endWord` is an **admissible** heuristic: each move fixes at most one mismatched position, so the
number of remaining moves is at least the number of mismatched positions. It never overestimates,
so A\* with that heuristic returns the true shortest path while expanding far fewer nodes than
plain BFS on long words. The cost is a heap (`log` factor) and more code — mention it, do not open
with it.

**"What if transformations had different costs?"**
Then BFS is invalid and you need Dijkstra with a priority queue, `O((V + E) log V)`. This is the
question that checks whether you know *why* BFS worked, rather than that it worked.

---

# 21. Alternative Optimal Approach

**Bidirectional BFS.**

Search forward from `beginWord` and backward from `endWord` simultaneously, always expanding
whichever frontier is currently smaller, and stop the moment a word generated by one side is
already in the other side's frontier.

```python
import string
from typing import List


class SolutionBidirectional:
    def ladderLength(self, beginWord: str, endWord: str, wordList: List[str]) -> int:
        word_set = set(wordList)
        if endWord not in word_set:
            return 0

        length = len(beginWord)
        front = {beginWord}
        back = {endWord}
        visited = {beginWord, endWord}
        steps = 1

        while front and back:
            if len(front) > len(back):
                front, back = back, front

            next_front = set()
            for word in front:
                for i in range(length):
                    prefix, suffix = word[:i], word[i + 1:]
                    for letter in string.ascii_lowercase:
                        candidate = prefix + letter + suffix
                        if candidate in back:
                            return steps + 1
                        if candidate in word_set and candidate not in visited:
                            visited.add(candidate)
                            next_front.add(candidate)
            front = next_front
            steps += 1

        return 0
```

**Why it is legal.** The graph is undirected — `u` reaches `v` in one edit iff `v` reaches `u` —
so a backward search from `endWord` explores exactly the same edges as a forward search would.
And `endWord` is known up front, which is the other precondition; bidirectional search is
unavailable when the goal is a *property* rather than a specific node.

**Why it is faster.** If the branching factor is `b` and the answer is `d` edges away,
unidirectional BFS touches roughly `b^d` nodes while two searches meeting in the middle touch
roughly `2 * b^(d/2)`. With `b` up to 250 here, halving the exponent is an enormous practical
saving even though the worst-case bound is unchanged at `O(N * L^2)` (you can still be forced to
touch the entire dictionary when no path exists).

**Why it uses letter mutation rather than pattern buckets.** The bucket-emptying optimisation
depends on "everything I just scanned is now visited by *the* search" — with two searches that
claim is no longer true, and keeping two independent bucket maps costs more than it saves. So
this version generates the `A * L` candidates directly and tests them against `word_set`. It also
means the bidirectional version needs only `O(N * L)` memory, which is a second, independent
advantage.

**Why the level accounting is `steps + 1`.** Maintain the reading: `front` sits `a` edges from
its origin, `back` sits `b` edges from its origin, and `steps == a + b + 1`. When a word
generated from `front` (so `a + 1` edges from the forward origin) is found inside `back` (`b`
edges from the backward origin), the full chain has `a + 1 + b` edges and therefore `a + b + 2`
words, which is `steps + 1`. Each round increments exactly one of `a` or `b`, so `a + b` grows by
one per round and chain lengths are examined in strictly increasing order — that is why the first
meeting found is the shortest.

**The subtle part, worth stating if asked:** `visited` is shared between the two directions, which
looks dangerous. It is safe *only because* the `candidate in back` test happens **before** the
`candidate not in visited` test. If you reorder those two lines, a word claimed by one side can
hide the meeting point from the other and the function silently returns a too-large answer or 0.

**Which one to write in an interview:** the section 9 version. It is shorter, its correctness
argument is one sentence ("BFS on an unweighted graph"), and it is much harder to get subtly
wrong. Bring up bidirectional search when asked to optimise, and be ready to explain the level
accounting — that is where it is easy to look shaky.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** BFS shortest path on an implicit graph; wildcard buckets (`h*t`) supply adjacency
**Brute Force:** Compare every pair of words to build an explicit adjacency list, then BFS
**Brute Time:** O(N² · L) — about 1.25 × 10⁸ comparisons at N = 5000, L = 10, and over 99% of
them answer "not an edge"
**Bottleneck:** "Differs by one letter" is a pairwise predicate, so it forces pair enumeration
**Key Insight:** Rewrite the pairwise predicate as a shared key — `u` and `v` are neighbours iff
blanking some position makes them identical — so grouping by `pattern` replaces comparing by
pairs (same move as Group Anagrams)
**Optimal Algorithm:** Index `word[:i] + "*" + word[i+1:] -> [words]`; BFS from `beginWord` with
the level starting at **1**; mark visited on enqueue; empty each bucket after scanning it
**Optimal Time:** O(N · L²) — N·L keys, each O(L) to build and hash; ≈ 5 × 10⁵ operations
**Optimal Space:** O(N · L²) for the index keys (mutation variant: O(N · L))
**Invariant:** `visited` = every word ever enqueued, each carrying its true minimum word count;
the queue holds at most two consecutive levels
**Main Edge Case:** `endWord` not in `wordList` → 0 (and `beginWord` need not be in it)
**Main Coding Trap:** Level counter starts at 1 (words, not edits), and mark visited **on
enqueue**, not on dequeue

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files, no
notebooks. Searching by title, by LeetCode slug (`word-ladder`), by normalised filename and by
folder name found no implementation.

If code turns up here later, five checks settle it quickly: (a) does it return the **word** count
(level starting at 1) rather than the edit count, (b) does it mark words visited at **enqueue**
time, (c) does it check `endWord in wordList` before searching, (d) is `wordList` converted to a
`set` before any membership test inside a loop — a list `in` there quietly restores the `O(N²)`
it was supposed to remove — and (e) if it uses bidirectional search, does the `candidate in back`
test come *before* the `visited` test, since reversing those two lines produces a wrong answer
only on specific graphs and will pass the official examples.
