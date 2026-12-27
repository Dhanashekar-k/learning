# Insert node before (kth node) in Doubly Linked List: model 7-step loop

[Insert node before (kth node) in Doubly Linked List (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/insert-node-before-kth-node-in-dll?category=fundamentals-doubly-ll&source=strivers-a2z-dsa-sheet) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `insertBeforeKthElement(self, head, X, k)` inserting X before the k-th node (1 ≤ k ≤ length) and returning the head. Nodes are `Node(data, next, prev)`; the site's class may differ in names [Unclear].

## 1. Constraints
- 1 ≤ k ≤ length ≤ 10^5 [Unclear].
- O(k) [Certain].

**Common wrong turn here:** inserting after the k-th node.

## 2. Contract
- **Input:** `head`, X, k.
- **Output:** the list with X immediately before its old k-th node [Certain].
- **Edge cases the output must handle:**
  - k = 1 (new head);
  - k = length (before the tail);
  - one node.

**Common wrong turn here:** returning the old head when k = 1.

## 3. Brute force
Read values, insert at index k − 1, rebuild. Time O(n), space O(n) [Certain].

**Common wrong turn here:** inserting at index k.

## 4. Target complexity
O(k) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Rebuilding copies every node, though the insertion only touches the k-th node and its predecessor.

**Common wrong turn here:** not naming the two nodes.

## 6. Tool and invariant
> Walk to the k-th node t; splice the new node between t.prev and t; if t was the head, the new node is the head.

**Common wrong turn here:** forgetting t.prev = new node.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. t = head moved k − 1 times.
2. new = Node(X, t, t.prev); fix t.prev.next or the head; t.prev = new.
3. Return the head.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3], X = 9, k = 2` | `[1, 9, 2, 3]` | the ordinary case |
| `head = [1, 2], X = 0, k = 1` | `[0, 1, 2]` | new head |
| `head = [1, 2, 3], X = 7, k = 3` | `[1, 2, 7, 3]` | before the tail |
| `head = [5], X = 4, k = 1` | `[4, 5]` | one node |

**Common wrong turn here:** no test that changes the head or the tail.

## If you got stuck
- **At step 3:** a comprehension gap. Insert 9 before the 2nd node of [1, 2, 3].
- **At step 5:** the real algorithmic difficulty. Which two nodes surround the new one?
- **At step 7:** an implementation problem. k = 1 changes the head.
