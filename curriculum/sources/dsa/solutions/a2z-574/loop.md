# Heap Sort: model 7-step loop

[Heap Sort (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/heap-sort/1) · Day 18, optional · Tools allowed: Days 1 to 18 (heaps, Day 18)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `heapSort(self, arr)` sorting in place ascending, without heapq [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5 [Unclear].
- Build a max-heap in O(n), then n extractions of O(log n) [Certain].

**Common wrong turn here:** using a min-heap and writing extracted values to a new list (correct but not in place).

## 2. Contract
- **Input:** `arr`.
- **Output:** nothing; arr is sorted ascending [Certain].
- **Edge cases the output must handle:**
  - one element;
  - duplicates;
  - already sorted.

**Common wrong turn here:** sorting descending.

## 3. Brute force
Selection sort. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** swapping on every comparison.

## 4. Target complexity
O(n log n), in place [Certain].

**Common wrong turn here:** nothing faster for comparison sorting.

## 5. Redundancy
> Selection sort scans the whole unsorted part for each maximum, though a max-heap over the unsorted part returns its maximum in O(log n).

**Common wrong turn here:** not naming the heap over the unsorted prefix.

## 6. Tool and invariant
> arr[:end] is a max-heap and arr[end:] holds the largest values in sorted order; swap arr[0] to position end − 1 and sift down within the shrunken heap.

**Common wrong turn here:** sifting down over the whole array, including the sorted tail.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build a max-heap bottom-up.
2. For end from n − 1 down to 1: swap arr[0], arr[end]; sift down arr[0] within [0, end).
3. Return nothing.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [4, 1, 3, 9, 7]` | `[1, 3, 4, 7, 9]` | the ordinary case |
| `arr = [1]` | `[1]` | one element |
| `arr = [2, 2, 1]` | `[1, 2, 2]` | duplicates |
| `arr = [1, 2, 3]` | `[1, 2, 3]` | already sorted |

**Common wrong turn here:** no duplicates test.

## If you got stuck
- **At step 3:** a comprehension gap. Run one extraction step on [9, 7, 3, 1, 4].
- **At step 5:** the real algorithmic difficulty. What does the heap give that a scan does not?
- **At step 7:** an implementation problem. Limit the sift to the heap part.
