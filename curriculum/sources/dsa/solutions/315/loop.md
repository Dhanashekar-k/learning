# 315. Count of Smaller Numbers After Self: model 7-step loop

[LeetCode 315](https://leetcode.com/problems/count-of-smaller-numbers-after-self/) · Day 41 · Tools allowed: Days 1 to 41 (Fenwick tree over values, Day 41; merge sort, Day 13).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; −10^4 ≤ nums[i] ≤ 10^4 [Likely].
- O(n^2) is 5·10^9: too slow. A Fenwick tree over the 2·10^4 + 1 values is O(n log V) [Certain].

**Common wrong turn here:** `bisect.insort` into a sorted list, which is O(n) per insertion in the worst case.

## 2. Contract
- **Input:** `nums`.
- **Output:** `counts[i]` = number of j > i with nums[j] < nums[i] [Certain].
- **Edge cases the output must handle:**
  - equal values (not counted, strictly smaller only);
  - negative values;
  - one element.

**Common wrong turn here:** counting equal values as smaller.

## 3. Brute force
For each i, scan every j > i. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** scanning j < i.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** a balanced BST written by hand.

## 5. Redundancy
> Scanning everything to the right repeats comparisons, though processing from right to left, the elements already seen can be stored as counts by value, and "how many seen values are smaller" is a prefix sum over those counts.

**Common wrong turn here:** "scans repeat" without turning the question into a prefix sum over values.

## 6. Tool and invariant
> Walk i from n − 1 down to 0; the Fenwick tree holds counts of the values nums[i + 1..]; `counts[i] = prefix(rank(nums[i]) − 1)`, then add nums[i].

**Common wrong turn here:** adding nums[i] before querying.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Offset values to 1..V.
2. From the right: query the prefix below the value, then add 1 at the value.
3. Return the counts.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [5, 2, 6, 1]` | `[2, 1, 1, 0]` | the ordinary case |
| `nums = [-1]` | `[0]` | one element |
| `nums = [-1, -1]` | `[0, 0]` | equal values |
| `nums = [1, 2, 3]` | `[0, 0, 0]` | increasing |
| `nums = [3, 2, 1]` | `[2, 1, 0]` | decreasing |

**Common wrong turn here:** no equal-values test.

## If you got stuck
- **At step 3:** a comprehension gap. Count by hand for [5, 2, 6, 1].
- **At step 5:** the real algorithmic difficulty. Process from the right and ask a prefix question over values.
- **At step 7:** an implementation problem. Query strictly below the value, then insert.
