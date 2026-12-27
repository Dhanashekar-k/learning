# Deletion of the head of LL: model 7-step loop

[Deletion of the head of LL (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/deletion-of-the-head-of-ll?category=fundamentals-single-ll&source=strivers-a2z-dsa-sheet) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `deleteHead(self, head)` returning the new head; an empty list stays empty [Unclear]. Nodes are LeetCode-style `ListNode(val, next)`; the site's node class may name the fields differently [Unclear].

## 1. Constraints
- 0 ≤ length ≤ 10^5 [Unclear].
- O(1) [Certain].

**Common wrong turn here:** walking the list to delete the first node.

## 2. Contract
- **Input:** `head`.
- **Output:** the list without its first node [Certain].
- **Edge cases the output must handle:**
  - empty list;
  - one node (result empty);
  - longer list.

**Common wrong turn here:** returning the old head.

## 3. Brute force
Copy values, drop the first, rebuild. Time O(n), space O(n) [Certain].

**Common wrong turn here:** rebuilding but returning the old head.

## 4. Target complexity
O(1) [Certain].

**Common wrong turn here:** nothing to improve beyond O(1).

## 5. Redundancy
> Rebuilding copies every node, though deleting the head only needs the head to move to its successor.

**Common wrong turn here:** not naming the single pointer move.

## 6. Tool and invariant
> The new head is head.next; nothing else changes.

**Common wrong turn here:** dereferencing head.next on an empty list.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If head is None return None.
2. Return head.next.
3. (Python frees the old node.)

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3]` | `[2, 3]` | the ordinary case |
| `head = [9]` | `[]` | one node |
| `head = []` | `[]` | empty |
| `head = [4, 4]` | `[4]` | duplicates |

**Common wrong turn here:** no empty-list test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the arrows for [1, 2, 3].
- **At step 5:** the real algorithmic difficulty. Which single pointer changes?
- **At step 7:** an implementation problem. Guard the empty list.
