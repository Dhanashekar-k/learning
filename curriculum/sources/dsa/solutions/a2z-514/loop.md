# Number of islands II: model 7-step loop

[Number of Islands II (LeetCode 305, Striver A2Z item)](https://leetcode.com/problems/number-of-islands-ii/) · Day 25, optional · Tools allowed: Days 1 to 25 (union-find and Dijkstra, Day 25)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ m, n, m · n ≤ 10^4; up to 10^4 positions, possibly repeated [Likely].
- Recounting after each addition is O(k · m · n) = 10^8; union-find is O(k α) [Certain].

**Common wrong turn here:** recounting the grid after each addition.

## 2. Contract
- **Input:** m, n, `positions`.
- **Output:** the island count after each addition [Certain].
- **Edge cases the output must handle:**
  - the same cell added twice (count unchanged);
  - a cell joining three islands;
  - a 1 × 1 grid.

**Common wrong turn here:** incrementing the count for a repeated position.

## 3. Brute force
After each addition, count islands with a full traversal. Time O(k · m · n), space O(m · n) [Certain].

**Common wrong turn here:** not resetting the visited grid between counts.

## 4. Target complexity
O(k α(m · n)) [Certain].

**Common wrong turn here:** nothing faster: each addition must be processed.

## 5. Redundancy
> Recounting re-traverses land that did not change, though a new cell only changes the count by 1 minus the number of distinct islands it touches, which union-find tracks.

**Common wrong turn here:** not naming the local change.

## 6. Tool and invariant
> count = number of union-find roots among land cells; adding a cell adds 1, and each successful union with a neighbour's root subtracts 1.

**Common wrong turn here:** subtracting once per land neighbour instead of once per successful union.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. parent dict for land cells; count = 0.
2. For a new cell: count += 1, union with each land neighbour, count −= 1 per successful union.
3. Append count (unchanged for a repeat).

| Input | Expected | What it catches |
|---|---|---|
| `m = 3, n = 3, positions = [[0, 0], [0, 1], [1, 2], [2, 1]]` | `[1, 1, 2, 3]` | the ordinary case |
| `m = 1, n = 1, positions = [[0, 0]]` | `[1]` | one cell |
| `m = 1, n = 3, positions = [[0, 0], [0, 2], [0, 1]]` | `[1, 2, 1]` | a bridge joins two islands |
| `m = 2, n = 2, positions = [[0, 0], [0, 0]]` | `[1, 1]` | repeated position |

**Common wrong turn here:** no repeated-position test.

## If you got stuck
- **At step 3:** a comprehension gap. Update the count by hand for the third test.
- **At step 5:** the real algorithmic difficulty. How much can one new cell change the count?
- **At step 7:** an implementation problem. Count successful unions, not neighbours.
