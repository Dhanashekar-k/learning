# Insertion before the value X in Linked List: model 7-step loop

[Insertion before the value X in LL (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/insertion-before-the-value-x-in-ll?category=fundamentals-single-ll&source=strivers-a2z-dsa-sheet) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `insertBeforeX(self, head, X, val)` inserting a node with value val before the first node holding X; unchanged if X is absent [Unclear]. Nodes are LeetCode-style `ListNode(val, next)`; the site's node class may name the fields differently [Unclear].

## 1. Constraints
- 0 ≤ length ≤ 10^5 [Unclear].
- O(n) [Certain].

**Common wrong turn here:** inserting after X.

## 2. Contract
- **Input:** `head`, X, val.
- **Output:** the list with val placed just before the first X [Certain].
- **Edge cases the output must handle:**
  - X at the head (new head);
  - X absent (unchanged);
  - X repeated (only before the first).

**Common wrong turn here:** inserting before every X.

## 3. Brute force
Copy values, insert before the first X, rebuild. Time O(n), space O(n) [Certain].

**Common wrong turn here:** list.index raising when X is absent.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster: X may be anywhere.

## 5. Redundancy
> Rebuilding copies all nodes, though the insertion only rewires the node before the first X.

**Common wrong turn here:** not naming the predecessor.

## 6. Tool and invariant
> With a dummy, prev advances while prev.next exists and prev.next.val != X; if prev.next holds X, splice val between them.

**Common wrong turn here:** splicing at the end when X is absent.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. dummy.next = head; prev = dummy.
2. Find the predecessor of the first X.
3. Splice if found; return dummy.next.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3], X = 2, val = 9` | `[1, 9, 2, 3]` | the ordinary case |
| `head = [1, 2], X = 1, val = 0` | `[0, 1, 2]` | X at the head |
| `head = [1, 2], X = 5, val = 0` | `[1, 2]` | absent |
| `head = [4, 4], X = 4, val = 7` | `[7, 4, 4]` | first of repeats |

**Common wrong turn here:** no absent-X test.

## If you got stuck
- **At step 3:** a comprehension gap. Insert 9 before 2 in [1, 2, 3].
- **At step 5:** the real algorithmic difficulty. Why must you stop at the node before X?
- **At step 7:** an implementation problem. Leave the list unchanged when X is absent.
