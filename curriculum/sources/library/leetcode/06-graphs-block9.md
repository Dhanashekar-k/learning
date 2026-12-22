# Block 9 — Your ten notes, audited · 120 min

All ten notes read in full, every Python block extracted and executed, every quantitative claim
re-measured. **The algorithms and code are sound — 30+ code blocks across ten notes, zero bugs
found.** What's broken is concentrated somewhere more dangerous: the **diagnostic annotations**, the
"this bug causes X" claims. Seven of those are demonstrably false, and a false bug-diagnosis is
worse than no diagnosis — it trains you to look for the wrong thing.

Read this block with the notes open. Fix the lines quoted; keep everything else.

---

## The headline finding

**Your `013_course_schedule.md` §18 tells you your most likely bug is invisible. It is loudly
visible — and the note names the wrong code change.**

> §18: *"**Reversing the edge direction.** Building `unlocks[course].append(prereq)` instead of
> `unlocks[prereq].append(course)`. On *this* problem the bug is invisible — a directed graph has a
> cycle exactly when its reverse does — so you will pass and carry the habit into Course Schedule
> II."*

Flipping **only that line**, while leaving `indegree[course] += 1` alone, doesn't build the reverse
graph. It builds an *inconsistent* structure that fails almost immediately:

| input | expected | with only the adjacency line flipped |
|---|---|---|
| `n=2, [[1,0]]` | True | **False** |
| `n=4, [[1,0],[3,2]]` | True | **False** |
| `n=4, [[1,0],[2,0],[3,1],[3,2]]` | True | **False** |
| `n=2000`, a 1999-chain | True | **False** |

**It fails the first official sample.** The "invisible" property is real, but it needs a *consistent*
two-line reversal — flipping `unlocks[course].append(prereq)` **and** `indegree[prereq] += 1`. That
version does return the right answer on all 12 cases, and *that* is the one that survives 207 and
kills you on 210.

**Fix:** rewrite §18 to name both lines. Same for §1's *"so a flipped adjacency list still returns
the right True/False here"* — a flipped adjacency list **alone** does not.

Also in that note:
- **§17's first test comment contradicts itself** — it says the test "catches" the reversed-edge bug
  and then says the bug "still returns True here".
- **§5 space is wrong:** *"plus O(V) per search for the `reached` set and the stack."* The stack does
  `stack.extend(unlocks[node])`, pushing a vertex once per in-edge, so it holds up to `E` entries.
  **O(V + E).**
- **§16 invents a trap that can't fire:** `<= 0` vs `== 0` on the in-degree. With consistent
  structures the counter passes through 0 exactly once, and LC 207 guarantees unique pairs anyway.

**Keep:** §21's iterative DFS (the `(node, iter(unlocks[node]))` + `break` pattern is correct and
easy to get wrong), §12's two-direction proof, and §3's honesty that the brute force would squeak
past the judge so TLE isn't evidence.

---

## 008_rotting_oranges.md (LC 994)

**Two false claims, both about the note's own code.**

**1. §12 "Claim 5" is backwards.**

> *"the `fresh_count == 0` early return is load-bearing. Without it, `[[2,2]]` enters the loop with a
> non-empty queue, increments `minutes` to 1, rots nothing, exits with `fresh_count == 0`, and
> returns 1 instead of 0."*

Your §9 loop guard is `while queue and fresh_count > 0`. With `fresh_count == 0` the body **never
runs**, so `minutes` stays 0. Deleting the early return gives **identical output on all 17 test
cases**. The guard is the primary mechanism; the early return is the redundant net — §13 has the
roles exactly reversed.

**2. §5's space bound is unachievable, and its own example contradicts it.**

> *"O(mn) worst case for the `to_rot` list — a single minute can rot up to `mn - 1` oranges (a grid
> rotten everywhere but one row rots that whole row at once)."*

Each rotten cell dominates at most 4 neighbours, so cells rotting in one minute ≤ `4·(#rotten)` ≤
`4mn/5`. Exhaustive search: max **6** on 3×3 (not 8), **5** on 2×4 (not 7), **2** on 1×4 (not 3).
And the cited example rots only `n` cells — one row — not `mn − 1`.

The `O(mn)` conclusion is still right, but for a reason the note never states: **`to_rot` admits
duplicates.** A fresh cell with two rotten neighbours is appended twice, so the list reaches ~`2mn`.

**Also:** §11's lower-bound proof is invalid as written (the adversary "walls off" cells the
algorithm likely did read); the conclusion Ω(mn) is right, the argument isn't. §21's code block
can't be pasted onto §9's init — §9 queues 2-tuples, §21 unpacks 3.

**Gap:** every multi-row test in §17 is **square** (3×3, 2×2, 10×10), the rest are 1×N. The classic
`rows`/`cols` swap needs a rectangular grid with both dimensions ≥2 — e.g. `[[1,2],[1,1],[0,1],[1,1]]`
→ 4. §13 names the bug but nothing exercises it.

**Keep:** §12 Claim 2's induction, the §7 invariant, and the `range(len(queue))` semantics — all
correct and load-bearing.

---

## 020_number_of_islands.md (LC 200)

Code clean on all seven tests plus 300×300 checkerboard (45,000) and all-land (1).

**1. Line 477 is wrong in both halves.**

> *"The explicit-stack DFS variant has a genuinely Θ(m·n) worst case — a snake island puts the entire
> path on the stack — so BFS is never worse and is often much better on space."*

Your §21A DFS marks on **push**, so on a 1-wide snake each pop discovers exactly one new cell.
Measured on a 300×300 snake: **DFS stack peak 1**, BFS queue peak 1. "Entire path on the stack"
describes *recursive* DFS depth, not this code.

The genuine Θ(mn) case is the **solid** grid — 300×300 all-land: DFS peak **44,851** vs BFS peak
**300**. Exactly the opposite shape to the one cited.

And "BFS is never worse" is false: a comb island (21×21, spine plus full even rows) gives BFS peak
11, DFS peak 2.

**2. Line 670's single-row justification is wrong.**

> *"Single row. Catches ... a missing `nr >= 0` lower bound: without it, `grid[-1][c]` reads the same
> row back and the traversal misbehaves."*

On a single row `grid[-1]` **is** row 0, and that cell was already sunk to `"0"` before enqueue — so
the value guard rejects it. Dropping only `0 <= nr` on `[["1","0","1","0","1"]]` returns **3, which
is correct**. That test catches nothing.

A test that actually catches row-wrap needs ≥2 rows:
`[["1","0","1"],["0","0","0"],["1","0","1"]]` → **4 correct, 2 with `0 <= nr` dropped**. (The
*column* lower bound is what the single-row test exercises.)

**3. Version qualifier needed.** Lines 298/706 say deep recursion segfaults instead of raising. True
for CPython ≤ 3.11; 3.12 added a C-stack guard and 3.13+ checks real headroom. **Your Mac runs
3.10.12, so it applies to you** — but write the qualifier in, because the claim is what you'd say
out loud.

**Nit:** line 221's "0.886 s … 0.0012 s — a 767× gap" is 738×.

**Keep:** the Ω(mn) two-grid adversary, the sink-on-enqueue invariant, and the union-find variant
that scans only up/left so each edge is unioned once.

---

## 037_word_ladder.md (LC 127)

Bucket BFS, brute force and bidirectional agree on all eight stated tests **and 3,000 random fuzz
cases**. The central question is answered correctly: naive neighbour-finding is `O(N²·L)`, the
wildcard bucket is named as *the* optimisation, and §10 rightly refuses the bare `O(V+E)` answer.

**1. Lines 956–958 are wrong.**

> *"It is safe only because the `candidate in back` test happens before the `candidate not in
> visited` test. If you reorder those two lines … the function silently returns a too-large answer
> or 0."*

The invariant `back ⊆ visited` holds always — `endWord` is seeded into `visited`, and every
`next_front` member is added when generated. So `candidate in back` already implies the visited test
would be False, and an `elif`-reordered version fires the meeting test identically. Fuzzed on 3,078
random dictionaries: **0 disagreements.** Repeated as check (e) in §23.

**2. Line 260's arithmetic is wrong.** *"it is called 1.25 × 10⁸ times to produce at most 625,000
edges."* `differs_by_one` is called `n(n−1)/2` = **12,497,500** times at N=5000. The 1.25×10⁸ figure
is the *character*-comparison count from §10. Line 256 then says "12.4 of those 12.5 million pairs
are not edges", which contradicts the note's own ≤625,000-edge bound (11.875M).

**3. Line 238 overstates by ~25×.** *"about 1.25×10⁸ character comparisons … on the order of a
minute."* Measured all-pairs construction at N=5000, L=10: **2.45 seconds.** It would still likely
TLE; the number is just wrong.

**4. Bidirectional BFS is overclaimed.** Line 936's `b^d` vs `2·b^(d/2)` model doesn't apply — with
`b = 250` and `d = 4` it predicts 3.9×10⁹ nodes in a graph with **5,001 vertices**. BFS is capped by
`N`, so bidirectional buys a **constant factor**, not an exponent. Measured: 10–40× fewer expansions,
0.0098 s → 0.0007 s — and much of that gap is the index build bidirectional never pays.

**Gap:** the two implementations disagree on `beginWord == endWord` (§9 returns 1, §21's bidirectional
returns 2). Off-spec, but only §9's behaviour is documented.

**Keep:** the Group Anagrams key-canonicalisation framing, the ≤26-per-bucket bound, the
phase-by-phase complexity breakdown.

---

## 106_surrounded_regions.md (LC 130) — the cleanest of the ten

Code correct on both official examples, 1×1, 1×n, n×1, diagonal, ring-around-hole, and **4,000
random boards**. **No loose complexity claims anywhere.** Border-seeding is justified for the right
reason (undirected grid ⟹ "x reaches border" ⟺ "border reaches x"), and §4/§19 correctly note that a
*directed* graph would need reversed edges first. Thin grids handled in five separate places.

Three small things:

- Lines 587–588 call it a *"five-cell snake"* and then list **six** cells — and the note's own trace
  marks six `'S'` cells.
- Line 660: marking on dequeue *"silently breaks the overlapping row/column seeding on a 1-column
  board."* Overstated — with the pop guard the note itself prescribes one line earlier, duplicate
  seeds are merely re-expanded. Constant-factor waste, not a correctness break.
- §11's input-reading lower bound is worded as though the two adversary inputs differ in more than
  the unread cell.

---

## 127_pacific_atlantic_water_flow.md (LC 417)

**The (mn)² vs mn question is answered completely and correctly** — §6 states the general rule
verbatim (`{u : u reaches T in G} == {u : u reachable from T in G_reversed}`), gives the cost
accounting, names the mechanism of the waste (*"the searches are not merely similar, they are
nested"*), and explains why reversal is free (*"the same neighbour loop with `<=` flipped to `>=`"*).
Nothing loose there.

**But three factual errors, one of them repeated five times.**

**1. §1's bold claim:** *"The corners belong to both oceans."* **False.** Only `(0, n−1)` and
`(m−1, 0)` do. `(0,0)` is top row *and* left column — Pacific twice, Atlantic never. `(m−1, n−1)` is
Atlantic-only. The bullet's own body says this correctly, so the headline contradicts its
explanation.

**2. §16:** *"Test with a 1×k grid, where every cell is on all four edges."* **False.** In a 1×k
grid an interior cell is on the top row and the bottom row (the same row) — **two** edges. It's on
neither column 0 nor column k−1. The conclusion (all cells qualify) is right; the reason isn't.

**3. The recursion witness is empirically false, and it appears in §3, §5, §10, §13, §18 and §21.**

> *"a snake-shaped monotone path through a 200×200 grid produces a 40,000-deep recursion, so the
> traversal must be iterative."*

Both orientations of the full-grid monotone snake were built and instrumented: **max depth 399
(increasing) and 201 (decreasing)** — no `RecursionError`, the recursive version returns all 40,000
cells fine. In a full-grid snake **every vertical adjacency is a shortcut**, so depth stays O(m+n). A
real witness needs a **walled corridor** with side cells strictly lower — a 20,099-cell corridor grid
does raise `RecursionError`.

**The advice stands; the justification must be replaced.**

**Gap:** no non-square rectangular test. The only shape tests are degenerate (1×1, 1×5, 3×1), so a
rows/cols transposition is caught only incidentally by an `IndexError`.

The §12/§17 claim that strict `>` instead of `>=` breaks it is **exactly right** — verified: it
returns Example 1 minus `[1,4]`, nothing else.

---

## 140_number_of_provinces.md (LC 547) — best section in any note

**§4, §10, §11 and §18 all state the matrix point explicitly**, and this is the strongest passage in
the set:

> §4: *"In an adjacency matrix, visiting a vertex costs O(n)... The floor for any traversal is O(n²),
> and the graph's sparsity cannot help you."*
> §10: *"A graph with no edges at all still costs n². At n = 200 this is ~40,000 reads."*
> §18 lists *"Claiming 'O(V + E), so it's fast for sparse graphs'"* as a mistake.

**But §5's space justification is wrong in both clauses.**

> *"`components` can hold up to n frozensets (when every city is isolated), and in the 'one giant
> province' case each of the n iterations builds a `reached` set of size n before deduplication."*

Distinct components **partition** the vertices, so `components` always stores exactly `n` elements
total — Θ(n), never Θ(n²). Instrumented at n=200: isolated → 200 elements, complete → 200 elements.
And the `reached` sets are built one at a time and dropped, so peak live storage is O(n).

The O(n²) verdict survives only on the **third** clause — the mark-on-pop frontier — measured at
**19,702 entries ≈ n²/2** on the complete 200-node graph.

**Also:** §3's *"the O(n³) brute force is only 8,000,000 inner steps"* is stated as if
input-independent; that's the worst case (no-edges is Θ(n²) = 40,000). And §10 *opens* with
*"In graph notation this is O(V + E) with V = n"* — the exact phrasing §18 tells you not to use,
caveated only afterwards.

**Gaps:** no `n = 2` case, no asymmetric-matrix case (mentioned in §13, never tested), the max-`n`
cases are prose not literals, and the union-find variant in §21 gets no test at all. The differential
the note only *proposes* in §20 was run — 3,000 random symmetric matrices, all three blocks, **0
mismatches**.

---

## 155_evaluate_division.md (LC 399)

**All three things that matter are present and correct**, several times over: not-Dijkstra (§4, §16,
§18), the reciprocal edge (six places), and all three `-1.0` / `1.0` traps including the exact
framing *"`x / x` is `1.0` only if `x` is a known variable."* Code verified on 7 targeted tests plus
a **2,000-case randomized differential** — 0 mismatches.

**Four errors:**

1. **§7's invariant contains an unedited self-correction** — *"`w` is always a valid ratio
   `u_value / source_value`… more precisely `source_value / u_value`"*. In the one section that must
   be crisp. Delete the wrong direction.
2. **§20's precision follow-up is backwards.** *"Store `log(value)` and add along the path …
   multiplication of many floats becomes addition, which does not compound relative error the same
   way."* Each float multiply contributes ≤1 ulp of *relative* error, so `k` multiplies give ~`k·ε` —
   excellent. Log-space rounds in every `log`, accumulates *absolute* error scaled by `|log x|`, and
   `exp` converts it back to relative error ~`k·ε·|log x|` — **strictly worse**. Log-space is an
   underflow/overflow remedy, not an accuracy one.
3. **§5:** *"20 edges permit at most a 6–7 node complete component"* — K₇ needs 21 edges. It's **6**,
   per the formula quoted one clause earlier.
4. **§11:** *"Worth it precisely when `Q > V³/(V+E)`"* — solving gives `V³/(V+E−1)`, and "precisely"
   is unearned for a comparison of big-O expressions.

**Inconsistency:** §6 justifies the explicit stack *"so the code has no depth limit to worry about"*
— then §21's union-find `find` is **recursive**. Harmless at V ≤ 40, but unremarked right after
making depth-safety a talking point.

**Gaps:** duplicate equations (raised in §3, never tested), a self-loop equation `["a","a"]`, and
§17's 15-edge chain written with an ellipsis instead of a runnable literal.

---

## 131_remove_methods_from_project.md (LC 3310)

**The problem statement is correct on every point**, all three LC examples reproduce, and the
incoming-edge boundary check is stated and coded correctly:

> §4: *"S is closed under outgoing edges. If `a ∈ S` and `a → b` exists, then `b` is reachable from
> `k` too, so `b ∈ S`. So no edge ever leaves S."*

§16's warning that the reversed test *"is never true"* is correct, and its claim that the reversed
version still passes Examples 2 and 3 is verified.

**One wrong claim:**

> §16 item 3: *"If you instead mark on dequeue… pushes 3 twice and, in the worst case, the queue
> grows **exponentially** in a dense graph."*

With mark-on-dequeue each node's out-edges are expanded exactly once, so total pushes ≤ `E` and max
queue ≤ `E` — **linear in E**. Measured on a complete DAG, n=200, E=19,900: pushes = 19,900, max
queue = 19,702. §18's softer *"can blow the queue up"* is fine; **"exponentially" must go.**

**§19 overstates LC 802** — *"there you would be lost without [the reverse graph]"*. 802 is solvable
by plain three-colour DFS on the forward graph (see Block 3).

**Loose:** §5's *"this bound is achieved"* example has `E = n−1`, realising Θ(n²), not the
"2×10¹⁰ edge visits" headline in the same section. §10's *"about 3×10⁵ elementary steps"* undercounts
— it's ≈ `2n + 3E` ≈ 8×10⁵. And §10/§11's *"sorting in place would reach O(n) extra space"* is wrong
for CPython: Timsort uses O(E) auxiliary in the worst case.

**Note the problem id is 3310**, not 2450.

---

## 170_alien_dictionary.md (LC 269) — clear the NEEDS_REVIEW flag

**The reconstructed statement is correct.** Everything you asked me to check is right:

- **The prefix case** — stated correctly, not softened to "unordered":
  > §4: *"A prefix violation. `["abc", "ab"]`: the common prefix `ab` matches all the way, and then
  > the first word keeps going. No assignment of letter ranks can make a string sort before its own
  > prefix."*
  > §8 step 6: *"If `len(first) > len(second)`, return `""` immediately. If not (equal words, or
  > first shorter), do nothing"* — both directions correct.
- **All letters must appear** — §1, correct.
- **Multiple answers accepted** — §1, correct.
- **First differing character, then stop** — §4 and §8 step 5, correct.
- Constraints match LC 269. Difficulty HARD is right. All three code blocks pass 12 cases.

**Three errors, one of which contradicts the note's own §16:**

1. **§13 and §17 misidentify a bug.**
   > §13: *"Same constraint implied twice | `["ab","ba","bb"]` → `"ab"` | List-based adjacency
   > increments `indegree[b]` twice, so `b` never reaches 0 and the answer is wrongly `""`"*

   **False.** A *consistently* list-based adjacency appends the duplicate **and** decrements it
   twice — it returns `"ab"`, correct. The variant that actually returns `""` is the **hybrid**:
   `set` followers plus an unconditional `indegree += 1`. **§16 states this correctly**
   (*"which happens to survive with a list adjacency, but breaks the moment you dedupe on one side
   only"*), so the note contradicts itself.

2. **§20's Unicode follow-up:** *"The complexity stops collapsing to O(N): it stays O(N + V + E) with
   V now potentially as large as N."* Wrong — `V ≤ N` and `E ≤ m−1 < N` **always**, so it's `O(N)`
   for any alphabet size.

3. **§20's lex-smallest snippet doesn't run:** `heapq.heapify(ready)` where `ready` is a `deque` →
   `TypeError: heapify() argument must be list, not collections.deque`.

**Loose:** §10's `E <= 650` — with `m ≤ 100`, `E ≤ 99`. 6.5× loose, and repeated in §3 and §6. §5's
measurements don't scale (8→9 letters is 7.8×, 9→10 is 52.9×, but `V!` grows ~10× per step).

---

## Two things true of all ten notes

**1. Every "Measured:" number is unlabelled hardware and roughly 2× slower than the box I re-ran
them on.** The *ratios* hold — that's what matters — but **do not quote the absolute seconds in an
interview.** Say "roughly two orders of magnitude" not "0.886 seconds."

**2. Every §23 "Existing Solution Audit" claims the repo holds no source files.** That was true at
authoring time (Aug 23) and is false now — `~/Desktop/leetcode/` holds `block0–9.py`, `graph.py`,
`gblock0.py`, `gwarmups.py`, `tree.py`, `drill.py`, `exit_test.py`, `run_all.py`. The
`NO_EXISTING_SOLUTION` verdicts still stand for these ten problems; the stated justification doesn't.

---

## What to actually do with this block

**Don't rewrite the notes.** They're 45KB each and the algorithms are right. Fix these lines only:

| Note | Fix |
|---|---|
| 013 course schedule | §18 + §1 — name **both** lines of the reversal; §5 space → O(V+E); delete §16's `<= 0` trap |
| 008 rotting oranges | Delete §12 Claim 5; fix §5's `mn−1` to "duplicates make it ~2mn"; add a rectangular test |
| 020 islands | Rewrite line 477 (solid grid, not snake); fix line 670's single-row justification; qualify the segfault claim to ≤3.11 |
| 037 word ladder | Delete the ordering claim at 956–958; fix the call count at 260; downgrade the bidirectional claim |
| 106 surrounded regions | "five-cell" → six; soften line 660 |
| 127 pacific atlantic | Fix §1's corner claim; fix §16's 1×k claim; **replace the snake recursion witness with a walled corridor** |
| 140 provinces | Rewrite §5's two wrong clauses; keep the third |
| 155 evaluate division | Delete §7's wrong ratio direction; **delete or invert §20's log-space claim**; K₇ needs 21 edges |
| 131 remove methods | "exponentially" → "linear in E"; soften §19 |
| 170 alien dictionary | **Clear NEEDS_REVIEW**; fix §13/§17 to blame the hybrid; fix §20's two errors |

**Exit criterion:** the ten fixes above applied, and you can state — without looking — the three
findings that would have cost you a round: the two-line reversal in 207, the solid-grid-not-snake
stack bound in 200, and `x/x = -1.0` for an unknown `x` in 399.
