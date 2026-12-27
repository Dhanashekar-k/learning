# 509. Fibonacci Number: model 7-step loop

[LeetCode 509](https://leetcode.com/problems/fibonacci-number/) · Day 15, core · Tools allowed: Days 1 to 15 (recursion and memoisation, Day 15).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- `0 ≤ n ≤ 30` [Likely].
- Even the exponential recursion (about 1.6^30 ≈ 1.3 million calls) finishes, but slowly in Python; the point is to see why it is exponential and fix it [Certain].

**Common wrong turn here:** concluding "it passes, so it is fine" without counting the calls.

## 2. Contract
- **Input:** an integer `n`.
- **Output:** F(n), with F(0) = 0, F(1) = 1, F(n) = F(n − 1) + F(n − 2) [Certain].
- **Edge cases the output must handle:**
  - n = 0;
  - n = 1;
  - the largest n.

**Common wrong turn here:** starting the sequence at 1, 1 and returning F(n + 1).

## 3. Brute force
Recurse directly on the definition. Time O(φ^n) with φ ≈ 1.618, space O(n) stack [Certain].

**Common wrong turn here:** saying the brute force is O(2^n) and stopping there; the bound is right but loose, and the cause (repeated subproblems) is what matters.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** keeping a full array of n values when two suffice.

## 5. Redundancy
> The plain recursion computes the same F(k) over and over (F(n − 2) is computed by both F(n) and F(n − 1)), though each value depends only on the two before it.

**Common wrong turn here:** "recursion is slow" instead of "the same subproblem is solved many times".

## 6. Tool and invariant
> Iterate upward holding `(a, b) = (F(i), F(i + 1))`; one step turns it into `(F(i + 1), F(i + 2))`, so after n steps `a = F(n)`.

**Common wrong turn here:** running n − 1 steps, an off-by-one that returns F(n − 1).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `a, b = 0, 1`.
2. Repeat n times: `a, b = b, a + b`.
3. Return `a`.

| Input | Expected | What it catches |
|---|---|---|
| `n = 2` | `1` | the ordinary case |
| `n = 4` | `3` | a few steps |
| `n = 0` | `0` | zero steps |
| `n = 1` | `1` | one step |
| `n = 30` | `832040` | the upper bound |

**Common wrong turn here:** testing only small n, where an exponential solution looks fine.

## If you got stuck
- **At step 3:** a comprehension gap. Write F(0) to F(6) by hand.
- **At step 5:** the real algorithmic difficulty. Draw the call tree for F(5) and circle the repeated calls.
- **At step 7:** an implementation problem. Two variables and exactly n steps.
