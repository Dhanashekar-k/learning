# 2033. Minimum Operations to Make a Uni-Value Grid: model 7-step loop

[LeetCode 2033](https://leetcode.com/problems/minimum-operations-to-make-a-uni-value-grid/) · Day 40 (mixed review) · Tools allowed: Days 1 to 40 (sorting and the median, Days 13 and 15).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ m · n ≤ 10^5; 1 ≤ x, grid values ≤ 10^4 [Likely].
- Sorting is O(N log N); a counting pass over values is O(N + V) [Certain].

**Common wrong turn here:** targeting the mean, which minimises squared distance, not absolute distance.

## 2. Contract
- **Input:** `grid`, x; one operation adds or subtracts x from one cell.
- **Output:** the minimum operations to make every cell equal, or −1 if impossible [Certain].
- **Edge cases the output must handle:**
  - cells with different remainders mod x (−1);
  - a single cell (0);
  - an even number of cells (any value between the two middle ones works).

**Common wrong turn here:** checking remainders only against the first cell's neighbours.

## 3. Brute force
If all remainders agree, try every target t from min to max with the same remainder and sum |v − t| / x. Time O(N · (max − min) / x), space O(N) [Certain].

**Common wrong turn here:** trying targets outside the value range, which is never better.

## 4. Target complexity
O(N log N), or O(N + V) with counting [Certain].

**Common wrong turn here:** binary search on the target with a convexity argument, which works but is more than needed.

## 5. Redundancy
> Trying every target recomputes the full sum each time, though the sum of absolute deviations is minimised at a median, and the median is itself a grid value, so it has the common remainder.

**Common wrong turn here:** "targets are many" without the median property.

## 6. Tool and invariant
> If every value has the same remainder mod x, the answer is Σ |v − median| / x; moving the target one step of x away from the median never decreases the number of values on the far side, so it cannot help.

**Common wrong turn here:** dividing before summing with values that do not share the remainder (the check must come first).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Flatten; if any value differs in `v % x` from the first, return −1.
2. Sort; take the middle element.
3. Return the summed distances divided by x.

| Input | Expected | What it catches |
|---|---|---|
| `grid = [[2, 4], [6, 8]], x = 2` | `4` | the ordinary case |
| `grid = [[1, 5], [2, 3]], x = 1` | `5` | x = 1 |
| `grid = [[1, 2], [3, 4]], x = 2` | `-1` | mixed remainders |
| `grid = [[5]], x = 3` | `0` | one cell |
| `grid = [[1, 1], [1, 1]], x = 7` | `0` | already equal |
| `grid = [[2, 8]], x = 3` | `2` | even count, either middle works |

**Common wrong turn here:** no mixed-remainder test.

## If you got stuck
- **At step 3:** a comprehension gap. Try targets 4 and 6 in the first test.
- **At step 5:** the real algorithmic difficulty here is small: absolute deviation is minimised at the median.
- **At step 7:** an implementation problem. Check remainders before anything else.
