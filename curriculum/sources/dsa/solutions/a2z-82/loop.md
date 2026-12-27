# Upper Bound: model 7-step loop

[Upper Bound (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/implement-upper-bound/1) · Day 10, optional · Tools allowed: Days 1 to 10 (binary search on boundaries, Day 10)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: the smallest index i with arr[i] > target, or n if none; signature `upperBound(self, arr, target)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5; arr sorted [Unclear].
- O(log n) [Certain].

**Common wrong turn here:** using ≥ (that is the lower bound).

## 2. Contract
- **Input:** sorted `arr`, `target`.
- **Output:** the first index with arr[i] > target, or n [Certain].
- **Edge cases the output must handle:**
  - duplicates of target (index after the last one);
  - target below all (0);
  - target ≥ all (n).

**Common wrong turn here:** returning the last occurrence of target itself.

## 3. Brute force
Scan from the left. Time O(n), space O(1) [Certain].

**Common wrong turn here:** returning −1 for 'none'.

## 4. Target complexity
O(log n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> A scan checks arr[i] > target one index at a time, though it is false then true in a sorted array, so binary search finds the boundary.

**Common wrong turn here:** not naming the predicate.

## 6. Tool and invariant
> Half-open [lo, hi): arr[mid] > target → hi = mid, else lo = mid + 1.

**Common wrong turn here:** the lower-bound comparison.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. lo, hi = 0, n.
2. Halve on arr[mid] > target.
3. Return lo.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [1, 2, 2, 3], target = 2` | `3` | duplicates |
| `arr = [3, 5, 8, 15, 19], target = 9` | `3` | absent target |
| `arr = [3, 5], target = 1` | `0` | below all |
| `arr = [3, 5], target = 5` | `2` | equal to the last |

**Common wrong turn here:** no 'equal to the last' test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the upper bound of 2 in [1, 2, 2, 3].
- **At step 5:** the real algorithmic difficulty. How does it differ from the lower bound?
- **At step 7:** an implementation problem. Strict comparison.
