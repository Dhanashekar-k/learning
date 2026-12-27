# 19. Remove Nth Node From End of List: model 7-step loop

[LeetCode 19](https://leetcode.com/problems/remove-nth-node-from-end-of-list/) · Day 12, core · Tools allowed: Days 1 to 12 (linked lists, two pointers with a fixed gap).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Between 1 and 30 nodes; 1 ≤ n ≤ list length; the follow-up asks for one pass [Likely].
- Size is tiny; the task is pointer handling, especially removing the head [Certain].

**Common wrong turn here:** forgetting that n can equal the length, which removes the head.

## 2. Contract
- **Input:** `head` and `n`.
- **Output:** the head of the list with the n-th node from the end removed [Certain].
- **Edge cases the output must handle:**
  - removing the head (n = length);
  - removing the last node (n = 1);
  - a one-node list (result empty);
  - two nodes.

**Common wrong turn here:** returning the original `head` after the head itself was removed.

## 3. Brute force
Count the length L, then walk to node L − n − 1 and unlink its successor (with a special case for the head). Time O(L), two passes; space O(1) [Certain].

**Common wrong turn here:** an off-by-one between "n-th from the end" and the index from the start (it is L − n, 0-based).

## 4. Target complexity
O(L) time in one pass, O(1) space [Certain].

**Common wrong turn here:** storing all nodes in a list to index backwards (O(L) space).

## 5. Redundancy
> The counting pass walks the whole list only to learn its length, though a second pointer started n nodes ahead reaches the end exactly when the first reaches the node before the target.

**Common wrong turn here:** "two passes are slow"; both are O(L), the point is the gap idea.

## 6. Tool and invariant
> Start both pointers at a dummy node before the head and move `fast` n + 1 steps first; then move both until `fast` is `None`, keeping the gap at n + 1, so `slow` stops on the node just before the one to delete.

**Common wrong turn here:** a gap of n instead of n + 1, which stops on the node to delete instead of its predecessor.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `dummy = ListNode(0, head)`; `slow = fast = dummy`.
2. Move `fast` n + 1 steps.
3. Move both until `fast` is `None`; then `slow.next = slow.next.next`.
4. Return `dummy.next`.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3, 4, 5], n = 2` | `[1, 2, 3, 5]` | the ordinary case |
| `head = [1], n = 1` | `[]` | the only node |
| `head = [1, 2], n = 1` | `[1]` | the last node |
| `head = [1, 2], n = 2` | `[2]` | the head |
| `head = [1, 2, 3], n = 3` | `[2, 3]` | the head of a longer list |

**Common wrong turn here:** testing without removing the head, where the dummy node is not needed and its absence goes unnoticed.

## If you got stuck
- **At step 3:** a comprehension gap. Convert "2nd from the end of 5 nodes" to an index from the start.
- **At step 5:** the real algorithmic difficulty here is small: a fixed gap turns "from the end" into "when the leader hits the end".
- **At step 7:** an implementation problem. Use a dummy node and a gap of n + 1.
