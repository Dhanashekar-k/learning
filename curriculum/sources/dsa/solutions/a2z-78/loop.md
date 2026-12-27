# Minimize Max Distance to Gas Station: model 7-step loop

[Minimize Max Distance to Gas Station (LeetCode 774, Striver A2Z item)](https://leetcode.com/problems/minimize-max-distance-to-gas-station/) · Day 11, optional · Tools allowed: Days 1 to 11 (binary search on the answer, Day 11)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

LeetCode 774 is a premium problem; its limits were not checked [Unclear]. Answers within 10^-6 are accepted.

## 1. Constraints
- 10 ≤ n ≤ 2000; strictly increasing positions up to 10^8; 1 ≤ k ≤ 10^6 [Unclear].
- Adding stations one at a time with a heap is O(k log n); binary search on the real-valued answer is O(n log(range / ε)) [Certain].

**Common wrong turn here:** adding all k stations to the largest gap.

## 2. Contract
- **Input:** `stations`, k.
- **Output:** the smallest possible maximum gap after adding k stations anywhere on the line [Certain].
- **Edge cases the output must handle:**
  - one large gap;
  - equal gaps;
  - k much larger than n.

**Common wrong turn here:** restricting new stations to integer positions.

## 3. Brute force
Repeatedly give one more station to the gap whose current piece length (gap / (stations + 1)) is largest, using a heap. Time O(k log n), space O(n) [Certain].

**Common wrong turn here:** splitting the longest gap in half each time, which ignores that stations in one gap should be spread evenly.

## 4. Target complexity
O(n log(range / ε)) [Certain].

**Common wrong turn here:** O(k log n) is too slow when k is 10^6 in Python (it is acceptable in C++).

## 5. Redundancy
> Placing stations one by one spends k heap operations, though for a candidate maximum D the stations each gap needs is ceil(gap / D) − 1, so feasibility of D is one pass and D can be binary searched on the reals.

**Common wrong turn here:** not naming the per-gap station count.

## 6. Tool and invariant
> feasible(D) ⟺ Σ over gaps of ceil(gap / D) − 1 ≤ k; binary search D in (0, max gap] for about 50 iterations or until hi − lo < 10^-6.

**Common wrong turn here:** using floor(gap / D), which undercounts stations when gap / D is an integer.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. gaps = differences of neighbours.
2. Binary search D on the reals with the count.
3. Return hi.

| Input | Expected | What it catches |
|---|---|---|
| `stations = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], k = 9` | `0.5` | the ordinary case |
| `stations = [23, 24, 36, 39, 46, 56, 57, 65, 84, 98], k = 1` | `14.0` | one station |
| `stations = [0, 10], k = 1` | `5.0` | halve one gap |
| `stations = [0, 9], k = 2` | `3.0` | three equal pieces |

**Common wrong turn here:** no 'one big gap' test.

## If you got stuck
- **At step 3:** a comprehension gap. Where should one extra station go in the second test?
- **At step 5:** the real algorithmic difficulty. How many stations does a gap need to get below D?
- **At step 7:** an implementation problem. Use ceil(gap / D) − 1.
