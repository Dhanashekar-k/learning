# Evaluate Division

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/evaluate-division
**Topics:** Array, String, Depth-First Search, Breadth-First Search, Union Find, Graph, Shortest Path
**Main Pattern:** Graph modelling — path product on a weighted undirected graph (DFS/BFS per query)
**CSV Position:** 155
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed a list of facts, each of the form "this variable divided by that variable equals
this number". `equations[i] = [Ai, Bi]` together with `values[i] = 2.0` means `Ai / Bi = 2.0`.
Then we are handed a list of questions of the same shape — `queries[j] = [Cj, Dj]` asks "what is
`Cj / Dj`?" — and we must return one float per query, or `-1.0` when the facts do not pin the
answer down.

The variables are **strings**, not numbers: `"a"`, `"x2"`, `"bc"`. No variable ever gets an actual
numeric value. We are never told that `a = 6`; we are only told how `a` compares to `b`. That is
the crux: the input describes *relationships*, and an answer has to be assembled by chaining
relationships together.

Details that change the code:

- **Every equation is usable in both directions.** `a / b = 2.0` also tells us `b / a = 0.5`.
  Nothing in the statement says so explicitly — it is just arithmetic — and forgetting it is the
  single most common way to get half the queries wrong.
- **Facts compose by multiplication.** `a/b = 2` and `b/c = 3` give `a/c = (a/b)(b/c) = 6`. The
  `b` cancels. Chain any number of these and the intermediates all cancel, leaving the endpoints.
- **`-1.0` covers two different failures.** Either a variable in the query never appeared in any
  equation at all (it is *undefined*), or both variables are defined but there is no chain of
  facts linking them.
- **`x / x` is `1.0` only if `x` is a known variable.** In Example 1, `["a","a"] -> 1.0` but
  `["x","x"] -> -1.0`, because `x` never appears in any equation. Mathematically `x/x = 1` for
  any nonzero `x`, but the problem's rule is that an undefined variable makes the query
  undeterminable, full stop. This one line in the statement is what most wrong submissions miss.
- **The input is guaranteed consistent** — no contradictions, no division by zero. So we never
  have to reconcile two different derivations of the same ratio, and we never have to validate.
- Constraints: `1 <= equations.length <= 20`, `1 <= queries.length <= 20`,
  `0.0 < values[i] <= 20.0`, variable names are 1–5 characters of lowercase letters and digits.

What makes it hard is not the arithmetic. It is seeing that "chain facts until the intermediate
variables cancel" is literally "walk from one node to another along edges and multiply the weights
you cross", and that "cannot be determined" is literally "there is no path". Once the problem is
restated as a graph, the code is short. Getting to that restatement is the interview.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate what an equation is: a ratio between two *named* variables, with no absolute values
   anywhere.
2. Say out loud that two facts chain by multiplication, and show it on two edges.
3. Say that each fact is bidirectional, with the reciprocal weight going the other way.
4. Name the model — nodes are variables, edges are ratios — and say a query is a path product.
5. Point out the two ways a query can fail, and that they need different handling in code.

Something you could actually say:

> "So I never learn what `a` is, only how `a` compares to `b`. If I know `a/b = 2` and `b/c = 3`,
> then `a/c` is `2 × 3 = 6` — the `b` cancels. That composition rule is a big hint: it says the
> facts are edges and the answer is a product along a chain. And the facts go both ways, so `b/a`
> is `1/2`. So I'll build an undirected graph, variables as nodes, and put weight `v` on the edge
> from `A` to `B` and `1/v` on the edge back. Then `C/D` is 'find any path from `C` to `D` and
> multiply the weights'. If either name isn't in the graph, or they're in different components,
> I return `-1.0`. One thing I want to flag: `x/x` is `1.0` if `x` is a known variable, but `-1.0`
> if `x` never appears — I'll handle those separately."

Saying "path product" before you write anything is most of the signal the interviewer is looking
for. Everything after it is implementation.

---

# 3. Clarifying Questions

- **Are all the queries available up front, or do they stream in one at a time?** Batch queries
  invite per-query search; a long-lived stream of queries makes preprocessing worth it.
- **Can new equations arrive after queries have started?** If facts and questions interleave, an
  incremental structure (weighted union-find) beats rebuilding a graph.
- **Roughly how many variables versus how many queries?** If queries vastly outnumber variables,
  an `O(V³)` all-pairs precomputation amortises to `O(1)` per query and wins.
- **How much floating-point drift is acceptable?** Long chains multiply relative error; if the
  answers feed something precision-sensitive, working with exact fractions or in log-space is
  worth discussing.
- **Can the same pair appear in two equations?** The statement promises consistency, but redundant
  edges (`a/b` given directly *and* derivable through `c`) are allowed, and I want to confirm my
  code just ignores the redundancy rather than trying to reconcile it.
- **Do you want the derivation chain returned as well, for debugging?** That is a one-line change
  (carry the path along) and interviewers sometimes ask for it as a follow-up.

**Which constraints actually decide the algorithm:** at most 20 equations and 20 queries, this
problem is not a performance test at all — the entire graph has at most 40 nodes and 20 edges, so
even a wasteful search finishes instantly. What the constraints *do* tell you is that the
interviewer is grading the **model**, not the micro-optimisation: can you turn a bag of ratios into
a graph, and do you handle "undefined variable" and "unreachable" separately and correctly. The
one place the constraints do bite is `0.0 < values[i]`: every weight is strictly positive, so every
path product is strictly positive, which makes `-1.0` a safe sentinel that can never collide with a
real answer, and makes the reciprocal `1 / value` always well defined.

---

# 4. What Should I Notice?

### "Ai / Bi = values[i]" — a fact about a *pair*, not a value for a variable

There is no equation of the form `a = 5` anywhere in the input. Every fact ties exactly two names
together. Whenever your data is "a number attached to a pair of entities", you are looking at an
edge list, and the entities are nodes. That is the first and biggest clue, and it arrives before
you have read a single example.

### Ratios compose by multiplication, and the intermediates cancel

`(a/b) × (b/c) × (c/d) = a/d`. Every interior variable appears once in a numerator and once in a
denominator and vanishes. That telescoping is precisely why a *path* — a sequence of edges where
consecutive edges share an endpoint — is the right object: sharing an endpoint is what makes the
cancellation happen. If ratios composed by *addition* you would want a shortest-path algorithm on
sums; because they compose by multiplication you want a product along the path.

### Each equation gives two edges, and the second weight is the reciprocal

`a/b = 2` is `b/a = 0.5`. So the graph is undirected in structure but the weight depends on the
direction you traverse. In code this means one equation pushes **two** entries into the adjacency
map: `a -> (b, 2.0)` and `b -> (a, 0.5)`. The alternative — keeping a directed graph and dividing
when you traverse an edge backwards — is more code and more chances to invert something.

### "Return -1.0 if the answer does not exist" is a reachability question in disguise

We are not asked for a shortest, cheapest or best path. We are asked whether *any* path exists,
and if one does, what it multiplies to. That is plain graph traversal — DFS or BFS — not Dijkstra.
The moment you catch yourself reaching for a priority queue, re-read the question: there is no
notion of a better answer here, because all paths give the same product.

### "The input is always valid" — so every path gives the same answer

This is a licence to stop at the first path found. If the facts were allowed to contradict each
other (`a/b = 2`, `b/c = 3`, `a/c = 7`), different routes would produce different numbers and
"which route" would suddenly matter. Consistency is what turns an enumeration problem into a
search problem.

### Variables are strings of up to five characters

Not integers, not indices `0..n-1`. So the adjacency structure is a **dict keyed by string**, not
a list indexed by number, and the "does this variable exist?" test is a dict membership check.
Also worth noticing: `"bc"` in Example 2 is a *single* variable named `bc`, not `b` times `c`.
Never parse or split a variable name.

### Values are strictly positive and bounded by 20

No zero weights (so no division by zero when we take reciprocals), no negatives (so no sign
bookkeeping), and a real answer can never be `-1.0` or `0.0`. That last point is what makes the
sentinel-return style safe here; in a problem where a legitimate answer could be negative, you
would return `None` instead.

---

# 5. Brute-Force Approach

## Intuition

Forget graphs for a moment and think like an algebra student. To find `a/c`, you look for a chain
of substitutions: start from `a`, use some equation that mentions `a` to get to another variable,
use an equation mentioning that one, and keep going until you land on `c`. Multiply the ratios you
used along the way.

You do not know in advance which chain works, so you try them all: at each step, branch into every
equation that touches the variable you are currently standing on. To avoid looping forever
(`a -> b -> a -> b -> ...`) you refuse to reuse a variable already on the current chain — but you
free it again when you backtrack, because a variable rejected on one chain might be exactly what a
different chain needs.

This is exhaustive enumeration of every simple path from `C` to `D`. Each path yields a candidate
product; the problem's consistency guarantee means they are all equal, so we return the first.

## Algorithm

1. Build an adjacency map: for each equation `[A, B]` with value `v`, record `A -> (B, v)` and
   `B -> (A, 1/v)`.
2. For each query `[C, D]`:
   1. If `C` or `D` is absent from the map, append `-1.0` and move on.
   2. Otherwise run a backtracking search from `C` carrying a running product, initially `1.0`,
      and a set of variables used so far on the current chain.
   3. On arriving at a node equal to `D`, record the running product as one candidate answer.
   4. Otherwise mark the node as used, recurse into every unused neighbour with the product
      multiplied by that edge's weight, then **unmark** the node so other chains may use it.
   5. Append the first candidate found, or `-1.0` if the list of candidates is empty.

## Python Code

```python
from typing import Dict, List, Tuple


class Solution:
    def calcEquation(
        self, equations: List[List[str]], values: List[float], queries: List[List[str]]
    ) -> List[float]:
        # adjacency: node -> list of (neighbour, weight) where weight = node / neighbour
        graph: Dict[str, List[Tuple[str, float]]] = {}
        for (top, bottom), value in zip(equations, values):
            graph.setdefault(top, []).append((bottom, value))
            graph.setdefault(bottom, []).append((top, 1.0 / value))

        def all_path_products(node: str, target: str, product: float,
                              path: set) -> List[float]:
            """Every simple path node -> target, as the product of its edge weights."""
            if node == target:
                return [product]
            found = []
            path.add(node)
            for neighbour, weight in graph[node]:
                if neighbour not in path:
                    found.extend(
                        all_path_products(neighbour, target, product * weight, path)
                    )
            path.remove(node)  # backtrack: this node is free for other chains again
            return found

        answers = []
        for start, end in queries:
            if start not in graph or end not in graph:
                answers.append(-1.0)
                continue
            products = all_path_products(start, end, 1.0, set())
            answers.append(products[0] if products else -1.0)
        return answers
```

## Time Complexity

Building the graph is `O(E)` where `E` is the number of equations: one pass, two dict appends
each.

The search is the expensive part. Let `V` be the number of distinct variables. The recursion
enumerates every *simple path* out of the source. In a densely connected component the number of
simple paths starting at a fixed node is
`(V-1) + (V-1)(V-2) + (V-1)(V-2)(V-3) + … ≈ e·(V-1)!` — one term per path length, each term
counting the ordered choices of distinct intermediate nodes. So a single query costs
**`O(V!)`** in the worst case, and `Q` queries cost `O(Q · V!)`.

The saving grace on *this* problem is that `E <= 20` bounds how dense the graph can be: a
component with `k` nodes needs `k(k-1)/2` edges to be complete, so 20 edges permit at most a
6–7 node complete component plus leftovers. `6! = 720`, so the factorial never actually gets off
the ground here and this code passes LeetCode comfortably.

## Space Complexity

`O(V + E)` for the graph, plus `O(V)` for the recursion stack and the `path` set (a simple path
visits each variable at most once), plus `O(P)` for the list of candidate products where `P` is
the number of simple paths found — which is the same factorial quantity as above, and is pure
waste since we only ever read the first element.

## Why This Approach Is Too Slow / Not Ideal

Two concrete pieces of waste, and they are different from each other:

1. **We compute every path's product when they are all guaranteed equal.** The problem tells us
   the input is consistent. Consistency means `a -> b -> d` and `a -> c -> d` multiply to the same
   number. We do the second computation to learn something we already knew.
2. **The same node is expanded once per distinct chain that reaches it.** In a diamond
   `a-b-d`, `a-c-d`, node `d` is explored from two different prefixes. In a bigger graph a node
   deep in the component is re-expanded exponentially many times, each time re-walking the same
   subgraph beneath it. The `path.remove(node)` line — the backtracking undo — is exactly what
   licenses that re-expansion.

The second point is the real bottleneck, and it is worth naming precisely: **the amount of work is
proportional to the number of paths, when the amount of *information* is proportional to the number
of nodes.**

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Take a component shaped like a ladder: `a` connects to `b1` and `c1`, both connect to `m`, and `m`
connects onwards to `b2`/`c2`, which reconnect, and so on. Every "rung" doubles the number of
distinct chains reaching the far end. After ten rungs there are 1024 chains, and the subgraph past
the tenth rung is walked 1024 times — producing 1024 numbers that are all bit-for-bit the same
answer (up to floating point).

Written as a question: *what did the 1024th visit to that subgraph tell us that the first did not?*
Nothing. The first visit already established both facts we care about: whether the target is
reachable from there, and what the ratio to it is.

There is also a subtler repetition. Each chain re-derives the ratio from the source to a node it
has already reached by another route. `a/m` is computed once via `b1` and once via `c1`. Since the
input is consistent, those are the same number.

## What information do I wish I had?

> "When my search arrives at variable `u`, I wish I knew whether I have *ever* stood on `u`
> before during this query — and if I have, I want to abandon this chain immediately, without
> exploring anything beneath `u`."

Two separate claims are bundled in that wish, and both need justifying before the code is allowed
to do it:

**Claim A — one path is enough.** The input is consistent, which means there exists (at least
conceptually) an assignment of real numbers to variables such that every equation holds. Under
such an assignment, the product along *any* path from `C` to `D` telescopes to `C_value / D_value`.
Different paths, same number. So the moment one path is found, searching for others is pointless.

**Claim B — never re-expanding a node is safe.** This is the standard property of depth-first
search with a permanent visited set: starting from `C`, DFS visits **exactly** the set of nodes
reachable from `C`. It never visits an unreachable node (it only walks real edges) and it never
misses a reachable one (any reachable node has a path from `C`; walk that path and the first node
on it not visited by the DFS would have been discovered when its predecessor was expanded — a
contradiction). So if `D` is reachable at all, the DFS reaches it. Dropping the backtracking undo
therefore cannot turn a "found" into a "not found".

Notice what claim B is *not* saying. It is not saying "the first path found is the best path" —
there is no better or worse here. It is saying reachability does not depend on how you got
somewhere, which is true for undirected traversal and is exactly why the visited set may be
permanent.

## What data structure or technique provides that?

A **`visited` set**, scoped to one query, that is added to and never removed from. That single
change — delete the `path.remove(node)` line, and mark nodes when you first push them — converts
path enumeration into graph traversal.

Concretely, the optimal version carries three things:

- `graph`: `dict` from variable name to a list of `(neighbour, weight)` pairs, built once and
  shared by all queries.
- `stack`: pairs `(node, product_so_far)`. Pairing the running product with the node is the trick
  that makes the iterative version as clean as the recursive one — the product travels with the
  frontier rather than living in a recursion variable.
- `visited`: the set of nodes already pushed.

DFS or BFS both work; nothing here prefers one over the other, because we are not looking for a
shortest anything. I use an explicit stack rather than recursion so the code has no depth limit to
worry about if the constraints ever grow.

## What complexity does that remove?

| | per query | total |
| --- | --- | --- |
| enumerate all simple paths | `O(V!)` worst case | `O(Q · V!)` |
| DFS with a permanent visited set | `O(V + E)` | `O(E + Q(V + E))` |

Each node enters the stack at most once, so at most `V` pops. Each pop scans that node's adjacency
list, and summing adjacency list lengths over all nodes gives `2E` (each equation contributed two
directed entries). So one query is `O(V + E)`, and since every variable appears in some equation,
`V <= 2E` and the per-query cost is simply `O(E)`.

**Factorial → linear.** And it costs nothing extra in space: the `visited` set is `O(V)`, the same
order as the backtracking `path` set it replaces, and we stop allocating the list of redundant
products.

---

# 7. Optimal Approach

## Core Idea

Build the graph once. Answer each query with one traversal that carries a running product from the
source, and return the product the instant the target is popped.

Before traversing at all, check that both variable names exist as keys in the graph. This guard is
not an optimisation — it is a correctness requirement, because it is the only thing that
distinguishes `"a"/"a" = 1.0` (a known variable) from `"x"/"x" = -1.0` (an unknown one).

## Why This Works

Fix any query `(C, D)` where both names are known.

- If `D` is not reachable from `C`, the DFS exhausts `C`'s connected component, the stack empties,
  and we return `-1.0`. Correct: with no chain of equations linking the two variables, no
  assignment of values is forced, so the ratio genuinely is not determined.
- If `D` is reachable, the DFS pops `D` at some point. The product carried on that stack entry is
  the product of the weights along the path from `C` to `D` in the DFS tree — a genuine path in the
  graph. Telescoping that product gives `C / D`.
- Because the input is consistent, *which* path the DFS happened to find does not affect the value.
  So the answer does not depend on adjacency-list order, stack versus queue, or anything else about
  the traversal.

## Invariant

**Every entry `(u, w)` sitting on the stack satisfies: `w` is the product of the edge weights along
the path from the source to `u` that the traversal used to discover `u`; and `visited` contains
exactly the nodes that have ever been pushed.**

Consequences that make the code correct:

- `w` is always a *valid* ratio `u_value / source_value`… more precisely `source_value / u_value`,
  since edge weight `top -> bottom` is `top/bottom` and the products telescope in that direction.
  So when `u == D`, `w` is exactly the requested `C / D`.
- Because `visited` is only ever added to, each node is pushed at most once, which bounds the total
  work and guarantees termination.
- The source is pushed with product `1.0`, so a query `C / C` returns `1.0` on the very first pop,
  without touching a single edge.
- Every `w` is strictly positive (a product of positive weights), so the `-1.0` returned on failure
  can never be mistaken for a real answer.

---

# 8. Step-by-Step Optimal Algorithm

1. Create an empty dict `graph` mapping a variable name to a list of `(neighbour, weight)` pairs.
2. For each equation `[top, bottom]` with its value `v`:
   1. Append `(bottom, v)` to `graph[top]` — traversing `top -> bottom` multiplies by `top/bottom`.
   2. Append `(top, 1.0 / v)` to `graph[bottom]` — the same fact read backwards.
   Use `setdefault` (or a `defaultdict`) so the first appearance of a name creates its list.
3. For each query `[start, end]`:
   1. If `start` is not a key of `graph`, or `end` is not a key of `graph`, output `-1.0` and
      continue. Do this **before** any traversal.
   2. Initialise `stack = [(start, 1.0)]` and `visited = {start}`.
   3. While the stack is non-empty:
      1. Pop `(node, product)`.
      2. If `node == end`, output `product` and stop this query.
      3. For each `(neighbour, weight)` in `graph[node]`: if `neighbour` is not in `visited`, add
         it to `visited` and push `(neighbour, product * weight)`.
   4. If the stack drained without reaching `end`, output `-1.0`.
4. Return the collected outputs, one per query, in query order.

The two order-sensitive details: **the existence check comes before the traversal**, and
**`visited` is updated when a node is pushed, not when it is popped**.

---

# 9. Optimal Python Solution

```python
from typing import Dict, List, Tuple


class Solution:
    def calcEquation(
        self, equations: List[List[str]], values: List[float], queries: List[List[str]]
    ) -> List[float]:
        # adjacency: node -> list of (neighbour, weight) where weight = node / neighbour
        graph: Dict[str, List[Tuple[str, float]]] = {}
        for (top, bottom), value in zip(equations, values):
            graph.setdefault(top, []).append((bottom, value))
            graph.setdefault(bottom, []).append((top, 1.0 / value))

        def ratio(start: str, end: str) -> float:
            """Product of the weights along one path start -> end, or -1.0 if none."""
            stack = [(start, 1.0)]
            visited = {start}
            while stack:
                node, product = stack.pop()
                if node == end:
                    return product
                for neighbour, weight in graph[node]:
                    if neighbour not in visited:
                        visited.add(neighbour)  # mark on push, not on pop
                        stack.append((neighbour, product * weight))
            return -1.0

        return [
            ratio(a, b) if a in graph and b in graph else -1.0
            for a, b in queries
        ]
```

---

# 10. Optimal Complexity

## Time Complexity

Let `E` be the number of equations, `Q` the number of queries, and `V` the number of distinct
variables.

**Building the graph: `O(E)`.** One pass over the equations, two dict lookups and two list appends
per equation, all expected `O(1)` — the keys are strings of at most five characters, so hashing
them is `O(1)` with a small constant.

**One query: `O(V + E)`.** Each node is added to `visited` at most once and therefore pushed at
most once and popped at most once, giving at most `V` iterations of the while loop. The inner
`for` at node `u` runs `deg(u)` times, and `Σ deg(u) = 2E` because each equation contributed one
directed entry in each direction. Total `O(V + E)`. Since every variable comes from some equation,
`V <= 2E`, so this is really `O(E)`.

**All together: `O(E + Q(V + E))`.** With the stated limits (`E, Q <= 20`, `V <= 40`) that is a few
hundred operations for the whole input.

## Space Complexity

**`O(V + E)`** total. The graph stores `2E` `(neighbour, weight)` pairs across `V` keys. Per query
the `visited` set and the stack each hold at most `V` entries, and both are discarded when the
query finishes, so query space does not accumulate across queries. The output array is `O(Q)` and
is required output, not auxiliary. There is no recursion, so no stack depth to account for.

---

# 11. Why Is This Optimal?

For a *single* query with no preprocessing, yes, up to constant factors. Deciding whether `D` is
reachable from `C` requires, in the worst case, examining the entire connected component of `C`:
if any edge went unexamined, an adversary could delete it and change a reachable target into an
unreachable one without the algorithm noticing. That gives an `Ω(V + E)` lower bound on a single
query, matching the algorithm.

For the problem as a whole, this is the **standard interview-optimal solution**, not the
information-theoretic optimum, and the tradeoff has a name. We re-traverse the graph `Q` times
because we keep no state between queries. Two preprocessing schemes beat it when `Q` is large:

- **Weighted union-find** (section 21): `O((E + Q)·α)` overall — effectively constant per query
  after the edges are absorbed. This is the right answer if equations and queries interleave.
- **Floyd–Warshall closure**: precompute the ratio between every pair in `O(V³)`, then answer each
  query in `O(1)`, for `O(V³ + Q)` overall. Worth it precisely when `Q > V³/(V+E)`.

With `Q <= 20` none of that pays for itself, and the DFS version is the one to write. Saying that
tradeoff out loud — "per-query DFS is optimal here because Q is tiny; if queries were a hot path I
would preprocess" — is the answer an interviewer is listening for.

---

# 12. Correctness Reasoning

**Unknown variables produce `-1.0`.** A name appears as a key of `graph` if and only if it occurs
in some equation, because the only writes to `graph` are the two `setdefault` calls per equation.
The guard `a in graph and b in graph` therefore tests exactly the statement's definition of
"defined". This is also what makes `["x","x"] -> -1.0` come out right: the equality of the two
names is never even examined, because the guard fails first.

**Known variable over itself produces `1.0`.** With `start == end` both present, the traversal
pushes `(start, 1.0)`, pops it immediately, finds `node == end`, and returns `1.0`. No edge is
traversed, so this holds even for a variable whose component is a single edge.

**A returned product is the correct ratio.** Suppose `D` is popped carrying product `w`, and let
`C = u0, u1, …, uk = D` be the discovery path. Each step `ui -> ui+1` used an edge whose weight is
`ui / ui+1` — true for the forward direction by definition of the input, and true for the reverse
direction because we stored `1/v`, and `1/(A/B) = B/A`. Then
`w = (u0/u1)(u1/u2)…(uk-1/uk)`, every interior term cancels, and `w = u0/uk = C/D`.

**A returned `-1.0` is correct.** The loop only ends with an empty stack after every node reachable
from `C` has been pushed and popped without matching `D` (see claim B in section 6). If `D` is in a
different connected component, then no chain of equations connects the two variables, so the given
facts are satisfied by infinitely many assignments with different `C/D` ratios — the answer is
genuinely undetermined and `-1.0` is right.

**The answer does not depend on traversal order.** Consistency of the input means all `C -> D` paths
have equal products, so whether the stack finds a two-edge route or a five-edge route, the number
is the same. (This is also the reason it is safe to swap the stack for a queue.)

**It terminates.** A node is pushed only when it is simultaneously added to `visited`, and never
removed from `visited`, so at most `V` pushes happen; the while loop consumes one entry per
iteration.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Query names a variable that never appears | `equations=[["a","b"]]`, query `["a","c"]` | `KeyError` on `graph[start]`, or a `defaultdict` silently inventing the node | The `a in graph and b in graph` guard runs before any traversal |
| Unknown variable divided by itself | query `["x","x"]` with no `x` anywhere | Returning `1.0` because the names are equal | Existence is checked first; equality of names is never reached |
| Known variable divided by itself | query `["a","a"]` | Requiring a real edge, or returning `-1.0` | Source is pushed with product `1.0` and popped immediately |
| Both variables known but in different components | `[["a","b"],["c","d"]]`, query `["a","c"]` | Assuming "known" implies "connected" | The DFS drains `a`'s component and falls through to `return -1.0` |
| Reversed query | `a/b = 2` given, query `["b","a"]` | Only storing the forward edge, so the reverse is unreachable | Both directions are inserted, the reverse carrying `1/v` |
| A cycle in the equations | `[["a","b"],["b","c"],["a","c"]]` | Infinite loop; or trusting one derivation over another | `visited` prevents re-entry; consistency makes both derivations equal |
| Long chain of equations | `v0/v1 = … = v14/v15 = 2`, query `["v0","v15"]` | Stopping the search early, or accumulating the product in the wrong direction | The product travels on the stack entry and multiplies once per edge crossed |
| Multi-character variable names | `[["bc","cd"]]`, query `["bc","cd"]` | Treating `"bc"` as `b × c`, or comparing only the first character | Names are used as opaque dict keys and compared with `==` |

---

# 14. Dry Run the Optimal Solution

`equations = [["a","b"], ["b","c"], ["bc","cd"]]`, `values = [1.5, 2.5, 5.0]`.

The graph that gets built:

```text
a  -> [(b, 1.5)]
b  -> [(a, 0.666…), (c, 2.5)]
c  -> [(b, 0.4)]
bc -> [(cd, 5.0)]
cd -> [(bc, 0.2)]
```

Note `bc` and `cd` form their own component, entirely separate from `a`–`b`–`c`.

Query `["a","c"]`, expected `1.5 × 2.5 = 3.75`:

| step | stack (top on the right) | popped | product | `node == end`? | pushes |
| ---- | ------------------------ | ------ | ------- | -------------- | ------ |
| 0 | `[(a, 1.0)]` | — | — | — | initial; `visited = {a}` |
| 1 | `[]` | `(a, 1.0)` | 1.0 | no | `(b, 1.0×1.5 = 1.5)`; `visited = {a, b}` |
| 2 | `[(b, 1.5)]` | `(b, 1.5)` | 1.5 | no | `a` already visited; push `(c, 1.5×2.5 = 3.75)`; `visited = {a,b,c}` |
| 3 | `[(c, 3.75)]` | `(c, 3.75)` | 3.75 | **yes** | **return 3.75** |

Query `["a","cd"]`, expected `-1.0`:

| step | popped | product | pushes | note |
| ---- | ------ | ------- | ------ | ---- |
| 0 | — | — | `visited = {a}` | `a` and `cd` are both in `graph`, so the guard passes |
| 1 | `(a, 1.0)` | 1.0 | `(b, 1.5)` | |
| 2 | `(b, 1.5)` | 1.5 | `(c, 3.75)` | `a` skipped — already visited |
| 3 | `(c, 3.75)` | 3.75 | none | `b` already visited |
| 4 | stack empty | — | — | **return -1.0** — reachability, not existence, is what failed |

---

# 15. How I Would Explain This While Coding

> "First I'll turn the equations into a graph. Each equation is one fact about a pair, and it
> works in both directions, so for `a/b = 2` I store an edge `a -> b` with weight 2 and an edge
> `b -> a` with weight one-half. The weight is 'what you multiply by when you walk this edge'.
>
> Then a query `C/D` is just: is there a path from `C` to `D`, and if so what do the weights along
> it multiply to? I'll do a DFS with an explicit stack, and I'll carry the running product in the
> stack entry alongside the node — so when I push a neighbour I push `product × weight`. When I pop
> a node equal to the target, the product I'm holding *is* the answer, and I return immediately.
>
> Before I search, I check both names are actually in the graph. That's not just defensive — it's
> the difference between `a/a` being 1 and `x/x` being minus one, which the problem calls out
> explicitly. If either name is unknown, I don't search at all.
>
> The visited set is per query and I add to it when I push, never when I pop, so no node is ever
> expanded twice. That's safe because the problem guarantees the equations don't contradict each
> other — every path between two variables gives the same product, so the first path I find is as
> good as any other. That guarantee is exactly what stops this from being an exponential
> all-paths enumeration.
>
> Building the graph is linear in the equations, each query is linear in the size of the graph, so
> overall it's `O(E + Q(V+E))`."

---

# 16. How I Should Code It in an Interview

1. Build the adjacency dict first, in its own loop, and say the weight convention out loud:
   "`graph[x]` holds `(y, x/y)` pairs." Writing that convention as a comment above the dict saves
   you from inverting a weight later.
2. Use `zip(equations, values)` and unpack in the loop header — `for (top, bottom), value in ...`.
   Naming the two variables `top` and `bottom` rather than `a` and `b` keeps the direction of the
   ratio straight in your head while you write the reciprocal.
3. Write the traversal as a small named helper taking `(start, end)`. Keeping it separate from the
   query loop means the guard and the search do not get tangled.
4. Push `(node, product)` **pairs**. Do not try to keep the running product in a variable outside
   the loop — with a stack, different frontier entries sit at different depths and a single
   variable cannot represent all of them.
5. Return `product` the moment `node == end`; do not finish the traversal first.
6. Build the answers with a comprehension that applies the existence guard inline, or with an
   explicit loop — either is fine, but the guard must be there.

Order-of-operations traps worth stating explicitly:

> **Check that both names exist *before* traversing.** If you use a `defaultdict(list)` and skip
> the guard, then `x/x` for an unknown `x` pushes `(x, 1.0)`, pops it, sees `node == end`, and
> returns `1.0` — the wrong answer, and one that no small test with distinct variables will catch.
> A `defaultdict` also mutates the graph as a side effect of a failed lookup, inventing nodes.

> **Mark `visited` when you push, not when you pop.** Marking on pop still terminates, but the same
> node can sit on the stack several times, and the stack can grow to `O(E)` entries with redundant
> expansions. Marking on push keeps each node in the frontier exactly once.

> **The reverse edge is `1.0 / value`, not `-value` and not `value`.** Store it as a float division
> at build time; do not "handle direction" inside the traversal.

> **Do not sort, and do not use a heap.** There is no shortest path here. If you find yourself
> importing `heapq`, you have modelled the problem as an optimisation when it is a reachability
> question.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
equations = [["a","b"],["b","c"]], values = [2.0,3.0]
queries = [["a","c"],["b","a"],["a","e"],["a","a"],["x","x"]]
Expected: [6.0, 0.5, -1.0, 1.0, -1.0]
The full official example. Catches four separate bugs at once: no chaining (a/c),
no reverse edges (b/a), no existence guard (a/e), and the x/x-versus-a/a distinction.
```

```text
equations = [["a","b"],["c","d"]], values = [2.0,3.0]
queries = [["a","c"],["a","d"],["a","b"]]
Expected: [-1.0, -1.0, 2.0]
Two disconnected components. Catches code that treats "both variables are known" as
"the answer exists", and code that crashes when the traversal drains without a hit.
```

```text
equations = [["a","b"],["b","c"],["a","c"]], values = [2.0,3.0,6.0]
queries = [["c","a"],["b","a"]]
Expected: [0.1666666..., 0.5]
A cycle. Catches an infinite loop from a missing visited set, and confirms the redundant
edge does not corrupt the answer.
```

```text
equations = [["ab","b"],["b","abc"]], values = [2.0,4.0]
queries = [["ab","abc"],["a","ab"]]
Expected: [8.0, -1.0]
Multi-character names that share prefixes. Catches any accidental character-level
comparison or name parsing, and confirms "a" is not silently treated as known.
```

```text
equations = [["v0","v1"],["v1","v2"],...,["v14","v15"]], values = [2.0]*15
queries = [["v0","v15"],["v15","v0"]]
Expected: [32768.0, 0.000030517578125]
A 15-edge chain. Catches a traversal that only looks one hop deep, and a product that is
accumulated in the wrong direction (you would get the reciprocal).
```

---

# 18. Common Interview Mistakes

- **Storing only the forward edge.** `a/b = 2` must also give `b -> a` with weight `0.5`. Half the
  queries silently return `-1.0` and the bug looks like a traversal problem, not a build problem.
- **Skipping the existence check**, or using `defaultdict(list)` without one. This is the bug that
  makes `["x","x"]` return `1.0`. It is the specific trap this problem is built around.
- **Assuming "both variables known" means "connected".** Two separate components are perfectly
  legal, and the correct answer for a cross-component query is `-1.0`.
- **Forgetting the visited set entirely.** With any cycle in the equations — and cycles are legal,
  since redundant consistent facts are allowed — the traversal never terminates.
- **Reaching for Dijkstra or a priority queue.** There is no cost to minimise. Every path gives the
  same product, so a plain DFS or BFS is not just sufficient, it is the *correct* model.
- **Carrying the running product in a variable outside the stack**, which mixes up products from
  different branches. The product belongs to the frontier entry, not to the traversal.
- **Comparing floats with `==` when testing.** Products of many multiplications drift; assert with
  a tolerance (`math.isclose`) rather than exact equality, and remember LeetCode itself accepts
  answers within `1e-5`.
- **Rebuilding the graph inside the query loop.** It depends only on the equations. Build it once.
- **Jumping straight to weighted union-find** without first showing the graph model. Union-find is
  a fine answer, but if you cannot explain the DFS version you look like you memorised a template.

---

# 19. Pattern Recognition

## Main Pattern

**Graph modelling — turn relations between named entities into weighted edges, and turn a derived
relation into a path product.**

## What clues should make me think of it?

- The input is a list of facts, each connecting exactly **two** named things, with a number
  attached. That is an edge list, whatever the problem calls it.
- The facts **compose**: combining two of them yields a fact of the same type about the outer pair.
  Composition by multiplication means path products; composition by addition means path sums;
  composition by "and" means plain reachability.
- Each fact is **invertible** (`a/b` gives `b/a`), which makes the graph undirected with a
  transformed weight on the reverse edge.
- The answer includes an explicit "cannot be determined" case, which almost always translates to
  "no path" / "different connected component".
- No absolute values are ever given — only relative ones. A problem that fixes no anchor point is
  telling you the answer only depends on relative structure.

## When should I NOT use this pattern?

- When the facts do **not** compose. If you were told `a + b = 5` and `b + c = 7`, you cannot get
  `a + c` by walking a path — that is a linear system, and the tool is Gaussian elimination.
- When the input can be **contradictory** and you must detect it. Plain DFS returns whatever it
  finds first; catching a contradiction means checking every edge against the derived values
  (union-find with a consistency check, or a full BFS labelling pass).
- When the composition is **not associative or not invertible**, so the reverse edge does not
  exist. Then the graph is genuinely directed and you must be careful about direction.
- When you need the *shortest* chain rather than any chain (for numerical stability, say). Then it
  is BFS by hop count or Dijkstra, not arbitrary DFS.

## Related pattern

The closest neighbours are **Course Schedule** (problem 13) and **Number of Islands** (problem 20):
both take input that does not look like a graph and win entirely on the modelling step, then apply
a textbook traversal. The difference here is that the edges carry a value that is *combined* along
the path rather than just followed, which puts this problem in the same family as
"currency arbitrage" (multiply exchange rates along a cycle) and "unit conversion" (chain
conversion factors). Recognising "weights that multiply along a path" once makes all three
instantly familiar. The union-find variant connects it to **Redundant Connection** and
**Accounts Merge**, where the same "which component am I in?" question appears without the weights.

---

# 20. Interview Follow-Ups

**"What if equations keep arriving, interleaved with queries?"**
Per-query DFS still works but wastes the structure it rebuilds each time. Weighted union-find
(section 21) absorbs a new equation in near-constant amortised time and answers a query in the same,
so it is the right structure for an online system.

**"What if there were a million queries?"**
Preprocess. Either run one BFS per connected component, labelling each variable with its ratio to
that component's representative — then a query is two dict lookups and one division, `O(1)` — or
run Floyd–Warshall for the full all-pairs ratio table in `O(V³)`. The BFS-labelling version is
`O(V + E)` preprocessing and is what I would actually write.

**"What if the input could be contradictory?"**
You must decide what "contradictory" means numerically, since floats never agree exactly. Label
every node by BFS as above, then check each equation against the labels with a relative tolerance;
any edge that disagrees is a contradiction. With union-find, the check falls out naturally: when an
edge joins two nodes that are already in the same set, compare the implied ratio with the stored
one instead of ignoring the edge.

**"What if a value could be zero or negative?"**
Zero breaks everything: `a/b = 0` means `a = 0`, the reverse edge `b/a` is undefined, and `-1.0`
stops being a safe sentinel because a legitimate answer could be `0.0` (or negative). You would
return `None` for failure and special-case zero-valued variables. The problem's `0.0 < values[i]`
constraint exists precisely to avoid this discussion.

**"Long chains lose precision — what would you do?"**
Store `log(value)` on each edge and *add* along the path, exponentiating at the end: multiplication
of many floats becomes addition, which does not compound relative error the same way. Or keep exact
`fractions.Fraction` weights if the inputs are rational. Both cost something — `log`/`exp` add their
own error, `Fraction` is much slower — so I would only do it if precision were stated as a
requirement.

**"Can you return the derivation, not just the number?"**
Push `(node, product, path)` instead of `(node, product)`, or keep a `parent` dict and walk back
from the target. The `parent` version keeps the memory at `O(V)` instead of `O(V²)`.

---

# 21. Alternative Optimal Approach

**Weighted union-find (disjoint set union with ratios to the root).**

Instead of keeping the edges and searching at query time, absorb each equation immediately into a
forest where every node stores its ratio to its parent. `find(x)` walks to the root, multiplying
ratios, and compresses the path so future walks are short. Two variables are comparable exactly
when they share a root, and then `x / y = (x/root) / (y/root)`.

```python
from typing import Dict, List, Tuple


class Solution:
    def calcEquation(
        self, equations: List[List[str]], values: List[float], queries: List[List[str]]
    ) -> List[float]:
        parent: Dict[str, str] = {}
        weight: Dict[str, float] = {}  # weight[x] == x / parent[x]

        def add(x: str) -> None:
            if x not in parent:
                parent[x] = x
                weight[x] = 1.0

        def find(x: str) -> Tuple[str, float]:
            """Return (root, x / root) and compress the path on the way back up."""
            if parent[x] != x:
                root, parent_ratio = find(parent[x])
                parent[x] = root
                weight[x] *= parent_ratio  # x/root = (x/parent) * (parent/root)
            return parent[x], weight[x]

        for (top, bottom), value in zip(equations, values):
            add(top)
            add(bottom)
            top_root, top_ratio = find(top)        # top / top_root
            bottom_root, bottom_ratio = find(bottom)  # bottom / bottom_root
            if top_root != bottom_root:
                # Hang top_root under bottom_root so that top / bottom == value.
                parent[top_root] = bottom_root
                weight[top_root] = value * bottom_ratio / top_ratio

        answers = []
        for a, b in queries:
            if a not in parent or b not in parent:
                answers.append(-1.0)
                continue
            root_a, ratio_a = find(a)
            root_b, ratio_b = find(b)
            answers.append(ratio_a / ratio_b if root_a == root_b else -1.0)
        return answers
```

The one line worth deriving rather than memorising is the union weight. We want
`top / bottom = value`. We know `top = top_ratio × top_root` and `bottom = bottom_ratio × bottom_root`.
Setting `parent[top_root] = bottom_root` requires `weight[top_root] = top_root / bottom_root`, and

```text
top_root / bottom_root = (top / top_ratio) / (bottom / bottom_ratio)
                       = (top / bottom) × (bottom_ratio / top_ratio)
                       = value × bottom_ratio / top_ratio
```

which is exactly the assignment in the code. Get that backwards and you get reciprocals in half
your answers.

- **Time:** `O((E + Q) · α(V))`, effectively linear — path compression makes each `find` nearly
  constant amortised. Against the DFS version's `O(E + Q(V+E))`, this wins as soon as `Q` grows.
- **Space:** `O(V)` — two dicts of one entry per variable. That is *less* than the DFS version's
  `O(V + E)`, because the edges are consumed rather than stored.

Why the DFS version is still the better first answer in an interview: it is a direct translation of
the model you just described out loud, it is much harder to get subtly wrong, and it generalises to
follow-ups like "return the chain of substitutions" that union-find cannot answer at all (the path
information is destroyed by compression). Bring up union-find as the improvement when the
interviewer asks about streaming input or many queries — that is where it genuinely wins.

A third option worth one sentence: **Floyd–Warshall** over the variable set, where
`dist[i][k] × dist[k][j]` replaces the usual addition-and-minimum. It is `O(V³)` preprocessing for
`O(1)` queries, trivial to write, and reasonable when `V` is tiny and `Q` is huge — but on this
problem's limits it is strictly more work than the DFS.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Weighted undirected graph; a query is a path product
**Brute Force:** Enumerate every simple chain of substitutions from `C` to `D` with backtracking
**Brute Time:** `O(Q · V!)` — the number of simple paths, not the number of nodes
**Bottleneck:** Un-marking nodes on backtrack lets the same subgraph be re-explored once per path,
producing many products that are provably identical
**Key Insight:** The input is consistent, so *every* `C -> D` path gives the same product —
one path is enough, so a permanent `visited` set replaces backtracking
**Optimal Algorithm:** Build `graph[x] = [(y, x/y)]` in both directions; per query, DFS with
`(node, running_product)` on the stack; return on reaching the target, `-1.0` if the stack drains
**Optimal Time:** `O(E + Q(V + E))`
**Optimal Space:** `O(V + E)`
**Invariant:** Each stack entry `(u, w)` holds the product along the discovery path from the
source to `u`; `visited` holds exactly the pushed nodes
**Main Edge Case:** `["x","x"]` where `x` is unknown → `-1.0`, while `["a","a"]` for a known `a` → `1.0`
**Main Coding Trap:** Check both names are in the graph **before** traversing (a `defaultdict`
without that guard returns `1.0` for `x/x`)

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — there are no source directories and no
Python, notebook or other implementation files anywhere in it. Searching by problem title, by the
LeetCode slug `evaluate-division`, and by the normalised filename `155_evaluate_division` returned
nothing.

If an implementation shows up later, the four things to check it against are: (a) does it insert
**both** the forward edge and the reciprocal reverse edge; (b) does it test that both query
variables exist *before* traversing, so `x/x` on an unknown variable returns `-1.0` rather than
`1.0`; (c) does it mark nodes visited on push so a cyclic input cannot loop forever; and (d) does
it return `-1.0` for two known-but-disconnected variables rather than assuming known implies
comparable.
