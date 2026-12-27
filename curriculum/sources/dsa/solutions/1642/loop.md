# 1642. Furthest Building You Can Reach: model 7-step loop

[LeetCode 1642](https://leetcode.com/problems/furthest-building-you-can-reach/) · Test 3, cold · Best tool: greedy with a min-heap, taught on Day 18 (binary search on the answer, Day 11, also works).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 buildings; heights up to 10^6; bricks up to 10^9; ladders up to n [Likely].
- Trying every ladder-or-bricks assignment is 2^(climbs): impossible. O(n log n) is the target [Certain].

**Common wrong turn here:** using ladders on the first climbs met, greedily in time order.

## 2. Contract
- **Input:** `heights`, `bricks`, `ladders`.
- **Output:** the largest index reachable from index 0, moving one building at a time; going down or level is free; a climb of d costs d bricks or one ladder [Certain].
- **Edge cases the output must handle:**
  - no climbs at all (reach the end);
  - no bricks and no ladders;
  - more ladders than climbs.

**Common wrong turn here:** charging for downward moves.

## 3. Brute force
Explore every choice of bricks or ladder at every climb, recursively, and return the furthest index any branch reaches. Time O(2^c) for c climbs, space O(n) [Certain].

**Common wrong turn here:** stopping a branch early when bricks run out even though a ladder remains.

## 4. Target complexity
O(n log L) with L ladders [Certain].

**Common wrong turn here:** re-sorting all climbs at every step (O(n^2 log n)).

## 5. Redundancy
> The brute force decides each climb when it happens, though for any prefix the best plan is simply to put ladders on its L largest climbs and pay bricks for the rest, so only the choice of which climbs are largest matters.

**Common wrong turn here:** "too many choices" without the "ladders on the largest climbs" rule.

## 6. Tool and invariant
> Walk forward pushing each climb into a min-heap of ladder climbs; when the heap holds more than L climbs, pop the smallest and pay for it with bricks; the first time bricks go negative, the previous index is the answer.

**Common wrong turn here:** paying bricks for the current climb instead of the smallest climb so far.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `heap = []`.
2. For i from 0 to n − 2 with `d = h[i + 1] − h[i] > 0`: push d; if `len(heap) > ladders`, `bricks −= heappop(heap)`; if `bricks < 0`, return i.
3. Return n − 1.

| Input | Expected | What it catches |
|---|---|---|
| `heights = [4, 2, 7, 6, 9, 14, 12], bricks = 5, ladders = 1` | `4` | the ordinary case |
| `heights = [4, 12, 2, 7, 3, 18, 20, 3, 19], bricks = 10, ladders = 2` | `7` | ladders saved for the big climbs |
| `heights = [14, 3, 19, 3], bricks = 17, ladders = 0` | `3` | bricks only |
| `heights = [1, 2], bricks = 0, ladders = 0` | `0` | stuck at once |
| `heights = [5, 4, 3], bricks = 0, ladders = 0` | `2` | downhill is free |

**Common wrong turn here:** no test where the first climb is small and a later one huge.

## If you got stuck
- **At step 3:** a comprehension gap. Walk the first test by hand, choosing where the ladder goes.
- **At step 5:** the real algorithmic difficulty. For a fixed target index, ladders belong on the largest climbs; a min-heap keeps the current largest L.
- **At step 7:** an implementation problem. Pay for the smallest climb in the heap, and return i (not i + 1) when bricks go negative.
