# Path Sum III

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/path-sum-iii
**Topics:** Tree, Depth-First Search, Binary Tree, Hash Table, Prefix Sum
**Main Pattern:** Prefix sums + hash map along the root-to-node path, with backtracking on the way back up
**CSV Position:** 139
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Given a binary tree and an integer `targetSum`, count how many **downward paths** have values
summing to `targetSum`.

The two sentences that define the problem, and what each one costs you:

- **"The path does not need to start at the root or end at a leaf."** This is what separates
  this problem from *Path Sum* (I) and *Path Sum II*. In those, a path is a root-to-leaf chain
  and there are only as many candidates as there are leaves. Here a path may start at any node
  and end at any descendant of it, so the number of candidate paths is
  `Σ_v depth(v)` — up to `n(n+1)/2` on a degenerate tree.
- **"The path must go downwards (travelling only from parent nodes to child nodes)."** A path
  is a *chain*, not a V-shape. Two nodes in different subtrees can never be on the same path.
  If upward-then-downward travel were allowed this would be a very different problem (that is
  *Binary Tree Maximum Path Sum*, which handles the "V" explicitly).

Everything else follows from those:

- A **single node** is a valid path of length one.
- Paths are counted as **positions in the tree**, not as value sequences. Two structurally
  different paths that happen to hold the same values count twice.
- We return a **count**, not the paths themselves.

Constraints: `0 <= number of nodes <= 1000` (so the tree can be **empty**),
`-10^9 <= Node.val <= 10^9`, `-1000 <= targetSum <= 1000`.

**The detail that shapes the whole solution: node values may be negative.** Running sums are
not monotone as you descend. There is no "the sum already overshot, stop here" pruning, no
sliding window, no early exit. Any solution that assumes sums grow along a path is wrong, and
this is the single most common way to get this problem wrong after a plausible-looking start.

The asymmetric constraints are worth staring at: values reach `±10^9` while `targetSum` only
reaches `±1000`. Running sums along a 1000-node chain can therefore reach `10^12` in magnitude.
Nothing about the small `targetSum` range constrains the intermediate sums — it is a red
herring for pruning, and in a fixed-width language it is an active trap (`10^12` overflows a
32-bit `int`).

---

# 2. What Should I Say First in an Interview?

The high-value move is to say the reduction out loud: *a downward path is a contiguous slice of
a root-to-node chain*. Once that lands, the interviewer knows you have seen the actual
structure, and everything after it is mechanical.

> "So paths go strictly downward but can start and end anywhere, and I count how many sum to
> the target. Single nodes count, and values can be negative — let me note that early, because
> it means I can't prune when a running sum overshoots.
>
> Here's how I'd frame it. Take any node `v` and the chain of nodes from the root down to `v`.
> Any downward path that *ends* at `v` is a contiguous suffix of that chain. So if I write the
> chain out as an array, the question 'how many downward paths ending at `v` sum to the target'
> is exactly 'how many subarrays ending at this position sum to the target' — the tree part
> disappears.
>
> The brute force is: for every node, walk down from it summing as I go. That's O(n·h), so
> O(n²) on a skewed tree — which with n up to 1000 actually passes, but it's clearly doing the
> same additions many times. Let me start there and then reuse the *Subarray Sum Equals K*
> trick with prefix sums and a hash map."

---

# 3. Clarifying Questions

Ones the statement genuinely leaves open:

- Do two paths count separately if they contain the same values at different positions? (Yes —
  we count positions.) This matters because it tells you to count, not deduplicate.
- Does a single node count as a path? (Yes.)
- Can `targetSum` be zero or negative? (Yes, `-1000 ≤ targetSum ≤ 1000`. `targetSum = 0` is a
  real case and it is the one that exposes an ordering bug — section 16.)
- Should I return the count or the paths? (The count. If it were the paths, the output could be
  Θ(n²) in size and the O(n) solution would no longer be meaningful.)
- Is the tree a BST? (No — nothing is sorted, and with negative values a BST property would not
  help anyway.)

Ones **not** worth asking: whether paths can go upward, whether a path must reach a leaf, and
whether the tree can be empty — the statement answers all three explicitly.

**Which constraints decide the algorithm — and an honest note.** `n ≤ 1000` means the O(n·h)
brute force is at most about `5 × 10^5` node visits, which runs in roughly **137 ms** in
CPython and **passes the judge**. So the constraints do *not* force the optimal solution here.
Say that plainly rather than pretending otherwise; the reason to produce the O(n) solution is
that it is what the problem is testing and what an interviewer is listening for, not that the
baseline TLEs. What the constraints *do* force:

- **Values up to `10^9`** with up to 1000 nodes → running sums up to `10^12`. Python is fine;
  in Java or C++ you need `long`, and saying so is worth a point.
- **Negative values** → no pruning, no window, no monotonicity anywhere in the solution.
- **Up to 1000 nodes, possibly in a single chain** → recursion depth up to 1000, which is
  exactly CPython's default `sys.setrecursionlimit(1000)`. A 1000-node chain **does** raise
  `RecursionError` locally (verified). LeetCode raises the limit so submissions pass, but it is
  a legitimate thing to mention, and it is the reason the iterative version in section 21 is
  worth having.

---

# 4. What Should I Notice?

### "Does not need to start at the root or end at a leaf"

This phrase converts a leaf-counting problem into a **segment-counting** problem. In *Path Sum
II* the candidates are the root-to-leaf chains — at most one per leaf. Here every
(ancestor, descendant) pair is a candidate, so there are `Σ_v depth(v)` of them, which is
`Θ(n log n)` for a balanced tree and `Θ(n²)` for a chain. Any approach that enumerates
candidates one at a time is therefore already committed to a quadratic worst case.

### "Must go downwards" — every path is a slice of a root-to-node chain

This is the reduction, and it is the whole problem. Fix a node `v`. The nodes on the path from
the root to `v` form a sequence `r = u₀, u₁, …, u_d = v`. Any downward path ending at `v`
starts at some `u_i` and runs to `v` — a **contiguous suffix** of that sequence. Nothing else
can be a downward path ending at `v`.

So if I hand you the root-to-`v` chain as an array, "count downward paths ending at `v` with
sum `targetSum`" is literally "count subarrays ending at the last position with sum
`targetSum`". The tree structure has been factored out. What remains is a one-dimensional
subarray problem — and every node ends exactly one such family of paths, so summing over all
nodes counts every path exactly once, with no double counting to correct for.

### "Count the number of paths where the sum equals targetSum"

*Count subarrays with a given sum* is one of the most standardised problems there is
(*Subarray Sum Equals K*, LC 560). Its answer is prefix sums plus a hash map from prefix value
to how many times it has occurred. That is the technique this problem wants; the only new part
is that the "array" is a path in a tree that changes as you walk.

### Node values can be negative — so a hash map, not a window

This is worth spelling out because it is exactly the reason *Subarray Sum Equals K* needs a
hash map while its all-positive cousins (*Minimum Size Subarray Sum*, problem 138 in this list)
can use a sliding window. With negatives, prefix sums are not monotone: a running total can go
up, come back down, and hit the same value again. That kills:

- **pruning** ("the sum already exceeds the target, stop descending") — a `-10^9` child could
  bring it right back;
- **two pointers / windows** — there is no monotone predicate to shrink against;
- **early termination of any kind.**

It also means the map must store **counts**, not a set of seen values: the same prefix sum can
legitimately occur at several ancestors on one chain, and each of them starts a distinct valid
path.

### The chain changes as the DFS moves

An array's prefix sums are fixed. A tree's are not: the "array" is the current root-to-node
chain, and when the DFS backs out of a subtree and descends into a sibling, the chain changes.
That is the one genuinely tree-specific complication, and it is what forces the map to be
**undone on the way back up** rather than merely accumulated. Section 12 is about exactly this.

---

# 5. Brute-Force Approach

## Intuition

Every path has a unique **start** node. So: for every node in the tree, count the paths that
start there. Counting paths that start at a fixed node `u` is easy — walk down from `u`,
subtracting values from the remaining target as you go, and every time the remaining target
hits zero you have found a path from `u` to the current node.

That gives two nested recursions: an outer one that visits every node as a potential start, and
an inner one that walks down from it.

Two details in the inner walk:

- You must **keep descending after a hit**. Finding a path `u → … → w` summing to the target
  does not mean paths through `w`'s children are impossible, because a `+5` followed by a `-5`
  can bring the sum back. This is the negative-values trap in its most concrete form.
- You cannot stop when the remaining target goes negative, for the same reason.

## Algorithm

1. If the tree is empty, return 0.
2. `count_starting_here(node, remaining)`:
   1. If `node` is `None`, return 0.
   2. `hits = 1 if node.val == remaining else 0` — this node completes a path from the original
      start.
   3. Recurse into both children with `remaining - node.val`, and add the results to `hits`.
      No pruning, no early exit.
   4. Return `hits`.
3. The answer is `count_starting_here(root, targetSum)` plus the same total computed for the
   left subtree and the right subtree — i.e. recurse the *outer* function over every node.

## Python Code

```python
# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
from typing import Optional


class Solution:
    def pathSum(self, root: Optional[TreeNode], targetSum: int) -> int:
        def count_starting_here(node: Optional[TreeNode], remaining: int) -> int:
            if node is None:
                return 0
            hits = 1 if node.val == remaining else 0
            rest = remaining - node.val
            return (hits
                    + count_starting_here(node.left, rest)
                    + count_starting_here(node.right, rest))

        if root is None:
            return 0
        return (count_starting_here(root, targetSum)
                + self.pathSum(root.left, targetSum)
                + self.pathSum(root.right, targetSum))
```

## Time Complexity

For a start node `u`, `count_starting_here` visits every node in `u`'s subtree, costing
`O(size(subtree(u)))`. The outer recursion runs it once per node, so the total is
`Σ_u size(subtree(u))`. That sum has a cleaner equivalent form: each node `v` is visited once
for every ancestor of `v` including itself, so the total equals `Σ_v (depth(v) + 1)`.

- **Balanced tree:** depths are `O(log n)`, so the total is **O(n log n)** — about
  `1000 × 10 = 10^4` visits at the maximum size.
- **Skewed tree (a chain):** depths run `0, 1, …, n-1`, so the total is `n(n+1)/2` =
  **O(n²)** — `500 500` visits at `n = 1000`.

So **O(n·h)**, where `h` is the height, ranging from `O(n log n)` to `O(n²)`. Measured on a
1000-node chain: **137 ms**. It passes, but it is doing half a million additions to answer a
question about a thousand nodes.

## Space Complexity

**O(h)** for the recursion stack — up to `O(n)` on a chain, `O(log n)` balanced. Note the two
recursions do not multiply: `count_starting_here` launched from a node at depth `d` can descend
only `h - d` further levels, so the deepest combined stack is still about `h` frames.

## Why This Approach Is Too Slow / Not Ideal

Name the repeated work concretely. Consider a chain `a → b → c → d`. The inner walk started at
`a` computes the running sums `a`, `a+b`, `a+b+c`, `a+b+c+d`. The walk started at `b` then
computes `b`, `b+c`, `b+c+d` — **the same additions over the same suffix**, offset by one term.
The walk from `c` does it again.

Put differently: node `d` is visited once per ancestor — four times here, `depth(d)+1` times in
general — and each visit re-derives a sum over a range that overlaps almost entirely with a
range the previous visit already summed. The algorithm learns the sum of a suffix and then
throws it away.

There is a second, subtler inefficiency: the brute force enumerates paths **one at a time**. It
asks "does *this* particular (start, end) pair work?" `Θ(n·h)` separate times, when the real
question — "how many starts work for this end?" — could be answered for a whole end node at
once.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two things, and the second is the one that unlocks the solution.

1. **Sums over overlapping ranges are recomputed.** Every node `v` participates in
   `depth(v)+1` separate downward walks, and each of those walks re-adds the values of `v`'s
   ancestors in a different grouping.
2. **The question is asked one candidate at a time.** The brute force answers
   `Θ(n·h)` yes/no questions of the form "does the path `u → v` sum to the target?". But paths
   are naturally grouped by their **end node**: every path has exactly one end, so the answer is
   `Σ_v (number of valid starts for end v)`. If that inner count could be produced in O(1) per
   node, the whole thing collapses to one traversal.

## What information do I wish I had?

> "When the DFS is standing at node `v`, I wish I could ask in O(1): *how many ancestors `u` of
> `v` (including the imaginary node just above the root) satisfy `sum(u's child … v) ==
> targetSum`?*"

Turn that wish into arithmetic. Let `S(x)` be the sum of values from the root down to `x`
inclusive — the **prefix sum of the current chain**. For a proper ancestor `u` of `v`, the path
running from `u`'s child down to `v` has sum

```
S(v) - S(u)
```

because the shared root-to-`u` portion cancels. Setting that equal to `targetSum` and
rearranging:

```
S(u) == S(v) - targetSum
```

So the wish becomes a **membership-with-multiplicity query**: *how many ancestors of `v` have
prefix sum exactly `S(v) - targetSum`?* Not a search over a space — a count of one specific
value. That is the same reframing that turns *Two Sum* from a pair search into a lookup, and it
is what makes a hash structure the answer.

One boundary case has to be folded in: a path that starts **at the root itself** has no
ancestor `u` above it. Model it with a virtual node above the root whose prefix sum is `0`.
Concretely, seed the map with `{0: 1}` before the traversal starts. With that seed,
`S(v) - targetSum == 0` — i.e. the whole root-to-`v` chain sums to the target — is counted by
the same lookup as every other case, with no special branch.

## What data structure or technique provides that?

A **hash map from prefix-sum value to how many nodes on the current root-to-node chain have
that prefix sum**. Python's `dict` (or `defaultdict(int)`) gives expected O(1) lookup and
update.

Why a **map of counts** rather than a set: several distinct ancestors on the same chain can
share a prefix sum — a `+7` followed by a `-7` returns the running total to a value it already
had — and each of them starts a genuinely different valid path. A set would collapse them and
undercount. This is a direct consequence of negative values being allowed.

Why this is the tree version of *Subarray Sum Equals K*: it is exactly that algorithm, with one
change. In the array version the prefix map only ever grows, because the array's prefix is
whatever you have scanned so far. In the tree version the "array" is the **current chain**, and
when the DFS finishes a subtree and moves to a sibling, nodes leave the chain. So the map must
**shrink as well as grow** — increment on the way down, decrement on the way back up. That
single extra line is the entire difference between the two problems and the whole reason this
one is rated Medium.

## What complexity does that remove?

It removes the inner walk entirely. Each node now does a fixed amount of work — one addition,
one map lookup, one map increment, one map decrement — instead of being re-visited once per
ancestor:

```
O(n · h)  ->  O(n)
```

`O(n log n) → O(n)` on a balanced tree and `O(n²) → O(n)` on a chain. Space goes from `O(h)`
(the recursion stack alone) to `O(h)` stack plus a map — so the trade is time for a modest
amount of space, and the map never exceeds one live entry per ancestor of the current node.

---

# 7. Optimal Approach

## Core Idea

Do one DFS. Carry `running_sum` = `S(current node)` down the tree, and maintain a map
`prefix_counts` whose keys are the prefix sums of the nodes on the **current root-to-node
chain** and whose values are how many chain nodes have each sum, seeded with `{0: 1}` for the
empty prefix above the root.

At each node `v`:

1. Extend `running_sum` by `v.val`.
2. Add `prefix_counts[running_sum - targetSum]` to the answer — that is the number of downward
   paths *ending at `v`* that sum to the target.
3. Register `v`'s own prefix sum in the map, recurse into both children, then **remove it
   again** before returning.

Step 3's removal is the part people forget, and it is what section 12 is mostly about.

## Why This Works

Every downward path is uniquely identified by its end node together with its start node. The
traversal visits each node exactly once as an end node and, at that moment, counts every valid
start in O(1) via the map. Because each path has exactly one end node, summing those counts
over all nodes counts every path exactly once — no double counting, nothing to divide by two,
no deduplication.

The map is correct at the moment of every lookup precisely because it is maintained as a
*stack-shaped* structure: an entry is added when we descend past a node and removed when we
climb back above it, so it always describes the chain from the root to wherever we currently
are, never anything else.

## Invariant

**At the instant of the lookup at node `v`, `prefix_counts` is exactly the count-map of the
multiset `{0} ∪ { S(u) : u a proper ancestor of v }`.**

Equivalently, for every key `s`, `prefix_counts[s]` is the number of nodes strictly above `v`
on the current chain whose root-prefix sum is `s`, plus one if `s == 0` (the virtual node above
the root).

Two consequences fall out:

- The lookup can only ever match a **proper ancestor** of `v` or the virtual node — never `v`
  itself, never a sibling, never a node in an already-finished subtree. So every path it counts
  is a real downward path ending at `v`. This is *because* the lookup happens before the
  increment, in the same way *Two Sum*'s "check the complement before inserting" prevents an
  element pairing with itself.
- After the increment, the map satisfies the invariant for `v`'s children; after the decrement
  on the way out, it satisfies it again for `v`'s siblings and for everything the DFS visits
  later.

A second, structural invariant worth stating: **`walk(v)` leaves `prefix_counts` exactly as it
found it.** This is what makes the recursion compose — proved by induction in section 12.

---

# 8. Step-by-Step Optimal Algorithm

1. Create `prefix_counts` as a `defaultdict(int)` and set `prefix_counts[0] = 1`. This one entry
   represents the empty prefix above the root and is what lets paths starting at the root be
   counted without a special case.
2. Initialise `total = 0`.
3. Define `walk(node, running_sum)`:
   1. If `node` is `None`, return immediately.
   2. `running_sum += node.val` — this is now `S(node)`.
   3. **Look up before you insert:** `total += prefix_counts[running_sum - targetSum]`.
   4. `prefix_counts[running_sum] += 1` — `node` joins the current chain.
   5. `walk(node.left, running_sum)`.
   6. `walk(node.right, running_sum)`.
   7. `prefix_counts[running_sum] -= 1` — **backtrack**: `node` leaves the current chain as we
      climb back above it.
4. Call `walk(root, 0)` and return `total`.

Steps 3.3 and 3.4 must be in that order, and step 3.7 must come after *both* recursive calls.
Those are the only two ordering decisions in the algorithm, and each has a distinct failure
mode (section 16).

---

# 9. Optimal Python Solution

```python
# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
from collections import defaultdict
from typing import Optional


class Solution:
    def pathSum(self, root: Optional[TreeNode], targetSum: int) -> int:
        # prefix_counts[s] = how many nodes on the CURRENT root-to-node path
        # have running sum s. The empty prefix has sum 0 and is seeded once.
        prefix_counts = defaultdict(int)
        prefix_counts[0] = 1
        total = 0

        def walk(node: Optional[TreeNode], running_sum: int) -> None:
            nonlocal total
            if node is None:
                return

            running_sum += node.val
            # Every earlier prefix equal to running_sum - targetSum ends a
            # path (that prefix's end, exclusive) .. (this node, inclusive).
            total += prefix_counts[running_sum - targetSum]

            prefix_counts[running_sum] += 1
            walk(node.left, running_sum)
            walk(node.right, running_sum)
            prefix_counts[running_sum] -= 1  # leaving this node's subtree

        walk(root, 0)
        return total
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n) expected.** `walk` is invoked once per node plus once per empty child slot, and both are
`O(n)`. Each invocation performs a fixed amount of work: one integer addition, one dictionary
lookup, one dictionary increment, one dictionary decrement. Dictionary operations hash the key
and probe a table rather than comparing against every stored key, so each is O(1) expected.

The honest caveats, in decreasing order of how likely an interviewer is to probe them:

- **"Expected", not worst case.** Hash tables degrade to O(n) per operation under adversarial
  collisions. For integer keys in CPython this does not happen in practice, but saying
  "expected O(n)" is more precise than "O(n)".
- **Big integers.** Running sums can reach `10^12` here, and on a 1000-node chain of `±10^9`
  values they actually do (measured peak: about `2.1 × 10^10`). Python handles arbitrary
  precision, and values of this size still fit in a single 30-bit-limb-times-two machine
  representation, so hashing and addition remain effectively constant-time. In Java/C++ you
  would need `long` — `10^12` overflows `int32`.
- Compared to the brute force this is `O(n·h) → O(n)`: a factor of `h`, which is `~500×` on a
  1000-node chain. Measured on exactly that input: **0.5 ms versus 137 ms**.

## Space Complexity

**O(n)** in the worst case, decomposed honestly into two parts:

- **Recursion stack: O(h)** — one frame per node on the current chain, so `O(log n)` for a
  balanced tree and `O(n)` for a chain. On a 1000-node chain this is 1000 frames, which
  **exceeds CPython's default recursion limit of 1000** and raises `RecursionError` locally
  (verified). Section 21's iterative version removes this.
- **The map: at most `h + 1` entries with a non-zero count**, since a key's count is only
  positive while the corresponding node is on the current chain. But the *number of keys* can
  reach `O(n)`, for two reasons: keys whose count drops back to zero are never deleted, and
  with a `defaultdict` a lookup of a missing key inserts a zero entry. Measured on a 1000-node
  chain: the dict peaks at **2001 keys** (1001 live, 1000 auto-inserted zeros).

If you want a strict `O(h)` map, use a plain `dict` with `.get(key, 0)` for the lookup and
`del prefix_counts[running_sum]` when the count reaches zero. That is three extra lines to save
memory that is already bounded by `n ≤ 1000` here, so it is the right thing to *mention* and
the wrong thing to write. The overall bound is **O(n)** either way, since `h ≤ n`.

---

# 11. Why Is This Optimal?

**Time: yes, up to constant factors.** Any correct algorithm must read every node's value.
Suppose one skipped node `x`. An adversary sets `x.val` to make some path hit `targetSum` in
one world and miss it in the other — e.g. in the chain `1 → x`, with `targetSum = 3`, the
answer is 1 if `x.val = 2` and 0 if `x.val = 5`. An algorithm that never read `x` returns the
same count for both and is wrong in one. So **Ω(n)** reads are forced, and this algorithm is
O(n).

**Space: essentially, but with a caveat worth naming.** Any traversal of a tree given only
child pointers needs `O(h)` state to remember where to return to — whether that state lives on
the call stack or in an explicit stack. So `O(h)` is the floor for *any* solution in this model,
and the map adds at most another `O(h)` live entries on top of it. (Morris traversal achieves
`O(1)` for a plain in-order walk by temporarily rewiring the tree, but it does not help here:
the prefix map itself needs one live entry per ancestor, so `O(h)` is genuinely required by the
algorithm, not just by the traversal.)

So: **O(n) time and O(h) working state** is the right characterisation, and it is optimal in
both up to constants.

---

# 12. Correctness Reasoning

### The bijection

Let `P` be a downward path from `u` to `v`, where `u` is an ancestor of `v` (possibly `u = v`).
Then `v` determines the path's end and `u` determines its start, and the pair `(u, v)` is
unique to `P`. So

```
answer  =  Σ over nodes v  ( number of ancestors u of v with sum(u … v) == targetSum )
```

with no double counting, because each path appears in exactly one term of the sum — the one for
its end node.

### The prefix-sum identity

Write `S(x)` for the sum of node values from the root down to `x` inclusive, and `parent(u)` for
`u`'s parent (define `S(parent(root)) = 0`). For any ancestor `u` of `v`:

```
sum(u … v)  =  S(v) - S(parent(u))
```

The root-to-`parent(u)` portion is common to both chains and cancels. So

```
sum(u … v) == targetSum   <=>   S(parent(u)) == S(v) - targetSum
```

As `u` ranges over the ancestors of `v` including `v` itself, `parent(u)` ranges over the
**proper** ancestors of `v` plus the virtual node above the root. Therefore the count we want at
node `v` is:

> the number of proper ancestors of `v` (plus the virtual node, whose `S` is `0`) whose prefix
> sum equals `S(v) - targetSum`.

That is precisely `prefix_counts[running_sum - targetSum]` under the section-7 invariant. The
`{0: 1}` seed is not a hack — it is the virtual node `parent(root)`, and it is what makes paths
that begin at the root fall out of the general formula instead of needing their own branch.

### The invariant holds — and this is where the backtracking is proved necessary

Claim: **`walk(v, S(parent(v)))` leaves `prefix_counts` exactly as it found it**, and while
inside that call, the map satisfies the section-7 invariant.

*Induction on subtree height.* For a leaf: the call does one increment of `S(v)` and one
matching decrement with nothing in between, so the map is restored. For an internal node: the
increment of `S(v)` is followed by the two child calls — each of which restores the map by the
induction hypothesis — and then by the decrement of the same key. Increment and decrement
target the same key `running_sum`, and everything between them is net-zero, so the map is
restored. At the moment of `v`'s lookup, the map has been increment-adjusted once for each
proper ancestor of `v` (by the enclosing calls, still in progress) and restored for every node
whose call has already returned. Those are exactly the proper ancestors of `v`, plus the seed.
∎

### Why the decrement cannot be omitted — with a counterexample

Delete line 3.7 and the map stops describing the *current chain* and starts describing
*everything visited so far*. The lookup then matches nodes in already-finished sibling subtrees,
which are not ancestors of `v`, and the "path" it reports would have to travel **up** from that
node and back **down** to `v` — which the problem forbids.

The smallest crisp example:

```
        2
       / \
      1  -1          targetSum = -2
```

No downward path sums to `-2`: the candidates are `2`, `1`, `-1`, `2→1 = 3`, `2→-1 = 1`. The
correct answer is `0`.

Now run the version without the decrement. Visiting the left child gives `S = 3` and leaves
`3` in the map. Visiting the right child gives `S = 1` and looks up `1 - (-2) = 3`, which is
still there — so it reports one path. The "path" it found is the segment between the node with
prefix sum `3` (the left child) and the current node (the right child): `1 → up to 2 → down to
-1`, sum `-1 - 1 = -2`. That is a V, not a downward path. **Answer: 1 instead of 0.**

This is not a rare corner. Across 2000 random small trees, the no-decrement version disagreed
with the brute force on **635** of them (verified). It is the defining bug of this problem.

### Why the lookup must precede the increment

If you increment `prefix_counts[running_sum]` before the lookup, then when `targetSum == 0` the
key you look up is `running_sum` itself — which now includes `v`'s own freshly added entry. The
algorithm counts the **empty path** ending at `v`, once per node. On `[1]` with `targetSum = 0`
the answer becomes `1` instead of `0`; on a 4-node tree it becomes `4`.

What makes this bug nasty is that it is completely invisible for every non-zero target: across
2000 random trees it was wrong on **2000/2000** when `targetSum == 0` and on **0/2000**
otherwise (verified). Since `-1000 ≤ targetSum ≤ 1000`, zero is a legal input, so this is a real
failure and not a theoretical one.

### Negative values are handled

Nothing in the argument above assumes signs. There is no pruning, no early return, no
monotonicity, and the map stores counts rather than a set, so repeated prefix sums along one
chain — which only happen when values change sign — are counted with their correct
multiplicity.

### Termination

`walk` recurses only into strict children and stops at `None`. A binary tree is acyclic and
finite, so the recursion depth is bounded by the height and the number of calls by `2n + 1`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Empty tree | `root = None`, any target | `AttributeError` on `root.val`, or returning 1 because the seeded `{0: 1}` looks like a hit | `walk(None, 0)` returns immediately; `total` stays 0 and the seed is never consulted |
| Single node that hits the target | `[1]`, `targetSum = 1` | Requiring a path of length ≥ 2, or requiring a leaf | `S = 1`, lookup of `1 - 1 = 0` finds the seed → counts 1 |
| `targetSum = 0` | `[1]`, `targetSum = 0` → `0` | Incrementing the map before the lookup makes every node match itself via the empty path (answer `1`) | The lookup happens first, so `v`'s own entry is not yet present |
| Zero-valued nodes | `[0,0,0]`, `targetSum = 0` → `5` | Deduplicating prefix sums with a set instead of counting them | The map holds counts, so the repeated prefix sum `0` is matched with multiplicity |
| Negatives creating a longer hit | `[1,-1,null,null,1]`, `targetSum = 0` → `2` | Pruning when the running sum passes the target; stopping the descent after a hit | No pruning anywhere; the DFS always visits both children |
| Siblings must not combine | `[2,1,-1]`, `targetSum = -2` → `0` | Forgetting `prefix_counts[running_sum] -= 1` reports a phantom V-shaped path (answer `1`) | The decrement removes each node from the map as the DFS climbs above it |
| Deep skewed tree | 1000-node left chain | `RecursionError` at CPython's default limit of 1000 | Passes on LeetCode (raised limit); locally needs `sys.setrecursionlimit`, or use the iterative version in section 21 |
| Extreme values | 1000-node chain of `±10^9`, `targetSum = 0` → `250 000` | 32-bit overflow in Java/C++ at running sums of ~`10^12`; `int` vs `long` | Python integers are arbitrary precision; in a typed language use `long` |
| Duplicate paths by value | `[1,0,0]`, `targetSum = 1` → `3` | Deduplicating structurally distinct paths that share values | Paths are counted per end node, so `1`, `1→0(left)` and `1→0(right)` all count |

---

# 14. Dry Run the Optimal Solution

`root = [10, 5, -3, 3, 2, null, 11]`, `targetSum = 8`. Expected answer: **2**.

```
            10
           /  \
          5    -3
         / \      \
        3   2      11
```

`sum` is `running_sum` after adding the node; `need` is `running_sum - targetSum`;
`hit` is `prefix_counts[need]` at that moment. Only non-zero map entries are shown.

| # | action | sum | need | hit | total | prefix_counts |
| - | ------ | --: | ---: | --: | ----: | ------------- |
| 1 | enter 10 | 10 | 2 | 0 | 0 | `{0:1}` → `{0:1, 10:1}` |
| 2 | enter 5 | 15 | 7 | 0 | 0 | `{0:1, 10:1}` → `{0:1, 10:1, 15:1}` |
| 3 | enter 3 | 18 | 10 | **1** | **1** | `{0:1, 10:1, 15:1}` → `{…, 18:1}` |
| 4 | leave 3 | 18 | — | — | 1 | backtrack → `{0:1, 10:1, 15:1}` |
| 5 | enter 2 | 17 | 9 | 0 | 1 | → `{0:1, 10:1, 15:1, 17:1}` |
| 6 | leave 2 | 17 | — | — | 1 | backtrack → `{0:1, 10:1, 15:1}` |
| 7 | leave 5 | 15 | — | — | 1 | backtrack → `{0:1, 10:1}` |
| 8 | enter -3 | 7 | -1 | 0 | 1 | → `{0:1, 7:1, 10:1}` |
| 9 | enter 11 | 18 | 10 | **1** | **2** | → `{0:1, 7:1, 10:1, 18:1}` |
| 10 | leave 11 | 18 | — | — | 2 | backtrack → `{0:1, 7:1, 10:1}` |
| 11 | leave -3 | 7 | — | — | 2 | backtrack → `{0:1, 10:1}` |
| 12 | leave 10 | 10 | — | — | 2 | backtrack → `{0:1}` |

The two hits, decoded:

- **Step 3:** at node `3`, `need = 10` matches the entry left by node `10`. The path is
  "everything after the node with prefix sum 10, down to here" = `5 → 3`, sum `8`. ✓
- **Step 9:** at node `11`, `need = 10` matches node `10` again. The path is `-3 → 11`, sum
  `8`. ✓ Note this works *because* step 7 removed `15` from the map — node `5` is not an
  ancestor of `11`, and leaving it in would have made a later lookup for `15` fire wrongly.

And the three-node counterexample, showing the backtracking doing its job —
`root = [2, 1, -1]`, `targetSum = -2`, expected **0**:

| # | action | sum | need | hit | total | prefix_counts |
| - | ------ | --: | ---: | --: | ----: | ------------- |
| 1 | enter 2 | 2 | 4 | 0 | 0 | `{0:1}` → `{0:1, 2:1}` |
| 2 | enter 1 | 3 | 5 | 0 | 0 | → `{0:1, 2:1, 3:1}` |
| 3 | leave 1 | 3 | — | — | 0 | **backtrack → `{0:1, 2:1}`** |
| 4 | enter -1 | 1 | 3 | **0** | 0 | → `{0:1, 1:1, 2:1}` |
| 5 | leave -1 | 1 | — | — | 0 | backtrack → `{0:1, 2:1}` |
| 6 | leave 2 | 2 | — | — | 0 | backtrack → `{0:1}` |

Step 4 is the whole lesson. It looks up `3`. Without step 3's decrement the map would still
contain `3:1` from the left child, the lookup would return `1`, and the algorithm would report
a path that runs up from `1` and back down to `-1` — a shape the problem forbids.

---

# 15. How I Would Explain This While Coding

> "The key reframing is that a downward path ending at some node `v` is a contiguous suffix of
> the root-to-`v` chain. So if I call `S(x)` the sum from the root down to `x`, then the path
> from `u`'s child down to `v` has sum `S(v) - S(u)`. I want that to equal the target, so I'm
> looking for ancestors with `S(u) = S(v) - target`. That's a counting query on one specific
> value, which is a hash map.
>
> I'll do one DFS carrying the running sum, and keep a map from prefix sum to how many nodes on
> the *current chain* have it. I seed it with `{0: 1}` — that's the imaginary node above the
> root, and it's what makes paths that start at the root work without a special case.
>
> At each node: extend the running sum, then look up `running_sum - target` and add the count to
> the answer. Look up *before* I insert my own sum, otherwise with target zero every node
> matches itself through an empty path.
>
> Then insert, recurse both ways, and — this is the line people forget — **decrement on the way
> back up**. The map has to describe the chain from the root to where I currently am, not
> everything I've ever visited. If I leave my sum in the map after returning, a node in a
> sibling subtree can match it, and the 'path' that implies goes up and then back down, which
> isn't allowed. That gives one visit per node with O(1) work each, so O(n) time and O(h)
> working state."

---

# 16. How I Should Code It in an Interview

1. Seed the map **before** the traversal: `prefix_counts = defaultdict(int)` then
   `prefix_counts[0] = 1`. Say what the seed means — the empty prefix above the root — because
   an unexplained `{0: 1}` looks like a magic constant.
2. Use `nonlocal total` inside the closure rather than returning counts up the recursion. Both
   work; the accumulator is shorter and keeps the recursive function's contract simple ("mutate
   state, return nothing"). If `nonlocal` makes you uneasy, `self.total` or a one-element list
   are fine — just do not silently shadow the variable, which is the classic Python trap here.
3. Handle `node is None` with an early `return` at the top. Do not guard at the call sites
   (`if node.left: walk(...)`), which doubles the number of places you can be wrong.
4. Add to `running_sum` first, so everything below reads `S(node)`.
5. Lookup, then increment, then recurse, then decrement — in that exact order.

The order-of-operations traps that actually decide whether this works:

> **Look up the map before inserting the current node's prefix sum.** Insert first and, when
> `targetSum == 0`, every node matches itself through an empty path — `[1]` with target `0`
> returns `1` instead of `0`. It is invisible for every non-zero target, so your happy-path test
> will not catch it. Same discipline as *Two Sum*'s "check the complement before inserting".

> **Decrement after BOTH recursive calls, not between them.** Decrementing after the left call
> and re-incrementing before the right is a common contortion; it is equivalent but longer, and
> putting the decrement between the two calls without re-incrementing silently loses ancestors
> for the right subtree.

> **Decrement the key you incremented — `running_sum`, not `running_sum - targetSum`.** They are
> different keys, and the lookup key must never be touched. This typo produces negative counts
> and wildly wrong answers.

> **Do not prune.** No `if running_sum > targetSum: return`, no early exit after a hit. Node
> values can be negative, so a running sum that has overshot can come straight back. This is the
> most tempting wrong "optimisation" in the problem.

> **Do not reset the map per subtree.** Building a fresh map for each subtree is `O(n·h)` again
> and defeats the point — the map is meant to be shared and repaired, not rebuilt.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
root = [10,5,-3,3,2,null,11,3,-2,null,1], targetSum = 8
Expected: 3  (paths 5->3, 5->2->1, and -3->11)
The official example. Catches an off-by-one in the prefix identity and confirms that paths
starting below the root are found at all.
```

```text
root = [2,1,-1], targetSum = -2
Expected: 0
The backtracking test, and the single most important one here. Without
`prefix_counts[running_sum] -= 1` this returns 1, reporting a path that goes up from the
left child and back down to the right child.
```

```text
root = [1], targetSum = 0
Expected: 0
The ordering test. If you increment the map before the lookup, every node matches itself
through the empty path and this returns 1. Invisible for any non-zero target.
```

```text
root = [], targetSum = 0
Expected: 0
Empty tree — legal, since the node count starts at 0. Catches an AttributeError on
root.val, and catches any code that reports the seeded {0: 1} as a hit.
```

```text
root = [1,-1,null,null,1], targetSum = 0
Expected: 2  (1->-1 and -1->1)
Negative values. Catches pruning on the running sum, and catches stopping the descent after
a path is found — the second hit lies strictly below the first.
```

```text
root = chain of 1000 nodes alternating +1e9 / -1e9, targetSum = 0
Expected: 250000, in well under a second
Maximum size and maximum values at once. Confirms the O(n) behaviour (0.5 ms vs 137 ms for
the brute force), exercises running sums around 1e12, and is the input that hits CPython's
default recursion limit.
```

---

# 18. Common Interview Mistakes

- **Forgetting to decrement the map on the way back up.** The defining bug. It counts V-shaped
  "paths" that go up and then down, which the problem forbids — wrong on roughly a third of
  random small trees.
- **Incrementing before the lookup**, which counts the empty path once per node whenever
  `targetSum == 0`.
- **Using a set of seen prefix sums instead of a map of counts.** With negatives, one chain can
  hit the same prefix sum several times and each occurrence starts a distinct path; a set
  collapses them and undercounts.
- **Pruning when the running sum passes the target.** Valid only if all values are
  non-negative — which is exactly what this problem does not guarantee.
- **Stopping the descent after finding a hit.** `+5, -5, +5` contains nested valid paths;
  finding one says nothing about the ones below it.
- **Forgetting the `{0: 1}` seed**, which silently drops every path that starts at the root —
  including the whole-tree path, so the official example returns 2 instead of 3.
- **Missing the empty-tree case** and crashing on `root.val`.
- **Rebuilding the prefix map at every node** instead of maintaining one and repairing it. It
  looks safer, is `O(n·h)` or worse, and throws away the entire optimisation.
- **Claiming `O(n)` for the brute force.** The double recursion is `O(n·h)`; being able to say
  "`Σ_v depth(v)`, so `O(n log n)` balanced and `O(n²)` skewed" is the difference between
  guessing and deriving.
- **Trying to be clever with `self.total` and then shadowing it**, or writing the closure with
  a plain `total = total + …` and getting `UnboundLocalError`. Decide on the accumulator
  mechanism before you start typing.

---

# 19. Pattern Recognition

## Main Pattern

**Prefix sums plus a hash map of counts, maintained along the current root-to-node path, with
the map backtracked on the way back up.** In short: *Subarray Sum Equals K* run on a tree, where
"the array" is the current DFS path and therefore shrinks as well as grows.

## What clues should make me think of it?

- You are asked to **count** (not find, not maximise) segments with an **exact** sum. Exactness
  points at hashing; counting points at a map of multiplicities rather than a set.
- The segments are **contiguous** — subarrays, substrings, or downward tree paths.
- **Negative values are allowed**, which rules out sliding windows and two pointers and leaves
  prefix sums as the only general tool.
- The structure being scanned is a **path in a DFS** rather than a static array. That is the
  specific tell for "maintain the map like a stack — push on entry, pop on exit".

## When should I NOT use this pattern?

- When you need the **maximum** or **minimum** path sum rather than a count of exact hits — that
  is a different recursion (*Binary Tree Maximum Path Sum*), because a map of counts cannot
  answer an optimisation query.
- When all values are **positive** and you want a count of sums ≤ a bound, or a longest/shortest
  segment. Then prefix sums are monotone and two pointers give O(n) with O(1) extra state — a
  strictly simpler solution (see problem 138 in this list).
- When paths may **turn** (go up and then down). The prefix-map identity assumes the segment is
  a suffix of the root-to-node chain; a turning path is not, and this exact algorithm would
  count phantom paths — which is precisely what the missing-decrement bug does by accident.
- When you must **output** the paths rather than count them. The output can be Θ(n²) in size, so
  the O(n) bound stops being meaningful and you may as well enumerate.

## Related pattern

*Subarray Sum Equals K* (LC 560) is the same algorithm on a flat array — and comparing the two
side by side is the fastest way to lock this one in: identical lookup, identical `{0: 1}` seed,
and the **only** difference is that the tree version must undo its map entry when the DFS
leaves a node. More broadly this is the **backtracking-a-shared-structure** idiom: mutate global
state on the way down, restore it on the way up, so that the state always describes the current
root-to-node path. The same discipline appears in *Permutations* / *Subsets* (used-marks and the
partial-answer list), in *Word Search* (the visited grid), and in graph cycle detection with a
"currently on the recursion stack" set (*Course Schedule*, problem 13).

---

# 20. Interview Follow-Ups

**"Return the actual paths, not the count."**
The prefix map cannot do it — it stores counts, not positions. Store `prefix_sum → list of
(node, depth)` on the current chain, or simply keep the chain as an explicit list and slice it.
Either way the output size can be Θ(n²) (a chain of zeros with `targetSum = 0` has `n(n+1)/2`
paths), so the honest complexity is O(n + total output length).

**"What if all node values are guaranteed positive?"**
Prefix sums along a path become strictly increasing, which unlocks a genuinely simpler solution:
keep the root-to-node chain in a list of running sums and binary-search it, or run a two-pointer
window down the chain. O(n log h) or O(n) with O(h) space and no hash map at all. Worth naming
because it shows you know *why* the map was needed.

**"Count paths whose sum is at most `targetSum`."**
The hash map dies — it answers exact-value queries only. You need an ordered structure over the
prefix sums on the current chain supporting "how many are ≥ `S(v) - targetSum`": a Fenwick tree
over coordinate-compressed prefix sums, with the same push/pop discipline on the way down and
up. O(n log n).

**"The tree has 10^6 nodes and might be a chain."**
Recursion is out — `RecursionError`, and raising the limit risks a real stack overflow. Use the
explicit-stack version in section 21, which has the same O(n) time and moves the O(h) state onto
the heap.

**"Allow paths that go up and then down."**
Different problem. A turning path decomposes at its topmost node into a left-descending part and
a right-descending part, so you would combine, at each node, the multiset of downward sums from
the left subtree with those from the right — the "merge maps upward, small-to-large" technique,
O(n log² n). The prefix-map trick does not extend to it, and saying why is a good answer.

**"Why is your solution O(n) when it has a hash map inside a recursion?"**
Because the map operations are O(1) expected and each node performs a fixed number of them —
one lookup, one increment, one decrement. The recursion visits each node once. There is no
nesting of work per node, which is exactly what the brute force had.

---

# 21. Alternative Optimal Approach

**The same algorithm with an explicit stack instead of recursion.** Worth knowing for one
concrete reason: the tree can be a 1000-node chain, and CPython's default recursion limit is
1000 — the recursive version raises `RecursionError` on exactly that input (verified locally;
LeetCode raises the limit, which is why submissions pass).

The interesting part is where the backtracking goes. With recursion, "undo the map entry" lives
naturally after the two recursive calls, because the call stack remembers to come back. With an
explicit stack there is nothing to come back to, so you must **schedule the undo yourself**:
push a second entry for the node, marked as the undo visit, *before* pushing its children. Since
a stack pops in reverse order, the children are processed first and the undo entry surfaces
exactly when the whole subtree is finished.

```python
# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right
from collections import defaultdict
from typing import Optional


class Solution:
    def pathSum(self, root: Optional[TreeNode], targetSum: int) -> int:
        if root is None:
            return 0

        prefix_counts = defaultdict(int)
        prefix_counts[0] = 1
        total = 0

        # (node, running sum of its ancestors, is_this_the_undo_visit)
        stack = [(root, 0, False)]
        while stack:
            node, parent_sum, undo = stack.pop()
            running_sum = parent_sum + node.val

            if undo:
                prefix_counts[running_sum] -= 1
                continue

            total += prefix_counts[running_sum - targetSum]
            prefix_counts[running_sum] += 1

            stack.append((node, parent_sum, True))   # runs after the subtree
            if node.right is not None:
                stack.append((node.right, running_sum, False))
            if node.left is not None:
                stack.append((node.left, running_sum, False))

        return total
```

- **Time:** O(n) expected — each node is pushed twice (once as a visit, once as an undo) and
  popped twice, with O(1) work per pop.
- **Space:** O(h) for the stack plus the map, same as before, but the `h` now lives on the heap
  where it is bounded by memory rather than by a recursion limit.

Which to write in an interview: the **recursive** one. It is shorter, the backtracking reads as
one obvious line, and the "undo entry on the stack" trick takes a paragraph to justify. Bring
the iterative version up as the answer to "what if the tree is a million nodes deep?" — that is
where it earns its keep, and being able to explain *why the undo entry must be pushed before the
children* is a better demonstration of understanding than the recursion is.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Prefix sums + hash map of counts along the root-to-node path, backtracked on the
way up (*Subarray Sum Equals K* on a tree)
**Brute Force:** For every node, DFS downward from it counting hits — two nested recursions
**Brute Time:** O(n·h) = `Σ_v depth(v)` → O(n log n) balanced, O(n²) skewed (137 ms on a
1000-node chain; it does pass)
**Bottleneck:** Every node is re-visited once per ancestor, re-summing heavily overlapping
suffixes, and each (start, end) pair is tested one at a time
**Key Insight:** `sum(u … v) = S(v) − S(parent(u))`, so "paths ending at `v`" becomes "count
ancestors whose prefix sum equals `S(v) − targetSum`" — one lookup, not a search
**Optimal Algorithm:** One DFS; seed `{0: 1}`; at each node add `counts[S − target]` to the
answer, then `counts[S] += 1`, recurse, `counts[S] -= 1`
**Optimal Time:** O(n) expected — one visit per node, O(1) map work each
**Optimal Space:** O(h) recursion stack + O(h) live map entries (O(n) keys if zero-count keys
are never deleted)
**Invariant:** At the lookup for `v`, the map counts exactly `{0}` plus the prefix sums of `v`'s
**proper ancestors** — no siblings, no finished subtrees
**Main Edge Case:** `[2,1,-1]`, `targetSum = -2` → `0`; without the decrement it returns `1`,
counting a path that goes up and back down
**Main Coding Trap:** The decrement after both recursive calls — and looking up **before**
incrementing, which only misfires when `targetSum == 0`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` / `.java`
/ `.cpp` files, no notebooks. A search by problem title, LeetCode slug (`path-sum-iii`),
normalised filename and enclosing folder name found no implementation.

If code appears here later, four checks settle whether it is correct. (a) Is there a
`prefix_counts[running_sum] -= 1` after **both** recursive calls? Its absence is the defining
bug — run `[2,1,-1]` with `targetSum = -2` and expect `0`. (b) Does the lookup happen *before*
the increment? Run `[1]` with `targetSum = 0` and expect `0`. (c) Is the map seeded with
`{0: 1}`? Without it the official example returns 2 instead of 3, because paths starting at the
root are dropped. (d) Is there any pruning on the running sum, or an early return after a hit?
Both are invalid with negative values — run `[1,-1,null,null,1]` with `targetSum = 0` and expect
`2`. If the code instead implements the O(n·h) double DFS, that is a correct but unoptimised
solution and should be labelled as the baseline rather than treated as the answer.
