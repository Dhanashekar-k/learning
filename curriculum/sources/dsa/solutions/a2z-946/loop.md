# Quick Sorting: model 7-step loop

[Quick Sorting (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/quick-sort/1) · Day 15, optional · Tools allowed: Days 1 to 15 (recursion, Day 15; sorting, Day 13)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `quickSort(self, arr)` sorting arr in place, ascending [Unclear]. The point is the algorithm, not a fast sort.

## 1. Constraints
- 1 ≤ n ≤ 10^3 to 10^5 depending on the algorithm [Unclear].
- O(n log n) [Certain].

**Common wrong turn here:** always taking the first element as the pivot, which is quadratic on sorted input.

## 2. Contract
- **Input:** `arr`, sorted in place.
- **Output:** nothing; arr ends in ascending order [Certain].
- **Edge cases the output must handle:**
  - one element;
  - already sorted;
  - reverse sorted;
  - duplicates.

**Common wrong turn here:** returning a new list while leaving arr unchanged.

## 3. Brute force
Build a new sorted list by repeatedly removing the minimum from a copy, then write it back. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** removing by value with duplicates without care (list.remove removes one copy, which is right).

## 4. Target complexity
Time O(n log n) expected, space O(log n) expected for the explicit stack for this algorithm [Certain].

**Common wrong turn here:** calling sorted(), which skips the exercise.

## 5. Redundancy
> Extracting the minimum repeatedly is quadratic, though partitioning around a pivot puts the pivot block in its final place with one linear pass and splits the rest.

**Common wrong turn here:** not naming the partition.

## 6. Tool and invariant
> Three regions around a random pivot: smaller, equal, larger; recurse on smaller and larger.

**Common wrong turn here:** advancing i after swapping with gt (the swapped-in element has not been examined).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. State the invariant for the sorted part.
2. Write the loop that extends it by one element (or one pass).
3. Stop when the sorted part is the whole array.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [4, 1, 3, 9, 7]` | `[1, 3, 4, 7, 9]` | the ordinary case |
| `arr = [10, 9, 8, 7, 6, 5]` | `[5, 6, 7, 8, 9, 10]` | reverse sorted |
| `arr = [1]` | `[1]` | one element |
| `arr = [2, 2, 1, 1]` | `[1, 1, 2, 2]` | duplicates |

**Common wrong turn here:** no duplicates test.

## If you got stuck
- **At step 3:** a comprehension gap. Sort [4, 1, 3] by hand with this algorithm.
- **At step 5:** the real algorithmic difficulty. What is true about the array after each pass?
- **At step 7:** an implementation problem. Check the loop bounds on a two-element array.
