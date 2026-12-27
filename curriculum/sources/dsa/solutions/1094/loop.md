# 1094. Car Pooling: model 7-step loop

[LeetCode 1094](https://leetcode.com/problems/car-pooling/) · Day 6, core · Tools allowed: Days 1 to 6 (difference arrays).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 1000 trips; 1 to 100 passengers each; locations `0 ≤ from < to ≤ 1000`; capacity up to 10^5 [Likely].
- Checking every location against every trip is 1001 × 1000 ≈ 10^6 steps, which already fits; the small coordinate range is what makes a difference array natural [Certain].

**Common wrong turn here:** missing that locations are small integers, which allows an array indexed by location.

## 2. Contract
- **Input:** `trips`, each `[numPassengers, from, to]`, and `capacity`; the car drives in one direction.
- **Output:** `True` if the number on board never exceeds `capacity` [Certain].
- **Edge cases the output must handle:**
  - a drop-off and a pick-up at the same location (passengers leave at `to` before new ones board);
  - one trip larger than the capacity;
  - overlapping trips that are fine separately but not together;
  - a trip spanning the whole range.

**Common wrong turn here:** counting passengers as still on board at their `to` location.

## 3. Brute force
For every location x, add the passengers of every trip with `from ≤ x < to`; fail if any total exceeds capacity. Time O(L·T) with L = 1001 locations, space O(1) [Certain].

**Common wrong turn here:** using `from ≤ x ≤ to`, which makes back-to-back trips collide.

## 4. Target complexity
O(T + L) with a difference array; O(T log T) with sorted events if coordinates were large [Certain].

**Common wrong turn here:** thinking the brute force must be replaced because it is "quadratic"; at these sizes it fits, but the difference array is the reusable tool.

## 5. Redundancy
> The brute force re-adds every trip's passengers at every location it covers, though a trip changes the load only where it starts and where it ends.

**Common wrong turn here:** "it loops over locations without passengers", which is not where the time goes.

## 6. Tool and invariant
> A difference array where `diff[x]` is the net change in passengers at location x (`+p` at `from`, `−p` at `to`); its running prefix sum at x is exactly the load while driving from x to x + 1.

**Common wrong turn here:** subtracting at `to + 1` (the closed-interval habit), which keeps passengers on board one stop too long.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `diff = [0] * 1001`.
2. For each trip `(p, a, b)`: `diff[a] += p`, `diff[b] -= p`.
3. Walk x from 0 to 1000 with a running sum; if it exceeds `capacity`, return `False`.
4. Return `True`.

| Input | Expected | What it catches |
|---|---|---|
| `trips = [[2, 1, 5], [3, 3, 7]], capacity = 4` | `False` | overlap exceeds capacity |
| `trips = [[2, 1, 5], [3, 3, 7]], capacity = 5` | `True` | the same trips fit a larger car |
| `trips = [[2, 1, 5], [3, 5, 7]], capacity = 3` | `True` | drop-off before pick-up at location 5 |
| `trips = [[3, 2, 7], [3, 7, 9], [8, 3, 9]], capacity = 11` | `True` | back-to-back trips under a long one |
| `trips = [[9, 0, 1], [3, 3, 7]], capacity = 4` | `False` | one trip alone is too big |
| `trips = [[1, 0, 1000]], capacity = 1` | `True` | full range, exactly at capacity |

**Common wrong turn here:** checking only the locations where trips start; that suffices for correctness, but forgetting to apply the drop-offs at the same point first breaks it.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the trips as intervals on a line and mark the load in each gap between locations.
- **At step 5:** the real algorithmic difficulty. The lesson's mirror image of prefix sums: "add to every element of a range" becomes two point updates plus one prefix sum at the end.
- **At step 7:** an implementation problem. Half-open intervals: `+p` at `from`, `−p` at `to`.
