# 973. K Closest Points to Origin: model 7-step loop

[LeetCode 973](https://leetcode.com/problems/k-closest-points-to-origin/) · Day 18, core · Tools allowed: Days 1 to 18 (heaps, Day 18; quickselect, Day 15).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^4 points; coordinates within ±10^4; `1 ≤ k ≤ n`; the answer may be returned in any order [Likely].
- Sorting is O(n log n) and passes; a heap gives O(n log k). Squared distances (up to 2·10^8) avoid square roots and floating point [Certain].

**Common wrong turn here:** computing `sqrt`, which is slower and introduces rounding for no benefit.

## 2. Contract
- **Input:** `points` and k.
- **Output:** any k points with the smallest Euclidean distances to the origin; when distances tie at the boundary, any valid choice is accepted [Likely].
- **Edge cases the output must handle:**
  - k = n (all points);
  - ties in distance;
  - the origin itself.

**Common wrong turn here:** expecting one specific order and comparing outputs exactly.

## 3. Brute force
Sort all points by squared distance and take the first k. Time O(n log n), space O(n) [Certain].

**Common wrong turn here:** sorting by `x + y` or `|x| + |y|`.

## 4. Target complexity
O(n log k) (or expected O(n)) [Certain].

**Common wrong turn here:** a min-heap of all points popped k times; correct, but O(n + k log n) and more memory.

## 5. Redundancy
> Sorting orders all n points, though only the k closest must be kept, and among those only the farthest matters when deciding whether a new point gets in.

**Common wrong turn here:** "sorting is too much" without the bounded-candidate idea.

## 6. Tool and invariant
> A max-heap (keys `−distance`) of size k holding the k closest points so far: a new point replaces the top whenever it is closer than the farthest kept point.

**Common wrong turn here:** a min-heap of size k, which keeps the k farthest.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `heap = []`.
2. For each point with `d = x² + y²`: push `(−d, x, y)`; if the size exceeds k, pop.
3. Return the points left in the heap.

| Input | Expected | What it catches |
|---|---|---|
| `points = [[1, 3], [-2, 2]], k = 1` | `[[-2, 2]]` | the ordinary case |
| `points = [[3, 3], [5, -1], [-2, 4]], k = 2` | `[[3, 3], [-2, 4]]` | a larger set |
| `points = [[0, 0]], k = 1` | `[[0, 0]]` | the origin |
| `points = [[1, 0], [0, 1], [2, 2]], k = 2` | `[[1, 0], [0, 1]]` | two at equal distance |
| `points = [[-5, 4], [4, 6], [2, -1]], k = 3` | `[[-5, 4], [4, 6], [2, -1]]` | k = n |

**Common wrong turn here:** comparing the output order exactly; the checker accepts any order and any valid tie choice.

## If you got stuck
- **At step 3:** a comprehension gap. Compute the squared distances of the second test.
- **At step 5:** the real algorithmic difficulty here is small: it is Kth Largest with a distance key, inverted.
- **At step 7:** an implementation problem. Negate the distance to get a max-heap; no square roots.
