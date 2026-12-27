# Sort LL: model 7-step loop

[Sort List (LeetCode 148, Striver A2Z item)](https://leetcode.com/problems/sort-list/) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists and fast/slow pointers, Day 12); merge sort, Day 13

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 ≤ length ≤ 5·10^4; values within ±10^5 [Likely].
- Merge sort on the list is O(n log n) [Certain].

**Common wrong turn here:** insertion sort, O(n^2).

## 2. Contract
- **Input:** `head`.
- **Output:** the list sorted ascending [Certain].
- **Edge cases the output must handle:**
  - empty list;
  - already sorted;
  - duplicates.

**Common wrong turn here:** sorting values in a copy and returning a different structure without saying so.

## 3. Brute force
Insertion sort on the list. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** restarting the insertion search from the head each time without a dummy.

## 4. Target complexity
O(n log n) time, O(log n) recursion [Certain].

**Common wrong turn here:** quicksort, which is awkward on lists and quadratic in bad cases.

## 5. Redundancy
> Insertion sort scans the sorted prefix for every node, though splitting at the middle (fast/slow pointers) and merging sorted halves sorts with O(n) work per level.

**Common wrong turn here:** not naming split and merge.

## 6. Tool and invariant
> sort(list) = merge(sort(first half), sort(second half)), splitting with slow/fast pointers and cutting the link at the middle.

**Common wrong turn here:** not cutting the first half, which makes the recursion loop forever.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Base case: 0 or 1 node.
2. Split at the middle and cut.
3. Merge the two sorted halves.

| Input | Expected | What it catches |
|---|---|---|
| `head = [4, 2, 1, 3]` | `[1, 2, 3, 4]` | the ordinary case |
| `head = [-1, 5, 3, 4, 0]` | `[-1, 0, 3, 4, 5]` | negatives |
| `head = []` | `[]` | empty |
| `head = [2, 1, 2, 1]` | `[1, 1, 2, 2]` | duplicates |

**Common wrong turn here:** no duplicates test.

## If you got stuck
- **At step 3:** a comprehension gap. Split [4, 2, 1, 3] and merge by hand.
- **At step 5:** the real algorithmic difficulty. How do you find the middle without the length?
- **At step 7:** an implementation problem. Cut the link before recursing.
