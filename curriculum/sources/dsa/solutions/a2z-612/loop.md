# Flattening of LL: model 7-step loop

[Flattening a Linked List (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/flattening-a-linked-list/1) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists and fast/slow pointers, Day 12); merging sorted lists, Day 12

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Structure used here: each node has `data`, `next` (to the next vertical list) and `bottom` (down its own sorted list); `flatten(self, root)` returns one sorted list linked through `bottom` [Unclear].

## 1. Constraints
- Up to about 50 vertical lists of up to 20 nodes [Unclear].
- Merging lists one by one is O(N · k) for N nodes and k lists; a heap gives O(N log k) [Certain].

**Common wrong turn here:** linking the result through next instead of bottom.

## 2. Contract
- **Input:** `root`, the head of the top-level list.
- **Output:** all nodes in one sorted list along bottom pointers, with next pointers cleared [Certain].
- **Edge cases the output must handle:**
  - one vertical list;
  - equal values across lists;
  - lists of length 1.

**Common wrong turn here:** leaving next pointers set.

## 3. Brute force
Collect all values, sort, and build a new bottom-linked list. Time O(N log N), space O(N) [Certain].

**Common wrong turn here:** sorting only the top-level heads.

## 4. Target complexity
O(N log k) [Certain].

**Common wrong turn here:** nothing much faster in general.

## 5. Redundancy
> Sorting all values ignores that each vertical list is already sorted, so merging sorted lists (pairwise from the right, or with a heap of heads) uses that order.

**Common wrong turn here:** not naming the merge of sorted lists.

## 6. Tool and invariant
> Flatten the rest of the top-level list first, then merge it with the current vertical list using the two-pointer merge on bottom pointers.

**Common wrong turn here:** merging through next pointers.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If root is None or root.next is None, return root.
2. rest = flatten(root.next); merge(root, rest) along bottom.
3. Clear next pointers in the result.

| Input | Expected | What it catches |
|---|---|---|
| `lists = [[5, 7, 8, 30], [10, 20], [19, 22, 50], [28, 35, 40, 45]]` | `[5, 7, 8, 10, 19, 20, 22, 28, 30, 35, 40, 45, 50]` | the ordinary case |
| `lists = [[1]]` | `[1]` | one node |
| `lists = [[1, 3], [2, 4]]` | `[1, 2, 3, 4]` | interleaved |
| `lists = [[2, 2], [2]]` | `[2, 2, 2]` | equal values |

**Common wrong turn here:** no equal-values test.

## If you got stuck
- **At step 3:** a comprehension gap. Merge the first two vertical lists by hand.
- **At step 5:** the real algorithmic difficulty. What order does each vertical list already have?
- **At step 7:** an implementation problem. Link the merged result through bottom.
