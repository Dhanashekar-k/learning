# 215. Kth Largest Element in an Array: model 7-step loop

[LeetCode 215](https://leetcode.com/problems/kth-largest-element-in-an-array/) · Day 18, core · Tools allowed: Days 1 to 18 (heaps, Day 18; quickselect from the sorting coverage lesson, Day 15).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5; values within ±10^4; `1 ≤ k ≤ n`; the statement asks whether you can avoid sorting [Likely].
- Sorting is O(n log n) and passes; O(n log k) with a heap or expected O(n) with quickselect is what is being asked. Values in a range of 2·10^4 also allow counting [Certain].

**Common wrong turn here:** a quickselect with a fixed pivot and two-way partition, which is quadratic on sorted input or many duplicates.

## 2. Contract
- **Input:** `nums` and k.
- **Output:** the k-th largest element in sorted order (duplicates count separately) [Certain].
- **Edge cases the output must handle:**
  - k = 1 and k = n;
  - all values equal;
  - negative values.

**Common wrong turn here:** returning the k-th largest distinct value.

## 3. Brute force
Sort and return `nums[n − k]`. Time O(n log n), space O(n) [Certain].

**Common wrong turn here:** `sorted(nums)[k]`, an off-by-one in both direction and index.

## 4. Target complexity
O(n log k), or expected O(n) [Certain].

**Common wrong turn here:** a max-heap of all n elements popped k times (O(n + k log n)), fine but not the usual target.

## 5. Redundancy
> Sorting orders all n elements, though the answer only needs the k largest kept (and only their minimum read), or only the side of a partition that contains position n − k.

**Common wrong turn here:** "sorting is too much" without saying what is enough instead.

## 6. Tool and invariant
> A min-heap of size k holding the k largest elements seen so far: push each element and pop when the size exceeds k; at the end the top is the k-th largest.

**Common wrong turn here:** popping before pushing, which can discard an element that belongs in the top k.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `heap = []`.
2. For each x: push x; if `len(heap) > k`, pop.
3. Return `heap[0]`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [3, 2, 1, 5, 6, 4], k = 2` | `5` | the ordinary case |
| `nums = [3, 2, 3, 1, 2, 4, 5, 5, 6], k = 4` | `4` | duplicates count |
| `nums = [1], k = 1` | `1` | one element |
| `nums = [2, 2, 2], k = 2` | `2` | all equal |
| `nums = [-1, -1], k = 2` | `-1` | negative values |
| `nums = [7, 6, 5, 4, 3, 2, 1], k = 7` | `1` | k = n |

**Common wrong turn here:** no all-equal test, which breaks naive quickselect.

## If you got stuck
- **At step 3:** a comprehension gap. Sort the second test by hand and count from the end.
- **At step 5:** the real algorithmic difficulty. Either keep only k candidates (heap) or keep only one side of a partition (quickselect).
- **At step 7:** an implementation problem. Push then trim; for quickselect, partition three ways and pick a random pivot.
