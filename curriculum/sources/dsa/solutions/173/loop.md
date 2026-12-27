# 173. Binary Search Tree Iterator: model 7-step loop

[LeetCode 173](https://leetcode.com/problems/binary-search-tree-iterator/) · Day 45, optional · Tools allowed: Days 1 to 45 (design: composing structures, Day 45)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 nodes and 10^5 calls; next is only called when an element remains [Likely].
- Follow-up: amortised O(1) per call with O(h) memory [Certain].

**Common wrong turn here:** recursion inside next (depth up to 10^5 on a chain).

## 2. Contract
- **Input:** BSTIterator(root); calls next(), hasNext().
- **Output:** the BST's values in increasing order, one per next [Certain].
- **Edge cases the output must handle:**
  - left chain;
  - right chain;
  - one node.

**Common wrong turn here:** returning preorder.

## 3. Brute force
Store the whole inorder sequence in the constructor (iteratively). Time O(n) setup, O(1) per call, space O(n) [Certain].

**Common wrong turn here:** recursive inorder on a 10^5 chain.

## 4. Target complexity
Amortised O(1) per call, O(h) space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Storing all values uses O(n) memory, though inorder only needs the stack of pending ancestors: the leftmost path of the unvisited part.

**Common wrong turn here:** not naming the pending-ancestor stack.

## 6. Tool and invariant
> The stack holds, from top to bottom, the next node to return and the ancestors whose left subtrees are being visited; after popping a node, push the left spine of its right child.

**Common wrong turn here:** pushing the right child alone instead of its whole left spine.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Constructor pushes the left spine of root.
2. next pops, pushes the left spine of the popped node's right child, returns its value.
3. hasNext checks the stack.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["BSTIterator", "next", "next", "hasNext", "next", "hasNext", "next", "hasNext", "next", "hasNext"], args = [[[7, 3, 15, None, None, 9, 20]], [], [], [], [], [], [], [], [], []]` | `[None, 3, 7, True, 9, True, 15, True, 20, False]` | the ordinary case |
| `ops = ["BSTIterator", "next", "hasNext"], args = [[[1]], [], []]` | `[None, 1, False]` | one node |
| `ops = ["BSTIterator", "next", "next", "next"], args = [[[3, 2, None, 1]], [], [], []]` | `[None, 1, 2, 3]` | left chain |
| `ops = ["BSTIterator", "next", "next", "next", "hasNext"], args = [[[1, None, 2, None, 3]], [], [], [], []]` | `[None, 1, 2, 3, False]` | right chain |

**Common wrong turn here:** no chain test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the stack for the first test after each next.
- **At step 5:** the real algorithmic difficulty. What does inorder still owe after visiting a node?
- **At step 7:** an implementation problem. Push the whole left spine.
