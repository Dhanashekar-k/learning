# Course Schedule

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/course-schedule
**Topics:** Depth-First Search, Breadth-First Search, Graph Theory, Topological Sort, Directed Acyclic Graph
**Main Pattern:** Topological Sort / Cycle Detection in a Directed Graph (Kahn's BFS)
**CSV Position:** 13
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We have `numCourses` courses labelled `0 … numCourses - 1` and a list of pairs. Each pair
`[a, b]` says: **to take course `a`, you must already have taken course `b`.** Return `True` if
some order lets you take every course, `False` otherwise.

Details that actually change the algorithm:

- **This is a graph question in disguise.** Each pair is a directed edge. Read `[a, b]` as
  "`b` comes before `a`", i.e. an arrow **from `b` to `a`** — `b` *unlocks* `a`. The list of
  pairs is an edge list; `numCourses` is the vertex count.
- **"Can you finish all courses" means "does a valid ordering exist"**, which means "is the
  graph a DAG", which means "is there no directed cycle". A cycle is the only thing that can
  ever make the answer `False`, and section 12 proves that.
- **The edge direction is easy to get backwards, and this particular problem will not tell
  you.** A directed graph has a cycle if and only if its reverse does, so a flipped adjacency
  list still returns the right `True`/`False` here. The same bug is fatal on *Course Schedule
  II*, which wants the order itself. Fix the direction now, out of habit.
- **The graph may be disconnected.** Nothing says the courses form one dependency tree. There
  can be several independent clusters, plus isolated courses with no prerequisites at all. Any
  traversal that starts only at course 0 is wrong.
- **A course can be its own prerequisite.** The constraints bound `ai` and `bi` to
  `[0, numCourses)` and require the *pairs* to be unique — they never say `ai != bi`. So
  `[[1, 1]]` is legal input and is an immediate one-vertex cycle: the answer is `False`.
- **`prerequisites` may be empty**, in which case the answer is trivially `True`.
- Constraints: `1 <= numCourses <= 2000`, `0 <= prerequisites.length <= 5000`, pairs are unique.

What makes it hard is mostly recognition. Once you see "pairwise before/after constraints" and
say the words *directed graph* and *cycle*, the algorithm is short. The traps that remain are
structural: direction, disconnected components, and — in Python specifically — recursion depth.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Translate the input into graph language out loud, and fix the arrow direction explicitly.
2. State the equivalence: "all courses finishable" ⟺ "a topological order exists" ⟺ "no
   directed cycle". Do not just assert it; give the one-line reason.
3. Draw the two-course example both ways — `[[1,0]]` versus `[[1,0],[0,1]]` — so the cycle is
   visible.
4. Flag disconnected components and self-loops *before* coding, because both are places where a
   plausible implementation quietly fails.
5. Name the brute force (check every course for whether it depends on itself) and price it.

Something you could actually say:

> "Each pair `[a, b]` is a dependency, so I'll model this as a directed graph with an edge from
> `b` to `a` — `b` has to happen first, so `b` points at what it unlocks. The question 'can I
> take all the courses' is just 'can I lay all the vertices out in a line so every edge points
> forward', which is possible exactly when there's no directed cycle: if courses 1 and 0 each
> require the other, neither can ever be first.
>
> Two things I want to be careful about. The graph doesn't have to be connected — there could be
> several independent groups of courses, so I can't just start from course 0. And nothing in the
> constraints forbids `[a, a]`, a course that's its own prerequisite, which is a cycle of length
> one.
>
> The naive approach is: for every course, search forward and see whether I can get back to
> where I started. That's a full traversal per course, so `V` times `V + E`. Let me start there
> and then use the fact that I'm really asking one global yes/no question, not `V` separate
> ones."

---

# 3. Clarifying Questions

- Can a course list itself as its own prerequisite, i.e. `[a, a]`?
- Can the same pair appear twice, or are duplicates guaranteed away? (The statement guarantees
  uniqueness — ask only if you plan to rely on it.)
- Can the dependency graph be disconnected, or is every course reachable from some root?
- Do I need to return a valid order, or just whether one exists?
- Can I take more than one course at a time? (It does not change feasibility, and saying so is
  better than asking — but it matters for the "minimum semesters" follow-up.)
- Is it guaranteed that every label in `prerequisites` is a valid course index?

**Which constraints decide the algorithm:** `numCourses <= 2000` and
`prerequisites.length <= 5000` make this a small, sparse graph — `V + E ≈ 7000`. That is so
small that even the O(V·(V+E)) ≈ 1.4 × 10⁷ brute force would probably squeak past the judge,
which means **you cannot rely on TLE to tell you the brute force is wrong**; you have to argue
it. The constraint that actually bites in Python is `numCourses = 2000` against a default
recursion limit of 1000: a single chain `0 → 1 → … → 1999` makes a naive recursive DFS raise
`RecursionError`. That is a real failure mode on this exact problem, not a theoretical one.

---

# 4. What Should I Notice?

### "You must take `b` before `a`" is a binary ordering constraint

Any problem that hands you a pile of "X must come before Y" facts and asks whether they can all
be satisfied simultaneously is a topological-ordering problem. The pairs are edges; the question
is whether the edges admit a linear extension. Recognising this sentence pattern is 80% of the
work — build order, task scheduling, package dependencies, alien alphabets and this problem are
all the same question with different nouns.

### "Can you finish **all** courses" is a global yes/no, not a per-course query

The output is a single bit about the whole graph. That is a strong hint that one pass over the
whole structure should suffice — you should be suspicious of any approach that asks a separate
question per vertex, because it is answering something more specific than what was asked.

### A cycle is the only possible obstruction

Suppose you get stuck: some non-empty set of courses can never be taken. Every one of them must
still have an unfinished prerequisite (otherwise you could take it). Follow prerequisites
backwards from any stuck course: each step lands on another stuck course, and there are finitely
many, so eventually you revisit one — a cycle. Conversely, courses in a cycle can obviously
never start. So "stuck" and "has a cycle" are the same condition. This is the argument to have
ready, because it is what licenses replacing the problem with cycle detection.

### Courses with no prerequisites are the only possible starting points

If every course has at least one prerequisite, you cannot take a first course at all, and the
answer is `False` immediately. That thought — "who can go first?" — is what leads naturally to
counting prerequisites per course, which is the indegree array.

### The graph is not guaranteed connected

`numCourses = 4` with `prerequisites = [[1,0],[3,2]]` is two separate two-course chains. So any
algorithm must loop over *all* vertices as potential starting points, not just vertex 0. This is
the single most common structural bug on graph problems where the vertex set is given as a count
rather than derived from the edges.

### `V = 2000` versus Python's recursion limit

A dependency chain can be 2000 deep. Python's default limit is 1000 frames. Recursive DFS is the
textbook cycle-detection answer and it will crash here unless you raise the limit or write it
iteratively. Kahn's BFS has no recursion at all, which is one concrete reason to lead with it.

---

# 5. Brute-Force Approach

## Intuition

Take the equivalence at face value: the answer is `False` exactly when some course transitively
depends on itself. So test that directly, one course at a time. Start at course `v`, walk
forward along every dependency arrow as far as you can, and see whether you ever arrive back at
`v`. Do that for all `V` courses. If no course reaches itself, there is no cycle anywhere.

## Algorithm

1. Build an adjacency list `unlocks`, where `unlocks[b]` lists every course that has `b` as a
   prerequisite.
2. For each course `start` in `0 … numCourses - 1`:
3. &nbsp;&nbsp;Run a graph search (stack-based DFS) from `start`'s successors.
4. &nbsp;&nbsp;If the search ever reaches `start` itself, a cycle passes through `start` →
   return `False`.
5. &nbsp;&nbsp;Otherwise discard everything the search learned and move to the next `start`.
6. If no start reaches itself, return `True`.

## Python Code

```python
from typing import List


class SolutionBrute:
    def canFinish(self, numCourses: int, prerequisites: List[List[int]]) -> bool:
        unlocks = [[] for _ in range(numCourses)]
        for course, prereq in prerequisites:
            unlocks[prereq].append(course)      # edge prereq -> course

        for start in range(numCourses):
            # Can we get from `start` back to `start` by following edges?
            stack = list(unlocks[start])
            reached = set()
            while stack:
                node = stack.pop()
                if node == start:
                    return False                # a cycle through `start`
                if node in reached:
                    continue
                reached.add(node)
                stack.extend(unlocks[node])
        return True
```

Note that `start` is deliberately never put into `reached`, so arriving at it is always detected
rather than skipped as "already seen". That also makes self-loops (`[a, a]`) work for free.

## Time Complexity

Building the adjacency list is O(V + E): one list per vertex, one append per edge. Each of the
`V` searches visits each vertex at most once and pushes each of its out-edges at most once, so a
single search is O(V + E). Running one per starting vertex gives **O(V · (V + E))**.

At the constraint limits that is `2000 × 7000 = 1.4 × 10^7` basic steps — a couple of seconds in
Python, and enough to be marginal rather than clearly fatal. That is exactly why the argument
matters more than the timing here.

## Space Complexity

**O(V + E)** — the adjacency list holds `E` entries across `V` lists — plus **O(V)** per search
for the `reached` set and the stack, which is reallocated `V` times but never coexists.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is concrete: **the same edges are walked over and over from different starting
points, and everything learned is thrown away between rounds.** If courses 5, 6 and 7 all lead
into the same 900-course subgraph, the search from 5 explores it, discards the result, the
search from 6 explores it again, and so on. The `reached` set is local to one round when the
knowledge it contains — "nothing downstream of here loops back" — is a fact about the graph, not
about the round.

There is a second, subtler inefficiency: we are computing `V` separate answers ("does course `v`
lie on a cycle?") when the problem asked for one bit ("does *any* cycle exist?"). Whenever the
brute force computes strictly more than what was requested, that surplus is usually where the
speedup lives.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two things, and separating them matters because the second one survives the first fix.

- **Edge traversal.** Each of the `V` rounds re-walks the same adjacency lists. Nothing carries
  over between rounds — the `reached` set is discarded even though its contents are permanent
  facts about the graph.
- **The question itself.** We ask `V` local questions to answer one global question. The
  aggregation ("is any of them true?") is done at the very end, so no round can benefit from an
  earlier round's conclusion.

## What information do I wish I had?

> "I wish a single sweep of the graph could decide the whole question, so that every edge is
> examined once and each vertex is settled once and for all."

Getting there is easier if you stop trying to detect cycles and instead answer the question the
problem literally asked: **can I schedule everything?** That reframing turns a detection problem
into a construction problem, and construction gives an obvious greedy:

> At any moment, take any course whose prerequisites are all already taken. Repeat. If you place
> all `V` courses, the answer is yes. If you run out of eligible courses with some still
> unplaced, the answer is no.

That greedy is clearly correct — it never makes a choice it could regret, because a course whose
prerequisites are all satisfied stays satisfied forever, so taking it can never block anything
else. But implemented naively it is *still* slow: "scan all courses for one whose prerequisites
are all done" costs O(V + E) per placement, and there are `V` placements, so we are back at
O(V · (V + E)). We removed the redundant *traversals* but not the redundant *scanning*.

So the wish sharpens into something much more specific:

> "When I finish a course, I want to be handed exactly the courses that just became eligible —
> without rescanning the ones that are still blocked."

## What data structure or technique provides that?

Three small pieces, each answering one part of that sentence:

- **`unlocks[b]` — an adjacency list keyed by prerequisite.** Finishing `b` should only make me
  look at courses that actually depend on `b`. This is the *reason* the edge points from
  prerequisite to dependent: it lets "who did I just help?" be an O(1) lookup.
- **`indegree[c]` — a counter of how many of `c`'s prerequisites are still unfinished.**
  Instead of re-checking a whole prerequisite list, each course tracks a single number.
  Finishing one of its prerequisites is a decrement, and "just became eligible" is exactly the
  moment that number hits zero — an O(1) test.
- **A queue of eligible courses.** Once a course hits indegree 0 we push it, so we never search
  for the next thing to do. A `collections.deque` gives O(1) `popleft`; a plain list's `pop(0)`
  is O(V) and would silently reintroduce a quadratic factor.

Together these are **Kahn's algorithm**: seed the queue with every zero-indegree course, then
repeatedly pop one, count it as finished, and decrement its dependents.

The key accounting fact is that each edge `b → a` is used **exactly once in the entire run** —
at the single moment `b` is popped. Not once per round, not once per starting vertex. Once.
That is the whole speedup, and it comes from the indegree counter being *maintained* across the
run instead of being *recomputed* each time.

And the bridge back to the original yes/no question is a counter: compare the number of courses
popped against `numCourses`. If they match, we produced a full valid order. If they do not,
every remaining course still has an unmet prerequisite, and by the argument in section 4 that
forces a cycle.

## What complexity does that remove?

| Cost in the brute force | Replaced by | New cost |
| --- | --- | --- |
| `V` full traversals | one traversal, each edge relaxed once | O(V + E) |
| Rescanning for an eligible course | queue of courses already known eligible | O(1) per placement |
| Re-checking a course's whole prerequisite list | one integer counter per course | O(1) per edge |

**O(V · (V + E)) → O(V + E)** — from about `1.4 × 10^7` steps to about `7 × 10^3`, a factor of
two thousand at the constraint limits. Space stays O(V + E), the size of the input itself.

---

# 7. Optimal Approach

## Core Idea

Simulate taking the courses, greedily and in bulk. Precompute for every course how many
prerequisites it has. Every course with a count of zero can be taken right now, so put them all
in a queue. Repeatedly take one out, count it as completed, and for each course it unlocks,
decrement that course's counter; if a counter reaches zero, that course has just become
available, so queue it. When nothing is available any more, check whether you got through all of
them.

## Why This Works

The greedy never needs to backtrack. Once a course's prerequisites are all satisfied, they stay
satisfied — completing more courses can only ever help. So there is never a reason to *not* take
an available course, and the order in which we drain the queue is irrelevant to feasibility.
That is what makes a single pass sufficient where the brute force needed `V` passes: there are
no choices to explore.

The finish counter converts the construction back into the yes/no answer. Reaching `numCourses`
means we exhibited a complete valid order, which is a constructive proof of `True`. Falling short
means we hit a deadlock, which section 12 shows is necessarily a cycle.

## Invariant

At the top of every iteration of the main loop:

1. **`indegree[c]` equals the number of `c`'s prerequisites that have not yet been dequeued.**
   Established by the initial count, and maintained because we decrement `indegree[a]` exactly
   when the prerequisite `b` on edge `b → a` is dequeued — once per edge, ever.
2. **`ready` holds exactly the courses whose indegree has reached 0 but which have not yet been
   dequeued** — no duplicates, because a course is pushed only on the transition *to* zero, and
   indegree is non-negative and only ever decreases, so that transition happens at most once.
3. **`finished` equals the number of courses dequeued so far**, and the dequeue order so far is
   a valid schedule: each dequeued course had all its prerequisites dequeued before it.
4. **Every course not yet dequeued and not in `ready` has at least one prerequisite still
   pending.**

Point (2) is what bounds the loop to at most `V` iterations, and point (4) is what makes the
final count meaningful.

---

# 8. Step-by-Step Optimal Algorithm

1. Create `unlocks` as a list of `numCourses` empty lists, and `indegree` as a list of
   `numCourses` zeros.
2. For each pair, unpacked as `course, prereq`:
   append `course` to `unlocks[prereq]`, and increment `indegree[course]`.
   (Arrow points *from* the prerequisite *to* the course it unlocks.)
3. Create a `deque` seeded with **every** course whose `indegree` is 0 — scan all of
   `0 … numCourses - 1`, not just course 0. Disconnected components each contribute their own
   sources here.
4. Set `finished = 0`.
5. While the queue is non-empty:
6. &nbsp;&nbsp;`course = ready.popleft()`; increment `finished`.
7. &nbsp;&nbsp;For each `unlocked` in `unlocks[course]`: decrement `indegree[unlocked]`.
8. &nbsp;&nbsp;&nbsp;&nbsp;If `indegree[unlocked] == 0`, append it to the queue.
9. Return `finished == numCourses`.

If the queue is empty at step 5 on the very first check, no course had zero prerequisites at all,
`finished` stays 0, and step 9 correctly returns `False` (for `numCourses >= 1`). No special case
is needed.

---

# 9. Optimal Python Solution

```python
from collections import deque
from typing import List


class Solution:
    def canFinish(self, numCourses: int, prerequisites: List[List[int]]) -> bool:
        unlocks = [[] for _ in range(numCourses)]   # prereq -> courses it unlocks
        indegree = [0] * numCourses                 # how many prereqs are still unmet

        for course, prereq in prerequisites:
            unlocks[prereq].append(course)
            indegree[course] += 1

        # Seed with EVERY course that starts with no prerequisites -- the graph
        # may have several disconnected components, each with its own sources.
        ready = deque(course for course in range(numCourses) if indegree[course] == 0)

        finished = 0
        while ready:
            course = ready.popleft()
            finished += 1
            for unlocked in unlocks[course]:
                indegree[unlocked] -= 1
                if indegree[unlocked] == 0:         # exactly 0: it just became ready
                    ready.append(unlocked)

        return finished == numCourses
```

---

# 10. Optimal Complexity

## Time Complexity

**O(V + E)**, with `V = numCourses` and `E = len(prerequisites)`.

- Allocating `unlocks` and `indegree` is Θ(V).
- The build loop runs once per edge, doing one append and one increment: Θ(E).
- Seeding the queue scans all vertices once: Θ(V).
- The main loop: each course is enqueued **at most once** (it is pushed only on the transition
  of its indegree to exactly 0, and indegree only decreases, so that transition occurs at most
  once), hence dequeued at most once — so the loop body runs at most `V` times.
- The inner `for` walks `unlocks[course]` for each dequeued `course`. Summed over the whole run,
  that visits each edge **exactly once at most**, because each course's out-edge list is
  traversed only on the single occasion it is dequeued. Total Θ(E), not Θ(V · E).

Adding up: Θ(V) + Θ(E) + Θ(V) + Θ(V) + Θ(E) = **O(V + E)**. At the constraint limits that is
about 7000 elementary operations. The `deque.popleft()` is genuinely O(1); using
`list.pop(0)` instead would make each dequeue O(V) and the total O(V² + E).

## Space Complexity

**O(V + E)**. The adjacency lists hold exactly `E` integers spread across `V` list objects; the
`indegree` array is `V` integers; the queue holds at most `V` entries, since no course is ever
enqueued twice. There is no recursion, so there is no call-stack term at all — which is the
practical reason this version cannot hit `RecursionError` on a 2000-deep chain.

This is O(input size), so it is not "extra" space in any meaningful sense beyond the input.

---

# 11. Why Is This Optimal?

**Ω(V + E) is a defensible lower bound.** Any correct algorithm must read every edge: deleting a
single edge can break the only cycle and flip the answer from `False` to `True`, so an algorithm
that skipped an edge could be fooled by an adversary who changes exactly that edge. It must also
account for all `V` vertices, since the answer is about *all* courses being finishable and
`numCourses` is given separately from the edge list. So merely consuming the input is Ω(V + E),
and this algorithm is O(V + E). It is optimal up to constant factors.

**Space is optimal for this approach**, though the bound is weaker: O(V + E) is just the input
size. You could shave the adjacency list if the edge list were pre-sorted by prerequisite (you
could then stream it), but that is a constant-factor and representation argument, not an
asymptotic one.

The remaining tradeoff worth naming is Kahn's BFS versus DFS three-colouring (section 21): both
are O(V + E) in time and space, and the choice is about what else you want — Kahn's hands you a
valid order for free and never recurses; DFS hands you the actual cycle for free.

---

# 12. Correctness Reasoning

The whole proof reduces to one equivalence: **`finished == numCourses` if and only if the graph
has no directed cycle.**

**Direction 1 — if there is a cycle, at least one course is never dequeued.**
Let `C` be a directed cycle. Every vertex of `C` has a predecessor that is also in `C`. Suppose
some vertex of `C` gets dequeued, and consider the first one, `x`. A vertex is dequeued only
after being enqueued, and it is enqueued only when its indegree reaches 0 — which requires every
one of its prerequisites to have been dequeued already (invariant 1). One of `x`'s prerequisites
is its predecessor in `C`, which is also in `C`, so that vertex was dequeued *before* `x`,
contradicting `x` being the first. Hence no vertex of `C` is ever dequeued, and
`finished <= V - |C| < V`.

**Direction 2 — if nothing is dequeued at the end but courses remain, there is a cycle.**
Let `S` be the set of courses never dequeued when the loop stops, and suppose `S` is non-empty.
The queue is empty, so no course in `S` has indegree 0 (invariant 2), so each has at least one
prerequisite that was never dequeued — that prerequisite is therefore itself in `S`. So every
vertex of `S` has an in-neighbour inside `S`. Start at any vertex of `S` and repeatedly step
backwards to such an in-neighbour. `S` is finite, so within `|S| + 1` steps some vertex repeats,
and the walk between the two occurrences is a directed cycle.

Together: `finished == numCourses` ⟺ no cycle ⟺ a topological order exists ⟺ all courses can be
finished. The `return finished == numCourses` line is therefore exactly the right test.

**Disconnected graphs are handled.** Step 3 seeds the queue by scanning every vertex, so each
component contributes its own sources independently, and the argument above never assumed
connectivity — `S` may span several components, and only needs to be non-empty.

**Self-loops are handled.** An edge `a → a` contributes 1 to `indegree[a]` and is only ever
decremented when `a` is dequeued, which requires `indegree[a]` to already be 0. So `indegree[a]`
stays at least 1 forever, `a` is never dequeued, and the answer is `False` — which is right,
since `a` is a cycle of length one.

**Termination.** Each course is enqueued at most once (invariant 2), so the loop runs at most `V`
times and the total inner work is bounded by `E`. There are no back-jumps and no recursion.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| No prerequisites at all | `numCourses = 5, prerequisites = []` → `True` | Code that assumes at least one edge, or indexes `prerequisites[0]` | All indegrees are 0, so all five are seeded and dequeued; `finished == 5` |
| Minimum input | `numCourses = 1, prerequisites = []` → `True` | Loops written for `V >= 2`, or a guard that returns `False` on an empty edge list | Course 0 is seeded, dequeued, `finished == 1` |
| Self-prerequisite | `numCourses = 1, prerequisites = [[0, 0]]` → `False` | Skipping `a == b` as "not a real edge", or a DFS that ignores a node reaching itself | `indegree[0] = 1` and can only be decremented by dequeuing 0 itself, so it never reaches 0 |
| Two disconnected components | `numCourses = 4, [[1,0],[3,2]]` → `True` | Seeding the queue with only course 0, or a DFS started only at vertex 0 | The seeding loop scans every course, so both sources (0 and 2) enter the queue |
| Cycle in only one component | `numCourses = 4, [[1,0],[3,2],[2,3]]` → `False` | Returning `True` because the reachable-from-0 part is fine | Courses 2 and 3 never reach indegree 0, so `finished == 2 != 4` |
| Diamond — one course with two prerequisites | `numCourses = 4, [[1,0],[2,0],[3,1],[3,2]]` → `True` | Enqueueing on the *first* decrement (`if indegree > 0` style), scheduling course 3 too early; or a two-colour DFS that calls the second visit to 3 a cycle | Course 3 is pushed only when its counter hits exactly 0, i.e. after both 1 and 2 |
| Course 0 is isolated | `numCourses = 5, [[1,4],[2,4],[3,1],[3,2]]` → `True` | Any assumption that vertex 0 is the root: a search launched from 0 sees only 0, since the real source is course 4 | Seeding is by indegree, not by label, so 0 and 4 both enter the queue |
| Long chain at the limit | `0 → 1 → … → 1999` → `True` | `RecursionError` from a recursive DFS at Python's default 1000-frame limit | Kahn's is fully iterative — the queue holds one course at a time and there is no call stack |

---

# 14. Dry Run the Optimal Solution

`numCourses = 6`, `prerequisites = [[1,0],[2,0],[3,1],[3,2],[4,3],[5,1]]`.

Edges (prerequisite → course): `0→1, 0→2, 1→3, 2→3, 3→4, 1→5`.
Initial `indegree = [0, 1, 1, 2, 1, 1]`, so only course 0 is ready.

| step | dequeued | finished | edges relaxed | indegree after | queue after |
| ---- | -------- | -------: | ------------- | -------------- | ----------- |
| seed | – | 0 | – | `[0,1,1,2,1,1]` | `[0]` |
| 1 | 0 | 1 | `0→1` → 0 ✔ enqueue; `0→2` → 0 ✔ enqueue | `[0,0,0,2,1,1]` | `[1, 2]` |
| 2 | 1 | 2 | `1→3` → 1 (not ready); `1→5` → 0 ✔ enqueue | `[0,0,0,1,1,0]` | `[2, 5]` |
| 3 | 2 | 3 | `2→3` → 0 ✔ enqueue | `[0,0,0,0,1,0]` | `[5, 3]` |
| 4 | 5 | 4 | none | `[0,0,0,0,1,0]` | `[3]` |
| 5 | 3 | 5 | `3→4` → 0 ✔ enqueue | `[0,0,0,0,0,0]` | `[4]` |
| 6 | 4 | 6 | none | `[0,0,0,0,0,0]` | `[]` |
| exit | – | 6 | – | – | empty → `6 == 6` → **True** |

Step 2 is the instructive one: course 3 is touched but *not* enqueued, because it still has one
unmet prerequisite. It only enters the queue at step 3, when the second decrement takes it to
zero. An implementation that enqueued on every decrement would schedule course 3 twice and
report `finished == 7`.

Now the cyclic official example, `numCourses = 2`, `prerequisites = [[1,0],[0,1]]`:

| step | dequeued | finished | indegree | queue |
| ---- | -------- | -------: | -------- | ----- |
| seed | – | 0 | `[1, 1]` | `[]` — nothing has indegree 0 |
| exit | – | 0 | `[1, 1]` | empty → `0 == 2` is false → **False** |

The loop body never runs. This is why the answer must be the *count*, not "did the queue drain".

---

# 15. How I Would Explain This While Coding

> "I'll build the graph first. Each pair is `[course, prereq]`, and I want the arrow to point
> from the prerequisite to what it unlocks, so `unlocks[prereq].append(course)`. At the same time
> I'll count, for each course, how many prerequisites it has — that's `indegree[course] += 1`.
> I'm unpacking the pair into named variables rather than using indices, because the direction is
> the easiest thing to get backwards here and names make it checkable.
>
> Now the idea: any course with indegree 0 can be taken right now. I'll seed a deque with all of
> them — scanning every course, not just course 0, because the graph can be several disconnected
> pieces. Then I pop one, count it as finished, and for everything it unlocks I decrement the
> counter. When a counter hits exactly zero, that course just became available, so I push it.
> That's the only moment it can ever be pushed, which is why nothing gets queued twice.
>
> The reason each edge costs O(1) total is that I only walk a course's out-edges on the one
> occasion I dequeue it. So the whole thing is O(V + E).
>
> At the end I compare the finished count to `numCourses`. If they match I've actually produced
> a complete valid ordering. If they don't, everything left over still has an unmet prerequisite,
> and if you follow prerequisites backwards inside a finite set where nothing is free, you have
> to loop — so there's a cycle, and the answer is `False`. And this version never recurses, which
> matters here: a chain of 2000 courses would blow Python's default recursion limit with a
> recursive DFS."

---

# 16. How I Should Code It in an Interview

1. **Unpack the pair into names**: `for course, prereq in prerequisites:`. Never `p[0]`/`p[1]` —
   the whole risk on this problem is direction, and names let you and the interviewer verify it
   by reading.
2. **Build both structures in the same loop** — `unlocks[prereq].append(course)` and
   `indegree[course] += 1`. They must agree, so keeping them adjacent stops them drifting apart.
3. **Seed the queue with a scan over all courses**, and say why out loud: disconnected
   components.
4. **Use `collections.deque`**, and say why: `popleft` is O(1).
5. **Enqueue only on the transition to exactly 0.**
6. **Return `finished == numCourses`.**

Order-of-operations traps that actually bite here:

> **Decrement first, then test for zero.** Write `indegree[u] -= 1` and *then*
> `if indegree[u] == 0`. Testing before decrementing schedules courses one prerequisite too
> early, and testing with `<= 0` instead of `== 0` can enqueue the same course twice if
> duplicate edges are ever possible.

> **Seed from every vertex, not from vertex 0.** `deque([0])` passes both official examples and
> fails on `numCourses = 4, [[1,0],[3,2]]`. This is the classic silent failure: the samples do
> not exercise disconnection, so you will only find it by thinking about it.

> **Count dequeues; do not conclude from an empty queue.** The queue is empty at the end of
> *every* run, successful or not. The answer lives in the counter.

> **Do not add a `visited` set.** Kahn's does not need one — the indegree counter already
> guarantees each course is enqueued at most once. Bolting on a visited set is redundant, and
> people who add one often also move the enqueue condition, which breaks the diamond case.

> **Build `unlocks` as a list of `numCourses` lists, not a `dict`.** With a plain dict you get a
> `KeyError` on any course that unlocks nothing — which is every sink in the graph. Either
> pre-size a list of lists (preferred, since `numCourses` is given) or use a `defaultdict(list)`.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
numCourses = 2, prerequisites = [[1, 0]]
Expected: True
The minimal acyclic case. Catches a reversed edge that makes indegree[0] = 1 and
indegree[1] = 0 — which still returns True here, so pair it with the test below.
```

```text
numCourses = 2, prerequisites = [[1, 0], [0, 1]]
Expected: False
The minimal cycle. Nothing has indegree 0, the loop body never executes, and the answer must
come from finished == 0 != 2. Catches "return True when the queue empties".
```

```text
numCourses = 4, prerequisites = [[1, 0], [3, 2]]
Expected: True
Two disconnected components. Catches seeding the queue with only course 0, and catches a DFS
launched from a single root — both report False or miss half the graph.
```

```text
numCourses = 4, prerequisites = [[1, 0], [2, 0], [3, 1], [3, 2]]
Expected: True
A diamond: course 3 has two prerequisites and is reached twice. Catches enqueueing on any
decrement rather than on reaching zero, and catches a two-colour DFS that mistakes the second
visit to course 3 for a cycle.
```

```text
numCourses = 1, prerequisites = [[0, 0]]
Expected: False
A course that is its own prerequisite. The constraints permit it (they only require the pairs
to be unique). Catches code that filters out a == b as a no-op edge.
```

```text
numCourses = 2000, prerequisites = [[i+1, i] for i in range(1999)]
Expected: True
A 2000-deep chain. Catches RecursionError from a recursive DFS at Python's default limit,
and catches list.pop(0) turning the dequeue into an O(V) operation.
```

---

# 18. Common Interview Mistakes

- **Reversing the edge direction.** Building `unlocks[course].append(prereq)` instead of
  `unlocks[prereq].append(course)`. On *this* problem the bug is invisible — a directed graph has
  a cycle exactly when its reverse does — so you will pass and carry the habit into *Course
  Schedule II*, where the returned order comes out backwards. Fix the direction here.
- **Starting the traversal at course 0.** Fails on any disconnected input. The samples do not
  cover it.
- **`list.pop(0)` instead of `deque.popleft()`.** Each pop shifts the whole list, so the claimed
  O(V + E) is really O(V² + E). If you say O(V + E), every operation must actually be O(1).
- **A two-colour DFS (`visited` only, no "on the current path" state).** It reports a cycle for
  any re-visited vertex, which is wrong for a DAG diamond: with `0→1, 0→2, 1→3, 2→3` the second
  arrival at 3 is a shared descendant, not a back edge. This is *the* classic DFS error here and
  the reason the standard solution uses three colours.
- **Recursive DFS without raising the recursion limit.** A 2000-long chain is legal input and
  Python's default limit is 1000 frames. Either write it iteratively or call
  `sys.setrecursionlimit`, and say which you are doing and why.
- **Concluding from the queue being empty.** It always ends empty. Compare the count.
- **Forgetting to reset the "on path" mark on the way out of a DFS.** If you never set a
  finished node back from grey to black, you report phantom cycles on any diamond.
- **Treating `[a, a]` as a no-op edge.** It is a one-vertex cycle.
- **Using a bare `dict` for adjacency and hitting `KeyError` on sink vertices.**
- **Saying "O(V)" or "O(E)".** It is O(V + E): you touch every vertex when seeding and every
  edge when relaxing, and neither term dominates the other in general.
- **Not stating the cycle equivalence.** Jumping straight to "this is topological sort" without
  saying why a cycle is the only obstruction skips the reasoning the question is testing.

---

# 19. Pattern Recognition

## Main Pattern

**Topological sort by indegree peeling (Kahn's BFS)**, used here as a cycle detector: build the
dependency graph, repeatedly remove sources, and check whether every vertex came off.

## What clues should make me think of it?

- The input is a collection of **pairwise "X must come before Y" facts**, and the question is
  whether they can all hold at once, or in what order they can hold.
- The domain vocabulary is dependency-flavoured: prerequisites, build targets, task
  dependencies, package installs, letter orderings in an unknown alphabet.
- The vertex count is given **separately from the edge list**, which is the tell that isolated
  vertices and disconnected components exist and must be handled.
- The answer is a single global feasibility bit, or an ordering — both of which fall out of one
  linear sweep.

## When should I NOT use this pattern?

- **Undirected graphs.** A cycle in an undirected graph does not mean deadlock, and the
  detection technique is different: union-find, or DFS that ignores the edge you arrived on.
  Applying indegrees to an undirected graph is meaningless.
- **When the constraints are numeric rather than ordinal** — "task B starts at least 3 hours
  after A" is a system of difference constraints, solved with Bellman–Ford on a weighted graph
  (and a negative cycle, not any cycle, is the obstruction).
- **When you need shortest paths or connectivity** rather than an ordering — that is BFS,
  Dijkstra, or union-find.
- **When resource limits enter the picture** — "at most `k` courses per semester with
  prerequisites respected" is precedence-constrained scheduling, which is NP-hard in general.
  Topological order gives you a feasible *sequence*, not an optimal *packing*.

## Related pattern

**Course Schedule II (210)** is the same algorithm with the dequeue order collected into a list —
which is exactly where a reversed edge direction stops being invisible. **Alien Dictionary (269)**
is the same algorithm with the interesting work moved into building the edges (deriving letter
order from adjacent words). **Minimum Height Trees (310)** peels by degree the same way but on an
*undirected* graph, peeling leaves (degree 1) rather than sources — a good contrast for seeing
which part of Kahn's is about directedness. **Course Schedule III (630)** shares only the name:
it is a greedy-with-heap deadline problem with no graph at all, which is a useful reminder that
the topic tag is not the algorithm.

---

# 20. Interview Follow-Ups

**"Return a valid order, not just whether one exists."**
Append each dequeued course to a list and return it if `len(order) == numCourses`, otherwise
return `[]`. Zero extra asymptotic cost. This is where the edge direction finally matters: with
the arrows reversed you produce a valid order of the *reverse* graph, which is the answer
backwards.

**"Return an actual cycle, not just `False`."**
Switch to the DFS three-colour version. When you find an edge into a grey (in-progress) vertex
`v`, the cycle is the segment of the current DFS stack from `v` down to the current node. Kahn's
does not give you this for free — it tells you *which* vertices are stuck (everything with
indegree still positive) but not the cycle itself.

**"Give the lexicographically smallest valid order."**
Replace the `deque` with a `heapq` min-heap. Correctness is unaffected — any available course may
be taken — and the cost becomes O((V + E) log V).

**"What is the minimum number of semesters, if unlimited courses can be taken in parallel?"**
Process the queue level by level: drain the current queue completely, counting one semester, and
let the newly unlocked courses form the next level. The number of levels equals the longest
prerequisite chain measured in courses — equivalently the longest path length in edges, plus one
(LeetCode 1136). Still O(V + E).

**"…and if at most `k` courses per semester?"**
Say plainly that this is NP-hard in general (precedence-constrained scheduling on identical
machines), so the honest answer is a heuristic — e.g. greedily take the `k` available courses
with the largest number of descendants — or exponential search for small instances. Recognising
the hardness boundary is the point of the question.

**"Prerequisites arrive one at a time; after each, say whether the plan is still feasible."**
With few updates, just recompute in O(V + E) per query. With many, maintain a topological order
incrementally and repair it only in the affected window when a new edge points backwards (the
Pearce–Kelly approach); or, for edge *deletions* as well, accept the recompute.

**"Which specific courses are impossible?"**
Exactly the vertices with `indegree > 0` when Kahn's halts. They are the vertices on a cycle
together with everything downstream of one, and no extra pass is needed to find them.

---

# 21. Alternative Optimal Approach

**DFS with three colours (white / grey / black).**

Kahn's asks "who can go first?". DFS asks the dual question: "does any path lead back into
itself?" A vertex is **white** (unvisited), **grey** (on the current DFS path), or **black**
(fully explored, provably not on any cycle). Meeting a grey vertex means a back edge, which is a
cycle. Meeting a black vertex means a shared descendant, which is fine — the third colour exists
precisely to tell those two cases apart.

```python
from typing import List

UNVISITED, IN_PROGRESS, DONE = 0, 1, 2


class SolutionDFS:
    def canFinish(self, numCourses: int, prerequisites: List[List[int]]) -> bool:
        unlocks = [[] for _ in range(numCourses)]
        for course, prereq in prerequisites:
            unlocks[prereq].append(course)

        state = [UNVISITED] * numCourses

        def has_cycle_from(node: int) -> bool:
            state[node] = IN_PROGRESS
            for nxt in unlocks[node]:
                if state[nxt] == IN_PROGRESS:       # back edge -> cycle
                    return True
                if state[nxt] == UNVISITED and has_cycle_from(nxt):
                    return True
            state[node] = DONE                      # fully explored, provably safe
            return False

        for course in range(numCourses):
            if state[course] == UNVISITED and has_cycle_from(course):
                return False
        return True
```

**Time O(V + E), space O(V) plus O(V) recursion stack.** Each vertex is coloured grey once and
black once, and each edge is examined once from its tail.

**The catch, specific to Python and to this problem's constraints:** a chain of 2000 courses
drives the recursion 2000 frames deep and the default limit is 1000, so this raises
`RecursionError` on perfectly legal input. Either call `sys.setrecursionlimit(10_000)` and say
why, or write it iteratively with an explicit stack of `(node, iterator)` pairs:

```python
from typing import List

UNVISITED, IN_PROGRESS, DONE = 0, 1, 2


class SolutionDFSIterative:
    def canFinish(self, numCourses: int, prerequisites: List[List[int]]) -> bool:
        unlocks = [[] for _ in range(numCourses)]
        for course, prereq in prerequisites:
            unlocks[prereq].append(course)

        state = [UNVISITED] * numCourses

        for start in range(numCourses):
            if state[start] != UNVISITED:
                continue
            state[start] = IN_PROGRESS
            stack = [(start, iter(unlocks[start]))]
            while stack:
                node, children = stack[-1]
                descended = False
                for nxt in children:
                    if state[nxt] == IN_PROGRESS:
                        return False
                    if state[nxt] == UNVISITED:
                        state[nxt] = IN_PROGRESS
                        stack.append((nxt, iter(unlocks[nxt])))
                        descended = True
                        break
                if not descended:
                    state[node] = DONE
                    stack.pop()
        return True
```

**Which to give.** Lead with Kahn's: it is iterative by construction, it needs no colour
bookkeeping, and it upgrades to *Course Schedule II* by appending one line. Offer the DFS as the
alternative and name what it buys — it recovers the actual cycle for free, and it is the natural
shape when you also want finishing times (strongly connected components, for instance). Being
able to say *why* three colours are needed, with the diamond `0→1, 0→2, 1→3, 2→3` as the
counterexample to two colours, is worth more than either implementation.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Topological sort / directed cycle detection — Kahn's BFS indegree peel
**Brute Force:** For each course, DFS forward and see whether you can return to it
**Brute Time:** O(V · (V + E)) — `V` full traversals, nothing reused between them
**Bottleneck:** The same edges are re-walked from every starting vertex, and `V` local questions are asked to answer one global one
**Key Insight:** Reframe "find a cycle" as "build a schedule": a course is takeable the moment its unmet-prerequisite counter hits 0, so one counter per course plus a queue removes all rescanning; every edge is relaxed exactly once
**Optimal Algorithm:** Edge `prereq → course`; `indegree[course] += 1`; seed a deque with **all** indegree-0 courses; pop, count, decrement dependents, enqueue on exactly 0; return `finished == numCourses`
**Optimal Time:** O(V + E) ≈ 7000 steps at `V = 2000, E = 5000`
**Optimal Space:** O(V + E), and **no recursion stack**
**Invariant:** `indegree[c]` = prerequisites of `c` not yet dequeued; the queue holds exactly the newly-eligible courses; each course is enqueued at most once
**Main Edge Case:** Disconnected components — seed from every course, not from course 0; plus self-prerequisites `[a, a]`
**Main Coding Trap:** Enqueue only when the indegree hits **exactly** 0; use `deque.popleft()` not `list.pop(0)`; the answer is the count, never "the queue emptied"

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository at `/Users/shekar/Desktop/leetcode` contains only the problem-list CSV files —
no source directories, no Python/Java/C++ files, no notebooks. Searching by title
(`Course Schedule`), by slug (`course-schedule`), by problem number (`207`) and by normalised
filename (`course_schedule`, `207_course_schedule`) found nothing to audit.

If an implementation appears here later, the five things to check it against are: (a) does the
edge point from prerequisite to dependent (`unlocks[prereq].append(course)`), (b) is the queue
seeded from **every** zero-indegree course rather than from course 0, (c) is the enqueue
condition `indegree == 0` after the decrement rather than before it or with `<=`, (d) is the
final answer a dequeue count compared against `numCourses` rather than a check that the queue
drained, and (e) if it is a DFS, does it distinguish "on the current path" from "already
finished" — and does it survive a 2000-deep chain without a raised recursion limit.
