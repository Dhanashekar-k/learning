# 337. House Robber III: model 7-step loop

[LeetCode 337](https://leetcode.com/problems/house-robber-iii/) · Day 44 · Tools allowed: Days 1 to 44 (DP on trees, Day 44).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 to 10^4 nodes; values 0 to 10^4 [Likely].
- Plain recursion that looks at grandchildren repeats subtrees exponentially; a post-order DP is O(n); depth can reach 10^4 [Certain].

**Common wrong turn here:** robbing alternate levels, which fails when the best set mixes levels.

## 2. Contract
- **Input:** `root`.
- **Output:** the most money from a set of nodes with no parent-child pair both chosen [Certain].
- **Edge cases the output must handle:**
  - one node;
  - a path-shaped tree;
  - a best answer that skips two levels in a row.

**Common wrong turn here:** forbidding grandparent-grandchild pairs (only direct links are forbidden).

## 3. Brute force
`rob(node) = max(node.val + rob of grandchildren, rob(left) + rob(right))` by plain recursion. Time exponential, space O(h) [Certain].

**Common wrong turn here:** memoising by node value instead of node identity.

## 4. Target complexity
O(n) time, O(h) space [Certain].

**Common wrong turn here:** BFS by level.

## 5. Redundancy
> The recursion evaluates each grandchild subtree from two different ancestors, though each subtree needs only two numbers (best with its root robbed, best with its root skipped), which its parent combines in O(1).

**Common wrong turn here:** "subtrees repeat" without the two-value summary.

## 6. Tool and invariant
> Post-order returns (take, skip) per node: `take = val + skip(L) + skip(R)`, `skip = max(L) + max(R)`; the answer is max at the root.

**Common wrong turn here:** `skip = take(L) + take(R)`, which forces the children to be robbed.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Iterative post-order (explicit stack) storing (take, skip) per node.
2. Combine children as above.
3. Return max(take, skip) at the root.

| Input | Expected | What it catches |
|---|---|---|
| `root = [3, 2, 3, None, 3, None, 1]` | `7` | the ordinary case |
| `root = [3, 4, 5, 1, 3, None, 1]` | `9` | children beat root |
| `root = [5]` | `5` | one node |
| `root = [1, 2]` | `2` | child alone |
| `root = [4, 1, None, 2, None, 3]` | `7` | skip two levels |

**Common wrong turn here:** no test that skips two levels in a row.

## If you got stuck
- **At step 3:** a comprehension gap. Choose the houses in the second test.
- **At step 5:** the real algorithmic difficulty. What two numbers does a parent need from each child?
- **At step 7:** an implementation problem. skip takes the max of each child's pair.
