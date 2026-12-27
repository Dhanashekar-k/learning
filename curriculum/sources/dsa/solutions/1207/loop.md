# 1207. Unique Number of Occurrences: model 7-step loop

[LeetCode 1207](https://leetcode.com/problems/unique-number-of-occurrences/) · Day 1 cold set (baseline, unlabelled) · Best tool: a frequency map plus a set of counts, taught on Day 3.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n is at most 1000; values lie in [-1000, 1000] [Likely].
- n^2 = 10^6 steps fits easily, so even a quadratic counting pass is accepted; the value range is small enough for a plain counting array [Certain].

**Common wrong turn here:** treating the small n as a reason to skip the loop; the point of a cold problem is to practise the steps on an easy case.

## 2. Contract
- **Input:** a list of integers `arr`.
- **Output:** `True` if no two distinct values occur the same number of times, else `False` [Certain].
- **Edge cases the output must handle:**
  - one element (one value, one count): `True`;
  - every element equal: one count, `True`;
  - two values tied on count (`[1, 2]`): `False`;
  - negative values and zero mixed with positives.

**Common wrong turn here:** checking that the values are unique instead of their counts.

## 3. Brute force
For each distinct value, count it with a full scan; then compare every pair of counts. Time O(n·d + d^2), which is O(n^2) when most values are distinct; space O(d) [Certain].

**Common wrong turn here:** counting each element (not each distinct value), so a value's count is compared with itself.

## 4. Target complexity
O(n): one counting pass and one pass over the counts. The constraints would accept O(n^2), so this is about choosing the natural tool, not about fitting a budget [Certain].

**Common wrong turn here:** sorting first "to group equal values"; it works in O(n log n) but adds a step the problem does not need.

## 5. Redundancy
> The brute force rescans the whole array to count each distinct value, though one pass can count all of them at once.

**Common wrong turn here:** saying the waste is comparing counts pairwise; that is the second, smaller waste, and a set removes it once the counts exist.

## 6. Tool and invariant
> A frequency map holds, for every value seen, how many times it occurs; the counts are pairwise different exactly when the set of counts has as many members as the map has keys.

**Common wrong turn here:** building a set of the values (`len(set(arr))`) instead of a set of the counts.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Count every value in one pass (a `Counter` or a dict).
2. Put the counts in a set.
3. Return whether the set's size equals the number of distinct values.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [1, 2, 2, 1, 1, 3]` | `True` | the ordinary case (counts 3, 2, 1) |
| `arr = [1, 2]` | `False` | two values tied at count 1 |
| `arr = [-3, 0, 1, -3, 1, 1, 1, -3, 10, 0]` | `True` | negatives and zero |
| `arr = [5]` | `True` | a single element |
| `arr = [1, 1, 2, 2, 3, 3, 3]` | `False` | a tie that is not at count 1 |

**Common wrong turn here:** forgetting the all-equal input (`[7, 7, 7]`), where an off-by-one in a hand-written counting array shows up.

## If you got stuck
- **At step 3:** a comprehension gap. Write the counts for the first example by hand; the question is only about those numbers.
- **At step 5:** the real algorithmic difficulty. Ask "what is recounted?" Every value is recounted by a full scan; a counting map removes that.
- **At step 7:** an implementation problem. Usually comparing the wrong two sizes; say what each set or map contains before you compare them.
