# Lower Bound: model 7-step loop

[Lower Bound (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/implement-lower-bound/1) · Day 10, optional · Tools allowed: Days 1 to 10 (binary search on boundaries, Day 10)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: the smallest index i with arr[i] ≥ target, or n if none; signature `lowerBound(self, arr, target)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5; arr sorted non-decreasing [Unclear].
- O(log n) [Certain].

**Common wrong turn here:** returning −1 when every element is smaller (this definition returns n).

## 2. Contract
- **Input:** sorted `arr`, `target`.
- **Output:** the first index with arr[i] ≥ target, or n [Certain].
- **Edge cases the output must handle:**
  - target smaller than all (0);
  - target larger than all (n);
  - duplicates of target (first of them).

**Common wrong turn here:** returning the last occurrence.

## 3. Brute force
Scan from the left. Time O(n), space O(1) [Certain].

**Common wrong turn here:** stopping at arr[i] > target and missing equal elements.

## 4. Target complexity
O(log n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> A scan checks a predicate that is false then true, though binary search on that boundary needs only log n checks.

**Common wrong turn here:** not naming the monotone predicate arr[i] ≥ target.

## 6. Tool and invariant
> Search [lo, hi) with hi = n: if arr[mid] ≥ target then hi = mid else lo = mid + 1; lo ends at the first true.

**Common wrong turn here:** hi = n − 1, which cannot return n.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. lo, hi = 0, n.
2. Halve on arr[mid] ≥ target.
3. Return lo.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [1, 2, 2, 3], target = 2` | `1` | duplicates |
| `arr = [3, 5, 8, 15, 19], target = 9` | `3` | absent target |
| `arr = [3, 5], target = 1` | `0` | below all |
| `arr = [3, 5], target = 9` | `2` | above all |

**Common wrong turn here:** no 'above all' test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the index by hand for target 9.
- **At step 5:** the real algorithmic difficulty. What predicate flips from false to true?
- **At step 7:** an implementation problem. Search a half-open range.
