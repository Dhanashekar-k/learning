# Check if the Array is Sorted I: model 7-step loop

[Check if the Array is Sorted I (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/check-if-an-array-is-sorted0701/1) · Day 2, optional · Tools allowed: Days 1 to 2 (loops, arithmetic, lists and strings from the Python fluency course)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `arraySortedOrNot(self, arr)` returning True for non-decreasing order (equal neighbours allowed) [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5 [Unclear].
- One pass of neighbour comparisons [Certain].

**Common wrong turn here:** sorting a copy and comparing (correct but O(n log n)).

## 2. Contract
- **Input:** `arr`.
- **Output:** `True` if arr[i] ≤ arr[i + 1] for every i [Certain].
- **Edge cases the output must handle:**
  - one element (True);
  - equal neighbours (True);
  - a single descent at the end.

**Common wrong turn here:** requiring strictly increasing order.

## 3. Brute force
Compare arr with sorted(arr). Time O(n log n), space O(n) [Certain].

**Common wrong turn here:** sorting arr in place, which destroys the input.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** stopping after checking the first pair.

## 5. Redundancy
> Sorting reorders the whole array just to test order, though order holds exactly when no adjacent pair descends, which one pass checks.

**Common wrong turn here:** not stating why adjacent pairs suffice (transitivity of ≤).

## 6. Tool and invariant
> The prefix arr[0..i] is non-decreasing exactly when every adjacent pair in it is; stop at the first descent.

**Common wrong turn here:** comparing each element with arr[0] only.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For i from 1 to n − 1:
2. if arr[i − 1] > arr[i], return False.
3. Return True.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [1, 2, 2, 3]` | `True` | equal neighbours |
| `arr = [3, 2, 1]` | `False` | decreasing |
| `arr = [5]` | `True` | one element |
| `arr = [1, 2, 4, 3]` | `False` | descent at the end |

**Common wrong turn here:** no equal-neighbour test.

## If you got stuck
- **At step 3:** a comprehension gap. Is [1, 2, 2, 3] sorted under this definition?
- **At step 5:** the real algorithmic difficulty. Why are neighbour checks enough?
- **At step 7:** an implementation problem. Return False at the first descent.
