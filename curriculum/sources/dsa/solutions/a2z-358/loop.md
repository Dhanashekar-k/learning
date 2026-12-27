# Insertion at the tail of Linked List: model 7-step loop

[Insertion at the tail of Linked List (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/linked-list-insertion-1587115620/1) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `insertAtTail(self, head, X)` returning the head [Unclear]. Nodes are LeetCode-style `ListNode(val, next)`; the site's node class may name the fields differently [Unclear].

## 1. Constraints
- 0 ≤ length ≤ 10^5 [Unclear].
- O(n) to find the tail without a tail pointer [Certain].

**Common wrong turn here:** forgetting the empty list, where the new node becomes the head.

## 2. Contract
- **Input:** `head`, X.
- **Output:** the list with X appended [Certain].
- **Edge cases the output must handle:**
  - empty list;
  - one node;
  - long list.

**Common wrong turn here:** returning the new node instead of the head.

## 3. Brute force
Copy values, append, rebuild. Time O(n), space O(n) [Certain].

**Common wrong turn here:** appending at the head.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** O(1) needs a tail pointer, which this interface does not keep.

## 5. Redundancy
> Rebuilding copies all nodes, though appending changes only the last node's next pointer.

**Common wrong turn here:** not naming the last node.

## 6. Tool and invariant
> Walk cur while cur.next exists; cur is the tail; link the new node after it.

**Common wrong turn here:** walking until cur is None, which loses the tail.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If head is None return ListNode(X).
2. Walk to the tail.
3. tail.next = ListNode(X); return head.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2], X = 3` | `[1, 2, 3]` | the ordinary case |
| `head = [], X = 5` | `[5]` | empty |
| `head = [4], X = 4` | `[4, 4]` | one node |
| `head = [9, 8, 7], X = 1` | `[9, 8, 7, 1]` | longer |

**Common wrong turn here:** no empty-list test.

## If you got stuck
- **At step 3:** a comprehension gap. Which node gets a new next pointer?
- **At step 5:** the real algorithmic difficulty. Where must the walk stop?
- **At step 7:** an implementation problem. Handle the empty list.
