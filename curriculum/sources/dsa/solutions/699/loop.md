# 699. Falling Squares: model 7-step loop

[LeetCode 699](https://leetcode.com/problems/falling-squares/) · Day 41 · Tools allowed: Days 1 to 41 (segment tree with range assignment over compressed coordinates, Day 41).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 1000 squares; left edge up to 10^8, side up to 10^6 [Likely].
- Coordinates are too large for an array; compress to at most 2000 points. O(n^2) pairwise is 10^6 (fine here); a segment tree is O(n log n) [Certain].

**Common wrong turn here:** treating squares that only touch at an edge as stacked.

## 2. Contract
- **Input:** `positions[i] = [left, side]`; square i occupies [left, left + side) horizontally and lands on whatever is below.
- **Output:** after each drop, the height of the tallest stack so far [Certain].
- **Edge cases the output must handle:**
  - squares touching at an edge (not stacked);
  - a square landing across two stacks (it rests on the higher);
  - the answer never decreasing.

**Common wrong turn here:** reporting the current square's height instead of the running maximum.

## 3. Brute force
Compress all edges into elementary segments; keep a height per segment; for each square, take the maximum over its segments, add its side, and write that height to all its segments. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** inclusive right edges, which make touching squares overlap.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** a segment tree over the raw coordinate range (10^8).

## 5. Redundancy
> Writing the new height to every covered segment and scanning them all again is linear per square, though a segment tree over the compressed coordinates answers "max on a range" and "set a range to a value" in O(log n) each with lazy assignment.

**Common wrong turn here:** "updates repeat" without range assignment.

## 6. Tool and invariant
> Lazy segment tree over elementary segments: each node stores the max of its range and an optional pending assignment; a drop queries max on [l, r), then assigns max + side to [l, r).

**Common wrong turn here:** pushing lazy values down after reading children instead of before.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Compress all lefts and rights; map each square to segment indices [a, b).
2. For each square: h = query(a, b) + side; assign(a, b, h); best = max(best, h).
3. Return the running maxima.

| Input | Expected | What it catches |
|---|---|---|
| `positions = [[1, 2], [2, 3], [6, 1]]` | `[2, 5, 5]` | the ordinary case |
| `positions = [[100, 100], [200, 100]]` | `[100, 100]` | touching squares do not stack |
| `positions = [[1, 5]]` | `[5]` | one square |
| `positions = [[1, 2], [1, 3]]` | `[2, 5]` | exact stack |
| `positions = [[1, 2], [3, 2], [2, 2]]` | `[2, 2, 4]` | resting on two stacks |

**Common wrong turn here:** no touching-squares test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first test.
- **At step 5:** the real algorithmic difficulty. Range max plus range assignment over compressed coordinates.
- **At step 7:** an implementation problem. Half-open ranges; push lazies before recursing.
