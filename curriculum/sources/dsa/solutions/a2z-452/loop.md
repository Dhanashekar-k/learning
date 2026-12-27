# Find Pairs with Given Sum in Doubly Linked List: model 7-step loop

[Find pairs with given sum in doubly linked list (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/find-pairs-with-given-sum-in-doubly-linked-list/1) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists and fast/slow pointers, Day 12); two pointers, Day 4

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: the list is sorted with distinct values; return all pairs [a, b] with a < b and a + b = target, ordered by a; signature `findPairsWithGivenSum(self, target, head)`. Nodes are `Node(data, next, prev)` [Unclear].

## 1. Constraints
- 1 ≤ length ≤ 10^5; sorted, distinct values [Unclear].
- Two pointers from both ends, O(n) [Certain].

**Common wrong turn here:** nested loops, O(n^2).

## 2. Contract
- **Input:** target and the sorted `head`.
- **Output:** the list of pairs in increasing order of their first element [Certain].
- **Edge cases the output must handle:**
  - no pairs;
  - pairs using both ends;
  - one node.

**Common wrong turn here:** returning each pair twice.

## 3. Brute force
Every pair of nodes. Time O(n^2), space O(1) besides the output [Certain].

**Common wrong turn here:** pairing a node with itself.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** a hash set (O(n) time but O(n) space).

## 5. Redundancy
> Checking every pair ignores sortedness: with one pointer at each end, a sum that is too small can only be fixed by moving the left pointer right, and a sum too large by moving the right pointer left.

**Common wrong turn here:** not naming the two-ended scan.

## 6. Tool and invariant
> All pairs using a node left of `left` or right of `right` are already reported or impossible; compare left.data + right.data with target and move one or both pointers.

**Common wrong turn here:** stopping when the pointers cross without checking that left is before right.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. left = head; right = the tail.
2. While left is before right: record and move both on a hit; else move the side that fixes the sum.
3. Return the pairs.

| Input | Expected | What it catches |
|---|---|---|
| `target = 7, head = [1, 2, 4, 5, 6, 8, 9]` | `[[1, 6], [2, 5]]` | the ordinary case |
| `target = 6, head = [1, 5, 6]` | `[[1, 5]]` | one pair |
| `target = 20, head = [1, 2]` | `[]` | no pairs |
| `target = 3, head = [3]` | `[]` | one node |

**Common wrong turn here:** no 'no pairs' test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the pairs in the first test with two fingers.
- **At step 5:** the real algorithmic difficulty. Why can only one pointer fix a too-small sum?
- **At step 7:** an implementation problem. Stop when the pointers meet.
