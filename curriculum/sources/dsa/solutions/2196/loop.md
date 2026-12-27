# 2196. Create Binary Tree From Descriptions: model 7-step loop

[LeetCode 2196](https://leetcode.com/problems/create-binary-tree-from-descriptions/) · Test 7, cold · Best tool: hash map of nodes plus a set of children to find the root (Days 3 and 16).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(descriptions) ≤ 10^4; values 1 to 10^5, distinct; the descriptions form a valid binary tree [Likely].
- One pass with a dict is O(n) [Certain].

**Common wrong turn here:** assuming the first description's parent is the root.

## 2. Contract
- **Input:** `descriptions[i] = [parent, child, isLeft]`.
- **Output:** the root of the tree built from these links [Certain].
- **Edge cases the output must handle:**
  - a single description;
  - descriptions in any order (children before parents);
  - a deep chain.

**Common wrong turn here:** creating a new node object each time a value appears.

## 3. Brute force
Build nodes, then for each candidate parent value scan all descriptions to check it is never a child. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** checking candidates among children only.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** computing depths to find the root.

## 5. Redundancy
> Scanning all descriptions per candidate repeats lookups, though a set of all child values answers "is this a child?" in O(1), and the root is the one parent value missing from it.

**Common wrong turn here:** "scans repeat" without the child set.

## 6. Tool and invariant
> `nodes[v]` returns the single node for value v (created on first sight); each description attaches the child on the stated side; the root is the unique parent value not in `children`.

**Common wrong turn here:** isLeft as a boolean versus 1/0: test `if isLeft`.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Dict of nodes; set of child values.
2. Attach each link.
3. Return the node whose value is a parent but not a child.

| Input | Expected | What it catches |
|---|---|---|
| `descriptions = [[20, 15, 1], [20, 17, 0], [50, 20, 1], [50, 80, 0], [80, 19, 1]]` | `[50, 20, 80, 15, 17, 19]` | the ordinary case |
| `descriptions = [[1, 2, 1], [2, 3, 0], [3, 4, 1]]` | `[1, 2, None, None, 3, 4]` | a zig-zag chain |
| `descriptions = [[5, 6, 0]]` | `[5, None, 6]` | one right link |
| `descriptions = [[2, 1, 1], [3, 2, 1]]` | `[3, 2, None, 1]` | child listed before its parent |
| `descriptions = [[7, 8, 1], [7, 9, 0]]` | `[7, 8, 9]` | both children |

**Common wrong turn here:** no out-of-order test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first test.
- **At step 5:** the real algorithmic difficulty here is small: the root is never a child.
- **At step 7:** an implementation problem. One node object per value.
