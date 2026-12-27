# 1669. Merge In Between Linked Lists: model 7-step loop

[LeetCode 1669](https://leetcode.com/problems/merge-in-between-linked-lists/) · Day 45 (linked-list review) · Tools allowed: Days 1 to 45 (linked-list pointer surgery, Day 12).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 3 ≤ len(list1) ≤ 10^4; 1 ≤ a ≤ b < len(list1) − 1; 1 ≤ len(list2) ≤ 10^4 [Likely].
- One walk over both lists is O(n + m) [Certain].

**Common wrong turn here:** copying values into a Python list and rebuilding the list.

## 2. Contract
- **Input:** `list1`, a, b, `list2`.
- **Output:** list1 with its nodes at indices a..b (0-indexed) removed and list2 spliced in their place; return the head [Certain].
- **Edge cases the output must handle:**
  - a == b (one node removed);
  - list2 of length 1;
  - b = len(list1) − 2 (only the last node follows).

**Common wrong turn here:** stopping at node a instead of node a − 1.

## 3. Brute force
Collect list1 and list2 into arrays, splice the arrays, and build a new list. Time O(n + m), space O(n + m) [Certain].

**Common wrong turn here:** losing the original nodes (allowed here, but not what the problem intends).

## 4. Target complexity
O(n + m) time, O(1) extra space [Certain].

**Common wrong turn here:** walking list1 twice from the head for the two cut points.

## 5. Redundancy
> Rebuilding the list allocates new nodes for everything, though only two links change: node a − 1 must point to list2's head, and list2's tail must point to node b + 1.

**Common wrong turn here:** no real redundancy in time; the gain is O(1) extra space and keeping the original nodes.

## 6. Tool and invariant
> Walk to node a − 1 (`before`) and continue to node b + 1 (`after`); set `before.next = list2` and the tail of list2's `.next = after`.

**Common wrong turn here:** off-by-one when counting to b + 1.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Walk a − 1 steps to `before`; walk b − a + 2 more to `after`.
2. Find list2's tail.
3. Relink and return list1.

| Input | Expected | What it catches |
|---|---|---|
| `list1 = [10, 1, 13, 6, 9, 5], a = 3, b = 4, list2 = [1000000, 1000001, 1000002]` | `[10, 1, 13, 1000000, 1000001, 1000002, 5]` | the ordinary case |
| `list1 = [0, 1, 2, 3, 4, 5, 6], a = 2, b = 5, list2 = [1000000, 1000001, 1000002, 1000003, 1000004]` | `[0, 1, 1000000, 1000001, 1000002, 1000003, 1000004, 6]` | longer removal |
| `list1 = [0, 1, 2], a = 1, b = 1, list2 = [9]` | `[0, 9, 2]` | shortest list1 |
| `list1 = [0, 1, 2, 3], a = 1, b = 2, list2 = [7]` | `[0, 7, 3]` | list2 of length 1 |
| `list1 = [5, 6, 7], a = 1, b = 1, list2 = [8, 9, 10]` | `[5, 8, 9, 10, 7]` | list2 longer than the removed part |

**Common wrong turn here:** no a == b test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the arrows for the first test.
- **At step 5:** the real algorithmic difficulty here is small: exactly two links change.
- **At step 7:** an implementation problem. Count steps carefully to a − 1 and b + 1.
