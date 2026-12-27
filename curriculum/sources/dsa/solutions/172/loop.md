# 172. Factorial Trailing Zeroes: model 7-step loop

[LeetCode 172](https://leetcode.com/problems/factorial-trailing-zeroes/) · Day 36, optional · Tools allowed: Days 1 to 36 (bits and number theory, Day 36)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 ≤ n ≤ 10^4 [Likely].
- Counting factors of 5 is O(log n) [Certain].

**Common wrong turn here:** computing n! (10^4! has 35660 digits; slow and pointless).

## 2. Contract
- **Input:** n.
- **Output:** the number of trailing zeros of n! [Certain].
- **Edge cases the output must handle:**
  - n = 0 (0! = 1);
  - n = 25 (two 5s in 25);
  - n below 5.

**Common wrong turn here:** counting only multiples of 5 once each.

## 3. Brute force
Compute n! as a big integer and strip zeros. Time O(n² log n) in digit work, space O(n log n) [Certain].

**Common wrong turn here:** counting zeros anywhere, not only trailing ones.

## 4. Target complexity
O(log n) [Certain].

**Common wrong turn here:** O(n) by counting 5s per factor.

## 5. Redundancy
> Building n! does work on every digit, though each trailing zero is one factor 10 = 2 · 5 and 2s are always more plentiful, so only the number of 5s in 1..n matters.

**Common wrong turn here:** not naming the count of 5s.

## 6. Tool and invariant
> Σ_k ⌊n / 5^k⌋ counts each multiple of 5^k once per power, so a number with j factors of 5 is counted j times.

**Common wrong turn here:** stopping after ⌊n / 5⌋.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. count = 0.
2. While n: n //= 5; count += n.
3. Return count.

| Input | Expected | What it catches |
|---|---|---|
| `n = 3` | `0` | below 5 |
| `n = 5` | `1` | one five |
| `n = 0` | `0` | zero |
| `n = 25` | `6` | 25 has two fives |

**Common wrong turn here:** no test with 25.

## If you got stuck
- **At step 3:** a comprehension gap. Count the 5s in 1..25 by hand.
- **At step 5:** the real algorithmic difficulty. Why are 2s never the limit?
- **At step 7:** an implementation problem. Add ⌊n / 5^k⌋ for every k.
