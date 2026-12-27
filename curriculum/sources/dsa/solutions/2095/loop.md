# 2095. Delete the Middle Node of a Linked List: model 7-step loop

[LeetCode 2095](https://leetcode.com/problems/delete-the-middle-node-of-a-linked-list/) · Day 16, mixed (unlabelled practice) · Best tool: fast and slow pointers, taught on Day 12.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 nodes [Likely].
- Two passes (count, then walk) are already O(n); the one-pass version avoids the count [Certain].

**Common wrong turn here:** taking the upper middle for even lengths; the index is ⌊n/2⌋ (0-indexed).

## 2. Contract
- **Input:** the head of a list.
- **Output:** the head after deleting the node at 0-indexed position ⌊n/2⌋; a one-node list becomes empty [Certain].
- **Edge cases the output must handle:**
  - one node (return None);
  - two nodes (delete the second);
  - odd and even lengths.

**Common wrong turn here:** returning the head unchanged for n = 1.

## 3. Brute force
Copy the nodes into an array, drop index ⌊n/2⌋, relink. Time O(n), space O(n) [Certain].

**Common wrong turn here:** creating new nodes for the result.

## 4. Target complexity
O(n) time, O(1) space, one pass [Certain].

**Common wrong turn here:** two passes are fine; but do not stop at the middle node itself, since deleting needs its predecessor.

## 5. Redundancy
> Counting first spends a pass only to locate ⌊n/2⌋, though a fast pointer moving two steps per slow step reaches the end exactly when the slow pointer reaches the node before the middle, if the fast pointer starts two nodes ahead.

**Common wrong turn here:** "two passes is slow" without saying how the pointers must be offset.

## 6. Tool and invariant
> Start `slow = head` and `fast = head.next.next`; while `fast` and `fast.next` exist, advance slow by one and fast by two; then `slow.next` is the middle, so set `slow.next = slow.next.next`.

**Common wrong turn here:** starting both pointers at the head, which lands slow on the middle instead of before it.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If `head.next` is None, return None.
2. `slow, fast = head, head.next.next`; advance while `fast and fast.next`.
3. `slow.next = slow.next.next`; return head.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 3, 4, 7, 1, 2, 6]` | `[1, 3, 4, 1, 2, 6]` | odd length |
| `head = [1, 2, 3, 4]` | `[1, 2, 4]` | even length takes index 2 |
| `head = [2, 1]` | `[2]` | two nodes |
| `head = [1]` | `[]` | one node |
| `head = [5, 6, 7]` | `[5, 7]` | three nodes |

**Common wrong turn here:** no test with one or two nodes.

## If you got stuck
- **At step 3:** a comprehension gap. Write ⌊n/2⌋ for n = 1, 2, 3, 4 and circle those nodes.
- **At step 5:** the real algorithmic difficulty here is small: offset the fast pointer so slow stops one node early.
- **At step 7:** an implementation problem. Handle n = 1 first.
