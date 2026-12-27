# 162. Find Peak Element: model 7-step loop

[LeetCode 162](https://leetcode.com/problems/find-peak-element/) · Day 10, optional · Tools allowed: Days 1 to 10 (binary search on boundaries, Day 10)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 1000; adjacent values differ; nums[−1] = nums[n] = −∞ [Likely].
- A linear scan is O(n); the problem asks for O(log n) [Likely].

**Common wrong turn here:** looking for the global maximum (any peak is accepted).

## 2. Contract
- **Input:** `nums`.
- **Output:** any index i with nums[i] greater than both neighbours (out-of-range neighbours count as −∞) [Certain].
- **Edge cases the output must handle:**
  - n = 1 (index 0);
  - peak at index 0;
  - peak at the last index.

**Common wrong turn here:** requiring the leftmost peak.

## 3. Brute force
Return the first i with nums[i] > nums[i + 1] (or n − 1). Time O(n), space O(1) [Certain].

**Common wrong turn here:** checking only one neighbour without the boundary rule.

## 4. Target complexity
O(log n) [Certain].

**Common wrong turn here:** ternary search, which needs a unimodal array.

## 5. Redundancy
> A linear scan inspects slopes one by one, though the slope at mid alone says which half must contain a peak: if nums[mid] < nums[mid + 1], a peak exists to the right.

**Common wrong turn here:** not stating why a rising slope guarantees a peak on that side.

## 6. Tool and invariant
> The range [lo, hi] always contains a peak: if nums[mid] < nums[mid + 1] set lo = mid + 1, else hi = mid; stop when lo == hi.

**Common wrong turn here:** setting hi = mid − 1 when nums[mid] > nums[mid + 1], which can skip the peak at mid.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. lo, hi = 0, n − 1.
2. While lo < hi: compare nums[mid] with nums[mid + 1] and halve.
3. Return lo.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 3, 1]` | `2` | the ordinary case |
| `nums = [1, 2, 1, 3, 5, 6, 4]` | `5` | two peaks (1 or 5 accepted) |
| `nums = [5]` | `0` | one element |
| `nums = [3, 2, 1]` | `0` | peak at the start |
| `nums = [1, 2, 3]` | `2` | peak at the end |

**Common wrong turn here:** no edge-peak test.

## If you got stuck
- **At step 3:** a comprehension gap. Mark every peak of the second test.
- **At step 5:** the real algorithmic difficulty. Why does a rising slope at mid guarantee a peak to the right?
- **At step 7:** an implementation problem. Keep mid in range when moving hi.
