# Delete Kth Element of Doubly Linked List: model 7-step loop

[Delete Kth Element of Doubly Linked List (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/delete-kth-element-of-dll?category=fundamentals-doubly-ll&source=strivers-a2z-dsa-sheet) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `deleteKthElement(self, head, k)` with 1 ≤ k ≤ length, returning the head. Nodes are `Node(data, next, prev)`; the site's class may differ in names [Unclear].

## 1. Constraints
- 1 ≤ k ≤ length ≤ 10^5 [Unclear].
- O(k) [Certain].

**Common wrong turn here:** fixing only one direction of links.

## 2. Contract
- **Input:** `head`, k.
- **Output:** the list without its k-th node [Certain].
- **Edge cases the output must handle:**
  - k = 1 (the head);
  - k = length (the tail);
  - one node.

**Common wrong turn here:** 0-based k.

## 3. Brute force
Read values, delete index k − 1, rebuild. Time O(n), space O(n) [Certain].

**Common wrong turn here:** deleting index k.

## 4. Target complexity
O(k) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Rebuilding copies every node, though deleting node x only joins x.prev and x.next to each other.

**Common wrong turn here:** not naming the two neighbours.

## 6. Tool and invariant
> Walk k − 1 steps to node x; link x.prev.next = x.next and x.next.prev = x.prev where those exist; if x was the head, the new head is x.next.

**Common wrong turn here:** returning the old head when k = 1.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. x = head moved k − 1 times.
2. Join its neighbours, guarding the ends.
3. Return x.next if x was the head, else head.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3, 4], k = 2` | `[1, 3, 4]` | the ordinary case |
| `head = [1, 2, 3], k = 1` | `[2, 3]` | head |
| `head = [1, 2, 3], k = 3` | `[1, 2]` | tail |
| `head = [7], k = 1` | `[]` | one node |

**Common wrong turn here:** no test that changes the head or the tail.

## If you got stuck
- **At step 3:** a comprehension gap. Which two links change when 2 leaves [1, 2, 3, 4]?
- **At step 5:** the real algorithmic difficulty. What does a node's prev pointer save you?
- **At step 7:** an implementation problem. Guard both ends and the head.
