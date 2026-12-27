# 2487. Remove Nodes From Linked List: model 7-step loop

[LeetCode 2487](https://leetcode.com/problems/remove-nodes-from-linked-list/) · Test 2, cold · Best tool: a monotonic stack, taught on Day 9 (list reversal from Day 12 gives an O(1)-space variant).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 nodes; values between 1 and 10^5 [Likely].
- Checking every node against everything to its right is O(n^2) = 10^10: too slow. O(n) is needed. Recursion would be 10^5 deep, beyond Python's default limit [Certain].

**Common wrong turn here:** a recursive solution that works on small lists and overflows the stack on long ones.

## 2. Contract
- **Input:** the head of a list.
- **Output:** the head of the list after removing every node that has a strictly greater value somewhere to its right [Certain].
- **Edge cases the output must handle:**
  - equal values (not removed, since "greater" is strict);
  - an increasing list (only the last survives);
  - a non-increasing list (nothing removed);
  - one node.

**Common wrong turn here:** comparing only with the immediate next node.

## 3. Brute force
For each node, scan everything to its right for a larger value; keep it if none. Time O(n^2), space O(1) beyond the output [Certain].

**Common wrong turn here:** removing nodes while scanning and losing the link to the rest.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** sorting values, which loses positions.

## 5. Redundancy
> The brute force rescans the whole suffix for every node, though a node survives exactly when it is at least the maximum of everything after it, so the survivors form a non-increasing sequence that a stack can maintain in one pass.

**Common wrong turn here:** "too many comparisons" without the suffix-maximum view.

## 6. Tool and invariant
> Walk the list keeping a stack of survivors so far with non-increasing values; a new node pops every smaller value (each has found a greater node to its right) and is pushed, so at the end the stack holds exactly the survivors in order.

**Common wrong turn here:** popping equal values too, which removes nodes the rule keeps.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `stack = []`; for each node: while the top's value `<` node's value, pop; push the node.
2. Relink: each stacked node points to the next one; the last points to `None`.
3. Return the first stacked node.

| Input | Expected | What it catches |
|---|---|---|
| `head = [5, 2, 13, 3, 8]` | `[13, 8]` | the ordinary case |
| `head = [1, 1, 1, 1]` | `[1, 1, 1, 1]` | equal values stay |
| `head = [1, 2, 3, 4]` | `[4]` | increasing |
| `head = [4, 3, 2, 1]` | `[4, 3, 2, 1]` | nothing removed |
| `head = [7]` | `[7]` | one node |
| `head = [3, 5, 5, 2, 5]` | `[5, 5, 5]` | equal values around a removed node |

**Common wrong turn here:** forgetting to cut the last survivor's `next`.

## If you got stuck
- **At step 3:** a comprehension gap. Read the first example from right to left keeping the largest value seen.
- **At step 5:** the real algorithmic difficulty. A node survives if nothing after it is larger: a right-to-left running maximum, or a left-to-right monotonic stack.
- **At step 7:** an implementation problem. Pop only strictly smaller values, then relink.
