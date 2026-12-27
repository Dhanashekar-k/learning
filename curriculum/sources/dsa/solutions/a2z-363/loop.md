# Removing given node in Doubly Linked List: model 7-step loop

[Removing given node in Doubly Linked List (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/removing-given-node-in-dll?category=fundamentals-doubly-ll&source=strivers-a2z-dsa-sheet) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `deleteGivenNode(self, node)` removing the given node, which is never the head; nothing is returned. Nodes are `Node(data, next, prev)`; the site's class may differ in names [Unclear].

## 1. Constraints
- 2 ≤ length ≤ 10^5 [Unclear].
- O(1) with prev pointers [Certain].

**Common wrong turn here:** walking from the head to find the node's predecessor.

## 2. Contract
- **Input:** a reference to a node of the list (not the head).
- **Output:** nothing; the node is unlinked [Certain].
- **Edge cases the output must handle:**
  - the node is the tail;
  - the node is second;
  - a two-node list.

**Common wrong turn here:** copying the next node's value into it (a singly-list trick) when the node is the tail.

## 3. Brute force
Walk back to the head through prev to find the node's position, then unlink it by walking forward from the head. Time O(n), space O(1) [Certain].

**Common wrong turn here:** losing the head reference while walking.

## 4. Target complexity
O(1) [Certain].

**Common wrong turn here:** nothing to improve.

## 5. Redundancy
> Walking to find the predecessor repeats information the node already has in its prev pointer.

**Common wrong turn here:** not naming node.prev.

## 6. Tool and invariant
> node.prev exists (node is not the head); set node.prev.next = node.next and, if node.next exists, node.next.prev = node.prev.

**Common wrong turn here:** forgetting the tail case where node.next is None.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. p, q = node.prev, node.next.
2. p.next = q; if q: q.prev = p.
3. Clear node's pointers.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3], index = 1` | `[1, 3]` | the ordinary case |
| `head = [1, 2, 3], index = 2` | `[1, 2]` | tail |
| `head = [4, 5], index = 1` | `[4]` | two nodes |
| `head = [1, 2, 3, 4], index = 2` | `[1, 2, 4]` | middle |

**Common wrong turn here:** no test that changes the head or the tail.

## If you got stuck
- **At step 3:** a comprehension gap. Which neighbours does node 2 have in [1, 2, 3]?
- **At step 5:** the real algorithmic difficulty. Why is no walk needed?
- **At step 7:** an implementation problem. Check whether the node is the tail.
