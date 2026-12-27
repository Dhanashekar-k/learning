# Merge two sorted arrays without extra space: model 7-step loop

[Merge two sorted arrays (LeetCode 88, Striver A2Z item)](https://leetcode.com/problems/merge-sorted-array/) · Day 3, optional · Tools allowed: Days 1 to 3 (hash maps, sets and counting, Day 3); three pointers preview Day 4

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

The link is LeetCode 88 (nums1 has room for nums2 at its end); this page follows it. Striver's own version, two full arrays rearranged in place, uses the gap method instead.

## 1. Constraints
- 0 ≤ m, n ≤ 200; m + n ≥ 1 [Likely].
- Filling from the back is O(m + n) with O(1) extra space [Certain].

**Common wrong turn here:** merging from the front, which overwrites nums1 values before they are read.

## 2. Contract
- **Input:** `nums1` (length m + n, last n slots are placeholders), m, `nums2`, n.
- **Output:** nothing; nums1 holds all m + n values in sorted order [Certain].
- **Edge cases the output must handle:**
  - m = 0;
  - n = 0;
  - all of nums2 smaller than nums1.

**Common wrong turn here:** returning a new list instead of filling nums1.

## 3. Brute force
Copy nums2 into the tail of nums1 and sort. Time O((m + n) log(m + n)), space O(1) extra besides the sort [Certain].

**Common wrong turn here:** sorting before copying.

## 4. Target complexity
O(m + n) time, O(1) extra space [Certain].

**Common wrong turn here:** a temporary merged list (O(m + n) extra).

## 5. Redundancy
> Sorting ignores that both inputs are already sorted, though writing the larger of the two current tails into the last free slot merges them in one backward pass.

**Common wrong turn here:** not saying why backwards avoids overwriting.

## 6. Tool and invariant
> Slots after k are final and hold the largest values; the free slots k and below cover exactly the unread values of nums1 plus the space for nums2's remainder, so writing at k never overwrites unread data.

**Common wrong turn here:** stopping when nums1's pointer runs out but nums2 still has values.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. i = m − 1, j = n − 1, k = m + n − 1.
2. While j ≥ 0: write the larger of nums1[i] (if i ≥ 0) and nums2[j] at k.
3. Leftover nums1 values are already in place.

| Input | Expected | What it catches |
|---|---|---|
| `nums1 = [1, 2, 3, 0, 0, 0], m = 3, nums2 = [2, 5, 6], n = 3` | `[1, 2, 2, 3, 5, 6]` | the ordinary case |
| `nums1 = [1], m = 1, nums2 = [], n = 0` | `[1]` | n = 0 |
| `nums1 = [0], m = 0, nums2 = [1], n = 1` | `[1]` | m = 0 |
| `nums1 = [4, 5, 0, 0], m = 2, nums2 = [1, 2], n = 2` | `[1, 2, 4, 5]` | nums2 all smaller |

**Common wrong turn here:** no m = 0 test.

## If you got stuck
- **At step 3:** a comprehension gap. Merge the first test on paper from the right.
- **At step 5:** the real algorithmic difficulty. Why is writing from the back safe?
- **At step 7:** an implementation problem. Loop while nums2 has values.
