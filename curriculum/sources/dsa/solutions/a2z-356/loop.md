# Insertion at the head of Linked List: model 7-step loop

[Insertion at the head of LL (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/insertion-at-the-head-of-ll?category=fundamentals-single-ll&source=strivers-a2z-dsa-sheet) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `insertAtHead(self, head, X)` returning the new head [Unclear]. Nodes are LeetCode-style `ListNode(val, next)`; the site's node class may name the fields differently [Unclear].

## 1. Constraints
- 0 ≤ length ≤ 10^5 [Unclear].
- O(1) [Certain].

**Common wrong turn here:** walking the list first.

## 2. Contract
- **Input:** `head`, X.
- **Output:** the list with X in front [Certain].
- **Edge cases the output must handle:**
  - empty list;
  - one node;
  - X equal to the head's value.

**Common wrong turn here:** returning the old head.

## 3. Brute force
Copy values, prepend, rebuild. Time O(n), space O(n) [Certain].

**Common wrong turn here:** appending instead of prepending.

## 4. Target complexity
O(1) [Certain].

**Common wrong turn here:** nothing to improve.

## 5. Redundancy
> Rebuilding copies every node, though a new node whose next is the old head is the whole operation.

**Common wrong turn here:** not naming the single link.

## 6. Tool and invariant
> new = ListNode(X, head) is the new head.

**Common wrong turn here:** creating the node but not returning it.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Create ListNode(X, head).
2. Return it.
3. (Works for an empty list too.)

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2], X = 0` | `[0, 1, 2]` | the ordinary case |
| `head = [], X = 5` | `[5]` | empty |
| `head = [3], X = 3` | `[3, 3]` | same value |
| `head = [9, 8, 7], X = 1` | `[1, 9, 8, 7]` | longer |

**Common wrong turn here:** no empty-list test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the new arrow.
- **At step 5:** the real algorithmic difficulty. What is the only link that changes?
- **At step 7:** an implementation problem. Return the new node.
