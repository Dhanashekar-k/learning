# 23. Merge k Sorted Lists: model 7-step loop

[LeetCode 23](https://leetcode.com/problems/merge-k-sorted-lists/) · Day 21, coverage set · Tools allowed: Days 1 to 21 (heaps, Day 18; merging two lists, Day 12).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- k up to 10^4 lists, total nodes N up to 10^4, values within ±10^4; lists may be empty [Likely].
- Merging lists one by one into an accumulator is O(k·N) = 10^8 in the worst case: too slow in Python. O(N log k) is the target [Certain].

**Common wrong turn here:** repeatedly scanning all k heads for the minimum (O(N·k)).

## 2. Contract
- **Input:** a list of k sorted linked lists.
- **Output:** one sorted linked list of all their nodes [Certain].
- **Edge cases the output must handle:**
  - no lists at all;
  - a list containing only empty lists;
  - empty lists mixed in;
  - duplicate values across lists.

**Common wrong turn here:** pushing `None` heads into the heap.

## 3. Brute force
Collect every value, sort, and build a new list. Time O(N log N), space O(N) [Certain].

**Common wrong turn here:** not handling the case where every list is empty.

## 4. Target complexity
O(N log k) [Certain].

**Common wrong turn here:** sequential pairwise merging, which looks like divide and conquer but is O(k·N).

## 5. Redundancy
> The brute force sorts values that are already sorted within each list, though at every step the next output node is the smallest of only k current heads, which a heap of size k returns in O(log k).

**Common wrong turn here:** "sorting is wasteful" without the k-heads observation.

## 6. Tool and invariant
> A min-heap holds the current head of every non-empty list as `(value, index, node)`; pop the smallest, append it to the output, and push its successor; the heap always contains exactly the smallest remaining node of each list.

**Common wrong turn here:** pushing `(value, node)` only, which compares nodes on equal values and raises a `TypeError` in Python.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Push `(head.val, i, head)` for each non-empty list.
2. Pop the minimum; link it after the tail; push its `next` if present.
3. Return `dummy.next`.

| Input | Expected | What it catches |
|---|---|---|
| `lists = [[1, 4, 5], [1, 3, 4], [2, 6]]` | `[1, 1, 2, 3, 4, 4, 5, 6]` | the ordinary case |
| `lists = []` | `[]` | no lists |
| `lists = [[]]` | `[]` | only an empty list |
| `lists = [[2], [1]]` | `[1, 2]` | order across lists |
| `lists = [[-1, 5], [], [-3, 0]]` | `[-3, -1, 0, 5]` | an empty list in the middle |

**Common wrong turn here:** no test with equal values across lists (the first test has them).

## If you got stuck
- **At step 3:** a comprehension gap. Merge the first test by hand, always taking the smallest head.
- **At step 5:** the real algorithmic difficulty here is small: only the k heads compete.
- **At step 7:** an implementation problem. Add a tie-breaker index to the heap entries and skip empty lists.
