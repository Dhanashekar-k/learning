# 217. Contains Duplicate: model 7-step loop

[LeetCode 217](https://leetcode.com/problems/contains-duplicate/) · Day 2, drill · Tools allowed: what Days 1 and 2 teach (the loop, complexity budgets, Python's `set`, `dict` and `sorted` with their costs).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5; values up to 10^9 in absolute value [Likely].
- n^2/2 = 5·10^9 comparisons is far too slow; the budget is O(n log n) or O(n) [Certain].
- The value range is too wide for a counting array, so membership must come from hashing or sorting [Certain].

**Common wrong turn here:** reaching for a boolean array indexed by value, which would need 2·10^9 slots.

## 2. Contract
- **Input:** a list of integers `nums`.
- **Output:** `True` if some value appears at least twice, else `False` [Certain].
- **Edge cases the output must handle:**
  - one element: `False`;
  - the duplicate pair at the two ends;
  - negative values and the extremes of the range;
  - all equal.

**Common wrong turn here:** returning the duplicate value or its count; only a boolean is asked.

## 3. Brute force
Compare every pair `i < j`. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** writing `nums[i] in nums[i + 1:]`, which looks like one loop but is O(n^2) and also copies the slice each time.

## 4. Target complexity
O(n) on average with hashing; O(n log n) with sorting also fits [Certain].

**Common wrong turn here:** believing `len(set(nums)) != len(nums)` is O(1); building the set is O(n).

## 5. Redundancy
> The brute force rescans all earlier elements to ask whether the current value was seen, for every element.

**Common wrong turn here:** calling the waste "comparing pairs twice", which only halves the work.

## 6. Tool and invariant
> A set of the values seen so far answers "seen before?" in O(1) average time; before index `i` is processed the set equals the set of `nums[:i]`, so the first value found in it is a duplicate.

**Common wrong turn here:** adding the value to the set before testing membership, which makes every value look like a duplicate.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `seen = set()`.
2. For each `x`: if `x in seen`, return `True`; otherwise add it.
3. After the loop, return `False`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 3, 1]` | `True` | duplicate at the two ends |
| `nums = [1, 2, 3, 4]` | `False` | no duplicate |
| `nums = [7]` | `False` | a single element |
| `nums = [-1000000000, 1000000000, -1000000000]` | `True` | extremes and negatives |
| `nums = [0, 0]` | `True` | smallest duplicate case, zero values |

**Common wrong turn here:** testing only the examples from the page, none of which has a single element.

## If you got stuck
- **At step 3:** a comprehension gap. State the output type (a boolean) and the two-element and one-element cases first.
- **At step 5:** the real algorithmic difficulty. Name the question the inner loop answers ("have I seen this value?"); a membership question is what a set answers.
- **At step 7:** an implementation problem. Test before you insert, and return as soon as you find a repeat.
