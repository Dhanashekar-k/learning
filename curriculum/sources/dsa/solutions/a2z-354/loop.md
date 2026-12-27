# Deletion of the tail of Linked List: model 7-step loop

[Deletion of the tail of Linked List (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/deletion-at-the-end-of-a-linked-list/1) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `deleteTail(self, head)` returning the head [Unclear]. Nodes are LeetCode-style `ListNode(val, next)`; the site's node class may name the fields differently [Unclear].

## 1. Constraints
- 0 ≤ length ≤ 10^5 [Unclear].
- O(n) to reach the second-to-last node [Certain].

**Common wrong turn here:** expecting O(1): a singly linked list has no back pointer.

## 2. Contract
- **Input:** `head`.
- **Output:** the list without its last node [Certain].
- **Edge cases the output must handle:**
  - empty list;
  - one node (result empty);
  - two nodes.

**Common wrong turn here:** deleting the head when the list has one node and still returning it.

## 3. Brute force
Copy values, drop the last, rebuild. Time O(n), space O(n) [Certain].

**Common wrong turn here:** rebuilding with the wrong slice.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster without a tail pointer and back links.

## 5. Redundancy
> Rebuilding copies every node, though only the second-to-last node's next pointer has to change.

**Common wrong turn here:** not naming that node.

## 6. Tool and invariant
> Walk cur while cur.next.next exists; cur is then the second-to-last node; set cur.next = None.

**Common wrong turn here:** walking to the last node itself, which cannot unlink itself.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Empty or one node → return None.
2. Walk to the second-to-last node.
3. Cut its next pointer; return head.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3]` | `[1, 2]` | the ordinary case |
| `head = [9]` | `[]` | one node |
| `head = []` | `[]` | empty |
| `head = [1, 2]` | `[1]` | two nodes |

**Common wrong turn here:** no two-node test.

## If you got stuck
- **At step 3:** a comprehension gap. Which node's pointer changes for [1, 2, 3]?
- **At step 5:** the real algorithmic difficulty. Where must the walk stop?
- **At step 7:** an implementation problem. Handle 0 and 1 nodes first.
