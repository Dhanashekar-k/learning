# Insertion at the Kth position of Linked List: model 7-step loop

[Insertion at the Kth position of LL (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/insertion-at-the-kth-position-of-ll?category=fundamentals-single-ll&source=strivers-a2z-dsa-sheet) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `insertAtKthPosition(self, head, X, K)` so that X becomes the K-th node (1 ≤ K ≤ length + 1) [Unclear]. Nodes are LeetCode-style `ListNode(val, next)`; the site's node class may name the fields differently [Unclear].

## 1. Constraints
- 1 ≤ K ≤ length + 1 ≤ 10^5 + 1 [Unclear].
- O(K) [Certain].

**Common wrong turn here:** 0-based K.

## 2. Contract
- **Input:** `head`, X, K.
- **Output:** the list with X as its K-th node [Certain].
- **Edge cases the output must handle:**
  - K = 1 (new head);
  - K = length + 1 (new tail);
  - empty list with K = 1.

**Common wrong turn here:** inserting after the K-th node instead of at position K.

## 3. Brute force
Copy values, insert at index K − 1, rebuild. Time O(n), space O(n) [Certain].

**Common wrong turn here:** list.insert(K, X).

## 4. Target complexity
O(K) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Rebuilding copies all nodes, though inserting at position K only rewires node K − 1's next pointer.

**Common wrong turn here:** not naming the predecessor.

## 6. Tool and invariant
> With a dummy before head, prev moves K − 1 steps; the new node goes between prev and prev.next.

**Common wrong turn here:** moving K steps, which inserts one position too late.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. dummy.next = head; prev = dummy.
2. Advance K − 1 times.
3. prev.next = ListNode(X, prev.next); return dummy.next.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3], X = 9, K = 2` | `[1, 9, 2, 3]` | the ordinary case |
| `head = [1, 2], X = 0, K = 1` | `[0, 1, 2]` | new head |
| `head = [1, 2], X = 3, K = 3` | `[1, 2, 3]` | new tail |
| `head = [], X = 5, K = 1` | `[5]` | empty |

**Common wrong turn here:** no new-tail test.

## If you got stuck
- **At step 3:** a comprehension gap. Insert 9 at position 2 of [1, 2, 3] by hand.
- **At step 5:** the real algorithmic difficulty. Which node's next changes?
- **At step 7:** an implementation problem. Move K − 1 steps from a dummy.
