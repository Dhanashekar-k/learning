# 202. Happy Number: model 7-step loop

[LeetCode 202](https://leetcode.com/problems/happy-number/) · Day 7, coverage set · Tools allowed: Days 1 to 7 (hash sets). Fast and slow pointers, in the solutions, come on Day 12.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 2^31 − 1 [Likely].
- A 10-digit number maps to at most 10·81 = 810, and every number below 1000 maps to at most 3·81 = 243, so after one step the sequence lives below 1000 [Certain].
- Hence the sequence either reaches 1 or repeats within about a thousand steps [Certain].

**Common wrong turn here:** worrying that the sequence could grow without bound; the digit-square sum shrinks large numbers fast.

## 2. Contract
- **Input:** a positive integer `n`.
- **Output:** `True` if repeatedly replacing a number by the sum of the squares of its digits reaches 1, else `False` (the sequence cycles forever) [Certain].
- **Edge cases the output must handle:**
  - n = 1: `True` immediately;
  - a cycle that does not contain 1 (starting from 2 or 4);
  - the largest input;
  - numbers that reach 1 after several steps (7, 19).

**Common wrong turn here:** stopping when a digit sum is a single digit and calling it unhappy.

## 3. Brute force
Run the sequence for a fixed number of steps (1000 is enough by the bound above) and report whether 1 appeared. Time O(1000 · digits), space O(1); correct only because of the bound [Certain].

**Common wrong turn here:** picking an arbitrary step limit such as 100 without justifying it.

## 4. Target complexity
O(log n) for the first step plus O(1) afterwards (all later numbers are below 1000) [Certain].

**Common wrong turn here:** analysing the number of steps as unbounded and settling for a time limit as the stopping rule.

## 5. Redundancy
> The brute force keeps stepping without remembering where it has been, though each value determines the rest of the sequence, so the first repeated value already proves a cycle.

**Common wrong turn here:** saying "the digit sums are slow"; computing one is O(digits), the issue is not knowing when to stop.

## 6. Tool and invariant
> A set of the values produced so far: if the next value is 1 the number is happy, and if it is already in the set the sequence has entered a loop without 1 and will repeat forever.

**Common wrong turn here:** adding the value to the set after checking it against 1 but before computing the next value, then testing membership of the wrong value.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `seen = set()`.
2. While `n != 1` and `n` not in `seen`: add `n`; replace `n` by the sum of the squares of its digits.
3. Return `n == 1`.

| Input | Expected | What it catches |
|---|---|---|
| `n = 19` | `True` | the ordinary happy case |
| `n = 2` | `False` | an unhappy cycle |
| `n = 1` | `True` | already 1 |
| `n = 7` | `True` | a single digit that is still happy |
| `n = 4` | `False` | a start inside the unhappy cycle |
| `n = 2147483647` | `False` | the largest input |

**Common wrong turn here:** treating every single-digit result other than 1 as unhappy (7 is happy).

## If you got stuck
- **At step 3:** a comprehension gap. Run the sequence for 2 by hand until a number repeats; the cycle is the "loop endlessly" in the statement.
- **At step 5:** the real algorithmic difficulty. Recognise "detect a repeat in a deterministic sequence": remember what you have seen.
- **At step 7:** an implementation problem. Test `n != 1` and membership before computing the next value, and compute digits with `% 10` and `// 10` (or `str`).
