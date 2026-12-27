# Delete the element with value X: model 7-step loop

[Delete the element with value X (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/delete-the-element-with-value-x?category=fundamentals-single-ll&source=strivers-a2z-dsa-sheet) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `deleteNodeWithValueX(self, head, X)` deleting the first node whose value is X; unchanged if absent [Unclear]. Nodes are LeetCode-style `ListNode(val, next)`; the site's node class may name the fields differently [Unclear].

## 1. Constraints
- 0 ≤ length ≤ 10^5 [Unclear].
- O(n) [Certain].

**Common wrong turn here:** deleting every occurrence.

## 2. Contract
- **Input:** `head`, X.
- **Output:** the list without the first node holding X [Certain].
- **Edge cases the output must handle:**
  - X at the head;
  - X absent;
  - X repeated (only the first goes).

**Common wrong turn here:** removing all copies of X.

## 3. Brute force
Copy values, remove the first X, rebuild. Time O(n), space O(n) [Certain].

**Common wrong turn here:** list.remove raising when X is absent.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster: X may be anywhere.

## 5. Redundancy
> Rebuilding copies all nodes, though removing one node only changes its predecessor's next pointer.

**Common wrong turn here:** not naming the predecessor.

## 6. Tool and invariant
> With a dummy before head, prev advances until prev.next holds X; then prev.next skips it.

**Common wrong turn here:** advancing prev past the node to delete.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. dummy.next = head; prev = dummy.
2. While prev.next and prev.next.val != X: advance.
3. If found, unlink; return dummy.next.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3], X = 2` | `[1, 3]` | the ordinary case |
| `head = [1, 2, 3], X = 1` | `[2, 3]` | head |
| `head = [1, 2], X = 5` | `[1, 2]` | absent |
| `head = [4, 4, 5], X = 4` | `[4, 5]` | first of repeats |

**Common wrong turn here:** no absent-value test.

## If you got stuck
- **At step 3:** a comprehension gap. Remove 2 from [1, 2, 3] by hand.
- **At step 5:** the real algorithmic difficulty. Which node do you need to stop at?
- **At step 7:** an implementation problem. Stop at the predecessor, not the node.
