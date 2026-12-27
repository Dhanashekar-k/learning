# Rotate a LL: model 7-step loop

[Rotate List (LeetCode 61, Striver A2Z item)](https://leetcode.com/problems/rotate-list/) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists and fast/slow pointers, Day 12)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 ≤ length ≤ 500; 0 ≤ k ≤ 2·10^9 [Likely].
- Rotating one step at a time is O(n · k); closing the ring once is O(n) [Certain].

**Common wrong turn here:** rotating k times without k %= n.

## 2. Contract
- **Input:** `head`, k.
- **Output:** the list rotated to the right by k places [Certain].
- **Edge cases the output must handle:**
  - empty list;
  - k a multiple of the length;
  - k larger than the length.

**Common wrong turn here:** rotating left.

## 3. Brute force
Move the last node to the front k mod n times. Time O(n · (k mod n)), space O(1) [Certain].

**Common wrong turn here:** skipping k mod n, which is up to 2·10^9 steps.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Repeated single rotations walk to the tail each time, though the result is fixed by one cut: the new tail is the (n − k mod n)-th node.

**Common wrong turn here:** not naming the cut position.

## 6. Tool and invariant
> Close the list into a ring, step n − (k mod n) nodes from the old tail to the new tail, and cut after it.

**Common wrong turn here:** cutting at the k-th node from the head (that is a left rotation).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Find n and the tail; return early for n ≤ 1 or k % n == 0.
2. tail.next = head; walk n − k % n steps from the tail.
3. New head = new_tail.next; new_tail.next = None.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3, 4, 5], k = 2` | `[4, 5, 1, 2, 3]` | the ordinary case |
| `head = [0, 1, 2], k = 4` | `[2, 0, 1]` | k larger than n |
| `head = [], k = 3` | `[]` | empty |
| `head = [1, 2], k = 2` | `[1, 2]` | k multiple of n |

**Common wrong turn here:** no k-multiple-of-n test.

## If you got stuck
- **At step 3:** a comprehension gap. Rotate the first test by hand.
- **At step 5:** the real algorithmic difficulty. Where is the cut?
- **At step 7:** an implementation problem. Reduce k modulo n.
