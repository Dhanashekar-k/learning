# 2055. Plates Between Candles: model 7-step loop

[LeetCode 2055](https://leetcode.com/problems/plates-between-candles/) · Test 2, online-assessment style · Best tool: prefix sums plus nearest-candle arrays, taught on Day 6.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- `s` up to 10^5 characters of `*` (plate) and `|` (candle); up to 10^5 queries `[left, right]` [Likely].
- Scanning each query's substring is O(n·q) = 10^10: too slow. O(n + q) or O((n + q) log n) is needed [Certain].

**Common wrong turn here:** counting all plates in `[left, right]`; only plates between the outermost candles inside the range count.

## 2. Contract
- **Input:** `s` and `queries`.
- **Output:** for each query, the number of plates strictly between the leftmost and the rightmost candle inside `s[left..right]`; 0 if there are fewer than two candles there [Certain].
- **Edge cases the output must handle:**
  - no candles in the range;
  - exactly one candle;
  - candles at both ends of the range;
  - a range of one character.

**Common wrong turn here:** returning a negative count when the nearest candles cross over.

## 3. Brute force
For each query, find the first and last candle in the range by scanning, then count plates between them. Time O(n·q), space O(1) beyond the output [Certain].

**Common wrong turn here:** scanning from left to right only, which finds the first candle but not the last one efficiently.

## 4. Target complexity
O(n + q) [Certain].

**Common wrong turn here:** a segment tree; there are no updates.

## 5. Redundancy
> Each query rescans its substring, though "the nearest candle at or after i", "the nearest candle at or before i" and "plates before i" do not depend on the query and can each be precomputed for every position once.

**Common wrong turn here:** "queries overlap" without naming the three per-position facts.

## 6. Tool and invariant
> Precompute `nxt[i]` (first candle at or after i), `prv[i]` (last candle at or before i) and the prefix count of plates; a query's answer is `plates[prv[right]] − plates[nxt[left]]` when `nxt[left] < prv[right]`, else 0, because everything strictly between two candles that is not a candle is a plate.

**Common wrong turn here:** using the nearest candle before `left` instead of at or after it, which reaches outside the range.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `pre[i + 1] = pre[i] + (s[i] == "*")`.
2. `prv` from the left, `nxt` from the right (sentinels −1 and n).
3. For each `[l, r]`: `a, b = nxt[l], prv[r]`; answer `pre[b] − pre[a]` if `a < b`, else 0.

| Input | Expected | What it catches |
|---|---|---|
| `s = "*\|*\|**\|*", queries = [[0, 7], [1, 3], [0, 1], [2, 5]]` | `[3, 1, 0, 0]` | mixed cases |
| `s = "***", queries = [[0, 2]]` | `[0]` | no candles |
| `s = "\|\|", queries = [[0, 1], [0, 0]]` | `[0, 0]` | adjacent candles |
| `s = "\|*\|*\|", queries = [[0, 4], [1, 3], [2, 2]]` | `[2, 0, 0]` | a candle in the middle |
| `s = "*", queries = [[0, 0]]` | `[0]` | one plate |

**Common wrong turn here:** off-by-one in the prefix indices; `pre[b] − pre[a]` counts plates in `s[a..b−1]`, which is right because `s[a]` is a candle.

## If you got stuck
- **At step 3:** a comprehension gap. For `[0, 7]` in the first test, circle the outermost candles and count the plates between.
- **At step 5:** the real algorithmic difficulty. Each query needs two candle positions and one range count; precompute all three per position.
- **At step 7:** an implementation problem. Sentinels for "no candle" and the `a < b` check.
