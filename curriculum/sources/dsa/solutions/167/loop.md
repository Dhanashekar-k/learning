# 167. Two Sum II - Input Array Is Sorted: model 7-step loop

[LeetCode 167](https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/) · Day 4, core · Tools allowed: Days 1 to 4 (two pointers: converging on sorted data).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n between 2 and 3·10^4; values and target in [-1000, 1000]; the array is sorted non-decreasingly; exactly one answer; only constant extra space is allowed [Likely].
- n^2/2 = 4.5·10^8 pair checks is too slow; the space rule rules out a hash map [Certain].

**Common wrong turn here:** reusing the Two Sum hash map, which is O(n) extra space and ignores both the sorted order and the space requirement.

## 2. Contract
- **Input:** a sorted list `numbers` and an integer `target`.
- **Output:** `[i + 1, j + 1]` (1-indexed) with `i < j` and `numbers[i] + numbers[j] == target` [Certain].
- **Edge cases the output must handle:**
  - equal values (`[0, 0, 3, 4]`, target 0);
  - negative values;
  - the answer at the two ends, or two adjacent elements;
  - duplicates that are not part of the answer.

**Common wrong turn here:** returning 0-indexed positions.

## 3. Brute force
Check every pair `i < j`. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** breaking out of the inner loop only on equality, missing the easy prune "sums only grow as `j` grows".

## 4. Target complexity
O(n) time with O(1) space [Certain].

**Common wrong turn here:** settling for binary search per element (O(n log n)); it fits but is not the intended tool.

## 5. Redundancy
> The brute force pairs each element with every later one, though in sorted data one comparison of the end pair already tells you which end cannot be in the answer.

**Common wrong turn here:** saying "it does not use the sorting" without saying how sorting lets you discard an element.

## 6. Tool and invariant
> Converging pointers `lo` and `hi`: the answer pair always lies within `[lo, hi]`; if `numbers[lo] + numbers[hi]` is too small, `lo` pairs with nothing in range (every partner is at most `numbers[hi]`), so `lo` moves right, and symmetrically for too large.

**Common wrong turn here:** moving both pointers after a non-matching sum, which can skip the answer.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `lo, hi = 0, n - 1`.
2. While `lo < hi`: compute the sum; if equal, return `[lo + 1, hi + 1]`; if smaller, `lo += 1`; else `hi -= 1`.
3. The guarantee means the loop returns.

| Input | Expected | What it catches |
|---|---|---|
| `numbers = [2, 7, 11, 15], target = 9` | `[1, 2]` | the ordinary case, 1-indexed |
| `numbers = [2, 3, 4], target = 6` | `[1, 3]` | answer at the two ends |
| `numbers = [-1, 0], target = -1` | `[1, 2]` | negatives, n = 2 |
| `numbers = [0, 0, 3, 4], target = 0` | `[1, 2]` | equal values |
| `numbers = [1, 2, 3, 4, 4, 9, 56, 90], target = 8` | `[4, 5]` | duplicates forming the answer in the middle |

**Common wrong turn here:** looping with `lo <= hi`, which lets an element pair with itself when `2·numbers[lo] == target`.

## If you got stuck
- **At step 3:** a comprehension gap. Re-read the output format (1-indexed) and the space rule before choosing a tool.
- **At step 5:** the real algorithmic difficulty. The lesson's question: after one comparison, which element can you prove useless? The smaller end when the sum is too small.
- **At step 7:** an implementation problem. `lo < hi`, one pointer per step, and the `+ 1` on output.
