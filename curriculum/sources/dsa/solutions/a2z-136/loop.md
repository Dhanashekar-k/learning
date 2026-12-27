# Pre, Post, Inorder in one traversal: model 7-step loop

[Pre, Post, Inorder in one traversal (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/pre,-post,-inorder-in-one-traversal) · Day 16, optional · Tools allowed: Days 1 to 16 (tree depth-first search, Day 16)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `treeTraversal(self, root)` returning [inorder, preorder, postorder] [Unclear]; the site's order of the three lists may differ.

## 1. Constraints
- 1 to 10^5 nodes [Unclear].
- One stack pass with a visit counter, O(n) [Certain].

**Common wrong turn here:** running three separate traversals (correct, but not what is asked).

## 2. Contract
- **Input:** `root`.
- **Output:** the inorder, preorder and postorder value lists [Certain].
- **Edge cases the output must handle:**
  - one node;
  - a left chain;
  - a right chain.

**Common wrong turn here:** returning the lists in another order without saying so.

## 3. Brute force
Three separate recursive traversals. Time O(n), space O(h) [Certain].

**Common wrong turn here:** recursing on a 10^5-deep chain.

## 4. Target complexity
O(n) in one pass, O(h) stack [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Three traversals visit every node three times in three passes, though one stack of (node, state) pairs meets each node three times in one pass: before its left subtree (preorder), between subtrees (inorder) and after both (postorder).

**Common wrong turn here:** not naming the visit state.

## 6. Tool and invariant
> Stack entries are (node, state); state 1 records preorder and pushes the left child, state 2 records inorder and pushes the right child, state 3 records postorder.

**Common wrong turn here:** incrementing the state after pushing the child, so the parent is popped first.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Push (root, 1).
2. Pop, record by state, push the node back with state + 1 and then the child.
3. Return the three lists.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 2, 3, 4, 5, 6, 7]` | `[[4, 2, 5, 1, 6, 3, 7], [1, 2, 4, 5, 3, 6, 7], [4, 5, 2, 6, 7, 3, 1]]` | the ordinary case |
| `root = [1]` | `[[1], [1], [1]]` | one node |
| `root = [1, 2, None, 3]` | `[[3, 2, 1], [1, 2, 3], [3, 2, 1]]` | left chain |
| `root = [1, None, 2]` | `[[1, 2], [1, 2], [2, 1]]` | right child only |

**Common wrong turn here:** no single-node test.

## If you got stuck
- **At step 3:** a comprehension gap. When does recursion pass through a node for each order?
- **At step 5:** the real algorithmic difficulty. What three moments does each node have?
- **At step 7:** an implementation problem. Push the node back before its child.
