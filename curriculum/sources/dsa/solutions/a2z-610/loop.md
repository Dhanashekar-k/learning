# Remove duplicates from sorted DLL: model 7-step loop

[Remove duplicates from a sorted doubly linked list (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/remove-duplicates-from-a-sorted-doubly-linked-list/1) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists and fast/slow pointers, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `removeDuplicates(self, head)` keeping one node per value. Nodes are `Node(data, next, prev)` [Unclear].

## 1. Constraints
- 1 ≤ length ≤ 10^5; sorted [Unclear].
- One pass [Certain].

**Common wrong turn here:** using a set, which ignores that duplicates are adjacent.

## 2. Contract
- **Input:** sorted `head`.
- **Output:** the list with one node per distinct value, links consistent [Certain].
- **Edge cases the output must handle:**
  - all equal;
  - no duplicates;
  - duplicates at the end.

**Common wrong turn here:** removing every copy of a repeated value.

## 3. Brute force
Read values, keep distinct in order, rebuild. Time O(n), space O(n) [Certain].

**Common wrong turn here:** rebuilding without prev links.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Rebuilding copies every node, though in a sorted list each duplicate sits right after a node with the same value and can be skipped by relinking.

**Common wrong turn here:** not naming adjacency.

## 6. Tool and invariant
> cur is the last kept node; while cur.next has the same value, skip it by linking cur to the node after it (fixing that node's prev).

**Common wrong turn here:** advancing cur after a removal, which misses a third copy.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. cur = head.
2. While cur.next: equal → skip it; else move cur forward.
3. Return head.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 1, 1, 2, 3, 4]` | `[1, 2, 3, 4]` | the ordinary case |
| `head = [1, 2, 3, 4]` | `[1, 2, 3, 4]` | no duplicates |
| `head = [5, 5, 5]` | `[5]` | all equal |
| `head = [1, 2, 2]` | `[1, 2]` | duplicates at the end |

**Common wrong turn here:** no all-equal test.

## If you got stuck
- **At step 3:** a comprehension gap. Remove duplicates from the first test by hand.
- **At step 5:** the real algorithmic difficulty. Where can a duplicate of cur be?
- **At step 7:** an implementation problem. Do not advance after a removal.
