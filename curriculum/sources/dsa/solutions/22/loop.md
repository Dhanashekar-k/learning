# 22. Generate Parentheses: model 7-step loop

[LeetCode 22](https://leetcode.com/problems/generate-parentheses/) · Day 19, core · Tools allowed: Days 1 to 19 (backtracking with constraints, Day 19).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- `1 ≤ n ≤ 8` [Likely].
- The answer has Catalan(n) strings (1430 at n = 8); filtering all 2^(2n) = 65536 strings also passes, but pruning generates only valid prefixes [Certain].

**Common wrong turn here:** building strings by inserting `()` into smaller answers and deduplicating, which is slow and easy to get wrong.

## 2. Contract
- **Input:** n.
- **Output:** every balanced string of n pairs, each once, any order [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - nested versus side-by-side shapes.

**Common wrong turn here:** producing only fully nested or only side-by-side strings.

## 3. Brute force
Generate all 2^(2n) strings of `(` and `)` and keep the balanced ones. Time O(n·4^n), space O(n·Catalan(n)) [Certain].

**Common wrong turn here:** a balance check that only compares totals, accepting `)(`.

## 4. Target complexity
O(n·Catalan(n)), the output size [Certain].

**Common wrong turn here:** expecting polynomial time.

## 5. Redundancy
> The brute force builds strings that went invalid early (a `)` with no partner, or more than n `(`), though a prefix that is already invalid can never be completed, so the search can refuse those characters on the spot.

**Common wrong turn here:** "too many strings" without the prefix condition.

## 6. Tool and invariant
> Backtracking with counts `open` and `close`: a prefix can be completed exactly when `close ≤ open ≤ n`, so add `(` while `open < n` and `)` while `close < open`, and record at length 2n.

**Common wrong turn here:** allowing `)` while `close < n`, which creates unbalanced prefixes.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `go(path, open, close)`.
2. If the length is 2n, record; if `open < n`, extend with `(`; if `close < open`, extend with `)`.
3. Start with `go([], 0, 0)`.

| Input | Expected | What it catches |
|---|---|---|
| `n = 1` | `["()"]` | the smallest case |
| `n = 2` | `["(())", "()()"]` | nested and side by side |
| `n = 3` | `["((()))", "(()())", "(())()", "()(())", "()()()"]` | the ordinary case |
| `n = 4` | `["(((())))", "((()()))", "((())())", "((()))()", "(()(()))", "(()()())", "(()())()", "(())(())", "(())()()", "()((()))", "()(()())", "()(())()", "()()(())", "()()()()"]` | 14 shapes |

**Common wrong turn here:** comparing order; the checker sorts.

## If you got stuck
- **At step 3:** a comprehension gap. Write the five strings for n = 3 by hand.
- **At step 5:** the real algorithmic difficulty here is small: a prefix stays completable while `close ≤ open ≤ n`.
- **At step 7:** an implementation problem. Two guarded branches, no deduplication needed.
