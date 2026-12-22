# Block 6 — Union-find · 60 min

Union-find answers **connectivity only** — never distance, never paths. That's the trade: `find` and
`union` are effectively constant, but the structure has thrown away everything except *who is with
whom*.

| LC | Problem | Freq | What it adds |
|---|---|---|---|
| **721** | **Accounts Merge** | **42.0 ★** | the node isn't the obvious noun |
| 947 | Most Stones Removed | 29.1 | union by *coordinate*, not by index |
| 684 | Redundant Connection | 27.8 | `union → False` is the answer |
| 1319 | Network Connected | 27.8 | Stage 1A F3 |
| 1061 | Smallest Equivalent String | 18.0 | union by **smallest**, not by rank |
| 990 | Equality Equations | 10.3 | two passes: `==` then `!=` |
| 547 | Provinces, by DSU | 50.7 | contrast with Block 3's traversal |

---

## The class — write this cold

```python
class DSU:
    def __init__(self, n):
        self.p = list(range(n))       # parent; everyone starts as their own root
        self.r = [0] * n              # rank: an upper bound on tree height
        self.count = n                # number of components, maintained free

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]      # path halving
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False                        # already together => this edge closes a CYCLE
        if self.r[ra] < self.r[rb]:
            ra, rb = rb, ra                     # attach the shorter tree under the taller
        self.p[rb] = ra
        if self.r[ra] == self.r[rb]:
            self.r[ra] += 1
        self.count -= 1
        return True
```

**Write `find` iteratively.** The recursive version is prettier and risks `RecursionError` on a
degenerate chain — and on your Python 3.10, `setrecursionlimit` segfaults rather than raising.

Verified against a BFS component count on 3,000 random graphs: 0 mismatches.

### Three things it gives you free

| | |
|---|---|
| `self.count` | the number of connected components |
| `union(...) is False` | this edge closes a cycle |
| `find(a) == find(b)` | are these two connected |

---

## The bug: unioning the nodes instead of the roots

```python
self.p[b] = a          # WRONG
self.p[rb] = ra        # right
```

**Why it breaks.** `p[b] = a` re-parents the *node* `b`. Everything else hanging off `b`'s old root
`rb` — its siblings, its cousins — stays under `rb`, which still points at itself. So you merged a
**subtree**, not a **set**, while `count` was decremented as if you'd merged the whole thing. The
count lies and `find` disagrees with it.

**Counterexample: `n = 5`, edges `[(0,1), (0,2), (3,1), (2,1)]`.**

| | components | `find` for 0..4 |
|---|---|---|
| truth | **2** | — |
| correct DSU | 2 | `[0, 0, 0, 0, 4]` |
| **buggy DSU** | **1** | `[0, 0, 0, 3, 4]` — node 3 is its own root, but `count` says merged |

Measured: wrong component count on **460 / 4,000** random edge sets (11.5%). Low enough to survive
your hand tests, high enough to fail the judge.

**The mnemonic:** `find` returns a **root**. The only thing you may ever write into `p[]` is a root.
If a variable in your `union` body didn't come out of `find`, it doesn't belong on either side of
that assignment.

---

## The α(n) claim, said honestly

Measured, `n = 200,000` with 199,999 random unions — average pointer hops per `find`:

| optimisations | hops | time |
|---|---|---|
| neither | **454.50** | 5.80 s |
| union by rank only | 4.61 | 0.29 s |
| path compression only | 1.49 | 0.24 s |
| **both** | **1.28** | 0.25 s |

**What to say:** *"`find` and `union` are O(α(n)) amortised — inverse Ackermann, at most 4 for any n
you can store, so effectively constant. Not literally O(1): one `find` can be longer; the bound is
amortised over the sequence."*

Two useful facts in that table: **path compression alone beats rank alone**, so if you're short on
time write compression and say you'd add rank. And 454 hops without either is a *measured* 350×
slowdown, not a theoretical worry.

---

## 684 Redundant Connection — `union → False` is the whole problem

A tree had one extra edge added. Find it.

```python
def findRedundantConnection(self, edges):
    dsu = DSU(len(edges) + 1)          # nodes are 1..n, so size n+1
    for u, v in edges:
        if not dsu.union(u, v):
            return [u, v]              # the first failure IS the answer
    return []
```

**Why the first failure is the one they want.** The problem guarantees exactly one redundant edge
and asks for the one appearing last in the input. Process in input order: every edge before the
redundant one joins two genuinely separate components, so the first `union` that returns `False` is
precisely that edge. No second pass.

**Nodes are 1-indexed** — size the DSU `n+1`.

This is Stage 1A F2 made concrete: the failing edge is the one pushing a component from `V−1` edges
to `V`.

---

## 1319 Number of Operations to Make Network Connected — F3

*"Fewest cable moves to connect everything, or −1."*

```python
def makeConnected(self, n, connections):
    if len(connections) < n - 1:
        return -1                       # not enough cable — no traversal needed
    dsu = DSU(n)
    for u, v in connections:
        dsu.union(u, v)
    return dsu.count - 1
```

**Two facts, both from Stage 1A, and no cleverness beyond them:**

- **F1/F3:** connecting `n` machines needs at least `n−1` cables. Fewer → impossible, decided by one
  comparison.
- With enough cable, every extra edge (one that fails to union) is a spare you can move. `k`
  components need `k−1` moves.

`n=1, connections=[]` → 0.

---

## 947 Most Stones Removed — union by coordinate

*"Remove a stone if it shares a row or column with another. How many can you remove?"*

**The reframe:** stones sharing a row or column are connected. In each component you can remove
everything but one. So the answer is `n − components`.

The trick is *what to union*. Don't compare every pair (`O(n²)`); union each stone with the **first
stone seen in its row** and the **first in its column**:

```python
def removeStones(self, stones):
    n = len(stones)
    dsu = DSU(n)
    rows, cols = {}, {}
    for i, (r, c) in enumerate(stones):
        if r in rows: dsu.union(i, rows[r])
        else:         rows[r] = i
        if c in cols: dsu.union(i, cols[c])
        else:         cols[c] = i
    return n - dsu.count
```

**Why one representative per row is enough:** union is transitive. Everything in row `r` gets joined
to the same anchor, so they all end up in one component regardless. That turns `O(n²)` unions into
`O(n)`.

---

## 1061 Lexicographically Smallest Equivalent String — union by *smallest*

Here you deliberately **throw away union by rank** and root each set at its smallest letter, because
the root is the answer you'll read out.

```python
def smallestEquivalentString(self, s1, s2, baseStr):
    p = list(range(26))
    def find(x):
        while p[x] != x:
            p[x] = p[p[x]]; x = p[x]
        return x
    for a, b in zip(s1, s2):
        ra, rb = find(ord(a)-97), find(ord(b)-97)
        if ra != rb:
            p[max(ra, rb)] = min(ra, rb)      # the SMALLER letter is always the root
    return "".join(chr(find(ord(c)-97) + 97) for c in baseStr)
```

**The lesson generalises: the merge rule is yours to choose.** Rank is the default because it keeps
trees shallow, but when the root *carries meaning* — smallest letter, largest weight, an owner id —
choose by that instead and accept slightly taller trees. With `n = 26` the depth cost is nothing.

---

## 990 Satisfiability of Equality Equations — order matters

*"Given `a==b` and `a!=c` style equations, is the set satisfiable?"*

**Two passes, and the order is the algorithm:**

```python
def equationsPossible(self, equations):
    dsu = DSU(26)
    for e in equations:
        if e[1] == '=':                                  # PASS 1: all the == first
            dsu.union(ord(e[0])-97, ord(e[3])-97)
    for e in equations:
        if e[1] == '!':                                  # PASS 2: then check the !=
            if dsu.find(ord(e[0])-97) == dsu.find(ord(e[3])-97):
                return False
    return True
```

**Why not one pass:** an `!=` you check early might be contradicted by an `==` you haven't read yet.
Equality is transitive, so you must close it completely before testing any inequality.

`["a!=a"]` → `False`, and it falls out for free: `find(a) == find(a)` always.

---

## 547 by DSU — and when to prefer it

```python
dsu = DSU(n)
for i in range(n):
    for j in range(i+1, n):
        if isConnected[i][j]:
            dsu.union(i, j)
return dsu.count
```

Same `O(n²)` as Block 3's traversal, because the matrix forces it. **The DSU version isn't faster
here** — it's just shorter, and it's the version you'd want if edges kept arriving.

### When DSU beats a traversal

- **Edges arrive incrementally** and you must answer connectivity *between* arrivals. A traversal
  restarts from scratch each time; DSU is amortised constant. (684, 1319, 721, 305)
- **The input is a raw edge list** and the question is only about grouping.
- **You need only the component count.**

### When it's the wrong tool

Anything asking for a **distance** or a **path**. DSU doesn't know how far apart two nodes are — it
doesn't even remember that they were ever adjacent. If the word "shortest" or "steps" appears, it's
BFS.

---

## 721 Accounts Merge ★ — the node isn't the obvious noun

*"Merge accounts that share any email. Two different people may have the same name."*

**That last sentence is the whole problem.** The node cannot be the name. It's the **email** — or,
as below, the account index, unioned through a `email → first account that owned it` map.

```python
def accountsMerge(self, accounts):
    dsu = DSU(len(accounts))
    owner = {}                                   # email -> index of the first account holding it
    for i, acc in enumerate(accounts):
        for e in acc[1:]:
            if e in owner: dsu.union(i, owner[e])
            else:          owner[e] = i

    groups = defaultdict(set)
    for e, i in owner.items():
        groups[dsu.find(i)].add(e)               # regroup by ROOT, not by original index

    return [[accounts[i][0]] + sorted(es) for i, es in groups.items()]
```

**Three details that are the problem:**

- **Union accounts, key by email.** Same move as 947 — one representative per email, and transitivity
  does the rest.
- **Group by `find(i)`, not by `i`.** The root is the merged identity.
- **The name comes from any member** — they're all the same person, so `accounts[i][0]` for the root
  works.

**Test that catches keying on the name:** `[["Alex","a@x.com"], ["Alex","b@x.com"]]` must stay **two**
accounts.

---

## Trap table

| Bug | Counterexample | Result |
|---|---|---|
| `p[b] = a` instead of `p[rb] = ra` | `n=5, [(0,1),(0,2),(3,1),(2,1)]` | count 1, truth 2 (460/4000 wrong) |
| recursive `find` | long chain | `RecursionError`; segfault risk on 3.10 |
| no path compression **and** no rank | n = 200,000 | 454 hops/find vs 1.28 — 350× |
| 684 sizing the DSU `n` not `n+1` | any | `IndexError` — nodes are 1-indexed |
| 684 returning the last failure | — | there is only one; the first *is* the last |
| 1319 skipping the `< n-1` check | `n=6`, 4 cables | returns a number, should be −1 |
| 947 unioning every pair | `n = 1000` | O(n²) |
| 990 checking `!=` before all `==` | `["a!=c","a==b","b==c"]` | `True`, should be `False` |
| 721 keying on the name | `[["Alex","a@x"],["Alex","b@x"]]` | merges two different people |
| 721 grouping by index instead of root | any merge case | groups don't merge |
| using DSU for a distance question | any | it cannot answer that |

---

## Exit criterion

**The DSU class cold** — `find` with path halving (iterative), `union` by rank, `count`, and
`union → False`. Then, without looking:

1. Say the α(n) sentence honestly.
2. Say what `p[b] = a` breaks, and give the 5-node counterexample.
3. Say why 721's node is an email and not a name.

Then `python3 gblock6.py`.
