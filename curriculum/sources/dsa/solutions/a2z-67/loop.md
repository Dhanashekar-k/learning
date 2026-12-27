# Matrix Median: model 7-step loop

[Matrix Median (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/median-in-a-row-wise-sorted-matrix1527/1) · Day 10, optional · Tools allowed: Days 1 to 10 (binary search on boundaries, Day 10); binary search on the answer is Day 11's theme

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: each row is sorted, R · C is odd, return the median of all values; signature `median(self, mat)` [Unclear].

## 1. Constraints
- 1 ≤ R, C ≤ 400; R · C odd; values 1 to 2000 [Unclear].
- Sorting all values is O(RC log RC); binary search on the value with upper bounds per row is O(R log C log V) [Certain].

**Common wrong turn here:** taking the median of the row medians.

## 2. Contract
- **Input:** `mat` with sorted rows.
- **Output:** the median, the ((R · C + 1) / 2)-th smallest value [Certain].
- **Edge cases the output must handle:**
  - one row;
  - one column;
  - many duplicates.

**Common wrong turn here:** averaging two middle values (R · C is odd here).

## 3. Brute force
Flatten, sort, take the middle. Time O(RC log RC), space O(RC) [Certain].

**Common wrong turn here:** sorting rows separately.

## 4. Target complexity
O(R · log C · log V) [Certain].

**Common wrong turn here:** a heap merge of rows, O(RC log R) for half the elements.

## 5. Redundancy
> Sorting every value ignores that the median is the smallest value v with at least (RC + 1)/2 elements ≤ v, a monotone condition whose count per row is one upper-bound search.

**Common wrong turn here:** not naming the counting condition.

## 6. Tool and invariant
> count(v) = Σ over rows of (number of elements ≤ v), found by bisect_right; binary search the smallest v with count(v) ≥ (RC + 1)/2 between the smallest first element and the largest last element.

**Common wrong turn here:** searching for count(v) == half, which may not exist with duplicates.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. lo = min row start, hi = max row end, need = (R·C + 1) // 2.
2. Binary search v with count(v) ≥ need.
3. Return lo.

| Input | Expected | What it catches |
|---|---|---|
| `mat = [[1, 3, 5], [2, 6, 9], [3, 6, 9]]` | `5` | the ordinary case |
| `mat = [[1], [2], [3]]` | `2` | one column |
| `mat = [[1, 2, 3, 4, 5]]` | `3` | one row |
| `mat = [[2, 2, 2], [2, 2, 9], [2, 9, 9]]` | `2` | duplicates |

**Common wrong turn here:** no duplicates test.

## If you got stuck
- **At step 3:** a comprehension gap. Sort the first test's values and find the 5th.
- **At step 5:** the real algorithmic difficulty. Why is 'count of elements ≤ v' monotone?
- **At step 7:** an implementation problem. Search for the smallest v reaching the needed count.
