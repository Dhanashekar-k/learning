# Revision Index — All Complete References

**Amazon SDE I (L4) onsite: Wednesday 2 September 2026.** Python.

Eleven `*-complete.md` reference files. Every code block in every one of them was executed before being written down; every complexity claim that carries a number was measured. Frequencies are Amazon all-time from your CSVs (`5. All.csv`, 2,011 problems).

---

## The files

| File | Topic | Problems | Top frequency |
|---|---|---|---|
| `03-two-pointers-complete.md` | Two pointers, expand-around-center | 20 | 42 Trapping Rain Water (88.0) |
| `04-hashing-complete.md` | Hashing, counting, prefix sums | 20 | **1 Two Sum (100.0)** |
| `05-trees-complete.md` | Binary trees, BST, traversals | — | 104 / 102 / 236 |
| `06-graphs-complete.md` | Graphs: BFS, DFS, topo, DSU, Dijkstra | 72 | 200 Number of Islands (85.6) |
| `07-sliding-window-complete.md` | Sliding window + monotonic deque | 21 | 3 Longest Substring (84.5) |
| `08-binary-search-complete.md` | Binary search, incl. on the answer | 21 | 4 Median Two Sorted (76.8) |
| `09-stacks-monotonic-complete.md` | Stacks, monotonic stacks | 24 | 42 Trapping Rain Water (88.0) |
| `10-ood-complete.md` | Object-oriented design | — | — |
| `11-heaps-intervals-complete.md` | Heaps, sorting, intervals | 17 | 56 Merge Intervals (76.6) |
| `12-linked-lists-design-complete.md` | Linked lists + design | 24 | **146 LRU Cache (88.5)** |
| `13-backtracking-complete.md` | Backtracking | 22 | 22 Generate Parentheses (69.1) |
| `14-greedy-dp-complete.md` | Greedy + dynamic programming | 26 | 121 Best Time to Buy/Sell (83.8) |

**Where the files live.** All of these are in the claude.ai project under `claude/crash-course/`.
On this Mac, `~/Desktop/leetcode/` has every one of them *except* `05-trees-complete.md` and
`10-ood-complete.md`, which exist only in the project — the trees block notes are on disk under
`trees-practice/notes/`. The verification scripts are in `~/Desktop/leetcode/verify/`; run
`python3 run_all_verify.py` there to re-check all 736.

**Verification totals for the nine new files: 736 executed checks**, comprising LeetCode's own examples plus randomized differential testing against independent brute-force references (typically 2,000–4,000 random inputs per problem), plus exhaustive checks where the space allowed (all 120 permutations of `0..4`; all 3ⁿ colour arrays to n=6; N-Queens counts for n=1..9; Roman numerals 1–3,999; every `uniquePaths(m,n)` for m,n ≤ 8).

---

## If you have limited time, in this order

**1. The two highest-frequency problems in the entire dataset are `1 Two Sum` (100.0) and `146 LRU Cache` (88.5).** They are in `04-hashing` and `12-linked-lists-design`. Be able to write LRU cold, with the doubly-linked list, in under 8 minutes.

**2. The five hard problems that actually appear:** 42 Trapping Rain Water (88.0), 4 Median of Two Sorted Arrays (76.8), 23 Merge k Sorted Lists (73.9), 76 Minimum Window Substring (61.7), 84 Largest Rectangle (60.4).

**3. The patterns with the highest problem-count-per-idea ratio:** binary search on the answer (`08`, Part B — four problems, one function), the atMost trick (`07`, Part E), the monotonic stack (`09`, Part B), and the two backtracking dedup rules (`13`, Part 0b).

---

## The measurements worth remembering

These came out of running the code, and several corrected what I had written from memory first.

| Claim | Measured |
|---|---|
| Sort Colors: `i += 1` after the 2-swap | wrong on **41%** of random length-6 inputs; minimal case `[1,2,0]` |
| LC 153: comparing to `nums[lo]` not `nums[hi]` | wrong on **57%** of random rotated arrays |
| LC 84 without the `[0]` sentinel | wrong on **46%** of random inputs |
| LC 907 with strict-smaller on both sides | wrong on **68%**; `[1,1]` → 4 not 3 |
| LC 3 without the `last[c] >= l` guard | wrong on **39%** of random strings |
| LC 560 without `seen[0] = 1` | wrong on **31%** of random arrays |
| LC 128 without the run-head guard | **1,294× slower** at n = 8,000 — and the ratio grows with n |
| LC 41 with the `nums[i] != i+1` swap guard | **does not terminate** on `[1,1]` |
| Kadane seeded with 0 | wrong on **9%** — exactly the all-negative inputs |
| LC 518 with the loops swapped | 9 instead of 4 (counts permutations, not combinations) |
| LC 435 sorted by start not end | wrong on only **1.6%** — which is what makes it dangerous |
| LC 56 sorted by end not start | wrong on **22%** |
| Backtracking without `path[:]` | `subsets([1,2,3])` → **eight empty lists** (right count, wrong contents) |

---

## Things my own drafts got wrong, that only execution caught

Worth reading as a warning about revision notes in general — including these.

1. **LeetCode expectations I hand-computed and got wrong:** LC 1152 Example 2 is `["a","b","a"]` not `["a","b","c"]`; `shipWithinDays([1,2,3,1,1], 4)` is 3 not 5; LC 1926 `[".+"]` is −1 not 1; LC 2115's seven-recipe case makes all 7, not 4.
2. **Folklore counterexamples that don't fire.** I asserted `[2,0]` breaks the Sort Colors bug (it doesn't — `[1,2,0]` does); `[2,-1,2]` breaks the two-pointer on LC 862 (it doesn't — `[-3,1]` does); `[10,9,2,5,3,7,101,18]` shows the LIS `tails` array isn't a real subsequence (it doesn't — `[1,3,5,2]` does). **Every counterexample in a notes file needs running, not recalling.**
3. **My own reference implementations were wrong twice** — the Merge Intervals brute force treated adjacent integers as overlapping, and the Add Two Numbers generator produced leading zeros. Both reported false failures against correct solutions. When a differential test fails, read the reference before you touch the solution.
4. **My first `asteroidCollision` was genuinely buggy** and failed 792/3,000 random inputs before I rewrote it.

---

## The binding constraint

These eleven files are input, not output. As of writing:

- trees exit test: **0/4 attempted**
- graphs exit test (`gexit.py`): **0/3 attempted**
- graph block harnesses `gblock1.py` … `gblock8.py`: **all blank**
- Block 0 four-decisions drill: **12/12 blank**
- `gwarmups.py`: **0/10**

Reading is not the same as producing. **Run `gexit.py` and the trees exit test before reading any more of this.** The failing item in either one names exactly which file to reread — that is a far better use of the remaining time than another pass through the notes.
