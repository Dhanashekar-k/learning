# Delete Tail of Doubly Linked List: model 7-step loop

[Delete Tail of Doubly Linked List (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/delete-tail-of-dll?category=fundamentals-doubly-ll&source=strivers-a2z-dsa-sheet) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `deleteTail(self, head)` returning the head (None if the list becomes empty). Nodes are `Node(data, next, prev)`; the site's class may differ in names [Unclear].

## 1. Constraints
- 1 ≤ length ≤ 10^5 [Unclear].
- O(n) to reach the tail from the head [Certain].

**Common wrong turn here:** leaving the new tail's next pointing at the removed node.

## 2. Contract
- **Input:** `head`.
- **Output:** the list without its last node [Certain].
- **Edge cases the output must handle:**
  - one node (empty result);
  - two nodes;
  - longer list.

**Common wrong turn here:** returning the removed node.

## 3. Brute force
Read values, drop the last, rebuild. Time O(n), space O(n) [Certain].

**Common wrong turn here:** rebuilding without prev links.

## 4. Target complexity
O(n) time, O(1) space (O(1) if a tail pointer were kept) [Certain].

**Common wrong turn here:** nothing faster from the head alone.

## 5. Redundancy
> Rebuilding copies every node, though only the second-to-last node's next pointer changes.

**Common wrong turn here:** not naming the new tail.

## 6. Tool and invariant
> Walk to the last node; its prev becomes the new tail; set new_tail.next = None and detach the old tail's prev.

**Common wrong turn here:** forgetting the one-node case where the head itself is removed.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If head.next is None return None.
2. Walk to the tail.
3. tail.prev.next = None; tail.prev = None; return head.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3]` | `[1, 2]` | the ordinary case |
| `head = [7]` | `[]` | one node |
| `head = [1, 2]` | `[1]` | two nodes |
| `head = [5, 5, 5]` | `[5, 5]` | duplicates |

**Common wrong turn here:** no test that changes the head or the tail.

## If you got stuck
- **At step 3:** a comprehension gap. Which pointers change when [1, 2, 3] loses 3?
- **At step 5:** the real algorithmic difficulty. Which node becomes the tail?
- **At step 7:** an implementation problem. Handle the single node first.
