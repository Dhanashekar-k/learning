# Traversal in Linked List: model 7-step loop

[Traversal in Linked List (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/linkedlist-traversal/1) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `traverse(self, head)` returning the values in order. Nodes are LeetCode-style `ListNode(val, next)`; the site's node class may name the fields differently [Unclear].

## 1. Constraints
- 0 ≤ length ≤ 10^5 [Unclear].
- One pass [Certain].

**Common wrong turn here:** recursion on a 10^5-node list, which exceeds Python's recursion limit.

## 2. Contract
- **Input:** the head of a singly linked list.
- **Output:** the list of values from head to tail [Certain].
- **Edge cases the output must handle:**
  - empty list ([]);
  - one node;
  - long list.

**Common wrong turn here:** stopping before the last node.

## 3. Brute force
Recursion: [head.val] + traverse(head.next). Time O(n^2) because of list concatenation, space O(n) stack [Certain].

**Common wrong turn here:** recursion depth for long lists.

## 4. Target complexity
O(1) extra space, with the time the position requires [Certain].

**Common wrong turn here:** nothing faster: reaching position k takes k steps.

## 5. Redundancy
> The recursive version rebuilds the output list at every level, though one loop can append each value once.

**Common wrong turn here:** not naming the copy in list concatenation.

## 6. Tool and invariant
> cur walks from head to None, appending cur.val before moving.

**Common wrong turn here:** testing cur.next instead of cur, which skips the last node.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. cur = head, out = [].
2. While cur: append cur.val; cur = cur.next.
3. Return out.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3]` | `[1, 2, 3]` | the ordinary case |
| `head = []` | `[]` | empty |
| `head = [5]` | `[5]` | one node |
| `head = [2, 2]` | `[2, 2]` | duplicates |

**Common wrong turn here:** no test on an empty or one-node list.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the walk on [1, 2, 3].
- **At step 5:** the real algorithmic difficulty. What does each recursive concatenation copy?
- **At step 7:** an implementation problem. Loop on cur, not cur.next.
