# 218. The Skyline Problem: model 7-step loop

[LeetCode 218](https://leetcode.com/problems/the-skyline-problem/) · Day 38 · Tools allowed: Days 1 to 38 (sweep line with a lazy-deletion max-heap, Day 38).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^4 buildings `[left, right, height]`, sorted by left; coordinates up to 2^31 − 1; heights ≥ 1 [Likely].
- Checking every building at every x-coordinate is O(n^2) = 10^8: too slow in Python. A sweep with a heap is O(n log n) [Certain].

**Common wrong turn here:** emitting a point at every building edge, including ones where the height does not change.

## 2. Contract
- **Input:** `buildings`.
- **Output:** the skyline as key points [x, height] where the outline's height changes, sorted by x, with no two consecutive points of the same height, ending with height 0 [Certain].
- **Edge cases the output must handle:**
  - adjacent buildings of equal height (merge into one segment);
  - identical buildings;
  - a short building inside a tall one.

**Common wrong turn here:** outputting [x, 3] twice for two touching buildings of height 3.

## 3. Brute force
Collect all edge coordinates; for each, take the maximum height of buildings with left ≤ x < right; emit a point whenever it differs from the previous height. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** using left ≤ x ≤ right, which keeps a building alive at its right edge.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** deleting arbitrary entries from a heap with `list.remove`, O(n) each.

## 5. Redundancy
> Recomputing the maximum height at every coordinate rescans all buildings, though at each x only a few buildings start or end, so a max-heap of active buildings (with ended ones removed lazily when they reach the top) gives the current height in O(log n).

**Common wrong turn here:** "scans repeat" without lazy deletion.

## 6. Tool and invariant
> Sweep the distinct x-coordinates; push buildings starting at x as (−height, right); pop from the top while its right ≤ x; the top (or 0) is the height on [x, next x), and a key point is emitted when it changes.

**Common wrong turn here:** processing ends before starts at the same x in a way that briefly drops to 0 and emits a false point.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. xs = sorted set of all lefts and rights; pointer into buildings.
2. For each x: push buildings with left == x; pop ended tops; read the height.
3. Append [x, h] when h differs from the last emitted height.

| Input | Expected | What it catches |
|---|---|---|
| `buildings = [[2, 9, 10], [3, 7, 15], [5, 12, 12], [15, 20, 10], [19, 24, 8]]` | `[[2, 10], [3, 15], [7, 12], [12, 0], [15, 10], [20, 8], [24, 0]]` | the ordinary case |
| `buildings = [[0, 2, 3], [2, 5, 3]]` | `[[0, 3], [5, 0]]` | touching equal heights merge |
| `buildings = [[1, 2, 1]]` | `[[1, 1], [2, 0]]` | one building |
| `buildings = [[1, 5, 3], [1, 5, 3]]` | `[[1, 3], [5, 0]]` | identical buildings |
| `buildings = [[1, 10, 2], [2, 3, 5]]` | `[[1, 2], [2, 5], [3, 2], [10, 0]]` | a tall building inside a long one |

**Common wrong turn here:** no test with touching equal heights.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first test and mark where the outline changes height.
- **At step 5:** the real algorithmic difficulty. Keep the active buildings in a heap; remove ended ones only when they surface.
- **At step 7:** an implementation problem. Push all starts at x before reading the height; compare with the last emitted height.
