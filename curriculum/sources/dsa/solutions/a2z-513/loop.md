# Most stones removed with same row or column: model 7-step loop

[Most Stones Removed with Same Row or Column (LeetCode 947, Striver A2Z item)](https://leetcode.com/problems/most-stones-removed-with-same-row-or-column/) · Day 25, optional · Tools allowed: Days 1 to 25 (union-find and Dijkstra, Day 25)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 1000 stones at distinct points, coordinates up to 10^4 [Likely].
- The answer is n − components; components cost O(n²) by graph search or O(n α) by union-find on rows and columns [Certain].

**Common wrong turn here:** greedily removing the stone with the most partners.

## 2. Contract
- **Input:** `stones`.
- **Output:** the maximum number of stones that can be removed [Certain].
- **Edge cases the output must handle:**
  - one stone (0);
  - no two stones share a line (0);
  - a chain linking all stones.

**Common wrong turn here:** removing a stone that shares nothing with remaining stones.

## 3. Brute force
Search over subsets: best(S) = max over removable stones s of 1 + best(S − s), memoised. Time O(2^n · n²), space O(2^n) [Certain].

**Common wrong turn here:** memoising on the count of stones instead of the set.

## 4. Target complexity
O(n α(n)) [Certain].

**Common wrong turn here:** O(n²) by graph search (fine at n = 1000).

## 5. Redundancy
> The subset search tries removal orders, though the answer depends only on how stones group into components: each component can be cut down to exactly one stone.

**Common wrong turn here:** not naming components.

## 6. Tool and invariant
> Union each stone's row node with its column node; stones in one union-find set form one component, and the answer is n − number of distinct sets containing stones.

**Common wrong turn here:** using the same key space for rows and columns (row 3 and column 3 would merge).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Keys: row r and column ~c.
2. Union find(r) with find(~c) for each stone.
3. Return n − number of distinct roots of the stones' rows.

| Input | Expected | What it catches |
|---|---|---|
| `stones = [[0, 0], [0, 1], [1, 0], [1, 2], [2, 1], [2, 2]]` | `5` | one component |
| `stones = [[0, 0], [0, 2], [1, 1], [2, 0], [2, 2]]` | `3` | two components |
| `stones = [[0, 0]]` | `0` | one stone |
| `stones = [[0, 0], [1, 1]]` | `0` | no shared lines |

**Common wrong turn here:** no test with isolated stones.

## If you got stuck
- **At step 3:** a comprehension gap. Group the stones of the second test.
- **At step 5:** the real algorithmic difficulty. How many stones must stay in each group?
- **At step 7:** an implementation problem. Separate row keys from column keys.
