# 1963. Minimum Number of Swaps to Make the String Balanced: model 7-step loop

[LeetCode 1963](https://leetcode.com/problems/minimum-number-of-swaps-to-make-the-string-balanced/) · Day 27, mixed (unlabelled practice) · Best tool: a balance counter (stacks, Day 8) plus a counting argument.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Even length n up to 10^6, with exactly n/2 `[` and n/2 `]` [Likely].
- Searching over swaps is exponential; the answer comes from one O(n) scan [Certain].

**Common wrong turn here:** simulating swaps greedily on a 10^6-character list without a proof.

## 2. Contract
- **Input:** a string `s` of brackets.
- **Output:** the minimum number of swaps (any two positions) to make s balanced [Certain].
- **Edge cases the output must handle:**
  - already balanced (0);
  - `"]["` (1);
  - all closing brackets first.

**Common wrong turn here:** counting adjacent swaps only.

## 3. Brute force
Breadth-first search over strings, where each move swaps two positions, until a balanced string is reached. Exponential states, space likewise; usable only for tiny inputs [Certain].

**Common wrong turn here:** depth-first search without a visited set.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** a stack holding the whole string (O(n) space, unnecessary).

## 5. Redundancy
> The search tries every swap, though after cancelling matched pairs the string reduces to m unmatched `]` followed by m unmatched `[`, and one swap fixes two unmatched pairs, so the answer is ⌈m/2⌉.

**Common wrong turn here:** "too many swaps" without the reduced form.

## 6. Tool and invariant
> Scan with `bal` (+1 for `[`, −1 for `]`); the most negative value reached is −m, where m is the number of unmatched `]`; each swap of an unmatched `]` with an unmatched `[` raises that minimum by 2 at best, so the answer is `(m + 1) // 2`.

**Common wrong turn here:** returning m instead of ⌈m/2⌉.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `bal = low = 0`.
2. For each character update `bal` and `low = min(low, bal)`.
3. Return `(−low + 1) // 2`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "][]["` | `1` | the ordinary case |
| `s = "]]][[["` | `2` | three unmatched pairs |
| `s = "[]"` | `0` | balanced |
| `s = "]["` | `1` | the smallest unbalanced case |
| `s = "]][["` | `1` | one swap fixes two pairs |
| `s = "]]]][[[["` | `2` | four unmatched pairs |

**Common wrong turn here:** no test with an even number of unmatched pairs.

## If you got stuck
- **At step 3:** a comprehension gap. Find a single swap that balances `"]][["`.
- **At step 5:** the real algorithmic difficulty. Cancel matched pairs first; the rest is `]]..[[..`, and one swap fixes two pairs.
- **At step 7:** an implementation problem. Track the minimum balance, then take the ceiling of half.
