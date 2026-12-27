# Build heap from a given Array: model 7-step loop

[Build heap from a given Array (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/heapify-the-vector--102013/1) · Day 18, optional · Tools allowed: Days 1 to 18 (heaps, Day 18)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: rearrange nums in place into a min-heap; signature `buildMinHeap(self, nums)` [Unclear]. Any valid min-heap is accepted.

## 1. Constraints
- 1 ≤ n ≤ 10^5 [Unclear].
- Bottom-up heapify is O(n) [Certain].

**Common wrong turn here:** pushing elements one by one into a new heap (O(n log n), and not in place).

## 2. Contract
- **Input:** `nums`.
- **Output:** nothing; nums is a min-heap with the same values [Certain].
- **Edge cases the output must handle:**
  - one element;
  - already a heap;
  - reverse sorted.

**Common wrong turn here:** sorting descending.

## 3. Brute force
Sort the array ascending (a sorted array is a min-heap). Time O(n log n), space O(n) [Certain].

**Common wrong turn here:** sorting a copy and not writing it back.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** O(n log n) by repeated insertion.

## 5. Redundancy
> Sorting fixes the relative order of all pairs, though a heap only needs each parent below its two children, which sifting down every internal node from the last one up provides.

**Common wrong turn here:** not naming bottom-up sift down.

## 6. Tool and invariant
> Processing i from n // 2 − 1 down to 0, after sift_down(i) the subtree at i is a heap, because both children's subtrees were made heaps earlier.

**Common wrong turn here:** processing from the root down, which leaves lower subtrees unordered.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For i from n // 2 − 1 down to 0:
2. sift down i.
3. Return nothing.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [5, 3, 8, 1, 2]` | `[1, 2, 8, 3, 5]` | the ordinary case (other heaps accepted) |
| `nums = [1]` | `[1]` | one element |
| `nums = [1, 2, 3]` | `[1, 2, 3]` | already a heap |
| `nums = [9, 8, 7, 6]` | `[6, 8, 7, 9]` | reverse sorted |

**Common wrong turn here:** no reverse-sorted test.

## If you got stuck
- **At step 3:** a comprehension gap. Heapify [5, 3, 8, 1, 2] by hand from index 1.
- **At step 5:** the real algorithmic difficulty. Why start from the last internal node?
- **At step 7:** an implementation problem. Sift down, not up.
