# Delete all occurrences of a key in DLL: model 7-step loop

[Delete all occurrences of a given key in a doubly linked list (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/delete-all-occurrences-of-a-given-key-in-a-doubly-linked-list/1) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists and fast/slow pointers, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `deleteAllOccurOfX(self, head, x)` returning the new head. Nodes are `Node(data, next, prev)` [Unclear].

## 1. Constraints
- 0 ≤ length ≤ 10^5 [Unclear].
- One pass [Certain].

**Common wrong turn here:** deleting only the first occurrence.

## 2. Contract
- **Input:** `head`, x.
- **Output:** the list without any node holding x, links consistent in both directions [Certain].
- **Edge cases the output must handle:**
  - x at the head (possibly several times);
  - all nodes are x (empty result);
  - x absent.

**Common wrong turn here:** forgetting to move the head when it is deleted.

## 3. Brute force
Read values, filter, rebuild. Time O(n), space O(n) [Certain].

**Common wrong turn here:** rebuilding without prev links.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Rebuilding copies every node, though each deleted node only needs its two neighbours joined.

**Common wrong turn here:** not naming the neighbour join.

## 6. Tool and invariant
> Walk cur; when cur.data == x, join cur.prev and cur.next (moving the head if cur was the head), then continue from cur.next.

**Common wrong turn here:** advancing to cur.next after clearing cur's pointers (save next first).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. cur = head.
2. On a match: save nxt, relink neighbours, update head if needed, cur = nxt.
3. Return head.

| Input | Expected | What it catches |
|---|---|---|
| `head = [2, 2, 10, 8, 4, 2, 5, 2], x = 2` | `[10, 8, 4, 5]` | the ordinary case |
| `head = [9, 1, 3, 4, 5, 1, 8, 4], x = 9` | `[1, 3, 4, 5, 1, 8, 4]` | head only |
| `head = [7, 7], x = 7` | `[]` | all removed |
| `head = [1, 2], x = 5` | `[1, 2]` | absent |

**Common wrong turn here:** no all-removed test.

## If you got stuck
- **At step 3:** a comprehension gap. Delete the 2s in the first test by hand.
- **At step 5:** the real algorithmic difficulty. Which links change for one deleted node?
- **At step 7:** an implementation problem. Save next before unlinking.
