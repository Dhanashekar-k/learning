# DSA Knowledge Base — Roadmap, Coverage Audit & Status

**Owner:** Shekar · **Language:** Python 3
**Purpose:** build the *logical sense* — when I see an unseen problem, how do I decide what to do.

> **Read this section before generating anything.** As of Sept 7 2026 there are **two**
> separate bodies of DSA notes, in two different numbering schemes, and confusing them has
> already cost two failed build sessions.

---

## The two bodies of material

**A. The August crash course — `~/Desktop/leetcode/` on the Mac. ~11,000 lines of topic
notes plus 171 problem write-ups (~150,000 lines) in `code/`.** Built Aug 23–31 2026 for the
Amazon loop. Organised by *pattern shape*, with LeetCode frequency percentages. This material
is good and largely supersedes the plan below. **Its numbering is not the plan's numbering.**

**B. The September rebuild — the `00–32` plan.** Approved Sept 7. Two attempts to generate
all 33 files died on the **account session limit**; nothing from either attempt reached the
Mac or the project. Files 00 and 01 in this project were written fresh on Sept 7 and are the
only surviving output.

---

## Numbering map — August files → September plan numbers

| On the Mac (`~/Desktop/leetcode/`) | Lines | Covers plan file(s) |
|---|---|---|
| `00-syllabus.md`, `00-revision-index.md` | 459 | — (course scaffolding) |
| `01-python.md` | 175 | 01 (partially — superseded by this project's file 01) |
| `02-data-structures.md` | 449 | 02, 12, 13 (cost tables + per-structure idioms) |
| `03-two-pointers-complete.md` | 763 | **05** |
| `04-hashing-complete.md` | 661 | **04** and **07** (prefix sums) |
| `trees-practice/notes/05-trees-*.md` | ~3,400 | **18** |
| `06-graphs*.md` (complete + 11 blocks) | ~3,700 | **20, 21, 22** |
| `07-sliding-window-complete.md` | 692 | **06** |
| `08-binary-search-complete.md` | 623 | **08** |
| `09-stacks-monotonic-complete.md` | 679 | **11** |
| `11-heaps-intervals-complete.md` | 583 | **09, 13, 14** |
| `12-linked-lists-design-complete.md` | 821 | **10, 32** |
| `13-backtracking-complete.md` | 752 | **17** |
| `14-greedy-dp-complete.md` | 722 | **23, 25** (and part of 24) |
| `code/001…171_*.md` | ~150,000 | worked problems, all topics |

---

## Coverage audit — measured, not assumed

Method: keyword frequency across all `.md` files in `~/Desktop/leetcode/`, excluding `code/`.

### Covered well — do not regenerate

| Topic | Evidence |
|---|---|
| Two pointers (4 shapes) | dedicated 763-line file |
| Hashing, counting, prefix sums | dedicated 661-line file |
| Sliding window (3 templates) | dedicated 692-line file |
| Binary search (3 skeletons, incl. on-answer) | dedicated 623-line file |
| Stacks & monotonic stack | dedicated 679-line file |
| Heaps, sorting, intervals | dedicated 583-line file |
| Linked lists & design | dedicated 821-line file |
| Backtracking (4 templates) | dedicated 752-line file |
| Greedy & DP (linear, knapsack, grid) | dedicated 722-line file |
| Graphs: BFS/DFS, topo sort, Dijkstra (84 mentions), MST/Kruskal/Prim (48), union-find (139) | ~3,700 lines |
| Trees & BSTs | ~3,400 lines |
| Monotonic deque | 11 mentions across sliding-window + heaps |

### Real gaps — this is the remaining work

| # | Plan file | Evidence of gap | Priority |
|---|---|---|---|
| 07b | **Difference arrays** | **0 mentions anywhere** | High — cheap, and range-update problems are unsolvable without it |
| 26 | **Bit manipulation** | 7 mentions, 3 files, no dedicated coverage | High — XOR tricks are a standard easy/medium |
| 19 | **Tries** | 24 mentions, all incidental; never taught | High — appears in Word Search II, autocomplete, XOR-max |
| 16 | **Recursion & divide-and-conquer** | 3 mentions, 1 file | High — prerequisite for reasoning about trees/DP rather than memorising |
| 24 | **DP advanced** — LIS (patience sorting), interval DP, bitmask DP, tree DP, digit DP | LIS 14 / interval DP 4 / bitmask 8 mentions — all thin | High — the DP file stops at grid DP |
| 27 | **Math & number theory** | 1 mention (sieve/gcd/modular) | Medium |
| 03 | **Strings as a topic** | spread across hashing/two-pointers/backtracking, no dedicated file | Medium |
| 15 | **Matrix/grid as a topic** | 102 mentions but scattered; no dedicated file | Medium |
| 28 | Fenwick / segment tree / sparse table | 2 mentions | Low — CP, not interview |
| 29 | KMP / Z / rolling hash / Manacher | 7 mentions, syllabus only | Low — CP, not interview |
| 30 | SCC, bridges, Euler, max flow, LCA | not audited; assume absent | Low |
| 31 | Competitive-programming tactics | absent | Low |

**Scope correction: the remaining work is ~8 files, not 29.** Roughly 20 of the 33 planned
files would have regenerated material that already exists on the Desktop at comparable depth.

---

## Status — files in this project

**All gap files are written. 67,191 lines, 857 executed Python blocks.** Every file carries a
recognition card, a trick index, and a first-person "thought process" block (including the
rejected ideas) inside every worked example.

| # | File | Lines | Status |
|---|---|---|---|
| — | `00-ROADMAP.md` — this file | 137 | ✅ |
| — | `00-FILE-SPEC.md` — the structure every topic file follows | 136 | ✅ |
| 00 | `00-problem-solving-framework.md` — seven-step protocol, redundancy taxonomy, invariant derivations | 544 | ✅ verified |
| 01 | `01-complexity-and-python-costs.md` — complexity + benchmarked Python cost tables | 427 | ✅ measured |
| 03 | `03-strings.md` — canonical keys, palindromes, Manacher, KMP, Z, Rabin–Karp, parsing state machines, comparators | 6,750 | ✅ 142 blocks |
| 07 | `07-prefix-sums-difference-arrays.md` — the identity, prefix+hashmap recipe, prefix XOR/parity, **difference arrays**, sweep-line equivalence, 2-D | 3,766 | ✅ 63 blocks |
| 15 | `15-matrix-grid.md` — grid mechanics, in-place transforms, 2-D prefix/difference, multi-source BFS, boundary flood fill, state grids, grid DP, diagonals | 7,333 | ✅ 110 blocks |
| 16 | `16-recursion-divide-conquer.md` — the recursion contract, stack conversion, master theorem, merge/quickselect/D&C, the memoise boundary | 2,949 | ✅ 30 blocks |
| 19 | `19-tries.md` — dict vs array children, wildcard DFS, Word Search II pruning, **binary tries for max-XOR**, counting tries | 3,464 | ✅ 37 blocks |
| 24 | `24-dp-advanced.md` — state invention, LIS + patience sorting, interval DP, bitmask DP, tree DP + rerooting, digit DP, deque/prefix optimisation | 6,825 | ✅ 90 blocks |
| 26 | `26-bit-manipulation.md` — XOR algebra, bit surgery, Python 32-bit emulation, submask enumeration, mask-as-set | 2,986 | ✅ 53 blocks |
| 27 | `27-math-number-theory.md` — gcd, sieves, modular arithmetic, combinatorics, fast/matrix exponentiation, digits, exactness, sampling | 2,944 | ✅ 45 blocks |
| 28 | `28-advanced-data-structures.md` — Fenwick (incl. 2-D, range-range, descent), segment tree + lazy, sparse table, coordinate compression, DSU extras | 7,871 | ✅ 99 blocks |
| 29 | `29-advanced-strings.md` — suffix arrays + Kasai, Aho–Corasick, suffix automaton, double hashing, eertree | 6,600 | ✅ 68 blocks |
| 30 | `30-advanced-graphs.md` — DFS timestamps + low-link, bridges/articulation/SCC, condensation DAG, Euler, binary lifting, 0-1 BFS, max flow/min cut/König, graph modelling | 7,595 | ✅ 59 blocks |
| 31 | `31-cp-tactics.md` — contest reading, Python I/O and speed (measured), meet-in-the-middle, sqrt decomposition + Mo's, offline processing, randomisation, Nim/Grundy, invariants, stress-test harness | 6,864 | ✅ 61 blocks |

**Deliberately not written** (the August files on the Mac already cover these at comparable
depth — see the numbering map above): 02 arrays · 04 hashing · 05 two pointers · 06 sliding
window · 08 binary search · 09 sorting · 10 linked lists · 11 stacks/monotonic · 12
queues/deques · 13 heaps · 14 intervals · 17 backtracking · 18 trees · 20–22 graphs I/II and
union-find · 23 DP foundations · 25 greedy · 32 design.

**Verification standard applied:** every code block was extracted from the finished markdown
and executed, and every solution cross-checked against a brute-force reference on randomised
inputs. Roughly 40 counterexamples across the batch were found to be *wrong as drafted* —
asserted failing inputs that did not actually fail — and were replaced with machine-verified
ones. Treat any future file without that step as unreliable.

---

## Build protocol — read before starting a session

Two prior attempts died on the **account session limit** (not the context limit). 33 files ×
~800 lines ≈ 2.5M output tokens; that does not fit in one session on any model.

1. **Audit before generating.** Check `~/Desktop/leetcode/` first. The single most expensive
   mistake so far was regenerating material that already existed.
2. **2–4 files maximum per session.**
3. **Save each file to the project the moment it is finished** — never batch the saves.
4. **Update this file's status table in the same write.** It is the only source of truth.
5. **Execute every Python block before saving.** Unverified code in a reference file teaches
   wrong invariants, which is worse than no file.
6. Next session opens by reading this file and taking the top of the priority list.

---

## How to use this material

These files are **reference cards, not a textbook**:

1. Attempt 2–3 problems from a topic's entry list for ~20 minutes. Failing is fine.
2. *Then* open the topic file and read the recognition card at the top.
3. Read the depth sections only for the specific thing that blocked you.
4. Re-attempt. Re-read recognition cards weekly; skip the depth on re-reads.

Reading front-to-back before touching problems produces recognition without recall — you will
nod at "monotonic stack → next-greater-element" and still freeze on an unseen medium. With
171 worked problems already in `~/Desktop/leetcode/code/`, the binding constraint is no longer
material. It is attempts.
