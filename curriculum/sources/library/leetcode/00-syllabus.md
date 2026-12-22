# Technical Syllabus — everything to learn before Wed Sep 2

**Scope:** DSA only. OOD and Leadership Principles are tracked separately.
**Status as of Mon Aug 31:** 2 of 14 closed. **All 14 now have complete written references** — see
`00-revision-index.md` — but only 2 are closed. Every other topic is **taught but not closed**: no
exit test has been attempted for any of them. A topic is done when its exit test passes, not when
the notes exist. Writing more notes cannot change that number.

Each topic lists the **atomic skills** (the things you either can or cannot do), the problems that
carry them, and the **exit test**.

---

## ✅ CLOSED

### 1. Python for algorithms — `01-python.md`
- Constraint → target complexity table (n≤20 → 2ⁿ · n≤5000 → n² · n≤10⁵ → n log n · n≤10⁷ → n)
- Operation cost table: `list.pop(0)` O(n) · `x in list` O(n) · `s += c` O(n²) · slicing copies
- `heapq` · `deque` · `Counter` · `defaultdict` · `bisect` · `lru_cache` · `divmod` · `math.isqrt`
- Traps: aliasing `[[0]*m]*n` · `//` floors to −∞ · sort stability vs `[::-1]` · `nonlocal` ·
  mutable defaults · recursion limit 1000

**Exit test.** Max-heap of `(count, item)` from memory · why `list.pop(0)` in BFS is a bug ·
target complexity from constraints alone.

### 2. Data structures — `02-data-structures.md`
- Per-structure init, operations, cost: list, tuple, str, set, dict, defaultdict/Counter/OrderedDict,
  stack, deque, heap, bisect, linked list, tree/BST, trie, graph, union-find, grid
- Statement-cue → structure map

**Exit test.** Name the structure from the statement cue in under 10 seconds, for 10 random cues.

⚠️ **§15 has one correction:** its note that mark-on-dequeue is "O(V²) on dense graphs and breaks the
dist bookkeeping" is imprecise. See `06-graphs.md` §4 — measured, it is a correct algorithm with an
E/V constant factor; the correctness bug is the *unguarded distance write* that usually accompanies it.

---

## 📝 TAUGHT — EXIT TEST OUTSTANDING

### 3. Two pointers — `03-two-pointers.md` → **full reference: `03-two-pointers-complete.md`** (20 problems, 80 checks)
- Converging on sorted input — **the discard argument** (LC 167)
- Converging with skips (LC 125) — the `l < r` guard in the inner whiles
- Move-the-limiting-side greedy (LC 11) and its proof
- Fast/slow write pointer for in-place O(1)-space (LC 26)
- Fix-one-then-two-point + duplicate skipping (LC 15)

**Exit test.** 3Sum cold, with correct duplicate handling. ⚠️ **not yet attempted**

### 4. Hashing & prefix sums — 22% — `04-hashing-prefix-sums.md` → **full reference: `04-hashing-complete.md`** (20 problems, 71 checks)
- The frame: hashing is what you use when the **monotonicity** two pointers and sliding window both
  need does not exist. Remember every left boundary instead of proving you can discard it.
- The bridge: `sum(i..j) = P[j+1] − P[i]`, so a range problem is a **pair-of-prefixes** problem —
  LC 560 is LC 1 run on the prefix array
- **Counts vs first index** is the decision: "how many" ⇒ increment; "how long / does one exist" ⇒
  store the earliest index and **never overwrite**
- value → index (LC 1; check *before* insert)
- canonical key → group (LC 49; sorted-tuple key, and the 26-count key that drops the log)
- only-extend-from-a-sequence-head → O(n) (LC 128)
- **prefix sum + count map** (LC 560) — `seen[0] = 1`, count before insert
- prefix **mod** + earliest-index map (LC 523)
- bucket-by-frequency for O(n) top-k (LC 347)
- The escalation: sorted ⇒ two pointers · non-negative + contiguous ⇒ sliding window · neither ⇒
  prefix + hash

**Exit test.** Write LC 560 cold. Say why it's O(n), and what breaks without `seen[0] = 1`.
⚠️ **not yet answered**

### 10. Trees — 28% (with graphs) — `05-trees-*.md`, nine files
Taught as a nine-block day. Every code block and counterexample in those files was **executed**
before it was written down.

- **The frame: down / up / base**, and the **contract test** — *"if my children hand me exactly X,
  can I produce X for my parent?"* A "no" always means the return type is too small.
- **The three shapes** — bottom-up (postorder) · top-down (preorder) · **accumulator** (return the
  ingredient, record the answer in `nonlocal`) — plus the widened tuple return.
- Traversals: one skeleton, three visit positions. Iterative in-order (`while cur or stack` —
  both disjuncts load-bearing), preorder (push **right** first), postorder (reversed preorder).
  LC 173 is amortised O(1): total pushes == n exactly, on every shape.
- BFS level order: `for _ in range(len(q))` is evaluated **once**; `deque` not `list.pop(0)`
  (measured **28×** at n = 65k). **BFS space is O(w), not O(h)** — 16,384 vs 15 on a perfect 32k tree.
- BST: in-order is sorted (⇒ 98, 230, 530, 501, 1038) · search is **O(h)**, not O(log n) (measured:
  10 vs 1,023 comparisons on the *same* 1,023 keys) · the min/max bounds argument, and why LC 98
  must be top-down · `[3,null,4,2]` is the minimal killer of the naive local check.
- Construction: brute-forced **which traversal pairs determine a tree**, over 5,411 labelled trees —
  pre+in ✓ · in+post ✓ · **pre+post ✗** · pre+sentinels ✓ · **in+sentinels ✗**.
- Twelve idioms, incl. **LC 437 = LC 560 run along a root-to-node path**, with the `seen[run] -= 1`
  undo (minimal counterexample `[-1,-1,-1]`, target 0).
- Recursion depth: default survives **997** frames; `setrecursionlimit` **segfaults on 3.10**,
  safe to 2M frames on 3.11.
- Corrections found by measuring: naive LC 110 is **Θ(n log n)**, not O(n²) · LC 662 raw indices do
  **not** break the answer (it's a difference; survives wraparound) · LC 222 is Θ(log² n),
  measured 2.03 × log²n.

**Problems.** 104 · 226 · 100 · 101 · 111 · 112 · 110 · 543 · 94 · 144 · 145 · 173 · 102 · 107 ·
103 · 199 · 515 · 637 · 98 · 230 · 700 · 701 · 235 · 530 · 501 · 105 · 106 · 108 · 297 · 449 ·
337 · 662 · 437 · 863 · 236 · 257 · 572 · 124 · 1038 · 1448 · 1026 · 1372 · 2265, plus the Part-2
map (114 · 116/117 · 366 · 222 · 1123 · 958 · 545 · 617 · 938 · 669 · 285 · 653).

**Your seven existing notes were audited** — all 25 code blocks executed, 1,500 random trees each.
All correct; one robustness gap (`116`'s brute force crashes on `None`; LC 124 guarantees n ≥ 1).

**Exit test** — `exit_test.py`, timed and self-grading. Level-order and Validate-BST cold · the
counterexample that kills the naive BST check · 543 written and converted into 124 in **under three
minutes**. ⚠️ **not yet attempted — reads 0/4**

### 11. Graphs — 28%, the biggest bucket and the weak spot — `06-graphs*.md`
Taught as **Stage 1 (foundations) → Block 0 (the four decisions) → Blocks 1–9**, mirroring the trees
day. Harness: `graph.py`; drills: `gwarmups.py`, `gblock0.py`.

**Stage 1 — `06-graphs-foundations.md`.** The vocabulary layer, from the definition `G = (V, E)` up.
Every claim verified by **exhaustive enumeration**, not sampling: all 32,768 labelled graphs on 6
vertices and all 4,096 digraphs on 4. Cross-checked two ways — tree counts come out as Cayley's
`n^(n−2)` (1,1,3,16,125,1296) and DAG counts as 1,3,25,543.
- The handshake lemma `Σdeg = 2E`, and the ten-second derivation of a grid's `E` from it
  (`4RC − 2R − 2C` ends ⇒ `E = 2RC − R − C`) so the formula never has to be memorised.
- **F1** three tree characterisations are one · **F2** a component with `E ≥ V` has a cycle ·
  **F3** forest ⇒ `components = V − E` · **F4** every DAG has an in-degree-0 vertex (why Kahn can
  start) · **F5** edge reversal preserves acyclicity and components (**why the topo length check is
  blind to a reversal**) · **F6** bipartite ⟺ no odd cycle.
- Tree→graph bridge as a table: what a tree guarantees, what a graph doesn't, what you add back.
- Six warm-ups + ten self-check questions. Exit: 8/10 and all six warm-ups.

**Stage 1B — the algorithms, refreshed** (added on request; written as a *jog*, not a lesson —
what it does · the code · when to reach for it · the one gotcha · the cost). The frame: every
shortest-path algorithm is BFS with the queue swapped out — FIFO → deque (0-1 BFS) → min-heap
(Dijkstra) → heap keyed on cost+guess (A\*) → no container at all (Bellman-Ford, Floyd).
Group 2 is structure, not distance: Kruskal · Prim · Kosaraju SCC · Tarjan bridges · Hierholzer.

Gotchas that carry the weight: **negative edge → Bellman-Ford** · 0-1 BFS is the one place
"mark on enqueue" does *not* apply · LC 787 needs `k+1` rounds reading from a **copy** of the
previous round (in-place gives 400 instead of 700) · Floyd's `k` must be the **outer** loop ·
`sorted(edges)` **is** Kruskal · bridges skip the parent **edge**, not the parent vertex ·
Hierholzer records a node only when it has no edges left.

Appendix keeps five measured surprises (Dijkstra-on-negative-edges is half-folklore; A\* on an open
grid saves 1.00×; Floyd's bug doesn't show on a chain; 787's bug is reading your own writes;
unsorted Kruskal is wrong 40%). Everything graded against independent brute force.
Four more warm-ups (`dijkstra`, `bfs01`, `find_cheapest_price`, `kruskal`) + six questions.
Exit: 5/6 and all four warm-ups. `gwarmups.py` now scores **/10**.

**Block 0 — `gblock0.py`.** The four decisions drilled on 12 unseen statements, five fills each,
plus six representation questions. Five of the twelve have a node that is not the obvious thing
(721 email-not-name · 1129 widened by colour · 490 stopping-cell **and directed** · 815 route-not-stop
· 787 widened by stops). Exit: 10/12, 5/5 on the node traps, 5/6 on representations.

**PART 1 — `06-graphs.md`, delivered Mon Aug 31.** Every algorithm, with its invariant, minimal
template, measured complexity and killing counterexample. Every code block executed: 34/34 template
assertions pass; failure rates below are from randomized runs of 3,000–4,000 cases each.
**PART 2 (Tier A skeletons + the ten frequency-ranked problems) is outstanding.**

- **The frame: the four decisions** — what is a node · what is an edge (and is it directed) · what
  does `visited` mean here (enqueued / finished / consumed) · what do I carry along. The node is
  wider than the cell whenever the answer depends on how you arrived (`(r, c, walls_used)`).
- **Bridge from trees:** a tree DFS needs no `visited` set only because child pointers go one way.
  LC 863's parent map is where you already crossed this.
- Representations: adjacency list O(V+E) · matrix O(V²) · edge list (DSU's native format) ·
  **implicit** (grid, word ladder, state space). The input format usually forces the choice —
  LC 547 hands you a matrix, so it is O(V²) and that is not your algorithm's fault.
- **The grid skeleton** — `DIRS`, bounds→value→visited in that order, mark at push time.
- **The `0 <=` trap: a missing lower bound does not raise, it wraps to the far edge.** Minimal
  counterexample `[['1','0','1']]` → 1 island, should be 2. Measured **32%** of random 5×5 grids
  silently wrong (sink version) / **66% IndexError** (seen-set version).
- **Recursive DFS on a grid dies at 1,024 cells** (measured: 31×31 ok, 32×32 RecursionError).
  LC 200/1091/130/417 all allow 300×300 = 90,000. Use BFS or an explicit stack.
- BFS: the two-level queue invariant (measured max 2 distinct distances, never 3), and the
  first-dequeue-is-shortest proof in two steps. Verified against Bellman-Ford, 3,000 graphs, 0 diffs.
- ⚠️ **Correction to this syllabus's own earlier claim.** "Mark on enqueue, not dequeue — the #1
  graph bug" is imprecise. Measured over 3,000 random graphs: mark-on-enqueue **0 wrong** ·
  mark-on-dequeue with the distance in the queue tuple **0 wrong** · mark-on-dequeue with an
  **unguarded** `dist` write **2,385 wrong (80%)**. Mark-on-dequeue alone is a *constant factor*
  of E/V — **1.99× on a grid, 12× on a word ladder, 500× on K₁₀₀₀** — and cannot TLE at LeetCode's
  grid constraints. The real #1s, ranked by measured failure rate: recursive-DFS stack overflow →
  missing `0 <=` → unguarded distance write → mark-on-dequeue.
- Multi-source BFS — seed *all* sources before the loop. The level-counter off-by-one (`[[2]]` → 1,
  should be 0) and the `while q and fresh` guard; plus the distance-in-the-tuple version that
  cannot have the bug at all.
- Bidirectional BFS — b^d → 2·b^(d/2), measured **30× fewer expansions** on H(8,4) but only 2× wall
  clock. **Not worth it for LC 127:** plain BFS at max constraints runs in 0.046s once you bucket
  the wildcards. The wildcard bucket is the real optimization; bidirectional is the thing to *name*.
- Topological sort via Kahn; `len(order) != n` ⇒ cycle. **Edge direction: `[a, b]` means b→a.**
  Reversing every edge preserves cycles exactly, so **the length check can never catch a reversal** —
  measured 0/4,000 caught, and 2,057/2,057 acyclic inputs produced an invalid order. **LC 207 accepts
  the backwards graph on every input**; the bug only surfaces on 210. Five-second check: `n=2,[[1,0]]`
  must give `[0,1]`. Plus the DFS-postorder-reversal alternative (agrees 3,000/3,000).
- Union-find: iterative `find` with path halving, union by rank, `count` = components,
  `union → False` = cycle. **The bug is `p[b] = a` instead of `p[rb] = ra`** — wrong count on
  460/4,000 random edge sets; `n=5, [(0,1),(0,2),(3,1),(2,1)]` reports 1 component when there are 2.
  α(n) stated honestly: measured **1.28 hops/find** at n=200,000 with both optimizations, 454.50
  with neither.
- **Cut, but nameable:** Dijkstra (unequal positive weights — "BFS with a heap; BFS *is* Dijkstra at
  weight 1") · 0-1 BFS (two weights — deque, `appendleft` for the 0-edge) · A* (huge state space +
  admissible heuristic). Plus Bellman-Ford, Floyd-Warshall, MST, Tarjan in one line each.
  **Kruskal is sort + your DSU — that one you can actually write.**
- Complexity: for a grid **V = mn, E(4-dir) = 2mn − m − n < 2V, E(8-dir) = 4mn − 3m − 3n + 2 < 4V**
  (formulas verified against a brute-force count). So O(V+E) = O(mn). **Stop saying O(n).**

**Blocks 1–10 — `06-graphs-block1.md` … `block10.md`, with `gblock1.py` … `gblock8.py`, `gdrill.py`,
`gexit.py` and the shared `graphs_cases.py` on the Mac.** Problems chosen by **Amazon all-time
frequency** pulled from the CSVs, not by guesswork: the 177 non-tree graph problems were ranked, and
the blocks take the top of that ranking. **All 219 solution checks pass; all 66 harness functions
acceptance-tested against the verified solutions.**

| # | Block | Min | Problems (freq) |
|---|---|---|---|
| 1 | **Grid flood fill** | 75 | **200 (85.6, #1)** · 733 (53.0) · 695 (40.2) · 827 (39.5) · 694 (35.9) · 419 (26.5) · 463 (20.0) |
| 2 | **Grid BFS + multi-source** | 75 | **994 (73.9, #3)** · 542 (40.2) · 1091 (38.2) · 934 (25.1) · 286 (23.6) · 1926 (20.0) · 1162 (18.0) |
| 3 | DFS on general graphs | 60 | 547 (50.7) · 133 (39.5) · 802 (35.1) · 323/785 (34.2) · 1971 (30.2) · 841 (29.1) · 2316 (27.8) · 886/997 (18.0) · 261 |
| 4 | **Reverse + seed from the border** | 90 | **130 (46.9)** · **417 (45.6)** · 1020 |
| 5 | **Topological sort** | 75 | **207 (75.0, #2)** · **210 (65.8, #6)** · 269 (38.2) · 2115 (29.1) · 310 (21.9) · 1462/2050 (20.0) · 2192 · 3310 |
| 6 | Union-find | 60 | **721 (42.0)** · 947 (29.1) · 684/1319 (27.8) · 1061 (18.0) · 990 · 547-by-DSU |
| 7 | Implicit graphs / state spaces | 75 | **127 (68.3, #5)** · 126 (44.1) · 752/909 (41.4) · 815 (36.7) · 1129 (26.5) · 1293 (27.8) · 433 (25.1) · 1197 |
| 8 | Weighted graphs | 75 | **399 (50.0)** · **787 (44.1)** · 1192 (40.2) · 332 (33.3) · 778/1584 (29.1) · 743 (26.5) · 1631/329 (25.1) |
| 9 | **The ten notes, audited** | 120 | see below |
| 10 | Exit test + cold drill | 60 | 1466 · 1267 · 2101 · 1765 · 1559 (all unseen) |

**Coverage check against the data:** the 30-day list contains **11 true graph problems** (the other
6 graph-tagged ones are trees, already done). All 11 are covered. Across all 725 problems in the
6-month list there are **zero** SCC, Eulerian or max-flow tags; MST, bridges and bipartite appear
once or twice each and are covered in Stage 1B + Block 8.

**Block 9 — the ten notes audited.** All read in full, all 30+ code blocks executed, every
quantitative claim re-measured. **The algorithms and code are sound — zero bugs found.** The defects
are in the *diagnostic annotations*, where seven claims are demonstrably false. The three that would
have cost a round:
- **`013_course_schedule.md` §18** says a reversed edge is "invisible on this problem." For the
  **single-line** flip it names, it fails the **first official sample** (`n=2,[[1,0]]` → False).
  Invisibility needs a *consistent two-line* reversal — the note never says so.
- **`020_number_of_islands.md` line 477** attributes the Θ(mn) DFS stack to a snake island. Measured:
  snake → DFS peak **1**; the real Θ(mn) case is the **solid** grid (peak 44,851 vs BFS 300). Line
  670's single-row justification is also wrong — that test returns the *correct* answer.
- **`127_pacific_atlantic.md`** repeats a false recursion witness **five times**: the full-grid snake
  reaches depth **399**, not 40,000, because every vertical adjacency is a shortcut. A real witness
  needs a walled corridor. (Its (mn)² vs mn explanation, though, is complete and correct.)
- **`170_alien_dictionary.md`: clear the NEEDS_REVIEW flag** — the statement, the prefix case
  (`["abc","ab"]` → `""`), the all-letters rule and first-differing-char-then-stop are all correct.
  Its §13/§17 blames the wrong variant for a bug §16 describes correctly.
- Plus: `008` §12 Claim 5 is false about its own code · `140` §5's space justification is wrong in
  two of three clauses · `155` §20 sells log-space as a precision fix (it's strictly worse) ·
  `131` §16 says "exponentially" where it's linear in E.
- **Every "Measured:" number in every note is unlabelled hardware and ~2× off.** Ratios hold; never
  quote the absolute seconds in an interview.

**Exit test (`gexit.py`) — three items, cold, self-grading and timed.** LC 200 in **under 5
minutes** · **Kahn's algorithm** cold · **the DSU class** cold (including a 200,000-union check that
fails a recursive `find`). Then `gdrill.py`: 5 unseen mediums, 8 min each, each mapping to exactly
one block so a failure names the gap. ⚠️ **not yet attempted**
**This is the single highest-value skill in the plan.**

---

## ⬜ REMAINING

### 5. Sliding window — 18% → **full reference: `07-sliding-window-complete.md`** (21 problems, 71 checks)
- The template: extend `right`, `while invalid: shrink left`, record
- **The precondition:** extending must move the quantity monotonically — negatives break it
- Variable window with set/dict (LC 3), and the stale-`left` bug (`"tmmzuxt"`)
- Frequency-map window (LC 424) + why a stale `maxf` is not a bug
- The inversion: shrink while **valid** for minimization (LC 76); `need` going negative = surplus
- Monotonic deque for window max (LC 239) — store indices, amortized O(n)

**Exit test.** Write the variable-window template from memory and instantiate it for LC 3 and 424.

### 6. Binary search — 12% → **full reference: `08-binary-search-complete.md`** (21 problems, 85 checks)
- Template 1: exact match, `lo <= hi`, `mid ± 1`
- Template 2: boundary/first-true, `lo < hi`, `hi = mid` — this is `bisect`
- Why `hi = mid` forces `lo < hi` (otherwise infinite loop at `lo == hi == mid`)
- Rotated arrays: compare `mid` to **`hi`** (LC 153); find the sorted half (LC 33)
- **Binary search on the answer** (LC 875) — monotonic feasibility, and justifying `lo`/`hi`
- 2D flatten with `divmod` (LC 74) · ceiling division `-(-a // b)`

**Exit test.** Binary search with no off-by-one first try. Recognize LC 875 as BS-on-answer in 30s.

### 7. Monotonic stack → **full reference: `09-stacks-monotonic-complete.md`** (24 problems, 102 checks)
- The pop-while skeleton, and why it's amortized O(n)
- Next greater / next smaller / previous smaller
- Stack basics: LC 20 Valid Parentheses, 155 Min Stack, 150 Evaluate RPN
- LC 739 Daily Temperatures — store **indices**
- LC 84 Largest Rectangle in Histogram — the sentinel trick (hard; skip if short on time)

**Exit test.** Daily Temperatures cold. State the stack's invariant in one sentence.

### 8. Backtracking → **full reference: `13-backtracking-complete.md`** (22 problems, 71 checks)
- `choose → explore → un-choose`
- Reading complexity off the recursion tree
- LC 78 Subsets · 46 Permutations · 39 Combination Sum · 79 Word Search
- Duplicate handling: sort, then skip `i > start and nums[i] == nums[i-1]`
- Pass an **index**, not `nums[1:]` — slicing makes it O(n²)

**Exit test.** Subsets and Permutations from one template, cold.

### 9. Kadane, greedy & DP → **full reference: `14-greedy-dp-complete.md`** (26 problems, 103 checks)
- LC 53 Kadane — "restart or extend"
- LC 198 House Robber — the two-state recurrence
- LC 70 Climbing Stairs — same recurrence, different dressing
- LC 55 Jump Game — greedy reachability
- The rule: state the exchange argument or don't use greedy

**Exit test.** Kadane cold, and say why restarting at a negative running sum is optimal.

### 12. Heaps & intervals — 15% → **full reference: `11-heaps-intervals-complete.md`** (17 problems, 56 checks)
- Min-heap only; negate for max; negate only the key in a tuple
- Size-k heap → top-k in O(n log k); root is the k-th largest
- **The tuple tie-break trap** — `next(itertools.count())` as tiebreaker (LC 23)
- `heapify` is O(n); building by n pushes is O(n log n)
- LC 215 Kth Largest · 347 Top K Frequent · 703 Kth in a Stream · 23 Merge k Sorted ·
  295 Median from Data Stream (two heaps) · 621 Task Scheduler
- Intervals: sort by **start** then sweep (LC 56, 57); sort by **end** for the greedy (LC 435)
- LC 253 Meeting Rooms II — two ways: min-heap of end times, and sweep-line

**Exit test.** Say why a size-k min-heap beats sorting for LC 215. Code LC 253 both ways.

### 13. Linked lists & design → **full reference: `12-linked-lists-design-complete.md`** (24 problems, 97 checks)
- Dummy head — kills every "is this the first node" branch
- Three-pointer reversal, written as one tuple assignment
- Slow/fast: cycle detection (LC 141/142) and midpoint
- LC 206 Reverse · 21 Merge Two Sorted · 19 Remove Nth From End (two pointers k apart)
- Every linked-list bug is an assignment-**order** bug

**Exit test.** Reverse a linked list iteratively, cold, first try, no null-pointer bug.

### 14. Mock drill
4 unseen mediums, 25 minutes each, no hints, weighted toward graphs and trees. Narrate as in the
room. Debrief names exactly where the round would have been lost; repair the same evening.

**Exit test.** 3 of 4 with working code and clean narration.

---

## Previously cut — now covered

The earlier cut list has been overtaken. Coin Change, LIS and Word Break are in
`14-greedy-dp-complete.md`; Tries are in `12-linked-lists-design-complete.md` (LC 208, 211) and
`13-backtracking-complete.md` (LC 212); Dijkstra is in `06-graphs-complete.md`.

**Still cut, and correctly so:** segment trees · Fenwick trees · bitmask DP over subsets ·
digit DP · matrix-exponentiation tricks · string algorithms beyond a mention of KMP ·
bit-manipulation puzzles. `14-greedy-dp-complete.md` has the full out-of-scope list with reasons.

**The cut that still matters:** do not read a new topic on Tuesday. Everything is written down;
adding a twelfth reference file cannot help you on Wednesday, and re-reading the ones you have is
worth less than one failed exit test.

## The frequency weighting, for triage

Graphs+trees **28%** · hashing **22%** · sliding window **18%** · heaps **15%** · binary search **12%**.
If you run out of time, cut from the bottom of *this* list, not from wherever you happen to be.

---

## Reality check — what is actually outstanding

Reference material: **complete**. Eleven `*-complete.md` files, ~48,000 words of new material this
session, 736 executed checks behind the nine newest. Nothing is missing.

Production: **nothing yet**.

| Artefact | State |
|---|---|
| Trees exit test | 0/4 attempted |
| Graphs exit test (`gexit.py`) | 0/3 attempted |
| `gblock1.py` … `gblock8.py` | all blank |
| Block 0 four-decisions drill | 12/12 blank |
| `gwarmups.py` | 0/10 |
| `gdrill.py` — 5 cold mediums | not started |

**The gap between "I have read this" and "I can produce this cold in 20 minutes under observation"
is the entire remaining risk, and no amount of further reading closes it.** Run `gexit.py` and the
trees exit test today. Whichever item fails names the file to reread — that is a targeted hour.
Reading straight through eleven reference files is not.
