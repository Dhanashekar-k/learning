# Linear Search: model 7-step loop

[Linear Search (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/who-will-win-1587115621/1) · Day 2, optional · Tools allowed: Days 1 to 2 (loops, arithmetic, lists and strings from the Python fluency course)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `linearSearch(self, arr, target)` returning the first index of target or −1 [Unclear]; the linked page may ask for a yes/no answer instead.

## 1. Constraints
- 1 ≤ n ≤ 10^5 [Unclear].
- One pass [Certain].

**Common wrong turn here:** binary search, which needs sorted input.

## 2. Contract
- **Input:** `arr` (unsorted) and `target`.
- **Output:** the smallest index i with arr[i] == target, or −1 [Certain].
- **Edge cases the output must handle:**
  - target absent;
  - target at index 0;
  - target repeated (first index).

**Common wrong turn here:** returning the last occurrence.

## 3. Brute force
Collect every matching index and return the first, or −1. Time O(n), space O(n) [Certain].

**Common wrong turn here:** returning None instead of −1.

## 4. Target complexity
O(n) time, O(1) space; unsorted data needs a full scan in the worst case [Certain].

**Common wrong turn here:** assuming O(log n) is possible without sorting.

## 5. Redundancy
> Collecting all matches keeps scanning after the answer is known, though the first match can be returned immediately.

**Common wrong turn here:** claiming the worst case improves (it does not; only the average does).

## 6. Tool and invariant
> Before index i, no element equals target; return i at the first match.

**Common wrong turn here:** returning −1 inside the loop on the first mismatch.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For i, x in enumerate(arr):
2. if x == target, return i.
3. Return −1.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [4, 2, 7, 2], target = 2` | `1` | first of repeats |
| `arr = [1, 2, 3], target = 9` | `-1` | absent |
| `arr = [5], target = 5` | `0` | index 0 |
| `arr = [3, 3], target = 3` | `0` | duplicates |

**Common wrong turn here:** no absent-target test.

## If you got stuck
- **At step 3:** a comprehension gap. Scan [4, 2, 7, 2] for 2 by hand.
- **At step 5:** the real algorithmic difficulty. When can you stop?
- **At step 7:** an implementation problem. Return −1 only after the loop.
