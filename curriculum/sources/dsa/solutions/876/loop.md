# 876. Middle of the Linked List: model 7-step loop

[LeetCode 876](https://leetcode.com/problems/middle-of-the-linked-list/) · Day 12, core · Tools allowed: Days 1 to 12 (fast and slow pointers).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Between 1 and 100 nodes; values between 1 and 100 [Likely].
- Size is tiny; the exercise is finding the middle in one pass without counting first [Certain].

**Common wrong turn here:** returning the first middle for even lengths; the problem wants the second.

## 2. Contract
- **Input:** the head of a non-empty list.
- **Output:** the middle node (for even length, the second of the two middle nodes); the returned list runs from it to the end [Certain].
- **Edge cases the output must handle:**
  - one node;
  - two nodes (return the second);
  - odd length;
  - even length.

**Common wrong turn here:** returning the middle value instead of the node.

## 3. Brute force
Count the nodes, then walk `n // 2` steps. Time O(n), two passes; space O(1) [Certain].

**Common wrong turn here:** walking `(n − 1) // 2` steps, which gives the first middle.

## 4. Target complexity
O(n) time, one pass, O(1) space [Certain].

**Common wrong turn here:** storing nodes in a list to index the middle; it works but costs O(n) space.

## 5. Redundancy
> The counting pass walks the whole list just to learn its length, though a second pointer moving at twice the speed reaches the end exactly when the first reaches the middle.

**Common wrong turn here:** "two passes is slow"; it is O(n) either way, the point is one pass and the speed-ratio idea.

## 6. Tool and invariant
> After k steps `slow` is at node k and `fast` at node 2k, so when `fast` can no longer take two steps, `slow` is at index `n // 2`, the second middle for even n.

**Common wrong turn here:** looping while `fast.next and fast.next.next`, which stops one step early and returns the first middle.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `slow = fast = head`.
2. While `fast` and `fast.next`: `slow = slow.next`; `fast = fast.next.next`.
3. Return `slow`.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3, 4, 5]` | `[3, 4, 5]` | odd length |
| `head = [1, 2, 3, 4, 5, 6]` | `[4, 5, 6]` | even length: the second middle |
| `head = [1]` | `[1]` | one node |
| `head = [1, 2]` | `[2]` | two nodes |

**Common wrong turn here:** testing only odd lengths.

## If you got stuck
- **At step 3:** a comprehension gap. Mark the middle of lists of length 4, 5 and 6 by hand.
- **At step 5:** the real algorithmic difficulty here is small: twice the speed, half the distance.
- **At step 7:** an implementation problem. The loop condition decides first versus second middle; check with length 2.
