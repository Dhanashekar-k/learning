# Aggressive Cows: model 7-step loop

[Aggressive Cows (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/aggressive-cows/1) · Day 11, optional · Tools allowed: Days 1 to 11 (binary search on the answer, Day 11); sorting from the fluency course

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: place k cows in distinct stalls to maximise the minimum distance between any two; signature `aggressiveCows(self, stalls, k)` with 2 ≤ k ≤ n [Unclear].

## 1. Constraints
- 2 ≤ n ≤ 10^5; stall positions up to 10^9, distinct [Unclear].
- Binary search on the distance with a greedy check is O(n log n + n log D) [Certain].

**Common wrong turn here:** placing cows evenly by index.

## 2. Contract
- **Input:** `stalls`, k.
- **Output:** the largest achievable minimum gap [Certain].
- **Edge cases the output must handle:**
  - k = 2 (the full span);
  - k = n (the smallest adjacent gap);
  - unsorted input.

**Common wrong turn here:** forgetting to sort the stalls.

## 3. Brute force
Try every choice of k stalls. Time O(C(n, k) · k), space O(k) [Certain].

**Common wrong turn here:** choosing stalls by position order without sorting.

## 4. Target complexity
O(n log n + n log D) [Certain].

**Common wrong turn here:** DP over stalls and cows.

## 5. Redundancy
> Trying every subset ignores that 'can k cows be placed with gap ≥ d' is monotone in d and checkable greedily from the left.

**Common wrong turn here:** not naming the greedy placement.

## 6. Tool and invariant
> place(d): put a cow in the first stall and each next cow in the first stall at least d beyond the last one; d is feasible when k cows fit; binary search the largest feasible d.

**Common wrong turn here:** searching for the smallest feasible d (that is always 0).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort.
2. lo, hi = 0, last − first; upper-middle search for the last feasible d.
3. Return lo.

| Input | Expected | What it catches |
|---|---|---|
| `stalls = [1, 2, 4, 8, 9], k = 3` | `3` | the ordinary case |
| `stalls = [10, 1, 2, 7, 5], k = 3` | `4` | unsorted |
| `stalls = [2, 12, 11, 3, 26, 7], k = 5` | `1` | tight |
| `stalls = [1, 100], k = 2` | `99` | k = 2 |

**Common wrong turn here:** no unsorted-input test.

## If you got stuck
- **At step 3:** a comprehension gap. Place three cows in the first test.
- **At step 5:** the real algorithmic difficulty. Why is 'gap ≥ d is achievable' monotone?
- **At step 7:** an implementation problem. Search for the last true.
