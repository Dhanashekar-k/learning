# Search in 2D matrix - II: model 7-step loop

[Search a 2D Matrix II (LeetCode 240, Striver A2Z item)](https://leetcode.com/problems/search-a-2d-matrix-ii/) · Day 10, optional · Tools allowed: Days 1 to 10 (binary search on boundaries, Day 10); matrices, Day 7

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ m, n ≤ 300; rows and columns each sorted ascending [Likely].
- The staircase walk is O(m + n) [Certain].

**Common wrong turn here:** flattening into one sorted array (rows do not continue each other here).

## 2. Contract
- **Input:** `matrix`, `target`.
- **Output:** `True` if target is present [Certain].
- **Edge cases the output must handle:**
  - target smaller than all;
  - target in a corner;
  - one row or one column.

**Common wrong turn here:** assuming each row starts after the previous row ends (that is LeetCode 74).

## 3. Brute force
Scan every cell. Time O(m · n), space O(1) [Certain].

**Common wrong turn here:** none: the scan is correct.

## 4. Target complexity
O(m + n) [Certain].

**Common wrong turn here:** binary search in every row, O(m log n), worse when m ≈ n.

## 5. Redundancy
> Scanning every cell ignores that from the top-right corner each comparison rules out a whole row or a whole column.

**Common wrong turn here:** not naming the corner choice.

## 6. Tool and invariant
> Start at the top-right; if the value is larger than target, the whole column below is too, so move left; if smaller, the row to the left is too, so move down.

**Common wrong turn here:** starting at the top-left, where both moves increase the value.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. r = 0, c = n − 1.
2. Move left or down by comparison.
3. Return True on a hit, False when out of bounds.

| Input | Expected | What it catches |
|---|---|---|
| `matrix = [[1, 4, 7, 11, 15], [2, 5, 8, 12, 19], [3, 6, 9, 16, 22], [10, 13, 14, 17, 24], [18, 21, 23, 26, 30]], target = 5` | `True` | the ordinary case |
| `matrix = [[1, 4, 7, 11, 15], [2, 5, 8, 12, 19], [3, 6, 9, 16, 22], [10, 13, 14, 17, 24], [18, 21, 23, 26, 30]], target = 20` | `False` | absent |
| `matrix = [[5]], target = 5` | `True` | one cell |
| `matrix = [[1, 2, 3]], target = 0` | `False` | smaller than all |

**Common wrong turn here:** no single-row test.

## If you got stuck
- **At step 3:** a comprehension gap. Walk the first test from the top-right corner.
- **At step 5:** the real algorithmic difficulty. What does one comparison rule out?
- **At step 7:** an implementation problem. Start where one move increases and the other decreases.
