# 138. Copy List with Random Pointer: model 7-step loop

[LeetCode 138](https://leetcode.com/problems/copy-list-with-random-pointer/) · Day 12, core · Tools allowed: Days 1 to 12 (hash maps, linked lists).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 1000 nodes; values within ±10^4; each `random` points to any node or `None` [Likely].
- Finding each random target's position by walking is O(n^2) = 10^6 and would pass; the point is a clean O(n) copy [Certain].

**Common wrong turn here:** copying `random` pointers directly, which leaves the copy pointing into the original list.

## 2. Contract
- **Input:** the head of a list whose nodes have `val`, `next` and `random`.
- **Output:** the head of a deep copy: new nodes with the same values, whose `next` and `random` point to the corresponding new nodes; no new node may point into the original [Certain].
- **Edge cases the output must handle:**
  - empty list;
  - `random` pointing to the node itself;
  - `random` pointing backwards and forwards;
  - `random` set to `None`.

**Common wrong turn here:** returning a shallow copy that shares nodes with the input.

## 3. Brute force
Create the copies in order; for each original node, find the position of its `random` target by walking from the head, and point the copy at the copy at that position. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** finding the target by value, which is ambiguous when values repeat.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** trying to set `random` in the same pass that creates nodes, before the target copy exists.

## 5. Redundancy
> The brute force walks the list again to locate every random target, though a map from each original node to its copy answers "which copy corresponds to this node" in O(1).

**Common wrong turn here:** "positions are slow to compute" without naming the node-to-copy map.

## 6. Tool and invariant
> A dict from each original node to its new copy, filled in a first pass; in a second pass each copy's `next` and `random` are the map's values for the original's `next` and `random` (with `None` mapping to `None`).

**Common wrong turn here:** keying the map by value instead of by node.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. First pass: `copy[node] = Node(node.val)` for every node.
2. Second pass: `copy[node].next = copy.get(node.next)`; `copy[node].random = copy.get(node.random)`.
3. Return `copy.get(head)`.

The table writes a list as `[value, index of random or None]` pairs, as LeetCode does.

| Input | Expected | What it catches |
|---|---|---|
| `head = [[7, None], [13, 0], [11, 4], [10, 2], [1, 0]]` | `[[7, None], [13, 0], [11, 4], [10, 2], [1, 0]]` | the ordinary case |
| `head = [[1, 1], [2, 1]]` | `[[1, 1], [2, 1]]` | a node pointing to itself |
| `head = [[3, None], [3, 0], [3, None]]` | `[[3, None], [3, 0], [3, None]]` | repeated values |
| `head = []` | `[]` | empty list |
| `head = [[5, 0]]` | `[[5, 0]]` | a single self-loop |

**Common wrong turn here:** checking only values; the checker also verifies that no copied node is an original one.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first example with its random arrows and draw the copy beside it.
- **At step 5:** the real algorithmic difficulty. The question "where is the copy of this node?" comes up for every pointer; a hash map from original to copy answers it.
- **At step 7:** an implementation problem. Two passes, and `copy.get(None)` must give `None`.
