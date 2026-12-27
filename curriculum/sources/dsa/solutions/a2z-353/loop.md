# Deletion of the Kth element of Linked List: model 7-step loop

[Deletion of the Kth element of LL (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/deletion-of-the-kth-element-of-ll?category=fundamentals-single-ll&source=strivers-a2z-dsa-sheet) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `deleteKthNode(self, head, k)` with 1 ≤ k ≤ length, k = 1 being the head [Unclear]. Nodes are LeetCode-style `ListNode(val, next)`; the site's node class may name the fields differently [Unclear].

## 1. Constraints
- 1 ≤ k ≤ length ≤ 10^5 [Unclear].
- O(k) [Certain].

**Common wrong turn here:** 0-based k.

## 2. Contract
- **Input:** `head`, k.
- **Output:** the list without its k-th node [Certain].
- **Edge cases the output must handle:**
  - k = 1 (the head);
  - k = length (the tail);
  - one node.

**Common wrong turn here:** deleting the (k + 1)-th node.

## 3. Brute force
Copy values, delete index k − 1, rebuild. Time O(n), space O(n) [Certain].

**Common wrong turn here:** rebuilding but forgetting k = 1.

## 4. Target complexity
O(k) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Rebuilding copies all nodes, though deleting the k-th node only changes the next pointer of node k − 1.

**Common wrong turn here:** not naming the predecessor.

## 6. Tool and invariant
> A dummy node before head makes every deletion an unlink of 'prev.next'; prev stops at node k − 1 (the dummy for k = 1).

**Common wrong turn here:** special-casing the head without a dummy and getting k = 1 wrong.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. dummy.next = head; prev = dummy.
2. Advance prev k − 1 times.
3. prev.next = prev.next.next; return dummy.next.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3, 4], k = 2` | `[1, 3, 4]` | the ordinary case |
| `head = [1, 2, 3], k = 1` | `[2, 3]` | head |
| `head = [1, 2, 3], k = 3` | `[1, 2]` | tail |
| `head = [7], k = 1` | `[]` | one node |

**Common wrong turn here:** no head-deletion test.

## If you got stuck
- **At step 3:** a comprehension gap. Which pointer changes for k = 2?
- **At step 5:** the real algorithmic difficulty. Why does a dummy node remove the special case?
- **At step 7:** an implementation problem. Advance exactly k − 1 times.
