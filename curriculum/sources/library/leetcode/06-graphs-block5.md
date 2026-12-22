# Block 5 — Topological sort · 75 min

**Course Schedule is #2 of every graph problem Amazon asks (frequency 75.0); Course Schedule II is
#6 (65.8).** Between them that's more weight than anything except Number of Islands. This block is
worth its 75 minutes.

| LC | Problem | Freq | What it adds |
|---|---|---|---|
| **207** | **Course Schedule** | **75.0 ★** | cycle detection via the length check |
| **210** | **Course Schedule II** | **65.8 ★** | return the order — where the direction bug surfaces |
| 269 | Alien Dictionary | 38.2 | build the graph from strings; the prefix trap |
| 2115 | Find All Possible Recipes | 29.1 | two kinds of node |
| 310 | Minimum Height Trees | 21.9 | Kahn's *shape* on an undirected graph |
| 2050 | Parallel Courses III | 20.0 | longest path on a DAG |
| 1462 | Course Schedule IV | 20.0 | reachability closure |
| 2192 | All Ancestors in a DAG | 13.2 | reverse reachability |
| 3310 | Remove Methods From Project | 7.2 | forward reachability + a boundary check |

All 61 checks pass with Block 6.

---

## Kahn's algorithm

**The invariant:** *a node is emitted only when its in-degree reaches 0 — meaning every prerequisite
has already been emitted. So the output is valid by construction.*

**Why it can start at all:** Stage 1A F4 — every DAG has at least one node with nothing pointing
into it. So the initial queue is never empty on a valid input.

**Why the length check works:** the only way to run out of zero-in-degree nodes before emitting all
`n` is for the remainder to contain a cycle.

```python
def findOrder(self, numCourses, prerequisites):
    adj = defaultdict(list)
    indeg = [0] * numCourses                    # sized over n, NOT built from edges
    for a, b in prerequisites:                  # "take b BEFORE a"  =>  edge b -> a
        adj[b].append(a)
        indeg[a] += 1

    q = deque(i for i in range(numCourses) if indeg[i] == 0)
    order = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1                       # decrement, THEN test
            if indeg[v] == 0:
                q.append(v)
    return order if len(order) == numCourses else []
```

**O(V + E)** time and space. LC 207 is this with `return len(order) == numCourses`.

### Three things people drop

- **`indeg = [0] * n`, not a defaultdict over the edges.** A course with no prerequisites *and* no
  dependents appears in no pair — a defaultdict never sees it, so it never enters the initial queue
  and the length check fails on a valid input.
- **Decrement first, then test for zero.** Testing before decrementing enqueues nothing, ever.
- **`deque`, not a list.** `list.pop(0)` is O(n).

**Want the lexicographically smallest valid order?** Swap the deque for a min-heap:
`O(V + E log V)`. That's the standard follow-up — name it.

---

## The edge direction — the thing that will actually cost you

LC 207/210 give `prerequisites[i] = [aᵢ, bᵢ]` meaning **"to take aᵢ you must first take bᵢ."**

> **The arrow points the way time flows: `b → a`. In-degree accumulates on `a`.**

Write `adj[a].append(b)` with `indeg[b] += 1` and you've built the reversed graph.

### Why the cycle check cannot catch it

**Stage 1A F5: reversing every edge preserves acyclicity.** A cycle `x→y→z→x` becomes `x→z→y→x`. So
"G is a DAG" and "Gᴿ is a DAG" are the same statement, and `len(order) == n` is true for the
reversed graph exactly when it's true for the correct one.

Measured over 4,000 random prerequisite sets: **the length check disagreed 0 times.** On
**2,057 of 2,057** acyclic inputs, the reversed order was invalid for LC 210.

**So LC 207 accepts backwards edges on every single input.** You pass 207, feel confident, carry the
same code to 210, and fail — on a test case you can't debug by reasoning about cycles, because
there is no cycle.

### The five-second check, and do it every time

```
n = 2, prerequisites = [[1, 0]]        # take 0 before 1

    correct  : [0, 1]     the course with no prerequisites comes out FIRST
    reversed : [1, 0]     length 2 == n, check passes, answer wrong
```

Run that in your head before you submit. Same discipline as dry-running LC 560 with `k = 0`.

---

## The DFS alternative

```python
def topo_dfs(n, edges):                 # edges are (before, after)
    adj = defaultdict(list)
    for u, v in edges:
        adj[u].append(v)
    color = [0] * n                     # 0 white, 1 grey, 2 black
    out = []
    def dfs(u):
        color[u] = 1
        for v in adj[u]:
            if color[v] == 1: return False          # grey -> cycle
            if color[v] == 0 and not dfs(v): return False
        color[u] = 2
        out.append(u)                               # append on the way UP
        return True
    for i in range(n):
        if color[i] == 0 and not dfs(i):
            return []
    return out[::-1]                                # reverse the postorder
```

**Why reversing postorder works:** a node is appended only after everything reachable from it has
been appended, so `out` is a valid order *backwards*.

Verified: Kahn and DFS agree on cyclic-vs-acyclic and both produce valid orders on 3,000 random
inputs.

**Write Kahn.** It's iterative (no recursion-depth risk at `n = 10⁵`), the cycle check is free, and
the in-degree-zero queue is easy to narrate. Know the DFS version exists because it's the same
three-colour machinery as Block 3.

---

## 269 Alien Dictionary (HARD)

*"Given words sorted in an alien alphabet, return an order of its letters, or `""` if impossible."*

**Two-thirds of this problem is building the graph.** The sort tells you one fact per adjacent pair:
at the **first position where they differ**, the earlier word's letter comes first. After that
position, the pair says nothing.

```python
def alienOrder(self, words):
    adj = defaultdict(set)
    indeg = {c: 0 for w in words for c in w}     # EVERY letter, even unconstrained ones

    for first, second in zip(words, words[1:]):
        for a, b in zip(first, second):
            if a != b:
                if b not in adj[a]:              # dedupe: don't count an edge twice
                    adj[a].add(b)
                    indeg[b] += 1
                break                            # STOP — later positions say nothing
        else:
            if len(first) > len(second):
                return ""                        # PREFIX VIOLATION

    q = deque(c for c in indeg if indeg[c] == 0)
    out = []
    while q:
        u = q.popleft(); out.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0: q.append(v)
    return "".join(out) if len(out) == len(indeg) else ""
```

### The prefix edge case — be explicit about this

**`["abc", "ab"]` is INVALID, not merely unordered.** Return `""`.

The comparison walks the common prefix `ab`, finds no difference, and then the first word keeps
going. No assignment of letter ranks can make a string sort *before its own prefix* — in any
dictionary order, `"ab"` comes before `"abc"`. So the input contradicts itself.

That's what the `for...else` is doing: the `else` runs only when the loop finished **without
breaking**, i.e. no differing character was found in the common prefix. Then:

- `len(first) > len(second)` → **invalid, return `""`**
- `len(first) <= len(second)` → fine, this pair simply gives no information (`["ab","abc"]` is
  legal, and so is `["ab","ab"]`)

### Three more things the graders check

- **Every letter appearing anywhere must be in the output**, even letters with no constraints —
  hence seeding `indeg` from all characters, not from the edges.
- **Any valid order is accepted.** Don't chase one specific string.
- **Dedupe the edges.** If the same constraint appears twice and you increment `indeg` twice while
  storing the follower once, that node never reaches 0 and you wrongly return `""`. Using a `set`
  for followers *and* guarding the increment (as above) keeps the two consistent.

**Your note `170_alien_dictionary.md` was flagged NEEDS_REVIEW — it is correct on all of this.**
Clear the flag. (Its one real defect is in §13/§17, where it blames a bug on list-based adjacency;
the actual culprit is the *hybrid* — set followers with an unguarded increment. Block 9 has the
detail.)

---

## 2115 Find All Possible Recipes — two kinds of node

Ingredients are either **supplies** (free) or **other recipes** (edges). Only recipe→recipe
dependencies go in the graph.

```python
have = set(supplies)
rset = set(recipes)
indeg = {r: 0 for r in recipes}
need = defaultdict(list)
for r, ings in zip(recipes, ingredients):
    for g in ings:
        if g in rset:                 # a recipe: a real edge
            need[g].append(r); indeg[r] += 1
        elif g not in have:           # neither supply nor recipe: unmakeable, ever
            indeg[r] += 10**9
```

The `10**9` is a blocker that guarantees `indeg` never reaches 0 — and because such a recipe is
never emitted, everything depending on it is blocked too. Then run Kahn.

**Duplicate ingredients are fine** as long as you're consistent: `["b","b"]` adds 2 to `indeg` and
appends `need[b]` twice, so processing `b` decrements twice. Balanced.

---

## 310 Minimum Height Trees — Kahn's *shape*, not a topological sort

*"Which roots give the shortest tree?"* The answer is the 1 or 2 **centres** of the tree.

There is no DAG here and no topological order. But the *loop* is Kahn's: repeatedly strip every
degree-1 node, layer by layer, until 1 or 2 remain.

```python
def findMinHeightTrees(self, n, edges):
    if n <= 2:
        return list(range(n))
    adj = defaultdict(set)
    for u, v in edges:
        adj[u].add(v); adj[v].add(u)
    leaves = [u for u in range(n) if len(adj[u]) == 1]
    left = n
    while left > 2:
        left -= len(leaves)
        nxt = []
        for u in leaves:
            v = adj[u].pop()          # a leaf has exactly one neighbour
            adj[v].discard(u)
            if len(adj[v]) == 1:
                nxt.append(v)
        leaves = nxt
    return leaves
```

**`n <= 2` must be special-cased** — with 1 or 2 nodes the answer is all of them, and the loop would
never run. **`set` not `list`** for the adjacency, so `discard` is O(1). **O(V+E)**, and the
alternative (BFS from every node to measure its height) is O(V²) — dead at `n = 20000`.

**Recognition:** *"minimum height", "the centre of the tree", "peel the outside"*.

---

## 2050 Parallel Courses III — longest path on a DAG

Courses can run in parallel, each takes `time[i]`. When does the last one finish?

Same Kahn loop, but instead of appending to an order you **relax a finish time**:

```python
finish[v] = max(finish[v], finish[u] + time[v-1])
```

Seed the sources with their own duration, and the answer is `max(finish)`.

**Longest path is NP-hard in general — but easy on a DAG**, precisely because a topological order
lets you process each node after all its predecessors. Say that; it's the point of the question.

---

## 1462 · 2192 — reachability, not ordering

**1462 Course Schedule IV** asks *"is a a prerequisite of b?"* for many pairs. That's the transitive
closure. With `n ≤ 100`, Floyd-Warshall on booleans is 10⁶ operations and four lines:

```python
for k in range(n):
    for i in range(n):
        if reach[i][k]:
            for j in range(n):
                if reach[k][j]: reach[i][j] = True
```

`k` outermost, as always (Stage 1B B5).

**2192 All Ancestors in a DAG** — for each node, who can reach it? Run a DFS from every source and
record that source as an ancestor of everything it reaches: `O(V·(V+E))`, fine at `n ≤ 1000`. This
is Block 4's reversal idea in a different costume.

---

## 3310 Remove Methods From Project

Remove the buggy method `k` and everything reachable from it — **unless** some surviving method
calls into that set, in which case remove nothing.

```python
sus = [False]*n; sus[k] = True
st = [k]
while st:                                    # everything reachable FROM k
    u = st.pop()
    for v in adj[u]:
        if not sus[v]: sus[v] = True; st.append(v)

for a, b in invocations:                     # any edge from OUTSIDE into the set?
    if sus[b] and not sus[a]:
        return list(range(n))                # remove nothing
return [i for i in range(n) if not sus[i]]
```

**Why one sweep of the edge list suffices:** the suspicious set is **closed under outgoing edges** —
if `a` is reachable from `k` and `a → b`, then `b` is reachable from `k` too. So no edge ever
*leaves* the set, and the only boundary to check is edges *entering* it. Testing the reverse
(`sus[a] and not sus[b]`) is never true, and still passes two of the three LC examples.

---

## Trap table

| Bug | Counterexample | Result |
|---|---|---|
| edges reversed (`adj[a].append(b)`) | `n=2, [[1,0]]` | `[1,0]`; length check **passes**, order invalid |
| same, on LC 207 | **every input** | Accepted — invisible until 210 |
| `indeg` from a defaultdict over edges | a course in no pair | never enqueued; valid input rejected |
| testing `indeg == 0` before decrementing | any | nothing is ever enqueued |
| `list.pop(0)` as the queue | `n = 10⁵` | O(n) per pop |
| 269 not returning `""` on `["abc","ab"]` | that input | wrong answer, not "unordered" |
| 269 seeding `indeg` from edges only | `["ac","ab","zc","zb"]` | drops unconstrained letters |
| 269 not breaking after the first difference | `["ab","cd"]` | invents `b→d` |
| 269 set-followers + unguarded `indeg += 1` | `["ab","ba","bb"]` | `""`, should be `"ab"` |
| 310 without the `n <= 2` guard | `n=1` | loop never runs, wrong output |
| 310 BFS from every node | `n = 20000` | O(V²) — TLE |
| 1462 with `k` not outermost | `0→1, 1→3, 3→2` | misses reachable pairs |
| 3310 testing the boundary backwards | LC examples 2 and 3 | still passes — silently wrong |

---

## Exit criterion

**Kahn's algorithm cold, from a blank editor.** Then, without looking:

1. Run `n=2, prerequisites=[[1,0]]` in your head and say which way the edges go and why.
2. Say why the `len(order) != n` check can never catch reversed edges.
3. Say what `["abc","ab"]` returns and why.

Then `python3 gblock5.py`.
