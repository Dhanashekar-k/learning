# 2130. Maximum Twin Sum of a Linked List: model 7-step loop

[LeetCode 2130](https://leetcode.com/problems/maximum-twin-sum-of-a-linked-list/) · Day 20, mock interview · Best tool: fast and slow pointers plus in-place reversal, taught on Day 12.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Even length from 2 to 10^5; values from 1 to 10^5 [Likely].
- Walking from the head to node n − 1 − i for every i is O(n^2) = 10^10: too slow. O(n) is easy with an array; O(1) extra space needs the half-reversal trick [Certain].

**Common wrong turn here:** reversing the whole list, which loses the first half's order.

## 2. Contract
- **Input:** the head of an even-length list.
- **Output:** the maximum of `node_i + node_{n−1−i}` over i in the first half [Certain].
- **Edge cases the output must handle:**
  - two nodes;
  - the maximum pair not at the ends;
  - large values.

**Common wrong turn here:** pairing neighbours instead of mirror positions.

## 3. Brute force
For each i in the first half, walk from the head to position n − 1 − i. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** computing n each time inside the loop.

## 4. Target complexity
O(n) time, O(1) extra space [Certain].

**Common wrong turn here:** settling for the array version when asked for O(1) space.

## 5. Redundancy
> The brute force walks to each twin from the head, though after reversing the second half the twins line up, so one simultaneous walk over both halves visits every pair.

**Common wrong turn here:** "walking repeats" without the reversal idea.

## 6. Tool and invariant
> Find the start of the second half with fast and slow pointers, reverse it in place, then walk the first half and the reversed second half together; the k-th nodes of the two walks are twins.

**Common wrong turn here:** stopping slow at the end of the first half instead of the start of the second.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `slow = fast = head`; while `fast`: `slow = slow.next`, `fast = fast.next.next` (slow ends at node n/2).
2. Reverse the list from slow.
3. Walk `head` and the reversed half together, tracking the maximum sum.

| Input | Expected | What it catches |
|---|---|---|
| `head = [5, 4, 2, 1]` | `6` | the ordinary case |
| `head = [4, 2, 2, 3]` | `7` | the maximum at the ends |
| `head = [1, 100000]` | `100001` | two nodes |
| `head = [1, 2, 3, 4, 5, 6]` | `7` | all twins equal |
| `head = [9, 1, 1, 9]` | `18` | the outer pair is largest |

**Common wrong turn here:** no two-node test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the positions under the first test and draw the twin arcs.
- **At step 5:** the real algorithmic difficulty here is small: reverse the second half so the twins walk together.
- **At step 7:** an implementation problem. With even n, the loop `while fast` leaves slow at index n/2.
