# Insert before given node in Doubly Linked List: model 7-step loop

[Insert before given node in Doubly Linked List (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/insert-before-given-node-in-dll?category=fundamentals-doubly-ll&source=strivers-a2z-dsa-sheet) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `insertBeforeGivenNode(self, node, X)` inserting X before the given node, which is never the head; nothing is returned. Nodes are `Node(data, next, prev)`; the site's class may differ in names [Unclear].

## 1. Constraints
- 2 ≤ length ≤ 10^5 [Unclear].
- O(1) [Certain].

**Common wrong turn here:** walking from the head to find the predecessor.

## 2. Contract
- **Input:** a node of the list (not the head) and X.
- **Output:** nothing; X now sits just before the node [Certain].
- **Edge cases the output must handle:**
  - the node is the tail;
  - the node is second;
  - a two-node list.

**Common wrong turn here:** inserting after the node.

## 3. Brute force
Walk back to the head to find the node's index, then insert by walking forward from the head. Time O(n), space O(1) [Certain].

**Common wrong turn here:** losing track of the index while walking.

## 4. Target complexity
O(1) [Certain].

**Common wrong turn here:** nothing to improve.

## 5. Redundancy
> Walking to find the predecessor repeats what node.prev already stores.

**Common wrong turn here:** not naming node.prev.

## 6. Tool and invariant
> With p = node.prev (it exists), link p ↔ new ↔ node in both directions.

**Common wrong turn here:** updating p.next but not node.prev.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. p = node.prev.
2. new = Node(X, node, p); p.next = new; node.prev = new.
3. Return nothing.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3], index = 1, X = 9` | `[1, 9, 2, 3]` | the ordinary case |
| `head = [1, 2, 3], index = 2, X = 7` | `[1, 2, 7, 3]` | before the tail |
| `head = [4, 5], index = 1, X = 0` | `[4, 0, 5]` | two nodes |
| `head = [1, 1, 1], index = 1, X = 1` | `[1, 1, 1, 1]` | same values |

**Common wrong turn here:** no test that changes the head or the tail.

## If you got stuck
- **At step 3:** a comprehension gap. Insert 9 before node 2 of [1, 2, 3].
- **At step 5:** the real algorithmic difficulty. Why is no walk needed?
- **At step 7:** an implementation problem. Four pointer assignments, both directions.
