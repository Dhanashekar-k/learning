# 1512. Number of Good Pairs: model 7-step loop

[LeetCode 1512](https://leetcode.com/problems/number-of-good-pairs/) · Day 2, core · Tools allowed: what Days 1 and 2 teach (complexity budgets, Python's `dict` and `Counter`).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 100; values between 1 and 100 [Likely].
- n^2/2 ≈ 5000 checks, so the brute force already fits; the drill is to see the linear version and say why it is linear [Certain].

**Common wrong turn here:** concluding there is nothing to think about because the brute force passes; Day 2 is about reading the budget, and here the budget is generous.

## 2. Contract
- **Input:** a list `nums`.
- **Output:** the number of index pairs `i < j` with `nums[i] == nums[j]` [Certain].
- **Edge cases the output must handle:**
  - all distinct: 0;
  - all equal: n·(n − 1)/2;
  - a single element: 0;
  - several values, each repeated a different number of times.

**Common wrong turn here:** counting ordered pairs (both `(i, j)` and `(j, i)`), which doubles the answer.

## 3. Brute force
Check every pair `i < j`. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** letting `j` start at `i`, which counts each element paired with itself.

## 4. Target complexity
The constraints accept O(n^2); a single pass gives O(n) [Certain].

**Common wrong turn here:** sorting first "to group equal values", which adds O(n log n) for nothing.

## 5. Redundancy
> The brute force compares each element with every earlier element one at a time, though it only needs how many earlier elements have the same value.

**Common wrong turn here:** saying "it compares pairs twice"; it compares each pair once, just one by one.

## 6. Tool and invariant
> A running count where `seen[v]` is the number of earlier elements equal to `v`; when `x` arrives it forms exactly `seen[x]` new good pairs, one with each earlier copy.

**Common wrong turn here:** incrementing `seen[x]` before adding it to the total, which counts the element pairing with itself.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `total = 0`, `seen = {}`.
2. For each `x`: add `seen.get(x, 0)` to `total`, then increment `seen[x]`.
3. Return `total`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 3, 1, 1, 3]` | `4` | several values with different counts |
| `nums = [1, 1, 1, 1]` | `6` | all equal: 4·3/2 |
| `nums = [1, 2, 3]` | `0` | all distinct |
| `nums = [5]` | `0` | a single element |
| `nums = [2, 2]` | `1` | the smallest good pair |

**Common wrong turn here:** forgetting that three copies make three pairs, not two; check `[1, 1, 1]` gives 3.

## If you got stuck
- **At step 3:** a comprehension gap. List the good pairs of the first example by index; there are four.
- **At step 5:** the real algorithmic difficulty. Ask what each new element contributes: one pair per earlier copy. A count of earlier copies is all you need.
- **At step 7:** an implementation problem. Add before you increment; test `[2, 2]` (answer 1).
