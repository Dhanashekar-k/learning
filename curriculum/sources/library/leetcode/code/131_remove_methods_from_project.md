# Remove Methods From Project

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/remove-methods-from-project
**Topics:** Depth-First Search, Breadth-First Search, Graph
**Main Pattern:** Directed-graph reachability from a single source, plus a one-pass incoming-edge boundary check
**CSV Position:** 131
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We have a codebase with `n` methods labelled `0 … n-1`. `invocations` is a list of directed
edges: `[a, b]` means "method `a` contains a call to method `b`". One method, `k`, is known to
be buggy.

Two definitions carry the whole problem:

- **Suspicious** = `k` itself, plus everything `k` can reach by following call edges, at any
  depth. "Directly or indirectly" is the statement's own phrasing, and it is the textbook
  definition of *reachability in a directed graph from a single source*.
- **Removable** = the suspicious set can be deleted only if nothing *outside* it calls
  *into* it. One offending caller anywhere is enough to veto the deletion.

The return value is the list of surviving method ids, in any order. And the last sentence is
the one that keeps this a Medium and not a Hard:

> If it is not possible to remove **all** the suspicious methods, **none** should be removed.

So there is no optimisation to do. We are not asked for the largest deletable subset, or the
minimum number of methods to keep. It is a single yes/no decision applied to one fixed set:
either every suspicious method goes, or nothing goes and we return `list(range(n))`.

Details that change the code:

- The graph is **directed** and may contain **cycles** — Example 3 is literally a 3-cycle
  `0 → 1 → 2 → 0`. Any traversal must mark visited nodes or it will loop forever.
- `ai != bi`, so there are no self-loops, and `invocations[i] != invocations[j]`, so there are
  no duplicate edges. Neither fact is load-bearing, but both remove worries.
- `invocations.length` may be **0**. Then the suspicious set is just `{k}`, nobody calls it,
  and we return everything except `k`.
- Constraints: `1 <= n <= 10^5`, `0 <= invocations.length <= 2 * 10^5`. Linear in `n + E`.

What actually makes it hard: the removability rule talks about edges pointing *into* the
suspicious set, while the reachability computation follows edges pointing *out of* it. Those
are opposite directions on the same edge list, and the natural first instinct — "BFS backwards
from `k` to find its callers" — is wrong for a reason that is easy to miss.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it as a graph problem out loud, and name the two phases: *find the set*, then
   *decide whether the set is deletable*.
2. Confirm the all-or-nothing reading, because it is the single assumption that collapses the
   problem from an optimisation to a decision.
3. Confirm cycles are allowed. The examples answer it, but saying it shows you looked.
4. Walk Example 1 by hand — it is the case where removal is blocked, so it is the interesting
   one.
5. Name the linear solution's shape *and* the naive one you are replacing.

Something you could actually say:

> "This is a directed call graph given as an edge list. 'Suspicious' just means 'reachable
> from `k`', so phase one is a graph search from `k` — BFS or iterative DFS, with a visited
> array because Example 3 shows cycles are allowed. Phase two is the removal rule: the set can
> go only if no method outside it invokes something inside it. That is a statement about edges
> pointing *into* the set, so I need to look at the edges in the opposite direction from the
> one I just traversed. Let me check Example 1: `k = 1`, so suspicious is `{1, 2}` because 1
> calls 2. But 0 calls 1 and 3 calls 2, and neither 0 nor 3 is suspicious — so the deletion is
> vetoed and we return all four methods. The naive version of phase one is to keep sweeping the
> whole edge list until nothing new gets marked, which is O(n · E); I want one pass instead."

---

# 3. Clarifying Questions

- Is `k` itself always suspicious, even if it invokes nothing? (Yes — "method `k`, along with
  any method invoked by it" — so `k` is in the set by definition.)
- If the full suspicious set cannot be removed, do I return *all* `n` methods, or do I remove
  the part of the set that happens to be safe? (The statement says none are removed, so: all
  `n`. Worth confirming out loud because it is the difference between an O(n + E) scan and a
  much subtler closure computation — see section 20.)
- Does the returned order matter? (No — "You may return the answer in any order.")
- Can a method invoke itself, and can the same invocation appear twice? (Constraints say no to
  both. Ask anyway, because if self-loops *were* allowed you would want to be sure your
  visited-marking does not break.)
- Is the graph guaranteed connected or acyclic? (Neither. Example 3 has a cycle; Example 2 has
  a component `{3, 4}` completely disconnected from `k`.)

**Which constraints decide the algorithm:** `n` up to `10^5` and `E` up to `2 × 10^5` together
demand something linear or near-linear — roughly `3 × 10^5` units of work is nothing, whereas
`n · E = 2 × 10^10` is hopeless. Because `n` is `10^5`, a graph can be a single chain of
`10^5` nodes, which is a hard recursion-depth failure in Python (the default limit is 1000):
that constraint alone is what pushes me to write the traversal **iteratively**. And because
edges are given as a flat list (not as adjacency), phase two gets to be a single `for` loop
over that list — no reverse adjacency structure needed.

---

# 4. What Should I Notice?

### "invoked by it, either directly or indirectly"

That phrase is not flavour text; it is the definition of *reachability*. It says: start at `k`,
follow edges forward, take the transitive closure. The moment a statement says "directly or
indirectly" about a relation given as pairs, you are being handed a graph traversal. One BFS or
one iterative DFS from a single source computes exactly this set in O(V + E).

### "A group of methods can only be removed if no method outside the group invokes any methods within it"

Read the direction carefully: the condition is about edges `a → b` where `b` is *inside* the
group and `a` is *outside*. The traversal I just did followed edges *out of* the group. So the
predicate lives on the reverse orientation of the same edges.

Here is the observation that makes phase two trivial instead of requiring a reverse adjacency
list. Let `S` be the suspicious set.

> **`S` is closed under outgoing edges.** If `a ∈ S` and `a → b` exists, then `b` is reachable
> from `k` too (go `k ⇝ a → b`), so `b ∈ S`.

So no edge ever leaves `S`. The only edges that can cross the `S` boundary at all are the ones
*entering* it. That means I do not have to build anything: I sweep the original edge list once
and ask, for each `[a, b]`, whether `b ∈ S` and `a ∉ S`. One boolean array lookup each.

### "If it is not possible to remove all the suspicious methods, none should be removed"

This kills the optimisation reading. There is no search over subsets, no greedy peeling, no
"remove what you can". The answer is one of exactly two lists: `[m for m not in S]` or
`list(range(n))`. Recognising that early saves you from designing a much harder algorithm than
the problem wants.

### Example 3 has a cycle, and `n` can be `10^5`

Two separate consequences. The cycle means a `visited`/`suspicious` flag is mandatory —
without it, `0 → 1 → 2 → 0` never terminates. The size means the traversal must not use the
Python call stack: a 100 000-node chain is a `RecursionError` with the default limit of 1000.
BFS with a `deque`, or DFS with an explicit list-as-stack, both avoid it.

### The edge list is given flat, and the answer is a list of survivors

The output itself can be Θ(n) (the vetoed case returns all `n` ids), so nothing sublinear in
`n` is achievable, and there is no point trying to be clever about the final list build.

---

# 5. Brute-Force Approach

## Intuition

Translate both English sentences into loops as literally as possible, without designing any
data structure.

*"Suspicious means reachable from `k`"* becomes a fixed-point sweep: mark `k`, then repeatedly
walk the entire `invocations` list and, whenever you see an edge whose caller is already
marked, mark its callee. Repeat the whole sweep until a complete pass changes nothing. This is
correct because it can only stop when the marked set is closed under edges, and it must stop
because each round that changes anything marks at least one new method.

*"No method outside the group invokes any method within it"* becomes: for each suspicious
method, scan the whole edge list looking for a caller of it that is not itself suspicious.

## Algorithm

1. Create `suspicious = [False] * n` and set `suspicious[k] = True`.
2. Repeat:
   - Set `changed = False`.
   - For every `[caller, callee]` in `invocations`: if `suspicious[caller]` and not
     `suspicious[callee]`, set `suspicious[callee] = True` and `changed = True`.
   - Stop when a full pass leaves `changed` false.
3. For every method `m` from `0` to `n-1` that is suspicious:
   - Scan the whole `invocations` list; if any edge has `callee == m` and its `caller` is not
     suspicious, return `list(range(n))`.
4. Return every `m` with `suspicious[m]` false.

## Python Code

```python
from typing import List


class SolutionBrute:
    def remainingMethods(self, n: int, k: int, invocations: List[List[int]]) -> List[int]:
        suspicious = [False] * n
        suspicious[k] = True

        # Fixed point: sweep every edge over and over until a whole sweep
        # marks nothing new. No adjacency list, no frontier - just re-reading
        # the entire edge list each round.
        changed = True
        while changed:
            changed = False
            for caller, callee in invocations:
                if suspicious[caller] and not suspicious[callee]:
                    suspicious[callee] = True
                    changed = True

        # For every suspicious method, rescan the whole edge list looking for a
        # caller that is not itself suspicious.
        for method in range(n):
            if not suspicious[method]:
                continue
            for caller, callee in invocations:
                if callee == method and not suspicious[caller]:
                    return list(range(n))

        return [m for m in range(n) if not suspicious[m]]
```

## Time Complexity

**Phase one.** Each sweep costs one pass over `E` edges. A sweep that sets `changed = True`
marks at least one new method, and at most `n - 1` methods can ever be newly marked, so there
are at most `n` productive sweeps plus one final unproductive one. Worst case therefore
`(n + 1) × E`, i.e. **O(n · E)**. This bound is achieved, not just theoretical: order the edge
list as `[[n-2, n-1], [n-3, n-2], …, [0, 1]]` — a chain written backwards. Each sweep then
propagates the mark exactly one step, so you need `n - 1` full sweeps.

**Phase two.** The outer loop runs over up to `n` suspicious methods and each iteration scans
all `E` edges: **O(n · E)** again.

Total **O(n · E)**. With `n = 10^5` and `E = 2 × 10^5` that is `2 × 10^10` edge visits — hours
in Python, not seconds.

## Space Complexity

**O(n)** — the single `suspicious` boolean array, plus the output list. No adjacency structure
is built, and there is no recursion.

## Why This Approach Is Too Slow / Not Ideal

Two very specific pieces of waste, and they are different from each other:

1. **Phase one re-reads edges it has already used, and edges it can never use.** Every sweep
   examines all `E` edges even though almost all of them have a caller that is either already
   marked and already propagated, or still unmarked and therefore irrelevant. The information
   "this edge has been used" is thrown away between sweeps. The propagation front advances one
   step per full `O(E)` pass, when it should advance along the front itself.

2. **Phase two asks "who calls `m`?" by linear search, once per suspicious method.** That is
   an `O(E)` search repeated up to `n` times, and every one of those searches walks the same
   list. Worse, it is asking the question the wrong way round: I do not actually need a
   per-method answer, I need a single global boolean ("does *any* bad edge exist?"), and a
   global question over an edge list should cost one pass over the edge list, not `n` of them.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

**In phase one:** the same edge is inspected once per sweep, and there can be `n` sweeps. Take
the reversed-chain edge order above: on sweep number `t`, exactly one edge is useful (the one
that extends the marked prefix by one), and the other `E - 1` inspections are pure overhead.
The total useful work is `n - 1` markings; the total work performed is `n · E`. The ratio of
waste to signal is `E`.

**In phase two:** for each suspicious method `m` I scan `E` edges to find the ones with
`callee == m`. Across all `m`, every edge is examined `|S|` times, but each edge is *relevant*
to exactly one `m` — the one it points at. So `|S| - 1` out of every `|S|` inspections are
guaranteed misses that I could have skipped by simply looking at the edge and asking what it
points at, instead of picking a target and hunting for edges.

## What information do I wish I had?

Phase one:

> "When I mark a method as suspicious, I wish I could immediately enumerate *only* the methods
> it invokes, instead of re-reading the whole edge list to find them."

That is the wish for an **adjacency list**: a per-method bucket of its outgoing edges. Building
one costs a single O(E) pass, and it turns "find the callees of `x`" from an O(E) search into an
O(deg(x)) walk. Summed over all methods, `Σ deg(x) = E`, so the *entire* traversal costs what a
*single* brute-force sweep cost.

Phase two:

> "I wish I could decide the whole removability question in one pass, instead of one pass per
> suspicious method."

Flip the quantifiers. Instead of *"for each suspicious `m`, does an outside caller exist?"*,
ask *"for each edge `[a, b]`, is this edge a violation?"* — that is, is `b` suspicious while
`a` is not? Both phrasings describe the same predicate, but the second is a loop over edges
with O(1) work inside, and the first is a loop over methods with O(E) work inside. Since I
already have `suspicious` as a boolean **array**, testing `suspicious[b] and not suspicious[a]`
is two O(1) index reads.

## What data structure or technique provides that?

- **An adjacency list `callees`**: a list of `n` lists, built by one pass over `invocations`.
  This is the standard translation from "edge list" input to "traversable graph".
- **A queue (`collections.deque`) driving a BFS**, plus the `suspicious` boolean array doing
  double duty as the visited marker. Marking a node *at the moment it is enqueued* (not when it
  is dequeued) is what guarantees each method enters the queue at most once — which is also
  what makes cycles safe: revisiting `0` in `0 → 1 → 2 → 0` finds `suspicious[0]` already
  true and stops.
- **One linear sweep of the original edge list** for the boundary check. Note what I am *not*
  building: a reverse adjacency list. I would need one if the question were "which methods call
  `m`?" per method, but the question is a single global OR over edges, and the flat edge list
  is already exactly the right shape for that.

Why BFS rather than recursive DFS: with `n = 10^5`, a straight-line call chain
`0 → 1 → … → 99999` produces recursion depth `10^5`. Python's default limit is 1000, so a
recursive DFS raises `RecursionError` — I confirmed this on exactly that input. Iterative DFS
with an explicit stack is equally valid; BFS with a `deque` is what I write because the marking
rule is easier to state.

## What complexity does that remove?

- Phase one goes from `O(n · E)` to `O(n + E)`: building the adjacency list is one pass over
  the edges, and the BFS dequeues each method at most once and walks each of its outgoing edges
  exactly once, so the traversal costs `O(V + E)` in total rather than `O(E)` *per marked node*.
  The factor of `n` disappears entirely.
- Phase two goes from `O(n · E)` to `O(E)`: one loop, two array reads per edge.

Overall **O(n · E) → O(n + E)**, at the cost of `O(n + E)` space for the adjacency list (the
brute force used only `O(n)`). At `n = 10^5, E = 2 × 10^5`, that is roughly `3 × 10^5`
operations instead of `2 × 10^10` — the difference between "instant" and "never finishes".

---

# 7. Optimal Approach

## Core Idea

Two linear passes with one boolean array shared between them.

1. **Grow the suspicious set once.** Build `callees` from the edge list. Seed a queue with `k`
   and mark `suspicious[k] = True`. Repeatedly pop a method and, for each method it invokes
   that is not yet marked, mark it and push it. When the queue empties, `suspicious` is exactly
   the set of methods reachable from `k`, `k` included.

2. **Veto in one sweep.** Walk the original `invocations` list. If any edge `[a, b]` has
   `suspicious[b]` true and `suspicious[a]` false, an outsider calls into the group: return
   `list(range(n))` immediately. If the sweep completes with no such edge, return every method
   that is not suspicious.

## Why This Works

Phase one is correct because the marked set is exactly the forward-reachable set from `k`: a
method is marked only when an already-marked method invokes it (so everything marked is
reachable), and the BFS does not stop while any marked method still has an unmarked callee (so
everything reachable is marked).

Phase two is correct because of the closure property from section 4: `S` has no outgoing
boundary edges, so "no method outside `S` invokes any method within `S`" is equivalent to
"no edge in the whole list has its head in `S` and its tail outside `S`". Checking every edge
therefore checks the exact removal condition, with no cases missed and none double-counted.

## Invariant

Two, one per phase.

**BFS invariant.** At every moment, `suspicious[m]` is `True` exactly for those methods that
have been discovered as reachable from `k` so far, and the queue holds precisely the
discovered methods whose outgoing edges have not yet been expanded. Marking happens at enqueue
time, so `suspicious[m] == True` implies `m` has been enqueued exactly once, which bounds the
loop at `n` dequeues and makes cycles harmless.

**Sweep invariant.** After examining the first `i` edges without returning, no edge among those
`i` has its callee inside `S` and its caller outside `S`. When `i` reaches `E`, that statement
covers the whole graph, which is precisely the removability condition.

---

# 8. Step-by-Step Optimal Algorithm

1. Build `callees`, a list of `n` empty lists. For each `[caller, callee]` in `invocations`,
   append `callee` to `callees[caller]`.
2. Create `suspicious = [False] * n`. Set `suspicious[k] = True`.
3. Create a `deque` containing just `k`.
4. While the queue is non-empty:
   1. Pop a method from the left.
   2. For each `nxt` in `callees[method]`: if `suspicious[nxt]` is false, set it to true and
      append `nxt` to the queue.
   (Mark **when you enqueue**, not when you dequeue — see section 16.)
5. For each `[caller, callee]` in `invocations`: if `suspicious[callee]` is true and
   `suspicious[caller]` is false, return `list(range(n))` — removal is vetoed.
6. Return `[m for m in range(n) if not suspicious[m]]`.

Note that step 5 must run over the *whole* edge list before you can conclude the deletion is
legal; you cannot short-circuit on success, only on failure.

---

# 9. Optimal Python Solution

```python
from typing import List
from collections import deque


class Solution:
    def remainingMethods(self, n: int, k: int, invocations: List[List[int]]) -> List[int]:
        callees = [[] for _ in range(n)]
        for caller, callee in invocations:
            callees[caller].append(callee)

        suspicious = [False] * n
        suspicious[k] = True
        queue = deque([k])

        # One BFS from k marks every method reachable from k, cycles included.
        while queue:
            method = queue.popleft()
            for nxt in callees[method]:
                if not suspicious[nxt]:
                    suspicious[nxt] = True
                    queue.append(nxt)

        # The group is removable unless some edge enters it from the outside.
        for caller, callee in invocations:
            if suspicious[callee] and not suspicious[caller]:
                return list(range(n))

        return [m for m in range(n) if not suspicious[m]]
```

---

# 10. Optimal Complexity

## Time Complexity

Write `V = n` for the method count and `E = len(invocations)` for the edge count.

- Building `callees`: allocating `V` empty lists is O(V); appending once per edge is O(E).
- BFS: a method is pushed only in the same statement that flips its flag from false to true,
  and the flag never flips back, so each method is pushed at most once and popped at most once
  — O(V) queue operations, each O(1) amortised on a `deque`. When a method is popped we walk
  its outgoing edges, and since each method is popped at most once, each edge is walked at most
  once across the entire traversal: O(E).
- Boundary sweep: one pass, two array index reads and two boolean tests per edge: O(E).
- Building the result: one pass over `V` flags: O(V).

Total **O(V + E)**, i.e. **O(n + len(invocations))**. At the constraint ceiling that is about
`3 × 10^5` elementary steps.

## Space Complexity

**O(V + E)**. The adjacency list stores every edge's head exactly once (O(E)) inside `V`
list objects (O(V)). `suspicious` is O(V). The queue holds at most `V` entries. There is no
recursion, so no stack growth — which is the point of using BFS here. The returned list is
output, up to `V` entries, and is not counted as auxiliary.

If you wanted to shave the O(E) adjacency list you could sort the edge list by caller and
binary-search, but that costs `O(E log E)` time to save a constant factor of memory — a bad
trade at these limits.

---

# 11. Why Is This Optimal?

Asymptotically optimal, with a defensible lower bound.

**Every edge must be read.** Suppose an algorithm returns an answer without inspecting some
edge `[a, b]`. An adversary can choose that edge's contents after the fact. If it makes `a` a
non-suspicious method and `b` a suspicious one, the true answer is "veto, return all `n`"; if
it instead makes both endpoints non-suspicious, the true answer is the reduced list. The
algorithm cannot distinguish those two worlds, so it must be wrong on one of them. Hence
Ω(E).

**Every method must be accounted for.** In the vetoed case the output is all `n` ids, so
merely writing the answer is Ω(n).

Together that gives Ω(n + E), and the algorithm above is O(n + E). So it is optimal up to
constant factors.

Space is *not* forced to be O(n + E): the brute force achieves O(n) auxiliary space, and a
variant that sorts the edge list in place by caller would reach O(n) extra space with
`O(E log E)` time. So the adjacency list is buying time, not being forced on us — but at these
constraints there is no reason to refuse it.

---

# 12. Correctness Reasoning

**The marked set equals the reachable set.**
*Soundness* (`marked ⊆ reachable`): induct on the order in which flags are set. `k` is
reachable from `k` by the empty path. Any other method `b` is marked only inside the loop body
that expands some already-marked `method`, and the existence of the edge `method → b` plus the
inductive hypothesis that `method` is reachable gives a path `k ⇝ method → b`.
*Completeness* (`reachable ⊆ marked`): suppose some reachable method is never marked, and take
one, `b`, whose shortest path from `k` is shortest among all such. That path is `k ⇝ a → b`
with `a` strictly closer, so `a` is marked. Every marked method is enqueued, and the loop only
exits when the queue is empty, so `a` is eventually dequeued, at which point the loop over
`callees[a]` inspects `b` and marks it unless it is already marked. Either way `b` is marked —
contradiction.

**The sweep decides removability exactly.** The condition to check is "no `a ∉ S`, `b ∈ S` with
edge `a → b`". The sweep tests exactly `suspicious[callee] and not suspicious[caller]` on every
edge, which is that predicate verbatim. It cannot report a false veto, because it only returns
early on an edge that genuinely violates the rule. It cannot miss a veto, because it visits
every edge before falling through.

**The two return values are the required ones.** On a veto the statement says none are removed,
so the survivors are all `n` methods: `list(range(n))`. Otherwise every suspicious method is
removed, so the survivors are the unmarked ones. Order is unconstrained, so ascending is fine.

**It terminates.** The BFS pushes each method at most once (the flag guard), so the queue
receives at most `n` items total and the loop runs at most `n` times. The sweep and the final
comprehension are bounded `for` loops. Cycles cannot cause non-termination because the guard is
on the flag, not on the path.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| `invocations` is empty | `n = 4, k = 2, invocations = []` | Building adjacency from an empty list, or assuming `k` has callees | BFS marks only `k`, the sweep has nothing to scan, result `[0, 1, 3]` |
| `n == 1` | `n = 1, k = 0, invocations = []` | Off-by-one when `k` is the only method; returning `[0]` instead of `[]` | `suspicious[0] = True`, no edges, result `[]` |
| Cycle inside the suspicious set | `n = 3, k = 0, [[0,1],[1,2],[2,0]]` | Infinite loop without a visited flag | Marking at enqueue time means `0` is never re-enqueued; result `[]` |
| Cycle plus an outside caller | `n = 4, k = 0, [[0,1],[1,2],[2,0],[3,0]]` | Concluding "cycle ⇒ closed ⇒ removable" | Edge `[3, 0]` has `suspicious[0]` true, `suspicious[3]` false → returns `[0,1,2,3]` |
| Outside caller points at a *non-`k`* member | `n = 3, k = 0, [[0,1],[2,1]]` | Checking only who calls `k`, or reverse-BFS from `k` | The sweep tests every edge, catches `[2, 1]`, returns `[0,1,2]` |
| Disconnected component not containing `k` | `n = 5, k = 0, [[1,2],[0,2],[0,1],[3,4]]` | Traversing from node 0 of the array instead of from `k`; treating `3 → 4` as relevant | BFS starts at `k`; edge `[3,4]` has an unsuspicious callee and is ignored → `[3, 4]` |
| Maximum-size straight chain | `n = 10^5`, edges `[i, i+1]` for all `i`, `k = 0` | `RecursionError` from a recursive DFS at depth `10^5` | BFS uses a heap-allocated `deque`, no call-stack growth |
| Chain with `k` in the middle | same chain, `k = 50000` | Assuming a chain is always removable | `[49999, 50000]` enters the group from outside → all `10^5` methods returned |

---

# 14. Dry Run the Optimal Solution

**Example 2:** `n = 5`, `k = 0`, `invocations = [[1,2],[0,2],[0,1],[3,4]]`

Adjacency built from the edge list: `callees = [[2, 1], [2], [], [4], []]`.

Phase one — BFS from `k = 0`:

| step | queue before | popped | callees walked | newly marked | `suspicious` after |
| ---- | ------------ | ------ | -------------- | ------------ | ------------------ |
| init | — | — | — | `0` | `[T, F, F, F, F]` |
| 1 | `[0]` | 0 | 2, 1 | `2`, `1` | `[T, T, T, F, F]` |
| 2 | `[2, 1]` | 2 | (none) | — | `[T, T, T, F, F]` |
| 3 | `[1]` | 1 | 2 (already marked) | — | `[T, T, T, F, F]` |
| 4 | `[]` | — | — | — | done, `S = {0, 1, 2}` |

Phase two — sweep the original edge list, testing `suspicious[callee] and not suspicious[caller]`:

| edge | caller suspicious? | callee suspicious? | violation? |
| ---- | ------------------ | ------------------ | ---------- |
| `[1, 2]` | yes | yes | no |
| `[0, 2]` | yes | yes | no |
| `[0, 1]` | yes | yes | no |
| `[3, 4]` | no | no | no |

No violation, so the suspicious set is removed and the answer is `[3, 4]`. ✓

**Contrast with Example 1** — `n = 4, k = 1, invocations = [[1,2],[0,1],[3,2]]`. BFS from 1
marks `{1, 2}`. The sweep then hits `[0, 1]`: `suspicious[1]` is true, `suspicious[0]` is
false — violation, return `[0, 1, 2, 3]` immediately. (Edge `[3, 2]` would have vetoed it too;
we never reach it because we return on the first violation.)

---

# 15. How I Would Explain This While Coding

> "First I turn the edge list into an adjacency list, because the whole reason the brute force
> is O(n·E) is that finding 'the methods `x` calls' means re-scanning every edge. One pass over
> `invocations` fixes that permanently.
>
> Then BFS from `k`. I use a boolean array called `suspicious` as both the answer set and the
> visited set — they are the same set, so one array does both jobs. I mark a node the instant I
> push it, not when I pop it, so nothing gets pushed twice; that also means the cycle in
> Example 3 just terminates.
>
> I'm using a deque rather than recursion on purpose: `n` is `10^5` and the graph can be one
> long chain, which would be a hundred-thousand-deep recursion and a `RecursionError`.
>
> Now the removal rule. The key thing I noticed is that no edge can point *out* of the
> suspicious set — if a suspicious method calls something, that something is reachable from `k`
> and so it is suspicious too. So the only edges crossing the boundary point *inward*, and I
> can decide the whole question with one pass over the original edge list: is the callee marked
> while the caller isn't? First such edge, I return all `n` methods. If I get through the whole
> list, the group is clean and I return the unmarked methods.
>
> Both phases are linear, so the whole thing is O(n + E) time and O(n + E) space."

---

# 16. How I Should Code It in an Interview

1. Build the adjacency list **first**, before touching the traversal. Say what it maps:
   `callees[a]` is the list of methods `a` invokes.
2. Allocate `suspicious = [False] * n` and set `suspicious[k] = True` **before** seeding the
   queue. If you push `k` but forget to mark it, and the graph has a cycle back to `k`, `k`
   gets processed twice — harmless here, but the same slip in a counting problem is a real bug,
   so build the habit.
3. **Mark when you enqueue, not when you dequeue.** With enqueue-marking, the flag test
   `if not suspicious[nxt]` is what prevents a method from entering the queue twice. If you
   instead mark on dequeue, a diamond like `0 → 1, 0 → 2, 1 → 3, 2 → 3` pushes `3` twice and,
   in the worst case, the queue grows exponentially in a dense graph.
4. Use `deque.popleft()`, not `list.pop(0)`. The latter is O(len) because it shifts the whole
   list, silently turning your O(V + E) BFS into O(V² + E).
5. **Do the boundary check over `invocations`, not over the adjacency list, and do it after the
   BFS has fully finished.** Checking mid-traversal is wrong: a caller you have not reached yet
   might still turn out to be suspicious.
6. Get the direction of the check right. It is
   `if suspicious[callee] and not suspicious[caller]`. Writing it the other way round
   (`suspicious[caller] and not suspicious[callee]`) tests a condition that, by the closure
   property, is *never* true — so your code would compile, run, and silently always remove the
   group. That is the single nastiest order-of-operations trap here, because the wrong version
   still passes Example 2 and Example 3.
7. Return `list(range(n))` on a violation — the whole list, not the suspicious ones, not an
   empty list.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
n = 4, k = 1, invocations = [[1,2],[0,1],[3,2]]
Expected: [0,1,2,3]
The veto path. Catches a solution that removes the suspicious set unconditionally, and catches
a reversed boundary test (`suspicious[caller] and not suspicious[callee]`), which never fires.
```

```text
n = 5, k = 0, invocations = [[1,2],[0,2],[0,1],[3,4]]
Expected: [3,4]
The removable path, with a disconnected component that must be left alone. Catches starting the
BFS from method 0 by habit instead of from k, and catches treating the edge [3,4] as relevant.
```

```text
n = 3, k = 2, invocations = [[1,2],[0,1],[2,0]]
Expected: []
A full cycle through k. Catches a missing visited flag (infinite loop) and catches an
implementation that forgets k itself is suspicious.
```

```text
n = 3, k = 0, invocations = [[0,1],[2,1]]
Expected: [0,1,2]
The outside caller points at method 1, not at k. Catches the very tempting wrong solution
"BFS backwards from k to see who can reach k" — nobody reaches 0, so that version wrongly
returns [2].
```

```text
n = 4, k = 2, invocations = []
Expected: [0,1,3]
Empty invocation list. Catches code that indexes invocations[0], or that assumes the adjacency
list is non-empty, or that returns [] because "the suspicious set is everything reachable".
```

```text
n = 100000, k = 0, invocations = [[i, i+1] for i in range(99999)]
Expected: []  (and it must finish in well under a second)
Maximum-size straight chain. Catches RecursionError from a recursive DFS, and catches
list.pop(0) turning the BFS quadratic.
```

---

# 18. Common Interview Mistakes

- **Searching backwards from `k`** to find "who calls the buggy method". The rule is about
  callers of *anything* in the suspicious set, and an outsider that calls a suspicious method
  need not be able to reach `k` at all. `n = 3, k = 0, [[0,1],[2,1]]` breaks that solution:
  method 2 calls suspicious method 1, but 2 cannot reach 0.
- **Checking only the direct callers of `k`.** Same failure mode one step earlier —
  `n = 4, k = 0, [[0,1],[3,1]]` must return all four methods, because 3 calls 1 which is
  suspicious, even though nothing calls 0.
- **Writing the boundary test backwards.** `suspicious[caller] and not suspicious[callee]` is
  never satisfiable (section 4's closure property), so the bug is invisible on the removable
  examples and only shows up on the vetoed one.
- **Recursive DFS.** Correct on paper, `RecursionError` at `n = 10^5` on a chain. If you insist
  on DFS, use an explicit stack; bumping `sys.setrecursionlimit` risks a hard interpreter crash
  because the C stack is the real limit.
- **Forgetting the visited guard** and looping forever on Example 3's cycle. Related: marking
  on dequeue instead of enqueue, which does not loop forever but can blow the queue up.
- **`list.pop(0)` instead of `deque.popleft()`** — an O(V²) BFS wearing an O(V + E) costume.
- **Removing the removable *part* of the suspicious set.** The statement is explicit: it is all
  or nothing. Producing a partial removal is a wrong answer, not a better one.
- **Returning the removed methods instead of the survivors.** Read the return sentence twice —
  it asks for what remains.
- **Building a reverse adjacency list "because the check is about incoming edges".** It works,
  but it doubles the memory and the code for no gain: the flat `invocations` list already
  supports the single global check in one pass.

---

# 19. Pattern Recognition

## Main Pattern

**Single-source reachability in a directed graph (BFS/iterative DFS from one node), followed by
a boundary predicate evaluated with one linear scan of the edge list.**

## What clues should make me think of it?

- The phrase **"directly or indirectly"** applied to a relation given as pairs. That is
  reachability, and reachability from *one* named source is a single traversal, not a
  transitive-closure computation.
- The input arrives as an **edge list** while the algorithm needs "the neighbours of `x`" —
  the standing signal to spend one O(E) pass building an adjacency list.
- The decision is **all-or-nothing on a set you have just computed**, not an optimisation over
  subsets. That means the second phase is a predicate check, and a predicate over edges is one
  sweep.
- Constraints in the `10^5` / `2 × 10^5` range with no ordering or weighting mentioned: plain
  BFS/DFS territory, not Dijkstra, not DP.
- A closure property you can prove in one line ("`S` has no outgoing edges") turning a
  "check the boundary" requirement into "check one direction only".

## When should I NOT use this pattern?

- When you need reachability between **many** pairs, not from one source. Running a BFS per
  source is O(V(V + E)); you want a condensation into strongly connected components plus a DAG
  reachability structure, or bitset closure.
- When the question is about **ordering** (can all tasks be scheduled?) rather than membership
  — that is a topological sort / cycle detection, as in *Course Schedule*.
- When the removal condition were **iterative** — "delete the group, then delete anything that
  became unreachable, and repeat" — because then a single boolean check is not enough and you
  need a peeling loop.
- When the graph is **undirected**. Then "reachable from `k`" is just `k`'s connected
  component and there is no incoming/outgoing distinction to reason about at all, so the second
  phase would be vacuous.

## Related pattern

*Course Schedule* (problem 13 in this list) works from the same "edge list → adjacency list →
traverse" opening but asks a global structural question (is there a cycle?) and answers it with
Kahn's algorithm. *Find Eventual Safe States* is the closest cousin to this problem: it is also
a reachability question with a closure property, but it needs the **reverse** graph, which is a
useful contrast — here you would be wrong to build one, there you would be lost without it.

---

# 20. Interview Follow-Ups

**"What if you were allowed to remove as much of the suspicious set as possible, instead of
all-or-nothing?"**
This is the genuinely interesting extension. A set `T` is removable exactly when it is closed
under *predecessors*: if `b ∈ T` and `a → b` exists, then `a ∈ T`. So the largest removable
`T ⊆ S` is `{x ∈ S : every ancestor of x lies in S}`, and a method fails that test precisely
when it is reachable from some method outside `S`. So: run a **multi-source BFS from every
method not in `S`**, and let `T = S` minus everything that search reaches. Still O(V + E), and
it degenerates to the original problem when the multi-source search touches nothing in `S`.

**"What if there were several buggy methods `k1 … km` instead of one?"**
Seed the queue with all of them and mark all of them before starting. Nothing else changes;
still O(V + E). The closure argument is unaffected, because the union of forward-closed sets is
forward-closed.

**"What if `ai == bi` were allowed?"**
Self-loops are harmless. On a suspicious method, the edge has a suspicious caller so it never
vetoes; on a non-suspicious method, the callee is not in `S` so the sweep ignores it. The
visited guard already stops the traversal from spinning on it.

**"The graph is 10^9 methods and does not fit in memory."**
Store the edge list on disk sorted by caller, keep the `suspicious` bitset in memory
(`10^9` bits ≈ 125 MB), and run the frontier expansion as a sequence of sorted merges — a
semi-external BFS. The boundary sweep is a pure streaming pass, so it needs no extra memory at
all.

**"Can you report *why* the removal failed?"**
Do not return on the first violation; collect every edge with `suspicious[callee] and not
suspicious[caller]`. That is the exact list of external call sites that would break if the
group were deleted, which is what a real refactoring tool would print. Same O(E), and the
output is bounded by `E`.

**"What if invocations came with call counts and you wanted the cheapest set of call sites to
rewrite so the group becomes removable?"**
Now it is an optimisation: every incoming boundary edge must be cut, and the cost is the sum of
the counts of those edges — which is still just a sum over the violating edges, so O(E). It
only becomes hard if you are also allowed to shrink the group, at which point you are choosing
a closed set and it turns into a min-cut / closure problem.

---

# 21. Alternative Optimal Approach

**Iterative DFS with an explicit stack** — same complexity, different traversal order.

```python
from typing import List


class SolutionIterativeDFS:
    def remainingMethods(self, n: int, k: int, invocations: List[List[int]]) -> List[int]:
        callees = [[] for _ in range(n)]
        for caller, callee in invocations:
            callees[caller].append(callee)

        suspicious = [False] * n
        suspicious[k] = True
        stack = [k]

        while stack:
            method = stack.pop()
            for nxt in callees[method]:
                if not suspicious[nxt]:
                    suspicious[nxt] = True
                    stack.append(nxt)

        for caller, callee in invocations:
            if suspicious[callee] and not suspicious[caller]:
                return list(range(n))

        return [m for m in range(n) if not suspicious[m]]
```

The only change is `deque` → `list` and `popleft` → `pop`. Since we only need the *set* of
reachable methods and never the distance to them, the order of exploration is irrelevant, so
DFS and BFS are interchangeable here — that is worth saying out loud, because it tells the
interviewer you know *why* BFS is not required rather than just defaulting to it. Both are
O(n + E) time and O(n + E) space, and both avoid the recursion-depth failure that the recursive
formulation hits at `n = 10^5`.

What is **not** worth doing: a union-find. Disjoint-set union merges components symmetrically,
but reachability here is directional (`0 → 1` does not make `1` a caller of `0`), so DSU would
happily merge `3` with `2` in Example 1 and lose exactly the information the veto depends on.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Single-source directed reachability (BFS/iterative DFS) + one-pass boundary sweep
**Brute Force:** Fixed-point sweeps of the edge list to grow the suspicious set, then a full
edge scan per suspicious method to find outside callers
**Brute Time:** O(n · E) — up to `n` sweeps of `E` edges, twice over
**Bottleneck:** "Who does `x` call?" and "who calls `x`?" are both answered by re-scanning all
`E` edges, once per node
**Key Insight:** The suspicious set `S` is closed under outgoing edges, so the only boundary
edges point *into* `S` — one pass asking `suspicious[callee] and not suspicious[caller]`
decides the whole removal question
**Optimal Algorithm:** Build adjacency list → BFS from `k` marking at enqueue → sweep
`invocations` once → return `list(range(n))` on any violation, else the unmarked methods
**Optimal Time:** O(n + E)
**Optimal Space:** O(n + E)
**Invariant:** `suspicious[m]` is true exactly for methods discovered reachable from `k`; the
queue holds the discovered-but-unexpanded ones, and marking at enqueue keeps each method in it
at most once
**Main Edge Case:** An outsider calling a member of the group that is *not* `k`
(`n = 3, k = 0, [[0,1],[2,1]]` → `[0,1,2]`), which defeats reverse-BFS-from-`k`
**Main Coding Trap:** The boundary test direction — `suspicious[callee] and not
suspicious[caller]`; the reverse is never true and silently always removes the group

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories and no code files
of any language. Searching by problem title, by the LeetCode slug
`remove-methods-from-project`, by the numeric id `3310`, and by the snake-cased filename turned
up nothing to compare against.

If an implementation shows up later, four things are worth checking: (a) is the traversal
iterative rather than recursive, given `n` can be `10^5` on a single chain; (b) is the boundary
test written as `suspicious[callee] and not suspicious[caller]` and not the reverse; (c) does
it check *all* edges rather than only the direct callers of `k` or only who can reach `k`; and
(d) does it return `list(range(n))` — the survivors — on a veto, rather than an empty list or
the suspicious set.
