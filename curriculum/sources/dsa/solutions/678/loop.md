# 678. Valid Parenthesis String: model 7-step loop

[LeetCode 678](https://leetcode.com/problems/valid-parenthesis-string/) · Day 35, coverage set · Tools allowed: Days 1 to 35 (greedy, Day 32; memoised search, Day 33; stacks, Day 8).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 100; characters "(", ")" and "*" [Likely].
- Trying all 3^k meanings of the stars is exponential; a DP over (index, open count) is O(n^2), and the greedy range is O(n) [Certain].

**Common wrong turn here:** treating every "*" as "(" or every "*" as ")".

## 2. Contract
- **Input:** `s`; each "*" may be "(", ")" or empty.
- **Output:** `True` if some choice for the stars makes s a balanced parenthesis string [Certain].
- **Edge cases the output must handle:**
  - only stars (True);
  - ")" before any "(" or star (False);
  - unmatched "(" near the end that stars after it can close.

**Common wrong turn here:** letting a star before a "(" close it.

## 3. Brute force
Try every meaning of every star and check balance. Time O(3^k · n), space O(n) [Certain].

**Common wrong turn here:** checking only that the final balance is 0, forgetting that it must never go negative.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** stopping at the O(n^2) DP.

## 5. Redundancy
> Enumerating star meanings ignores that all that matters at each point is the set of possible open counts, and that set is always a contiguous range [lo, hi], so two numbers describe it.

**Common wrong turn here:** "choices branch" without the range argument.

## 6. Tool and invariant
> Track `lo` and `hi`, the smallest and largest possible open counts: "(" adds 1 to both, ")" subtracts 1 from both, "*" does lo − 1 and hi + 1; fail if hi < 0, clamp lo at 0, and succeed if lo == 0 at the end.

**Common wrong turn here:** not clamping lo, which lets an impossible negative count look reachable.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `lo = hi = 0`.
2. For each character, update; if hi < 0 return False; `lo = max(lo, 0)`.
3. Return `lo == 0`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "()"` | `True` | balanced |
| `s = "(*)"` | `True` | star as empty |
| `s = "(*))"` | `True` | star as "(" |
| `s = ")("` | `False` | wrong order |
| `s = "*("` | `False` | star cannot close a later "(" |
| `s = "((*)"` | `True` | star as ")" |

**Common wrong turn here:** no test where a star appears before the "(" it would need to close.

## If you got stuck
- **At step 3:** a comprehension gap. Find a meaning of the star in "(*))".
- **At step 5:** the real algorithmic difficulty. Why are the reachable open counts a contiguous range?
- **At step 7:** an implementation problem. Clamp lo at 0 after each step; fail as soon as hi < 0.
