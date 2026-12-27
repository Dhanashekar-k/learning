# 169. Majority Element: model 7-step loop

[LeetCode 169](https://leetcode.com/problems/majority-element/) · Day 2, drill · Tools allowed: what Days 1 and 2 teach (complexity budgets, Python's `dict`, `Counter` and `sorted`). The O(1)-space voting method in the solutions is not part of the plan's lessons.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 5·10^4; values up to 10^9 in absolute value; a majority element (more than n/2 copies) always exists [Likely].
- O(n^2) = 2.5·10^9 is too slow; O(n) or O(n log n) fits [Certain].
- The guarantee that a majority exists is itself a constraint you can use [Certain].

**Common wrong turn here:** ignoring the guarantee and writing code to handle "no majority", which is not asked.

## 2. Contract
- **Input:** a list `nums` in which one value occurs more than `n // 2` times.
- **Output:** that value [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - the majority is negative;
  - the majority is exactly `n // 2 + 1` copies, scattered;
  - the majority value is not the first element.

**Common wrong turn here:** reading "majority" as "most frequent" and using `>= n/2`; the guarantee is strictly more than half.

## 3. Brute force
For each element, count its occurrences with a full scan and return it if the count exceeds `n // 2`. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** counting with `nums.count(x)` inside the loop and calling it O(n).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** settling on sorting as "optimal"; it is O(n log n), fine here, but the count is linear.

## 5. Redundancy
> The brute force recounts the same value from scratch for every one of its occurrences, though one pass can keep a running count per value.

**Common wrong turn here:** describing the waste as "checking values that are not the majority", which no algorithm can avoid knowing in advance.

## 6. Tool and invariant
> A frequency dict where `count[x]` is the number of copies of `x` seen so far; the first value whose count passes `n // 2` is the majority, because no other value can ever reach that count.

**Common wrong turn here:** returning the value with the largest count after a partial pass, before its count has passed half.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `half = len(nums) // 2`; `count = {}`.
2. For each `x`: increment `count[x]`; if it exceeds `half`, return `x`.
3. The guarantee means the loop always returns.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [3, 2, 3]` | `3` | the ordinary case |
| `nums = [2, 2, 1, 1, 1, 2, 2]` | `2` | the majority is not the first to lead |
| `nums = [1]` | `1` | a single element |
| `nums = [-1, -1, 2]` | `-1` | a negative majority |
| `nums = [6, 5, 5]` | `5` | the first element is not the answer |

**Common wrong turn here:** using `>= half` with `half = n // 2`; on `[1, 2, 2]` (n = 3, half = 1) the very first element already reaches 1 and the code returns 1.

## If you got stuck
- **At step 3:** a comprehension gap. Write what "more than n/2 times" means for n = 7 (at least 4) and n = 6 (at least 4).
- **At step 5:** the real algorithmic difficulty. A value's count is the only thing you need, and you can keep all counts at once in one pass.
- **At step 7:** an implementation problem. The comparison must be strictly greater than `n // 2`.
