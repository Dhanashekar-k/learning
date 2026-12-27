# K-th Largest element in an array: model 7-step loop

[K-th Largest element in an array (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/k-th-largest-element-in-an-array?category=theory-and-implementation&source=strivers-a2z-dsa-sheet) · Day 18, optional · Tools allowed: Days 1 to 18 (heaps, Day 18)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `kthLargestElement(self, nums, k)` with 1 ≤ k ≤ n; duplicates count separately (LeetCode 215's contract) [Unclear].

## 1. Constraints
- 1 ≤ k ≤ n ≤ 10^5 [Unclear].
- A size-k min-heap is O(n log k); quickselect is O(n) expected [Certain].

**Common wrong turn here:** returning the k-th distinct value.

## 2. Contract
- **Input:** `nums`, k.
- **Output:** the value that would be at index n − k after sorting [Certain].
- **Edge cases the output must handle:**
  - k = 1;
  - k = n;
  - duplicates.

**Common wrong turn here:** 0-based k.

## 3. Brute force
Sort and index. Time O(n log n), space O(n) [Certain].

**Common wrong turn here:** sorting ascending and taking index k − 1.

## 4. Target complexity
O(n log k) with a heap, O(n) expected with quickselect [Certain].

**Common wrong turn here:** nothing much faster in general.

## 5. Redundancy
> Sorting orders every element, though only the k largest matter, which a min-heap of size k keeps while scanning.

**Common wrong turn here:** not naming the size-k heap.

## 6. Tool and invariant
> The heap holds the k largest values seen so far; its root is the smallest of them, which is the current k-th largest.

**Common wrong turn here:** keeping a max-heap of everything.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. heap = [].
2. Push each value; pop when the size exceeds k.
3. Return heap[0].

| Input | Expected | What it catches |
|---|---|---|
| `nums = [3, 2, 1, 5, 6, 4], k = 2` | `5` | the ordinary case |
| `nums = [3, 2, 3, 1, 2, 4, 5, 5, 6], k = 4` | `4` | duplicates |
| `nums = [7], k = 1` | `7` | one element |
| `nums = [1, 2, 3], k = 3` | `1` | k = n |

**Common wrong turn here:** no duplicates test.

## If you got stuck
- **At step 3:** a comprehension gap. Sort the second test and count from the end.
- **At step 5:** the real algorithmic difficulty. Which values can you forget while scanning?
- **At step 7:** an implementation problem. Pop when the heap grows past k.
