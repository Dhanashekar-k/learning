# 238. Product of Array Except Self: model 7-step loop

[LeetCode 238](https://leetcode.com/problems/product-of-array-except-self/) · Day 6, core · Tools allowed: Days 1 to 6 (prefix and suffix accumulations).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n between 2 and 10^5; values in [-30, 30]; every prefix and suffix product fits in a 32-bit integer; division is not allowed; the follow-up asks for O(1) extra space besides the output [Likely].
- O(n^2) = 10^10 is impossible; O(n) is the target [Certain].
- Zeros are allowed, which is one reason division would be fragile even if it were permitted [Certain].

**Common wrong turn here:** dividing the total product by `nums[i]`, which the statement forbids and which fails on zeros.

## 2. Contract
- **Input:** a list `nums`.
- **Output:** a list `answer` with `answer[i]` = the product of every element except `nums[i]` [Certain].
- **Edge cases the output must handle:**
  - one zero: only its own position is non-zero;
  - two or more zeros: every position is 0;
  - negative values (signs must come out right);
  - n = 2 (each answer is the other element).

**Common wrong turn here:** special-casing zeros with a division-based method and getting the two-zero case wrong.

## 3. Brute force
For each i, multiply all other elements. Time O(n^2), space O(1) besides the output [Certain].

**Common wrong turn here:** skipping elements equal to `nums[i]` instead of skipping index i.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** thinking the no-division rule forces O(n log n); it does not.

## 5. Redundancy
> The brute force remultiplies the same prefix and suffix products for every index, though the product except `i` is the product of everything left of `i` times everything right of it.

**Common wrong turn here:** "it multiplies the same numbers many times" without naming the left/right split that removes it.

## 6. Tool and invariant
> Two sweeps: during the left-to-right sweep `answer[i]` becomes the product of `nums[:i]`; during the right-to-left sweep a running `suffix` holds the product of `nums[i + 1:]`, and multiplying it in gives the product of all elements except `nums[i]`.

**Common wrong turn here:** including `nums[i]` in its own prefix (multiplying before storing instead of storing before multiplying).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `answer = [1] * n`; `prefix = 1`; for i from 0 to n − 1: `answer[i] = prefix`, then `prefix *= nums[i]`.
2. `suffix = 1`; for i from n − 1 down to 0: `answer[i] *= suffix`, then `suffix *= nums[i]`.
3. Return `answer`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 3, 4]` | `[24, 12, 8, 6]` | the ordinary case |
| `nums = [-1, 1, 0, -3, 3]` | `[0, 0, 9, 0, 0]` | one zero |
| `nums = [0, 0]` | `[0, 0]` | two zeros |
| `nums = [2, 3]` | `[3, 2]` | n = 2 |
| `nums = [0, 4, 5]` | `[20, 0, 0]` | a zero at the start |
| `nums = [-2, -3, 4]` | `[-12, -8, 6]` | signs |

**Common wrong turn here:** updating `prefix` before writing `answer[i]`, which includes `nums[i]` and shifts every value.

## If you got stuck
- **At step 3:** a comprehension gap. Write `answer[2]` of the first example as (1·2)·(4): left part times right part.
- **At step 5:** the real algorithmic difficulty. Once the answer is "left product times right product", both are prefix-style accumulations, the multiplicative version of Day 6's prefix sums.
- **At step 7:** an implementation problem. Store, then multiply, in both sweeps; test one zero and two zeros.
