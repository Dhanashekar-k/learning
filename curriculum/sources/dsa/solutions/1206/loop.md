# 1206. Design Skiplist: model 7-step loop

[LeetCode 1206](https://leetcode.com/problems/design-skiplist/) · Day 45, optional · Tools allowed: Days 1 to 45 (design: composing structures, Day 45)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Values 0 to 2 · 10^4, up to 5 · 10^4 calls, duplicates allowed [Likely].
- Expected O(log n) per operation with random levels [Certain].

**Common wrong turn here:** using a sorted list and calling it a skiplist (the question asks for the structure).

## 2. Contract
- **Input:** Skiplist(); search(target), add(num), erase(num).
- **Output:** search: whether the value is present; erase: removes one copy and returns whether one existed [Certain].
- **Edge cases the output must handle:**
  - duplicates;
  - erase of a missing value;
  - search on empty.

**Common wrong turn here:** erasing all copies.

## 3. Brute force
A Counter of values. Time O(1) per call, space O(n) [Certain].

**Common wrong turn here:** erasing when the count is already 0.

## 4. Target complexity
Expected O(log n) per call [Certain].

**Common wrong turn here:** O(log n) worst case with a balanced tree (not asked).

## 5. Redundancy
> A plain sorted linked list needs a linear walk to find a value, though express lanes (each node promoted with probability 1/2) let a search drop down levels and skip most nodes.

**Common wrong turn here:** not naming the express lanes.

## 6. Tool and invariant
> Each level is a sorted linked list and every node on level i is also on all levels below; update[i] is the last node before the target on level i.

**Common wrong turn here:** unlinking the node on levels where update[i].next is a different equal-valued node.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Head node with MAX levels.
2. Search records update[] per level; add links a node of random height after update[i].
3. erase unlinks the first node with that value on each of its levels.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["Skiplist", "add", "add", "add", "search", "add", "search", "erase", "erase", "search"], args = [[], [1], [2], [3], [0], [4], [1], [0], [1], [1]]` | `[None, None, None, None, False, None, True, False, True, False]` | the ordinary case |
| `ops = ["Skiplist", "search"], args = [[], [5]]` | `[None, False]` | empty |
| `ops = ["Skiplist", "add", "add", "erase", "search", "erase", "search"], args = [[], [7], [7], [7], [7], [7], [7]]` | `[None, None, None, True, True, True, False]` | duplicates |
| `ops = ["Skiplist", "erase"], args = [[], [3]]` | `[None, False]` | erase missing |

**Common wrong turn here:** no duplicates test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw a skiplist of 1..4 with random heights.
- **At step 5:** the real algorithmic difficulty. How does a search use the upper levels?
- **At step 7:** an implementation problem. Record update[] on the way down.
