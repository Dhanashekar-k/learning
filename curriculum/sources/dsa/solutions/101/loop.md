# 101. Symmetric Tree: model 7-step loop

[LeetCode 101](https://leetcode.com/problems/symmetric-tree/) · Day 16, optional · Tools allowed: Days 1 to 16 (tree depth-first search, Day 16)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 to 1000 nodes; values within ±100 [Likely].
- One simultaneous traversal of both halves is O(n) [Certain].

**Common wrong turn here:** comparing the left subtree with the right subtree directly (it must be compared with the mirror).

## 2. Contract
- **Input:** `root`.
- **Output:** `True` if the tree is a mirror image of itself [Certain].
- **Edge cases the output must handle:**
  - one node;
  - same values but different shapes;
  - a missing child on one side only.

**Common wrong turn here:** checking only that each level's values read the same both ways (shape matters too).

## 3. Brute force
Build the level-order list with None placeholders and check every level reads as a palindrome. Time O(n), space O(n) [Certain].

**Common wrong turn here:** dropping None placeholders, which hides shape differences.

## 4. Target complexity
O(n) time, O(h) space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Materialising every level stores the whole tree, though comparing the left subtree with the mirror of the right subtree pairwise needs only the two current nodes.

**Common wrong turn here:** no time redundancy; the gain is memory.

## 6. Tool and invariant
> mirror(a, b) holds when both are None, or both exist with equal values and mirror(a.left, b.right) and mirror(a.right, b.left).

**Common wrong turn here:** pairing a.left with b.left.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. mirror(root.left, root.right).
2. Base cases for None.
3. Recurse on the crossed pairs.

| Input | Expected | What it catches |
|---|---|---|
| `root = [1, 2, 2, 3, 4, 4, 3]` | `True` | the ordinary case |
| `root = [1, 2, 2, None, 3, None, 3]` | `False` | same values, different shape |
| `root = [1]` | `True` | one node |
| `root = [1, 2, 3]` | `False` | different values |

**Common wrong turn here:** no shape-difference test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the mirror of the first tree.
- **At step 5:** the real algorithmic difficulty. Which pairs of nodes must match?
- **At step 7:** an implementation problem. Cross the children in the recursive calls.
