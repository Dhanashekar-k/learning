# 1649. Create Sorted Array through Instructions: model 7-step loop

[LeetCode 1649](https://leetcode.com/problems/create-sorted-array-through-instructions/) · Day 41, optional · Tools allowed: Days 1 to 41 (Fenwick and segment trees, Day 41)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5, values 1 to 10^5 [Likely].
- A Fenwick tree over values: O(n log V) [Certain].

**Common wrong turn here:** inserting into a Python list with insort and calling it O(log n) (the shift is O(n)).

## 2. Contract
- **Input:** `instructions`.
- **Output:** Σ min(count less than x, count greater than x) over insertions, mod 10^9 + 7 [Certain].
- **Edge cases the output must handle:**
  - duplicates (equal values count as neither);
  - one element;
  - sorted input.

**Common wrong turn here:** counting equal values as greater.

## 3. Brute force
For each insertion, scan the inserted values. Time O(n²), space O(n) [Certain].

**Common wrong turn here:** including the current element itself.

## 4. Target complexity
O(n log V) [Certain].

**Common wrong turn here:** O(n log n) with merge-sort style counting (offline).

## 5. Redundancy
> Each scan recounts all earlier values, though counts of values below x and at most x are prefix sums over a frequency table, which a Fenwick tree updates and queries in O(log V).

**Common wrong turn here:** not naming prefix counts by value.

## 6. Tool and invariant
> Before inserting the k-th value x, the tree holds the frequencies of the first k values; less = prefix(x − 1), greater = k − prefix(x).

**Common wrong turn here:** greater = k − prefix(x − 1) (counts equals as greater).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Fenwick tree of size max value.
2. For each x: cost += min(prefix(x − 1), k − prefix(x)); add x.
3. Return cost mod 10^9 + 7.

| Input | Expected | What it catches |
|---|---|---|
| `instructions = [1, 5, 6, 2]` | `1` | the ordinary case |
| `instructions = [1, 2, 3, 6, 5, 4]` | `3` | mostly sorted |
| `instructions = [1, 3, 3, 3, 2, 4, 2, 1, 2]` | `4` | duplicates |
| `instructions = [5]` | `0` | one element |

**Common wrong turn here:** no duplicates test.

## If you got stuck
- **At step 3:** a comprehension gap. Compute each cost of the third test.
- **At step 5:** the real algorithmic difficulty. Which quantities are prefix counts by value?
- **At step 7:** an implementation problem. Exclude equal values from both sides.
