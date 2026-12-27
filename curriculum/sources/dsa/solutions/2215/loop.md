# 2215. Find the Difference of Two Arrays: model 7-step loop

[LeetCode 2215](https://leetcode.com/problems/find-the-difference-of-two-arrays/) · Test 1 cold set (unlabelled) · Best tool: hash sets and set difference, taught on Day 3.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Both lists have length between 1 and 1000; values in [-1000, 1000] [Likely].
- Scanning one list for each element of the other is 10^6 steps and fits; sets make it O(n + m) [Certain].
- The value range is small enough for presence arrays too [Certain].

**Common wrong turn here:** missing that the output must be distinct values, so duplicates in the input must collapse.

## 2. Contract
- **Input:** lists `nums1` and `nums2`.
- **Output:** `[A, B]`: A = distinct values of `nums1` not in `nums2`, B = distinct values of `nums2` not in `nums1`; each in any order [Certain].
- **Edge cases the output must handle:**
  - identical lists: `[[], []]`;
  - duplicates in either list (reported once);
  - negative values;
  - one list's values all inside the other's.

**Common wrong turn here:** returning one combined list (the symmetric difference) instead of two.

## 3. Brute force
For each value of `nums1`, scan `nums2`; keep it if absent and not already kept; then the same the other way. Time O(n·m), space O(n + m) [Certain].

**Common wrong turn here:** checking "already kept" with a list scan, which adds another quadratic factor.

## 4. Target complexity
O(n + m) on average; O(n·m) already fits these sizes [Certain].

**Common wrong turn here:** sorting both lists first; O(n log n) works but is more code for no gain here.

## 5. Redundancy
> The brute force rescans the other list for every element, though membership in it is a fixed set that can be built once.

**Common wrong turn here:** naming duplicates as the waste; they are a correctness detail.

## 6. Tool and invariant
> Build `s1 = set(nums1)` and `s2 = set(nums2)`; a value belongs to the first answer exactly when it is in `s1` and not in `s2`, which is the set difference `s1 − s2`, and symmetrically for the second.

**Common wrong turn here:** computing `set(nums1) - set(nums2)` once and deriving the second list from it, which is impossible.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `s1, s2 = set(nums1), set(nums2)`.
2. Return `[list(s1 - s2), list(s2 - s1)]`.

| Input | Expected | What it catches |
|---|---|---|
| `nums1 = [1, 2, 3], nums2 = [2, 4, 6]` | `[[1, 3], [4, 6]]` | the ordinary case |
| `nums1 = [1, 2, 3, 3], nums2 = [1, 1, 2, 2]` | `[[3], []]` | duplicates reported once; an empty side |
| `nums1 = [1], nums2 = [1]` | `[[], []]` | identical inputs |
| `nums1 = [-1, 0], nums2 = [0, 1]` | `[[-1], [1]]` | negatives |
| `nums1 = [5, 5, 5], nums2 = [6]` | `[[5], [6]]` | repeated value collapses |

**Common wrong turn here:** returning sets instead of lists; LeetCode expects lists.

## If you got stuck
- **At step 3:** a comprehension gap. Write both answer lists for the second example by hand, noting that 3 appears once.
- **At step 5:** the real algorithmic difficulty here is small: it is set membership, the first move of Day 3.
- **At step 7:** an implementation problem. Convert both lists to sets first, then take both differences.
