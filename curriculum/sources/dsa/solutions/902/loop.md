# 902. Numbers At Most N Given Digit Set: model 7-step loop

[LeetCode 902](https://leetcode.com/problems/numbers-at-most-n-given-digit-set/) · Day 44, optional · Tools allowed: Days 1 to 44 (digit DP, Day 44)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Digits are distinct, from '1'..'9', sorted; 1 ≤ n ≤ 10^9 [Likely].
- O(L · |D|) for L digits of n [Certain].

**Common wrong turn here:** enumerating all candidates (|D|^L can be 9^9).

## 2. Contract
- **Input:** `digits`, n.
- **Output:** how many positive integers ≤ n can be written with those digits [Certain].
- **Edge cases the output must handle:**
  - a digit of n not in the set (stop early);
  - n itself writable;
  - single digit set below n's first digit.

**Common wrong turn here:** forgetting shorter numbers.

## 3. Brute force
Enumerate every number with 1..L digits from the set and count those ≤ n. Time O(|D|^L · L), space O(L) [Certain].

**Common wrong turn here:** counting only length-L numbers.

## 4. Target complexity
O(L · |D|) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Enumeration lists numbers one by one, though shorter numbers are counted by |D|^len, and length-L numbers are counted digit by digit: smaller digits at a position free all later positions.

**Common wrong turn here:** not naming the tight prefix walk.

## 6. Tool and invariant
> Walking n's digits left to right with an equal prefix, each smaller allowed digit adds |D|^(remaining); if n's digit is not allowed, stop; finishing the walk adds 1 for n itself.

**Common wrong turn here:** adding 1 even when the walk stopped early.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Add Σ |D|^l for l < L.
2. Walk n's digits adding smaller-digit counts; stop if the digit is missing.
3. Add 1 if the walk completes.

| Input | Expected | What it catches |
|---|---|---|
| `digits = ["1", "3", "5", "7"], n = 100` | `20` | the ordinary case |
| `digits = ["1", "4", "9"], n = 1000000000` | `29523` | large n |
| `digits = ["7"], n = 8` | `1` | single digit |
| `digits = ["3"], n = 2` | `0` | none |

**Common wrong turn here:** no 'none' test.

## If you got stuck
- **At step 3:** a comprehension gap. Count the two-digit numbers in the first test.
- **At step 5:** the real algorithmic difficulty. What happens after you place a smaller digit?
- **At step 7:** an implementation problem. Stop when n's digit is missing.
