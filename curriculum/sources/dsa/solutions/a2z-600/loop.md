# Kth Missing Positive Number: model 7-step loop

[Kth Missing Positive Number (LeetCode 1539, Striver A2Z item)](https://leetcode.com/problems/kth-missing-positive-number/) · Day 11, optional · Tools allowed: Days 1 to 11 (binary search on the answer, Day 11)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 1000; 1 ≤ arr[i] ≤ 1000 strictly increasing; 1 ≤ k ≤ 1000 [Likely].
- Binary search on 'missing before index i' is O(log n) [Certain].

**Common wrong turn here:** simulating number by number without bounding the loop.

## 2. Contract
- **Input:** strictly increasing `arr`, k.
- **Output:** the k-th positive integer missing from arr [Certain].
- **Edge cases the output must handle:**
  - missing numbers before arr[0];
  - the answer beyond the last element;
  - no gaps inside arr.

**Common wrong turn here:** counting from 0.

## 3. Brute force
Walk the positive integers, skipping those in arr, until k are missing. Time O(n + k), space O(n) [Certain].

**Common wrong turn here:** testing membership with a list (O(n) each).

## 4. Target complexity
O(log n) [Certain].

**Common wrong turn here:** O(n) scan (fine at this size, but the binary search is the point).

## 5. Redundancy
> Walking every integer ignores that arr[i] − (i + 1) is exactly how many positives are missing before arr[i], a non-decreasing quantity that binary search can bracket.

**Common wrong turn here:** not naming the missing-count formula.

## 6. Tool and invariant
> Find the first index lo with arr[lo] − (lo + 1) ≥ k; then the answer is lo + k (lo elements of arr lie below it).

**Common wrong turn here:** returning arr[lo − 1] + something without handling lo = 0.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. lo, hi = 0, n.
2. First index where missing ≥ k.
3. Return lo + k.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [2, 3, 4, 7, 11], k = 5` | `9` | the ordinary case |
| `arr = [1, 2, 3, 4], k = 2` | `6` | beyond the end |
| `arr = [5, 6], k = 3` | `3` | before the start |
| `arr = [1], k = 1` | `2` | one element |

**Common wrong turn here:** no 'before the start' test.

## If you got stuck
- **At step 3:** a comprehension gap. List the missing numbers of the first test.
- **At step 5:** the real algorithmic difficulty. How many numbers are missing before arr[i]?
- **At step 7:** an implementation problem. Answer = lo + k.
