# Insert node before tail in Doubly Linked List: model 7-step loop

[Insert node before tail in Doubly Linked List (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/insert-node-before-tail-in-dll?category=fundamentals-doubly-ll&source=strivers-a2z-dsa-sheet) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `insertBeforeTail(self, head, X)` inserting X just before the last node and returning the head (for one node, X becomes the new head). Nodes are `Node(data, next, prev)`; the site's class may differ in names [Unclear].

## 1. Constraints
- 1 ≤ length ≤ 10^5 [Unclear].
- O(n) to reach the tail [Certain].

**Common wrong turn here:** inserting after the tail.

## 2. Contract
- **Input:** `head`, X.
- **Output:** the list with X as its second-to-last node [Certain].
- **Edge cases the output must handle:**
  - one node (new head);
  - two nodes;
  - longer list.

**Common wrong turn here:** returning the old head in the one-node case.

## 3. Brute force
Read values, insert before the last, rebuild. Time O(n), space O(n) [Certain].

**Common wrong turn here:** inserting at index len − 2.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster from the head.

## 5. Redundancy
> Rebuilding copies every node, though the insertion only touches the tail and its predecessor.

**Common wrong turn here:** not naming the two nodes.

## 6. Tool and invariant
> Walk to the tail t; the new node goes between t.prev and t; if t has no prev, the new node becomes the head.

**Common wrong turn here:** linking only next pointers.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Walk to the tail t.
2. new = Node(X, t, t.prev); fix t.prev.next (or the head) and t.prev.
3. Return the head.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3], X = 9` | `[1, 2, 9, 3]` | the ordinary case |
| `head = [5], X = 1` | `[1, 5]` | one node |
| `head = [1, 2], X = 0` | `[1, 0, 2]` | two nodes |
| `head = [4, 4, 4], X = 4` | `[4, 4, 4, 4]` | same values |

**Common wrong turn here:** no test that changes the head or the tail.

## If you got stuck
- **At step 3:** a comprehension gap. Where does 9 go in [1, 2, 3]?
- **At step 5:** the real algorithmic difficulty. Which two nodes surround the new one?
- **At step 7:** an implementation problem. One node: the new node is the head.
