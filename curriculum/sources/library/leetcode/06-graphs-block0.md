# Block 0 — The four decisions

**~40 min. No code in this block.** Read this (about 12 min), then fill in and run `gblock0.py`.

---

## Why a block with no code

Almost no graph problem hands you a graph. It hands you a grid, a word list, a set of prerequisites,
a table of exchange rates. **Turning that into a graph is the hard part.** Once it *is* a graph, the
code is one of six templates you already have in `06-graphs.md`.

So this block is about the sixty seconds *before* you type. Four questions, asked in order:

1. **What is a node?**
2. **What is an edge — and does it go both ways?**
3. **What does "visited" mean here?**
4. **What do I carry along?**

They're worth the sixty seconds because each one breaks in a specific, named way:

| Get it wrong | What happens |
|---|---|
| **the node** | `visited` throws away the route you needed |
| **the edge direction** | your topological sort passes LC 207 and fails LC 210 |
| **what `visited` means** | you report a cycle in a graph that has none |
| **what you carry** | you compute the wrong thing — reachability when they asked for distance |

They also constrain each other. **Decision 1 decides decision 3**, because `visited` is keyed on
whatever you decided a node is. Most "my BFS gives the wrong answer" bugs are a mismatch between
those two, not a bug in the BFS.

---

## Decision 1 — What is a node?

**A node is a thing you can be *at*.** Not the thing the problem talks about most — the thing whose
identity fully determines what you can do next.

Usually it's obvious:

| The problem | A node is |
|---|---|
| a grid of land and water | a cell `(r, c)` |
| a list of words, change one letter at a time | a word |
| courses and prerequisites | a course |
| exchange rates `a/b = 2.0` | a currency name |

Two things make it not obvious, and both show up in the drill.

### Trap A — the node is wider than it looks

Ask yourself:

> **"Would I ever want to be in the same place twice, in two different situations?"**
>
> If yes, the situation is part of the node.

Three cases, side by side:

- **LC 200, Number of Islands.** You're standing on a cell. Nothing about how you arrived changes
  what you can do next. → node = `(r, c)`. Plain.

- **LC 1129, alternating red/blue edges.** Arriving at node `v` on a *red* edge and arriving on a
  *blue* edge are different situations — different edges are legal next. → node = `(v, colour of
  the edge I arrived on)`. The node count doubles.

- **LC 787, at most k stops.** Arriving at a city having used 2 stops and arriving having used 4 are
  different situations — one still has budget, one might not. → node = `(city, stops used)`.

**The tell in the wording** is a phrase that limits or flavours *how you got here*: "at most k
stops", "alternating", "you may break at most k walls", "without reusing an edge". When you see one,
your node is a tuple.

What happens if you miss it: you mark `(r, c)` visited, a later route arrives at the same cell with
budget to spare, and your `visited` set throws it away. You get a wrong answer with no error.

### Trap B — the node isn't the noun the problem keeps saying

- **LC 815, Bus Routes.** The problem is all about *stops*. But the answer counts **buses**, so one
  BFS level has to equal one bus — which makes the node a **route**, not a stop. BFS over stops
  counts stops and answers a different question.
- **LC 721, Accounts Merge.** The problem is all about *people*. But two different people can share
  a name, so the node is an **email** (or an account index). Keying on the name merges strangers.
- **LC 490, The Maze.** The ball rolls through many cells but only *stops* at some. The node is a
  **stopping cell**. Mark every cell it rolls over as visited and you block legal moves.

A useful check when the answer is a count of steps:

> **If the answer is "how many X", then one BFS level must be one X.** That pins down the node.
> Answer in minutes → node is a cell, level is a minute (LC 994). Answer in buses → node is a route
> (LC 815).

---

## Decision 2 — What is an edge, and does it go both ways?

An edge is **one legal move**. The only real question is direction.

**Undirected** — the tell is a symmetric phrase: "connected to", "adjacent", "friends with", "shares
an email", "in the same group". Store it **twice**:

```python
adj[u].append(v)
adj[v].append(u)
```

**Directed** — the tell is an asymmetric verb: "before", "depends on", "calls", "points to", "leads
to". Store it once, and **be careful which way**.

Two things to watch:

- Forgetting the second `append` in an undirected graph silently gives you a directed one.
- In prerequisites, `[a, b]` almost always means "take **b** before **a**", so the arrow is
  `b → a`. Get it backwards and — because reversing every edge of a DAG gives another DAG
  (Stage 1A, F5) — the cycle check **cannot** catch it. LC 207 accepts it on every input.

One more, previewing Block 4: sometimes you deliberately traverse edges **the opposite way** to how
the problem states them. "Water flows downhill to the ocean" becomes "start at the ocean and walk
uphill." That's not a different edge — it's the same edge, walked backwards on purpose.

---

## Decision 3 — What does "visited" mean here?

Three different meanings. Mixing them up is its own bug class.

| Meaning | Looks like | Used by |
|---|---|---|
| **"already queued"** | a `set`, or the `dist` dict | ordinary BFS/DFS — the usual one |
| **"already finished"** | a colour array (white/grey/black) | cycle detection in *directed* graphs |
| **"destroyed"** | mutating the input grid | sinking islands |

The middle one is the one people miss. A plain "have I seen this?" set can't tell *"I'm currently
standing on this path"* from *"I finished exploring this ages ago and it was fine"* — and in a
directed graph those mean completely different things. That's why three colours exist.

**And whichever you pick, key it on the node you named in decision 1.** If your node is
`(r, c, walls_used)`, your `visited` must hold triples. This is the single most common way decisions
1 and 3 come apart.

---

## Decision 4 — What do you carry along?

| Carry | When | Example |
|---|---|---|
| **nothing** | "does a path exist", "how many components" | LC 200, 547 |
| **a distance** | "shortest", "fewest steps", "minimum time" | LC 994, 1091 |
| **a running value** | the answer accumulates along the path | LC 399 — a product of ratios |
| **the whole path** | only when they ask you to *print* the route | rare — say the O(V·L) space out loud |

The bug here is quiet: you carry nothing, your code runs, and you've answered "can I get there?"
when the question was "how far is it?"

---

## Three worked conversions

Say these out loud. Thirty seconds each is the whole ritual.

**LC 200, Number of Islands.**
Node: a cell. Edge: the four neighbours, undirected. Visited: *destroyed* — sink the land as you go,
no set needed. Carry: nothing.
→ *Any traversal. The `count += 1` goes in the outer loop, not the inner one.*

**LC 994, Rotting Oranges.**
Node: a cell. Edge: four neighbours, undirected. Visited: already-queued — a cell rots once. Carry:
**distance**, and the answer is the largest one.
→ *Multi-source BFS, every rotten orange seeded at distance 0.*
Notice decision 4 did the work: the moment you said "distance", seeding all the sources becomes
forced, because one BFS from one source can't express "nearest of many".

**LC 1293, Shortest Path in a Grid with Obstacle Elimination** — *"you may remove at most k
obstacles."*
Node: **`(r, c, obstacles_removed)`** — that phrase is the tell from Trap A. Edge: four neighbours;
stepping onto a wall spends one of your `k`. Visited: already-queued, **keyed on the triple**.
Carry: distance.
→ *BFS over `m · n · (k+1)` states.*
Key `visited` on `(r, c)` alone and you throw away the route that arrived with budget left. That is
decision 1 failing and dragging decision 3 down with it.

---

## Representations

Covered in Stage 1A §3 — adjacency list by default, matrix only when the input forces it, edge list
means union-find, and grids store nothing at all. Part 2 of the drill checks you still have it.

---

## The drill

```
cd ~/Desktop/leetcode
open gblock0.py      # fill in Q1..Q12 and R1..R6
python3 gblock0.py
```

Twelve unseen problems. For each, five short fills — node, directed, visited, carry, algo. Then six
input formats.

**Rules.** Notes closed. No LeetCode tab. **90 seconds per problem** — if you're stuck past that,
write your best guess and move on; a blank scores the same as a wrong answer and costs you the
clock.

Grading is by keyword, so paraphrase freely — "the cell (r,c)" and "a grid square" both pass. It's
looking for the idea, not your wording.

**Pass when:** 10/12 overall, **5/5 on the node traps**, and 5/6 on representations.

Five of the twelve are Trap A or Trap B. The script names them after you run it. Those five are the
block — everything else here is warm-up for them.

---

## One thing I checked so you don't have to take my word for it

One drill answer is subtle enough that I tested it rather than asserting it. In **LC 490** the ball's
roll relation is **directed**: on the single row `. . S . #`, rolling right from `S` (index 2) stops
at index 3 — but rolling left from 3 overshoots `S` and runs all the way to 0. So the move `2 → 3`
exists and `3 → 2` does not.

Across 400 random mazes, **46% of roll edges are one-way.** If you answer "undirected" there you're
in good company, and the key explains it.
