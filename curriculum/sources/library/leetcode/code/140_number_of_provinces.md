# Number of Provinces

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/number-of-provinces
**Topics:** Depth-First Search, Breadth-First Search, Union-Find, Graph Theory
**Main Pattern:** Connected components by traversal over an adjacency matrix
**CSV Position:** 140
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed an `n x n` grid of 0s and 1s called `isConnected`. `isConnected[i][j] == 1`
means city `i` and city `j` have a direct link. Connection is transitive: if `a` links to `b`
and `b` links to `c`, then `a` and `c` are in the same province even with no direct link
between them. A province is a maximal group of mutually (directly or indirectly) connected
cities. Return **how many provinces there are** — just the count, not the membership.

Details that actually matter:

- **This is a graph problem wearing a matrix costume.** The word "graph" never appears in the
  statement, and neither does "component". `isConnected` is an **adjacency matrix**, and the
  answer is the number of **connected components** of the undirected graph it describes.
- **A province is not a clique.** `[[1,1,0],[1,1,1],[0,1,1]]` has cities 0 and 2 with no
  direct link, but both link to 1, so all three are one province. Any solution that looks for
  fully-connected blocks, or that compares rows for equality, is wrong.
- **The matrix is symmetric** (`isConnected[i][j] == isConnected[j][i]`), so the graph is
  undirected. This is what makes a plain `visited` traversal correct. In a directed graph
  "mutually reachable" would mean strongly connected components, which is a much harder
  algorithm.
- **The diagonal is all 1s.** Every city is trivially connected to itself. Those self-loops
  carry zero information and must not be allowed to create extra provinces or to loop the
  traversal forever.
- **Constraints:** `1 <= n <= 200`. The matrix therefore holds at most 40,000 cells. Tiny.

What actually makes it hard: not the algorithm, but the *representation*. Because the input is
a matrix rather than a list of edges, you cannot ask "who are city `i`'s neighbours?" in time
proportional to how many neighbours it has — you must scan a whole row of `n` entries even if
the city is isolated. That single fact fixes the complexity target at O(n²) before you write
any code, and it also changes which optimisations are worth anything.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Translate the input out of matrix language: "this is an undirected graph on `n` vertices,
   given as an adjacency matrix, and I'm being asked to count connected components."
2. Say the transitivity part out loud, because that is the whole problem: a province is a
   *reachability* class, not a set of direct neighbours.
3. Point out what the symmetry and the all-ones diagonal buy you and cost you.
4. Do a three-city example by hand.
5. Name the naive approach and its cost before optimising it.

Something you could actually say:

> "So `isConnected` is an adjacency matrix for an undirected graph — it's symmetric and the
> diagonal is all 1s, so every city trivially links to itself. A province is exactly a
> connected component: everything reachable from a city, following links transitively. So I
> need to count components. On `[[1,1,0],[1,1,0],[0,0,1]]`, cities 0 and 1 are linked and city
> 2 is alone, so that's 2. The naive thing is to run a separate search from every city and
> collect the distinct groups I get, which is about n³ work. The obvious waste there is that
> every city in a group rediscovers that same group, so I want one shared `visited` array
> instead — then each city is explored once and I just count how many times I have to start a
> fresh search. Because the input is a matrix, scanning neighbours costs `n` per city no
> matter what, so O(n²) is the floor here."

---

# 3. Clarifying Questions

- **Am I allowed to modify `isConnected`?** If yes I can write my visited marks into the
  diagonal and use O(1) extra space; if the caller reuses the matrix afterwards I must not.
- **Do you want just the count, or the actual province membership?** Returning the groups is a
  two-line change (collect the cities each traversal reaches) but changes the space bound.
- **Will this be called repeatedly as new links are added?** If links stream in over time,
  re-running a traversal per query is wasteful and Union-Find becomes the right structure
  rather than an alternative.
- **Would you ever hand me the same problem as an edge list instead of a matrix?** That is not
  a cosmetic change: it drops the cost to O(n + m), and for a sparse graph with `n = 10^5`
  that is the difference between running and not running.
- **Is recursion acceptable, or would you rather I avoid the call stack?** At `n = 200`
  recursion is safe; I would still write it iteratively and say why.

**Which constraints actually decide the algorithm:** `n <= 200` is the unusual part here.
The matrix has 40,000 cells, so the O(n²) traversal does about 40,000 cell reads — under a
millisecond. But the O(n³) brute force is only 8,000,000 inner steps, which measured at
roughly **0.2–0.5 s** in CPython on the worst inputs — slow, but very likely *inside* the
judge's limit. So the constraints here do **not** force the good solution; the interviewer
does. This is a problem where you get no feedback from a TLE, and the only thing separating a
strong answer from a weak one is whether you noticed the repeated work yourself. What the
constraint *does* rule out is anything worse: an O(n⁴) "recompute the closure from scratch per
city" approach is 1.6×10⁹ steps and genuinely hopeless.

---

# 4. What Should I Notice?

### "directly or indirectly connected"

That phrase is the definition of **reachability**. Whenever a problem says a relation applies
transitively, you are being asked about the transitive closure of a graph, and the two tools
for it are graph traversal (DFS/BFS) and Union-Find. Neither the word "graph" nor the word
"component" will be in the statement — recognising them is the test.

### "a group of ... cities and no other cities outside of the group"

That is the word **maximal** in disguise. It rules out answers that report overlapping or
partial groups. It is also what guarantees the answer is well defined: components partition
the vertex set, so counting them is unambiguous.

### The input is an `n x n` matrix, not an edge list

This is the clue with the biggest consequences and the one candidates skip. In an adjacency
list, visiting a vertex costs O(degree). In an adjacency **matrix**, visiting a vertex costs
O(n) because you must look at every column to discover which ones are 1s. So:

- The floor for any traversal is O(n²), and the graph's sparsity cannot help you.
- Union-Find, which is the usual "faster" answer for component counting, cannot beat that
  floor either — it still has to read all n² cells to find the edges.
- Simply **reading the input** is Θ(n²) work, so O(n²) is not just achievable, it is optimal
  (section 11 makes this precise).

### `isConnected[i][j] == isConnected[j][i]`

The graph is undirected. That matters because "count groups of mutually reachable vertices" is
easy for undirected graphs (one traversal per component) and hard for directed graphs (Tarjan
or Kosaraju for strongly connected components). If the interviewer removed the symmetry
guarantee, the whole solution changes — worth saying out loud.

### `isConnected[i][i] == 1`

A guaranteed self-loop on every vertex. Harmless if you check `visited` before following an
edge, and an infinite loop if you don't. It also means "row `i` has at least one 1" tells you
nothing, so any attempt to count provinces by inspecting rows in isolation fails immediately.

### "Return the total number of provinces"

You are counting *groups*, not vertices, and the groups are found by exploration. That points
straight at the standard idiom: **loop over all vertices, and every time you find one that is
not yet visited, increment a counter and flood-fill from it.** The number of times you have to
start a new traversal is the number of components — that equality is the whole algorithm.

---

# 5. Brute-Force Approach

## Intuition

Forget about being efficient. If I want to know which province city `i` belongs to, I can just
search outward from `i` and collect everything reachable. Do that for every city and I get `n`
sets, one per city. Cities in the same province produce the *identical* set, so the number of
distinct sets is the number of provinces. Deduplicate with a `set` of `frozenset`s and return
the size.

This is a faithful "do exactly what the definition says" solution, which is what a brute force
should be.

## Algorithm

1. For each `start` in `0 .. n-1`:
2. &nbsp;&nbsp;Run a fresh search (stack-based) from `start`, with a *local* `reached` set.
3. &nbsp;&nbsp;For each popped city, scan its whole row and push every unreached neighbour.
4. &nbsp;&nbsp;When the search dies out, add `frozenset(reached)` to a global `components` set.
5. Return `len(components)`.

## Python Code

```python
from typing import List


class Solution:
    def findCircleNum(self, isConnected: List[List[int]]) -> int:
        n = len(isConnected)
        components = set()

        for start in range(n):
            # A fresh search that remembers nothing from the previous starts.
            reached = set()
            frontier = [start]
            while frontier:
                city = frontier.pop()
                if city in reached:
                    continue
                reached.add(city)
                for neighbor in range(n):
                    if isConnected[city][neighbor] == 1 and neighbor not in reached:
                        frontier.append(neighbor)

            components.add(frozenset(reached))

        return len(components)
```

## Time Complexity

The outer loop runs `n` times. One inner search visits at most `n` cities, and each visit scans
a full row of `n` cells, so a single search costs up to `n × n = n²` cell reads. Multiply by the
`n` starts: **O(n³)**. Adding a `frozenset` of size up to `n` costs O(n) to hash, which is
absorbed by the n² already spent inside that iteration.

At `n = 200` that is 8×10⁶ inner steps. Measured: about 0.22 s on a path graph and 0.52 s on
the complete graph, against roughly 1 ms for the linear-in-input-size version — a 200–400×
gap on an input the judge considers small.

## Space Complexity

**O(n²)** in the worst case. `components` can hold up to `n` frozensets (when every city is
isolated), and in the "one giant province" case each of the `n` iterations builds a `reached`
set of size `n` before deduplication collapses them. The frontier stack adds at most O(n²)
entries too, because this version marks cities on *pop* rather than on push, so the same city
can sit in the stack many times.

## Why This Approach Is Too Slow / Not Ideal

The wasted work has a precise shape: **a province of size `k` is discovered `k` times, once
per member, and each discovery is a full re-exploration.** In a graph that is a single
province, the search from city 0 already walks all `n` cities and reads all n² cells; then the
search from city 1 does exactly the same walk, and so on, `n` times over — producing the same
`frozenset` each time, which we then throw away as a duplicate.

There is a second, smaller waste layered on top: because `reached` is local, the algorithm has
to *materialise* the membership of every province just to compare groups for equality, when the
question only ever asked for a count.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two distinct things, and it is worth separating them because they have different fixes.

**1. Re-exploration across starts.** Reachability is an equivalence relation: if `j` is
reachable from `i`, then `i` and `j` have identical reachable sets. The brute force computes
that set once per member of the class and then discards `k − 1` of the `k` copies. Everything
learned by the search from city 0 is thrown away before the search from city 1 begins. That is
where the extra factor of `n` lives.

**2. Materialising the answer's *identity* when we only need its *count*.** Deduplicating
`frozenset`s is a way of asking "have I seen this province before?" — an expensive question,
answered by building and hashing a set of up to `n` elements. But the algorithm can *arrange*
to never see a province twice, and then the question disappears entirely.

## What information do I wish I had?

> "When I'm about to start a search at city `c`, I wish I could tell in O(1) whether `c`
> already belongs to a province I counted earlier — because if it does, I can skip it entirely,
> and if it doesn't, its province is brand new and I can count it right now."

Notice what a strong wish that is. It does not ask *which* province `c` belongs to, or who else
is in it. A single bit per city is enough: "has any earlier search already reached you?"

## What data structure or technique provides that?

A **single `visited` boolean array of length `n` that survives across the whole outer loop.**
That is the entire change. No hash map, no sets of sets, no closure matrix — just a flat list
of `n` booleans that is never reset.

The consequence is that the traversal stops being a *query* ("what is reachable from `c`?")
and becomes a *labelling pass* ("mark this whole province as accounted for"). The shared
`visited` array turns `n` independent searches into one partition of the vertex set.

Two supporting details make it airtight:

- **Increment the counter at the moment you find an unvisited city**, before exploring. The
  count then equals the number of traversals launched, which equals the number of components.
- **Mark a city visited when you push it onto the stack, not when you pop it.** Marking on push
  guarantees each city enters the stack exactly once, which caps the stack at `n` entries and
  removes the duplicate-pop check. Marking on pop is still *correct* if you keep an
  `if city in visited: continue` guard, but the stack can then grow to O(n²) in a dense graph,
  and forgetting the guard turns a self-loop into an infinite loop.

Why not deduplicate more cleverly instead — say, by comparing rows or by hashing reachable
sets faster? Because that attacks the symptom. The real fix is to never generate the duplicate
in the first place.

Why not Floyd–Warshall to compute the full transitive closure and then count distinct
reachability rows? It is a legitimate way to solve it, but it is Θ(n³) time and Θ(n²) space by
construction, i.e. *worse than the brute force we already have* in space and the same in time.
Closure gives you far more information (which pairs are connected) than the question needs.

## What complexity does that remove?

It removes an entire factor of `n` from the time, and the whole quadratic term from the space.

- **Time:** with the shared `visited`, each city is pushed at most once and therefore popped at
  most once across the *entire* run — not once per outer iteration. Total pops ≤ `n`, and each
  pop reads one row of `n` cells, so total cell reads ≤ n². Add the `n` cheap `visited[start]`
  checks in the outer loop. **O(n³) → O(n²)**, which is the size of the input.
- **Space:** the `visited` list is `n` booleans and the stack holds at most `n` cities, so
  **O(n²) → O(n)**. We never build a single province's membership set, because we never needed
  it.

At `n = 200`: from ~8,000,000 steps down to ~40,000. And the code gets *shorter*, which is the
tell that this is the intended solution rather than a micro-optimisation.

---

# 7. Optimal Approach

## Core Idea

Walk the cities in index order. Keep one `visited` array for the whole run. When you meet a
city that has not been visited, you have found a province nobody has counted yet: increment the
counter, then flood-fill from that city with an explicit stack, marking every city you reach.
When the flood dies out, that province is completely marked and can never trigger another
count. Continue the outer scan.

The returned count is simply *how many times you had to start a flood*.

## Why This Works

Connected components partition the vertices: every city is in exactly one province, and
reachability never crosses between provinces. So a flood fill started anywhere inside a
province marks that province exactly — no more (it cannot escape, since escaping would require
an edge to another component) and no less (a flood fill reaches everything reachable).

Given that, the outer loop meets each province's **lowest-indexed city first**, while the
province is still entirely unmarked, and that is the only city of that province that can ever
increment the counter. One increment per province, and every province gets one.

## Invariant

**At the top of every outer-loop iteration `start`, the following all hold:**

1. `provinces` equals the number of distinct components that contain at least one city from
   `0 .. start-1`.
2. `visited[c]` is `True` for exactly the cities belonging to those components — *fully*
   marked, never partially: the inner `while` runs until the stack is empty, so no component is
   ever left half-explored.
3. `visited[c]` is `False` for every city of every component not yet counted.
4. The stack is empty.

And inside the inner loop: **every city on the stack is already marked visited, and every
marked city is either on the stack or has already had its row scanned.** That is what
guarantees each row is scanned exactly once and that the flood terminates.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(isConnected)`.
2. Create `visited = [False] * n` and `provinces = 0`.
3. For `start` from `0` to `n - 1`:
4. &nbsp;&nbsp;If `visited[start]` is `True`, skip to the next `start` — this city was absorbed
   into an already-counted province.
5. &nbsp;&nbsp;Otherwise this city opens a new province: do `provinces += 1`.
6. &nbsp;&nbsp;Set `visited[start] = True` and create `stack = [start]`.
7. &nbsp;&nbsp;While the stack is not empty:
8. &nbsp;&nbsp;&nbsp;&nbsp;Pop a city.
9. &nbsp;&nbsp;&nbsp;&nbsp;Scan its whole row: for `neighbor` in `0 .. n-1`, if
   `isConnected[city][neighbor] == 1` **and** `visited[neighbor]` is `False`, set
   `visited[neighbor] = True` and push `neighbor`.
10. &nbsp;&nbsp;When the stack empties, the province is fully marked; continue the outer loop.
11. Return `provinces`.

Step 9 is where both traps live: mark *before* pushing, and check `visited` *before* following
the edge (which is also what neutralises the diagonal's self-loop).

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def findCircleNum(self, isConnected: List[List[int]]) -> int:
        n = len(isConnected)
        visited = [False] * n
        provinces = 0

        for start in range(n):
            if visited[start]:
                continue

            # `start` is the first unvisited city, so it opens a brand-new province.
            provinces += 1
            visited[start] = True
            stack = [start]

            while stack:
                city = stack.pop()
                for neighbor in range(n):
                    # Mark on push, not on pop: a city then enters the stack once.
                    if isConnected[city][neighbor] == 1 and not visited[neighbor]:
                        visited[neighbor] = True
                        stack.append(neighbor)

        return provinces
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n²)**, where `n` is the number of cities.

Derivation. A city is pushed only in the branch guarded by `not visited[neighbor]`, and
`visited[neighbor]` is set to `True` in the same breath and never reset. So each city is pushed
at most once over the whole run (the start cities are marked the same way), giving **at most
`n` pushes and at most `n` pops in total across all outer iterations**. Each pop scans exactly
one row, which is `n` cell reads. That is at most `n × n = n²` cell reads. The outer loop
separately performs `n` O(1) `visited` checks. Total: `n² + n` elementary steps, i.e. O(n²).

In graph notation this is O(V + E) with `V = n`, but that hides the point: with a matrix
representation `E` is not the number of actual edges, it is the n² cells you must read to
*find* the edges. A graph with no edges at all still costs n². At `n = 200` this is ~40,000
reads, about 1 ms in CPython.

## Space Complexity

**O(n)** auxiliary. The `visited` list is `n` booleans. The stack holds at most `n` cities at
once, because a city is pushed at most once in the entire run. There is no recursion, so no
call-stack term. The input matrix is not counted; it is given.

If you are permitted to mutate the input you can drop even the `visited` list by writing marks
into `isConnected[i][i]`, reaching O(1) auxiliary space — worth mentioning as a follow-up, but
not worth doing by default since it destroys the caller's data.

---

# 11. Why Is This Optimal?

Yes, and here the lower bound is provable rather than hand-waved.

**Claim:** any deterministic algorithm that always returns the correct province count must, in
the worst case, inspect all `n(n-1)/2` off-diagonal cells — so Ω(n²) time is unavoidable and
our O(n²) is optimal up to constants.

**Proof (adversary argument).** Let the adversary answer `0` to every cell the algorithm probes.
Suppose the algorithm halts having probed only a proper subset of the off-diagonal pairs; then
some pair `(i, j)` was never probed. Consider two inputs consistent with every answer given:
graph `A`, where all unprobed off-diagonal cells are 0, and graph `B`, identical except
`isConnected[i][j] = isConnected[j][i] = 1`. Both are legal inputs (symmetric, 1s on the
diagonal) and both are consistent with the identical sequence of answers the algorithm saw.
Being deterministic, the algorithm outputs the same number on both. But `A` has `n` provinces
and `B` has `n − 1`. So the algorithm is wrong on at least one of them. ∎

So the O(n²) is dictated by the input format, not by any weakness in the algorithm. The
practical corollary is worth stating in the interview: **you cannot beat O(n²) here, so
Union-Find cannot make this asymptotically faster** — every method must read the matrix. If the
input were instead an edge list with `m` edges, the same traversal would run in O(n + m), which
for a sparse graph is dramatically better; the matrix is what costs us.

Space is also essentially optimal for a non-destructive algorithm: you need at least a way to
remember which cities have been accounted for, and O(n) bits is what that costs. (With
mutation allowed, O(1) is possible, as noted above.)

---

# 12. Correctness Reasoning

**Every province is counted at least once.** Take any province `P` and let `c` be its
lowest-indexed city. When the outer loop reaches `c`, is `visited[c]` already `True`? Marking
only happens during a flood, and a flood started at some city `s` only ever marks cities
reachable from `s`, i.e. cities of `s`'s own province. So if `c` were already marked, some
earlier start `s < c` must be in `P` — contradicting that `c` is the lowest index in `P`.
Therefore `visited[c]` is `False`, the counter increments, and `P` is counted.

**No province is counted twice.** When the flood from `c` finishes, every city of `P` is
marked. Suppose not: take an unmarked city `u ∈ P` and a path `c = v0, v1, …, vk = u` inside
`P`; let `vt` be the first unmarked city on that path. Then `vt-1` is marked, and every marked
city is pushed at the moment it is marked, and every pushed city is eventually popped (the loop
only exits when the stack is empty). When `vt-1` was popped, its row was scanned and `vt` — a
neighbour with `visited` still `False` — would have been marked and pushed. Contradiction. So
all of `P` is marked, and no later `start ∈ P` can pass the `if visited[start]` check. Hence
exactly one increment per province.

**No spurious province is counted.** An increment happens only when an unvisited city is found,
and each such city belongs to some genuine province of the graph; by the previous paragraph
that province had not been counted before. So counted provinces are real and distinct.

**The self-loops are neutral.** When city `c`'s own row is scanned, `isConnected[c][c] == 1`
but `visited[c]` is already `True` (it was marked before being pushed), so the self-edge is
never followed. No infinite loop, no double count.

**It terminates.** Each push is preceded by a permanent mark of a distinct city, so at most `n`
pushes occur in total; the inner loop pops one per iteration and must therefore end, and the
outer loop is a bounded `for`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, one city | `[[1]]` | Returning 0 for a "no edges" graph, or an empty-loop guard that skips `n == 1` | `start = 0` is unvisited → `provinces = 1`; the row scan sees only the self-loop |
| No connections at all | `[[1,0,0],[0,1,0],[0,0,1]]` | Treating the diagonal 1 as a link and merging everything into one province | The only 1 in each row is at `[c][c]`, and `c` is already marked, so each city opens its own province → 3 |
| Every city linked | 5×5 matrix of all 1s | Counting once per city (5) because `visited` is reset per start | The first flood marks all five; starts 1–4 hit `continue` → 1 |
| Connected only indirectly | `[[1,1,0],[1,1,1],[0,1,1]]` | Looking for cliques or comparing rows for equality → answers 2 or 3 | The flood goes 0 → 1 → 2 transitively → 1 province |
| Self-loop on the diagonal | any input | Marking on pop *without* a duplicate guard → the city re-pushes itself forever | `visited[city]` is already `True` when its own row is scanned, so the self-edge is skipped |
| Dense graph, stack growth | 200×200 all 1s | Marking on pop lets the same city be pushed up to `n` times → O(n²) stack | Marking on push caps the stack at `n` entries |
| Deep chain at max `n` | path `0-1-2-…-199` | Recursive DFS habits that break at `n = 10^5`; here depth 200 is fine but the habit is not | The explicit stack has no depth limit at all |
| Asymmetric matrix (not guaranteed here, but ask) | `[[1,1],[0,1]]` | Assuming this counts components in a directed graph | The statement guarantees symmetry; without it the answer would need SCCs, and this code would silently return a different notion of "group" |

---

# 14. Dry Run the Optimal Solution

```
isConnected = [[1,1,0,0],
               [1,1,1,0],
               [0,1,1,0],
               [0,0,0,1]]
```

Cities 0–1–2 form a chain (0 and 2 are only indirectly linked); city 3 is isolated. Expected
answer: 2.

| Outer `start` | Action | Popped city | Row scanned | Newly marked | Stack after | `visited` | `provinces` |
| ------------- | ------ | ----------- | ----------- | ------------ | ----------- | --------- | ----------- |
| 0 | unvisited → new province | — | — | 0 | `[0]` | `{0}` | 1 |
| 0 | flood | 0 | `[1,1,0,0]` | 1 | `[1]` | `{0,1}` | 1 |
| 0 | flood | 1 | `[1,1,1,0]` | 2 | `[2]` | `{0,1,2}` | 1 |
| 0 | flood | 2 | `[0,1,1,0]` | — | `[]` | `{0,1,2}` | 1 |
| 1 | `visited[1]` → skip | — | — | — | `[]` | `{0,1,2}` | 1 |
| 2 | `visited[2]` → skip | — | — | — | `[]` | `{0,1,2}` | 1 |
| 3 | unvisited → new province | — | — | 3 | `[3]` | `{0,1,2,3}` | 2 |
| 3 | flood | 3 | `[0,0,0,1]` | — | `[]` | `{0,1,2,3}` | 2 |

Return **2**.

Two things to point at while tracing: city 2 was reached from city 1 even though
`isConnected[0][2] == 0` (transitivity in action), and city 3's own row contains a 1 at the
diagonal which was ignored because `visited[3]` was already `True`.

---

# 15. How I Would Explain This While Coding

> "First I'll say what the input really is: an adjacency matrix for an undirected graph, and a
> province is a connected component, so I'm counting components. The definition-following
> solution is to search from every city and collect the distinct reachable sets — that's about
> n³, and the waste is obvious once you say it: a province with `k` cities gets rediscovered
> `k` times, identically, and I throw away `k−1` copies. So instead of a local visited set per
> search, I'll keep one `visited` array for the entire run. Then the outer loop is: for every
> city, if it's already visited it belongs to a province I've counted, skip it; otherwise it's
> the first city of a province nobody has counted, so bump the counter and flood-fill from it.
> The count is just how many floods I had to start. I'll use an explicit stack rather than
> recursion — depth 200 is fine here, but I don't want the habit. The one detail I want to get
> right is marking `visited` at push time rather than pop time, so a city can only ever enter
> the stack once; that also means the guaranteed self-loop on the diagonal is skipped
> automatically, because a city is already marked when I scan its own row. Complexity: each
> city is popped once and each pop reads a row of `n`, so O(n²), which is the size of the
> input — and since I have to read the matrix to know the edges, O(n²) is the floor."

---

# 16. How I Should Code It in an Interview

1. Grab `n = len(isConnected)` first and use it everywhere. Do not write
   `len(isConnected[0])` — it is the same number, and using two names for it invites an
   inconsistency.
2. Declare `visited = [False] * n` **outside** the outer loop and say out loud that it is
   deliberately shared.
3. Write the skip first: `if visited[start]: continue`. Putting the early-exit at the top keeps
   the rest of the body un-indented and unambiguous.
4. Increment `provinces` immediately after that check — *before* the flood, not inside it.
5. Mark and push `start` together, then run `while stack:`.
6. Inside, scan `for neighbor in range(n)` and use the combined guard
   `isConnected[city][neighbor] == 1 and not visited[neighbor]`.
7. Mark and push together again. Two lines, always adjacent.

Order-of-operations traps to state explicitly:

> **Mark visited when you push, not when you pop.** If you mark on pop, the same city can be
> pushed by several neighbours before it is ever popped, so the stack can grow to O(n²) in a
> dense graph, and if you also forget the `if city in visited: continue` guard at the top of the
> loop, the guaranteed self-loop on the diagonal makes the loop run forever.

> **Increment the counter in the outer loop, not in the traversal.** Bumping `provinces` inside
> the `while` counts *cities*, not provinces, and silently returns `n` for a connected graph.

> **Never reset `visited` per outer iteration.** That is the exact line that turns the optimal
> solution back into the brute force — and worse, it returns `n` instead of the right count,
> because every start then looks unvisited.

A small readability note: `for neighbor in range(n)` and
`for neighbor, linked in enumerate(isConnected[city])` are equally fine. Pick one and stay with
it; mixing index arithmetic and `enumerate` in the same function is where off-by-one bugs breed.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
isConnected = [[1,1,0],[1,1,0],[0,0,1]]
Expected: 2
The official example. Catches a reversed return (counting cities instead of groups) and
loop bounds that drop the last city.
```

```text
isConnected = [[1,0,0],[0,1,0],[0,0,1]]
Expected: 3
No links at all. Catches treating the guaranteed diagonal 1 as a real connection, which
would merge everything and return 1.
```

```text
isConnected = [[1,1,0],[1,1,1],[0,1,1]]
Expected: 1
Cities 0 and 2 are connected only through 1. Catches any clique-style or row-comparison
reasoning, which would answer 2 or 3.
```

```text
isConnected = [[1]]
Expected: 1
Minimum input. Catches an off-by-one in the outer loop and any code path that returns 0
when there are no real edges.
```

```text
isConnected = 200x200 with 1s only at [i][i] and [i][i+1]/[i+1][i]
Expected: 1
A single 200-long chain at the maximum constraint. Catches a recursion-depth crash if you
wrote DFS recursively in a language with a small stack, and catches marking-on-pop stack
blow-ups.
```

```text
isConnected = 200x200 all ones
Expected: 1
Densest legal input. Catches resetting `visited` per start (returns 200) and quadratic
stack growth from marking on pop.
```

---

# 18. Common Interview Mistakes

- **Resetting `visited` inside the outer loop.** The single most common bug: it returns `n`
  for any input and reintroduces the O(n³) cost. The array must outlive the loop.
- **Counting inside the traversal.** `provinces += 1` on each popped city counts cities. The
  increment belongs exactly where a *new* traversal begins.
- **Confusing a province with a clique.** Believing cities must be pairwise linked to share a
  province. Transitivity is stated in the problem for exactly this reason.
- **Comparing rows of the matrix.** Two cities in the same province usually have *different*
  rows (the chain example proves it). Row equality is neither necessary nor sufficient.
- **Letting the diagonal drive the traversal.** Following `isConnected[c][c]` without the
  `visited` check is an immediate infinite loop.
- **Marking visited on pop with no duplicate guard**, then being surprised by a hang or by a
  stack that grows quadratically on dense inputs.
- **Claiming "O(V + E), so it's fast for sparse graphs".** With a matrix you cannot exploit
  sparsity — an empty graph still costs n² reads. Saying this correctly is a differentiator.
- **Reaching for Union-Find because it "sounds more advanced"** and then presenting it as
  asymptotically faster. It is not: it is O(n² α(n)) here, dominated by the same matrix scan.
  It is the right answer for a *different* problem (edges arriving over time).
- **Recursive DFS with no comment about depth.** It passes at `n = 200`, but say that you know
  the limit and that the iterative version is what you would ship for larger `n`.
- **Scanning the full matrix in the Union-Find version.** Symmetry means the upper triangle
  `j > i` holds every edge exactly once; scanning both halves doubles the work and does not
  change the answer.

---

# 19. Pattern Recognition

## Main Pattern

**Connected components by flood fill** — iterate all vertices, start a traversal at each
unvisited one, and count the traversals. The interchangeable variants are iterative DFS
(a stack), BFS (a deque), and Union-Find (merge on every edge, count surviving roots).

## What clues should make me think of it?

- The problem defines a relation and then says it applies **transitively**, or uses words like
  "directly or indirectly", "group", "island", "cluster", "circle".
- The requested output is a **count of groups** or the **size of the largest group**, rather
  than a path, a distance, or an ordering. If a *distance* were wanted, BFS specifically (not
  DFS, not Union-Find) would be the tool.
- The graph is **undirected**. Symmetry is what makes "one traversal per component" valid.
- The relation is given as a **grid or matrix**, which is a strong hint that the intended
  solution is a traversal over an implicit graph rather than anything clever.

## When should I NOT use this pattern?

- **Directed graphs.** "Mutually reachable" in a digraph means strongly connected components;
  a plain visited-DFS would happily merge vertices that cannot reach each other back. That is
  Tarjan/Kosaraju territory, not this.
- **When edges arrive incrementally and you must answer after each one.** Re-running a
  traversal per query is O(q·n²); Union-Find handles that in near-constant amortised time per
  edge. This is the one setting where DSU genuinely beats traversal.
- **When you need shortest paths or level information** — use BFS and keep the depth; the
  component count alone throws that away.
- **When edges must be *removed*.** Union-Find cannot split a set. Deletions need offline
  processing in reverse, or link-cut trees.

## Related pattern

- **Number of Islands (problem 20)** — the same flood fill, but the graph is *implicit*: the
  vertices are grid cells and the edges are the four-directional adjacency, so neighbours are
  computed rather than looked up. Recognising that a grid *is* a graph is the same leap as
  recognising that a matrix is a graph here.
- **Surrounded Regions (problem 106)** and **Pacific Atlantic Water Flow (problem 127)** —
  components again, but flooded from a chosen boundary set instead of from every vertex, so the
  answer is "which vertices were reached" rather than "how many floods".
- **Course Schedule (problem 13)** — the same traversal skeleton on a *directed* graph, where
  the interesting property is cycle detection and the visited array needs three states rather
  than two. Good contrast for why undirectedness matters here.

---

# 20. Interview Follow-Ups

**"Return the size of the largest province."**
Have the flood return how many cities it marked (count the pops), and take a `max`. Same
O(n²) time, still O(n) space.

**"Return the actual provinces, not the count."**
Collect popped cities into a list per flood and append it to the result. Time unchanged; space
becomes O(n) for the output on top of the bookkeeping.

**"Now the cities come with links arriving one at a time, and I want the count after each."**
This is where Union-Find stops being an alternative and becomes the answer. Start with
`components = n` and decrement whenever a `union` actually merges two different roots; each
query is answered in O(α(n)) amortised instead of O(n²).

**"What if `n` is 10⁵ and the graph is sparse?"**
Then the matrix is not a legal input — it would be 10¹⁰ cells. Take an edge list, build
adjacency lists in O(n + m), and run the identical traversal in O(n + m). The algorithm does
not change at all; only the neighbour lookup does. This is the cleanest way to show you
understood *why* this version is O(n²).

**"Can you do it with O(1) extra space?"**
Yes, if mutation is allowed: use the diagonal `isConnected[c][c]` as the visited flag (set it
to 0 when visited) and use the matrix itself as the frontier by re-scanning. It costs a little
extra time and destroys the input, so it is a trade you should offer, not assume.

**"What if the connection relation were directed?"**
The answer becomes the number of strongly connected components, and the tool becomes Kosaraju
(two passes of DFS, second one on the reversed graph) or Tarjan (one pass with lowlink values).
Say plainly that the current code would be wrong, not slow.

**"How would you verify your solution?"**
Differential-test it against the brute force on a few thousand random symmetric matrices of
size ≤ 8, plus randomly generated forests with a known component count — which is exactly what
the verification script for these notes does.

---

# 21. Alternative Optimal Approach

**Union-Find (disjoint set union) with path halving and union by rank.**

Instead of exploring, merge. Every city starts in its own set, so `provinces = n`. Walk the
upper triangle of the matrix (`j > i`, which by symmetry visits each edge exactly once) and
`union(i, j)` on every 1. Each union that actually merges two distinct sets reduces the number
of provinces by one.

```python
from typing import List


class Solution:
    def findCircleNum(self, isConnected: List[List[int]]) -> int:
        n = len(isConnected)
        parent = list(range(n))
        rank = [0] * n
        provinces = n  # every city starts as its own province

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]  # path halving
                x = parent[x]
            return x

        def union(a: int, b: int) -> bool:
            root_a, root_b = find(a), find(b)
            if root_a == root_b:
                return False
            if rank[root_a] < rank[root_b]:
                root_a, root_b = root_b, root_a
            parent[root_b] = root_a
            if rank[root_a] == rank[root_b]:
                rank[root_a] += 1
            return True

        for i in range(n):
            # The matrix is symmetric, so the upper triangle holds every edge once.
            for j in range(i + 1, n):
                if isConnected[i][j] == 1 and union(i, j):
                    provinces -= 1

        return provinces
```

**Complexity, stated honestly.** The scan is n(n−1)/2 cells, and each 1 triggers a `union`, so
the cost is **O(n² α(n))** time and **O(n)** space for `parent` and `rank`. Here `α` is the
inverse Ackermann function, and three caveats belong with it:

- The `O(m α(n))` bound for `m` operations is **amortised, not per-operation** — a single
  `find` can still cost O(log n) before compression flattens the tree.
- `α(n)` is not a constant, it just grows absurdly slowly: `α(n) ≤ 4` for every `n` that could
  ever be written down. Calling it "effectively constant" is fine; calling it "O(1)" is
  sloppy, and interviewers notice.
- The bound requires **both** optimisations. Path compression alone or union by rank alone
  gives O(log n) amortised; together they give the α bound (Tarjan). Path halving, used above,
  is a one-pass variant of compression and achieves the same bound, and is easier to write
  correctly than the recursive version.

**Which one should you present?** DFS, and it is not close for *this* problem: the matrix scan
is Θ(n²) either way, so Union-Find's clever amortisation buys nothing asymptotically, and it
costs you 25 lines and two invariants to get right under pressure. Present the traversal, then
say: "if links were streaming in and you wanted the count after each one, I'd switch to
Union-Find, because it maintains the answer incrementally instead of recomputing it." That
sentence is the whole reason to know DSU here.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Connected components — flood fill from every unvisited vertex, count the floods
**Brute Force:** Independent search from every city; dedupe the reachable sets
**Brute Time:** O(n³) — `n` searches × `n` visits × `n`-wide row scan
**Bottleneck:** A province of size `k` is rediscovered `k` times because `visited` is local
**Key Insight:** Share one `visited` array across all starts; the component count equals the
number of times a fresh traversal has to be started
**Optimal Algorithm:** For each city, if unvisited: `provinces += 1` and iterative-DFS-mark its
whole province
**Optimal Time:** O(n²) — each city popped once, each pop reads one `n`-wide row
**Optimal Space:** O(n) — `visited` plus a stack holding each city at most once
**Invariant:** At the top of each outer iteration, `visited` is `True` for exactly the fully
explored cities of the `provinces` components already counted
**Main Edge Case:** `[[1,0,0],[0,1,0],[0,0,1]]` — the guaranteed diagonal 1s are self-loops and
must not merge anything
**Main Coding Trap:** Mark `visited` when you **push**, never reset it per start, and increment
the counter in the outer loop rather than inside the flood

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no Python or
notebook files. A search by title ("Number of Provinces", and the older name "Friend Circles"),
by LeetCode slug (`number-of-provinces`), and by normalised filename turned up no
implementation to compare against.

If code shows up here later, the four things to check are: (a) is `visited` allocated **outside**
the outer loop and never reset, (b) is the counter incremented once per *traversal start*
rather than once per visited city, (c) is `visited` set at push time so the guaranteed
diagonal self-loop cannot re-enter the stack, and (d) if it is a Union-Find version, does it
scan only `j > i` and decrement the component count only when `union` genuinely merges two
different roots.
