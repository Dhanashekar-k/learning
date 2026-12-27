# Insert node before head in Doubly Linked List: model 7-step loop

[Insert node before head in Doubly Linked List (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/insert-node-before-head-in-dll?category=fundamentals-doubly-ll&source=strivers-a2z-dsa-sheet) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `insertBeforeHead(self, head, X)` returning the new head. Nodes are `Node(data, next, prev)`; the site's class may differ in names [Unclear].

## 1. Constraints
- 0 ≤ length ≤ 10^5 [Unclear].
- O(1) [Certain].

**Common wrong turn here:** forgetting head.prev = new node.

## 2. Contract
- **Input:** `head`, X.
- **Output:** the list with X in front [Certain].
- **Edge cases the output must handle:**
  - empty list;
  - one node;
  - longer list.

**Common wrong turn here:** returning the old head.

## 3. Brute force
Read values, prepend X, rebuild. Time O(n), space O(n) [Certain].

**Common wrong turn here:** appending instead.

## 4. Target complexity
O(1) [Certain].

**Common wrong turn here:** nothing to improve.

## 5. Redundancy
> Rebuilding copies every node, though the new node only needs two links to the old head.

**Common wrong turn here:** not naming the two links.

## 6. Tool and invariant
> new.next = head and, if head exists, head.prev = new; new is the head.

**Common wrong turn here:** skipping head.prev, which breaks backward traversal.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. new = Node(X, head, None).
2. If head: head.prev = new.
3. Return new.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2], X = 0` | `[0, 1, 2]` | the ordinary case |
| `head = [], X = 5` | `[5]` | empty |
| `head = [3], X = 3` | `[3, 3]` | one node |
| `head = [9, 8, 7], X = 1` | `[1, 9, 8, 7]` | longer |

**Common wrong turn here:** no test that changes the head or the tail.

## If you got stuck
- **At step 3:** a comprehension gap. Draw both new arrows.
- **At step 5:** the real algorithmic difficulty. Which two links does the new head need?
- **At step 7:** an implementation problem. Guard the empty list.
