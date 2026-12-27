# 664. Strange Printer: model 7-step loop

[LeetCode 664](https://leetcode.com/problems/strange-printer/) · Day 43, optional · Tools allowed: Days 1 to 43 (interval and bitmask DP, Day 43)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 100, lowercase [Likely].
- Interval DP: O(n³) ≈ 10^6 [Certain].

**Common wrong turn here:** counting runs of equal letters (it ignores painting over).

## 2. Contract
- **Input:** `s`.
- **Output:** the fewest turns, each painting one letter over a contiguous range [Certain].
- **Edge cases the output must handle:**
  - one letter;
  - all equal (1);
  - alternating letters.

**Common wrong turn here:** forbidding overpainting.

## 3. Brute force
Breadth-first search over canvas states, each move painting one range with one letter. Time exponential in n, space the same [Certain].

**Common wrong turn here:** starting from s and erasing (painting is not reversible).

## 4. Target complexity
O(n³) [Certain].

**Common wrong turn here:** nothing much faster known for interviews.

## 5. Redundancy
> The canvas search explores every partial painting, though the cost of s[i..j] depends only on the interval: either print s[j] alone or print it in the same stroke as an earlier equal letter s[k].

**Common wrong turn here:** not naming the merge with an equal letter.

## 6. Tool and invariant
> f(i, j) = min(f(i, j − 1) + 1, min over k in [i, j) with s[k] = s[j] of f(i, k) + f(k + 1, j − 1)), with f of an empty range 0 and f(i, i) = 1.

**Common wrong turn here:** splitting at every k without requiring s[k] = s[j].

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Collapse runs of equal letters (they never need separate strokes).
2. Fill f by increasing interval with the recurrence.
3. Return f(0, n − 1).

| Input | Expected | What it catches |
|---|---|---|
| `s = "aaabbb"` | `2` | two runs |
| `s = "aba"` | `2` | overpaint the middle |
| `s = "a"` | `1` | one letter |
| `s = "abab"` | `3` | alternating |

**Common wrong turn here:** no overpaint test.

## If you got stuck
- **At step 3:** a comprehension gap. Paint 'aba' in two strokes.
- **At step 5:** the real algorithmic difficulty. When can the last letter share a stroke?
- **At step 7:** an implementation problem. Collapse runs first.
