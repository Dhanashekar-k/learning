# Convert Min Heap to Max Heap: model 7-step loop

[Convert Min Heap to Max Heap (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/convert-min-heap-to-max-heap?category=theory-and-implementation&source=strivers-a2z-dsa-sheet) · Day 18, optional · Tools allowed: Days 1 to 18 (heaps, Day 18)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `minToMaxHeap(self, nums)` rearranging in place; any valid max-heap is accepted [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5 [Unclear].
- Bottom-up max-heapify is O(n) [Certain].

**Common wrong turn here:** reversing the array (a reversed min-heap is not a max-heap in general).

## 2. Contract
- **Input:** `nums`, a min-heap.
- **Output:** nothing; nums is a max-heap with the same values [Certain].
- **Edge cases the output must handle:**
  - one element;
  - all equal;
  - two elements.

**Common wrong turn here:** sorting ascending.

## 3. Brute force
Sort descending (a descending array is a max-heap). Time O(n log n), space O(n) [Certain].

**Common wrong turn here:** reversing instead of sorting.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** O(n log n) by sorting or repeated insertion.

## 5. Redundancy
> Sorting ignores that a max-heap only needs parent ≥ children, which bottom-up sift down builds in linear time; the existing min-heap order does not help.

**Common wrong turn here:** claiming the min-heap order can be reused.

## 6. Tool and invariant
> Processing i from n // 2 − 1 down to 0, sift down with the larger child; afterwards the subtree at i is a max-heap.

**Common wrong turn here:** sifting toward the smaller child.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For i from n // 2 − 1 down to 0:
2. max-sift down i.
3. Return nothing.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [3, 5, 9, 6, 8, 20, 10, 12, 18, 9]` | `[20, 18, 10, 12, 9, 9, 3, 5, 6, 8]` | the ordinary case (other heaps accepted) |
| `nums = [1]` | `[1]` | one element |
| `nums = [1, 2]` | `[2, 1]` | two elements |
| `nums = [4, 4, 4]` | `[4, 4, 4]` | all equal |

**Common wrong turn here:** no two-element test.

## If you got stuck
- **At step 3:** a comprehension gap. Max-heapify [1, 2, 3] by hand.
- **At step 5:** the real algorithmic difficulty. Does the min-heap order help?
- **At step 7:** an implementation problem. Larger child when sifting down.
