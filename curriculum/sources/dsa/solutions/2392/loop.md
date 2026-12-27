# 2392. Build a Matrix With Conditions: model 7-step loop

[LeetCode 2392](https://leetcode.com/problems/build-a-matrix-with-conditions/) · Day 40 · Tools allowed: Days 1 to 40 (two topological sorts, Days 24 and 40).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2 ≤ k ≤ 400; up to 10^4 row conditions and 10^4 column conditions over the numbers 1..k [Likely].
- Two topological sorts are O(k + conditions); building the matrix is O(k^2) [Certain].

**Common wrong turn here:** trying to satisfy rows and columns together, when they are independent.

## 2. Contract
- **Input:** k, `rowConditions = [above, below]`, `colConditions = [left, right]`.
- **Output:** a k × k matrix containing each of 1..k exactly once and 0 elsewhere, with every row condition (above strictly in a higher row) and column condition (left strictly in an earlier column) satisfied; or `[]` if impossible. Any valid matrix is accepted [Certain].
- **Edge cases the output must handle:**
  - a cycle in either set of conditions (`[]`);
  - no conditions at all;
  - repeated conditions.

**Common wrong turn here:** placing several numbers in one row, which the one-per-row ordering avoids anyway but must still produce a valid matrix.

## 3. Brute force
Try every permutation of 1..k as the row order and as the column order, keep the first pair satisfying all conditions, and place the numbers. Time O((k!)^2 · conditions) in the worst case, space O(k^2) [Certain].

**Common wrong turn here:** testing only one permutation pair.

## 4. Target complexity
O(k^2 + conditions) [Certain].

**Common wrong turn here:** a DFS that does not detect cycles.

## 5. Redundancy
> Searching permutations ignores that row positions and column positions are constrained separately, and each set of conditions is a precedence order that a topological sort satisfies directly (or proves impossible by finding a cycle).

**Common wrong turn here:** "permutations are many" without separating rows from columns.

## 6. Tool and invariant
> Topologically sort 1..k under the row conditions and under the column conditions; if either has a cycle return `[]`; otherwise put number v at (row index of v, column index of v).

**Common wrong turn here:** forgetting numbers that appear in no condition (they still need a position).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `order(conds)`: Kahn's algorithm on 1..k; return None if not all are popped.
2. Get both orders; if either is None, return [].
3. Build the matrix from the positions.

| Input | Expected | What it catches |
|---|---|---|
| `k = 3, rowConditions = [[1, 2], [3, 2]], colConditions = [[2, 1], [3, 2]]` | `[[3, 0, 0], [0, 0, 1], [0, 2, 0]]` | the ordinary case (any valid matrix is accepted) |
| `k = 3, rowConditions = [[1, 2], [2, 3], [3, 1], [2, 3]], colConditions = [[2, 1]]` | `[]` | a cycle |
| `k = 2, rowConditions = [[1, 2]], colConditions = [[1, 2]]` | `[[1, 0], [0, 2]]` | both orders agree |
| `k = 2, rowConditions = [], colConditions = []` | `[[1, 0], [0, 2]]` | no conditions |
| `k = 2, rowConditions = [[1, 2], [2, 1]], colConditions = []` | `[]` | two-number cycle |

**Common wrong turn here:** comparing with one specific matrix; the checker validates any answer.

## If you got stuck
- **At step 3:** a comprehension gap. Check that the first expected matrix meets every condition.
- **At step 5:** the real algorithmic difficulty here is small: rows and columns are two independent orderings.
- **At step 7:** an implementation problem. Include every number 1..k in each sort.
