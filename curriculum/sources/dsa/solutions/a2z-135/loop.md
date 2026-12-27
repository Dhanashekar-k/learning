# Postorder Traversal: model 7-step loop

[Postorder Traversal (LeetCode 145, Striver A2Z item)](https://leetcode.com/problems/binary-tree-postorder-traversal/) · Day 16, optional · Tools allowed: Days 1 to 16 (tree depth-first search, Day 16)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 ≤ nodes ≤ 100; values within ±100 [Likely].
- Every traversal visits each node once: O(n) [Certain].

**Common wrong turn here:** mixing up the position of the node visit relative to the two subtrees.

## 2. Contract
- **Input:** `root`.
- **Output:** the node values in postorder order [Certain].
- **Edge cases the output must handle:**
  - empty tree ([]);
  - a left-only chain;
  - a right-only chain.

**Common wrong turn here:** returning nodes instead of values.

## 3. Brute force
Plain recursion. Time O(n), space O(h) recursion [Certain].

**Common wrong turn here:** recursing on a deep tree without raising the limit (not an issue at 100 nodes).

## 4. Target complexity
O(n) time; O(h) space with a stack, O(1) with Morris threading [Certain].

**Common wrong turn here:** nothing faster: every node is output.

## 5. Redundancy
> The recursion's call stack holds the path of pending ancestors, which an explicit stack can hold instead, making the traversal iterative and removing the recursion limit.

**Common wrong turn here:** claiming a time improvement; the gain is control over memory and depth.

## 6. Tool and invariant
> The explicit stack holds exactly the work still pending for postorder order, so popping it reproduces the recursive visiting sequence.

**Common wrong turn here:** pushing children in the wrong order for the stack's last-in-first-out behaviour.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Write the recursive version and mark where the visit happens.
2. Replace the call stack with an explicit one.
3. Collect values in visiting order.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, None, 2, 3]` | `[3, 2, 1]` | the ordinary case |
| `root = []` | `[]` | empty |
| `root = [1]` | `[1]` | one node |
| `root = [1, 2, 3, 4, 5, None, 8, None, None, 6, 7, 9]` | `[4, 6, 7, 5, 2, 9, 8, 3, 1]` | larger tree |

**Common wrong turn here:** no empty-tree test.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the recursion on [1, None, 2, 3].
- **At step 5:** the real algorithmic difficulty. What does each frame of the call stack remember?
- **At step 7:** an implementation problem. Push right before left when you pop in preorder.
