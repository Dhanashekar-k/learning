# Trees — the full-day itinerary

**11¼ hours of work, 12½ hours elapsed with breaks.** Nine blocks. Written in *relative* hours so
it works whenever you start — write your start time in the margin and add.

**Interview:** Wed 2 Sep, 11:00 MST, Denver. Graphs is Monday.

---

## How this day is built, and why

Three design decisions worth knowing, because they change how you use the plan:

**Every block ends in production, not consumption.** The failure mode of a twelve-hour DSA day is
reading twelve hours of excellent material and retaining four. Each block below has an **exit
criterion** that requires you to produce something from a blank editor. If you can't hit it, the
block isn't done — go back rather than forward.

**The last third is deliberately retrieval, not new material.** Hours 8–11 are cold recall and timed
drills on things you learned in hours 1–7. This is where the day's actual value is. Reading a
solution feels like learning and mostly isn't; retrieving one under time pressure is the thing that
transfers to the room.

**Narrate out loud from Block 4 onward.** Your loop is in-person on LiveCode with the interviewer
watching your editor in real time. Silent coding is a different skill from the one being graded.
Practise the one being graded.

**Assumed done:** `05-trees-foundations.md` (Stage 1) and the harness at `~/Desktop/leetcode/tree.py`.

---

# BLOCK 0 — Foundations lock-in · 45 min

**No teaching from me. You produce.**

1. Answer the **10 self-check questions** at the end of `05-trees-foundations.md`. Written, cold, no
   scrolling up. 15 min.
2. From a blank file, type the **six warm-ups**: `count`, `leaves`, `total`, `biggest`, `depth`,
   `mirror`. 20 min.
3. Run them against the battery:

```python
from tree import *
for arr in ([1,2,3,4,5], [], [1], [1,None,2,None,3], [1,2,2,3,4,4,3]):
    t = build(arr)
    print(arr, count(t), leaves(t), total(t), biggest(t), depth(t))
```

**Exit criterion:** 8/10 on the self-check, and all six warm-ups correct within two attempts each.
If `leaves` or `biggest` needed a third try, reread section 9 — those two carry the real lesson
(a base case *above* `None`, and the identity element).

---

# BLOCK 1 — The frame and the three shapes · 90 min ★

**The most important block of the day.** Everything after this is an instance of it.

**I teach (35 min):** what goes down, what comes up, what the base case is · the contract test
*"if my children hand me exactly X, can I produce X for my parent?"* · the three shapes — pure
bottom-up, top-down, accumulator — each derived rather than listed · why the accumulator exists at
all (the quantity you want isn't composable; the one you pass up is) · the three ways the accumulator
fails.

**You code (55 min), cold, stating the contract out loud before each:**

| LC | Problem | Shape | Why it's here |
|---|---|---|---|
| 104 | Maximum Depth | bottom-up | the contract test's "yes" |
| 226 | Invert Tree | bottom-up | combine is a swap |
| 100 | Same Tree | bottom-up, **pair** contract | base case has three branches |
| 101 | Symmetric Tree | bottom-up, pair | the helper takes two nodes, not one |
| 111 | Minimum Depth | bottom-up + **leaf** base case | `min` through a missing child is the trap |
| 112 | Path Sum | **top-down** | first time state flows down |
| 110 | Balanced | **widened return** | the contract test's "no" |

**Exit criterion:** LC 110 written first try with the `-1` poison return, and you can say the sentence
*"a bool isn't composable — balance at me is a claim about my children's heights"* without prompting.

---

## ☕ Break · 15 min. Away from the screen.

---

# BLOCK 2 — Traversals, recursive and iterative · 75 min

**I teach (30 min):** one skeleton, three visit positions · the mapping — preorder knows the path
from the root, postorder knows the subtree, inorder on a BST knows everything smaller has been
emitted · iterative in-order and why `while cur or stack` needs both disjuncts · iterative preorder
(push right first) · iterative postorder as reversed preorder · the BST iterator as this loop cut in
half.

**You code (45 min):**

| LC | Problem | Note |
|---|---|---|
| 94 | Inorder Traversal | **recursive and iterative** — iterative is the one to own |
| 144 | Preorder Traversal | push right before left; get the bug once deliberately |
| 145 | Postorder Traversal | reversed-preorder trick |
| 173 | BST Iterator | amortized O(1) `next()`, O(h) space — say both |

**Exit criterion:** iterative in-order from a blank editor in under 3 minutes, and you can state what
breaks with `while cur` alone (`[1,2]` → returns `[2]`, drops the root) and with `while stack` alone
(never starts).

---

# BLOCK 3 — BFS and levels · 60 min

**I teach (20 min):** the level-boundary invariant · why `range(len(q))` is evaluated exactly once
(the `for` evaluates its iterator expression once; `range` freezes `stop`) · the version that loses
boundaries · the two bugs that produce *wrong* levels.

**You code (40 min):**

| LC | Problem | Adds |
|---|---|---|
| 102 | Level Order | the template |
| 107 | Level Order II | `[::-1]`, or `appendleft` |
| 103 | Zigzag | reverse alternate levels — don't reverse the queue |
| 199 | Right Side View | last of each level — **also do it as DFS**, root→right→left, depth == len(res) |
| 515 | Largest Value per Row | trivial once the template is muscle memory |
| 637 | Average of Levels | same |

**Exit criterion:** LC 102 cold in under 4 minutes, and LC 199 written **both ways** with a one-line
argument for which you'd ship (BFS reads better; DFS is O(h) space instead of O(w)).

---

## 🍽 Meal · 45 min. Actually eat.

---

# BLOCK 4 — Binary search trees · 75 min

**Narrate from here on.**

**I teach (25 min):** the definition's quantifier — *every* key in the subtree, not the children ·
in-order is sorted, and the five problems that collapses · search is O(h) and why "O(log n)" is an
overclaim · the min/max bounds argument, and why LC 98 is necessarily top-down · the naive local
check and the tree that kills it.

**You code (50 min):**

| LC | Problem | Adds |
|---|---|---|
| 98 | Validate BST | **both ways** — bounds, and in-order with a `prev` |
| 230 | Kth Smallest | iterative in-order with early exit — O(h + k), not O(n) |
| 700 | Search in a BST | the O(h) loop |
| 701 | Insert into a BST | the `root.left = insert(root.left, v)` reassignment pattern |
| 235 | LCA of a **BST** | the easy cousin of 236 — first node between p and q |
| 530 | Minimum Absolute Difference | min gap = min *adjacent* in-order difference |
| 501 | Mode in a BST | in-order run-counting, O(1) extra space |

**Exit criterion:** LC 98 cold, both ways, plus the counterexample **`[3,null,4,2]`** drawn from
memory with the sentence about the quantifier. This is half your exit test — get it solid now.

---

# BLOCK 5 — Construction and serialization · 60 min

**I teach (20 min):** preorder gives the root, inorder gives the split · the value→index map and why
`list.index` makes it O(n²) · why **left must be built before right** when a single cursor is shared ·
the null-sentinel encoding and why bare preorder is ambiguous.

**You code (40 min):**

| LC | Problem | Adds |
|---|---|---|
| 105 | Build from Preorder + Inorder | the shared-cursor discipline |
| 106 | Build from Inorder + Postorder | consume postorder **backwards**, build **right first** |
| 108 | Sorted Array → BST | middle element is the root; no traversal needed |
| 297 | Serialize / Deserialize | the sentinel |
| 449 | Serialize a **BST** | the follow-up: drop the sentinels, ordering recovers structure |

**Exit criterion:** LC 105 cold, and you can say why swapping the two recursive calls throws
`IndexError` rather than silently mis-building.

---

## ☕ Break · 15 min.

---

# BLOCK 6 — Tricks and patterns · 90 min ★

**The block you asked for.** These are the reusable idioms — the things that turn an unseen tree
problem into one you've already solved. For each: the idiom, the problems it unlocks, and the tell
that tells you to reach for it.

| # | Idiom | Tell in the statement | Problems |
|---|---|---|---|
| 1 | **`nonlocal` accumulator** — return the ingredient, record the answer | "path that may bend at a node" | 543, 124, 687, 1372 |
| 2 | **Poison return value** — `-1` means "already failed" | a bool that needs a measurement | 110, 1361 |
| 3 | **Tuple contract** — return a pair of states | "cannot use two adjacent" | 337, 968 |
| 4 | **`(node, extra)` in the queue** — carry state through BFS | position, depth, or parent needed per node | 662, 993, 116 |
| 5 | **Index encoding** — `2i`, `2i+1`; normalize per level | "width", "between two nodes on a level" | 662 |
| 6 | **Reverse in-order** — right, node, left = descending | "greater", "larger than or equal" | 1038, 538 |
| 7 | **Parent map + BFS** — turn the tree into a graph on purpose | "distance K", "burn the tree", "all nodes within" | 863, 742, 1372 |
| 8 | **Serialize as a subtree key** — a string identifies a subtree | "duplicate subtrees", "is this a subtree of that" | 652, 572 |
| 9 | **Prefix sum along the path** — a hash map keyed by running sum, **undone on the way back up** | "number of paths summing to k, any start" | 437 |
| 10 | **Backtracking paths** — `append` / recurse / `pop`, copy only at leaves | "return all root-to-leaf paths" | 113, 257, 988 |
| 11 | **Return the node, not a bool** — the LCA contract | "lowest common ancestor" | 236, 235, 1650 |
| 12 | **Morris traversal** — O(1) space via threading | asked explicitly for O(1) space | 94 follow-up |

**Idiom 9 is the one to actually understand.** LC 437 is `04-hashing-prefix-sums.md` pattern 4 (LC
560) run along a root-to-node path instead of an array: `seen[0] = 1`, count `running - k` before
inserting, and — the tree-only part — **decrement on the way back up**, because a prefix that's valid
on one branch is not valid on a sibling branch. If you see why that decrement is necessary, you
understand both topics.

**Idiom 12 is a mention.** Know Morris exists and that it's O(1) space by temporarily rewiring right
pointers. Do not spend time implementing it today; it has never been the difference between an offer
and no offer at L4.

**You do (35 min):** the recognition drill — I give you 12 unseen statements, you name the idiom in
under 10 seconds each.

**Exit criterion:** 10/12 on the drill, and idiom 9's decrement explained in your own words.

---

# BLOCK 7 — The frequency-ranked seven · 120 min ★★

**The highest-value block. All seven already have notes on your Mac.** For each I read your existing
note first, teach the problem, then tell you where the note is wrong, loose about complexity, or
missing an edge case.

| Order | LC | Problem | Your note | Why it's here |
|---|---|---|---|---|
| 1 | **543** | Diameter | `071_diameter_of_binary_tree.md` | the accumulator, in its simplest form |
| 2 | **124** | Max Path Sum (hard) | `116_binary_tree_maximum_path_sum.md` | **taught as a diff from 543**, not independently |
| 3 | **236** | LCA | `048_lowest_common_ancestor_...md` | the return-a-node contract |
| 4 | **662** | Maximum Width | `143_maximum_width_of_binary_tree.md` | index encoding, and the overflow question made explicit |
| 5 | **1038** | BST → Greater Sum Tree | `157_binary_search_tree_to_greater_sum_tree.md` | reverse in-order, one-line diff from in-order |
| 6 | **437** | Path Sum III | `139_path_sum_iii.md` | prefix sums on a tree — the hashing cross-link |
| 7 | **337** | House Robber III | `060_house_robber_iii.md` | tree DP, the tuple contract |

**543 → 124 is taught as one algorithm.** Same accumulator, two differences: clamp the child
contribution at zero, and sum values instead of counting edges. You should see the diff, not two
solutions. **This is on your exit test at a three-minute budget.**

**Exit criterion:** 543 written cold, then converted into 124 in under three minutes, out loud.

---

# BLOCK 8 — Exit test and cold drill · 60 min

**The exit test (20 min), no notes, no editor autocomplete:**

1. LC 102 Level Order, cold.
2. LC 98 Validate BST, cold.
3. The counterexample that kills the naive BST check — drawn, plus the one-sentence reason.
4. LC 543 written, then converted to LC 124, **under three minutes**.

**Trees is not done until this passes.** If it doesn't, the failing item names the block to redo.

**Cold drill (40 min):** four unseen tree mediums, 10 minutes each, narrated as in the room. Before
writing a line, state the four things: expected complexity · brute force · likely bottleneck · most
dangerous edge case. Then debrief: for each, name exactly where the round would have been lost.

---

# The day at a glance

| Block | Min | Content | Exit criterion |
|---|---|---|---|
| 0 | 45 | Foundations lock-in | 8/10 self-check; 6 warm-ups |
| 1 | 90 | **The frame + three shapes** | LC 110 first try with the poison return |
| — | 15 | break | |
| 2 | 75 | Traversals, rec + iterative | iterative in-order cold, <3 min |
| 3 | 60 | BFS and levels | LC 102 cold <4 min; 199 both ways |
| — | 45 | meal | |
| 4 | 75 | BSTs | LC 98 cold both ways + `[3,null,4,2]` |
| 5 | 60 | Construction + serialization | LC 105 cold |
| — | 15 | break | |
| 6 | 90 | **Tricks and patterns** | 10/12 recognition drill |
| 7 | 120 | **The frequency-ranked seven** | 543 → 124 in <3 min |
| 8 | 60 | Exit test + cold drill | all four exit items |
| | **675 min work · 750 min elapsed (12½ h)** | | |

**If you fall behind, cut in this order:** Block 5 (construction is the least frequent of the seven
areas) → Block 2's LC 145 and 173 → Block 4's LC 501 and 530. **Never cut Blocks 1, 6, or 7.**

---

## One planning fact to check now

Your loop is in Denver, you're on Eastern time, and the interview is Wednesday 11:00 MST. **If you're
flying Tuesday, Tuesday is not a study day.** That would leave Monday to carry graphs *and* sliding
window (18%), heaps (15%), binary search (12%), monotonic stack, backtracking, Kadane and linked
lists — which it cannot. Worth resolving that today rather than discovering it Monday night: either
Tuesday is real study time, or Monday's plan needs to be triage rather than teaching.
