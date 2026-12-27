# 1249. Minimum Remove to Make Valid Parentheses: model 7-step loop

[LeetCode 1249](https://leetcode.com/problems/minimum-remove-to-make-valid-parentheses/) · Test 2, cold · Best tool: a stack of unmatched indices, taught on Day 8.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Length up to 10^5; characters are `(`, `)` and lowercase letters [Likely].
- Trying subsets of parentheses to remove is exponential; one or two linear passes are needed [Certain].

**Common wrong turn here:** building the answer with repeated string concatenation or deletion inside a loop, which can be quadratic.

## 2. Contract
- **Input:** a string `s`.
- **Output:** a valid string obtained by deleting the fewest parentheses; letters are never deleted; when several answers exist, any one is accepted [Certain].
- **Edge cases the output must handle:**
  - no parentheses;
  - only unmatched parentheses (empty result);
  - `)` before any `(`;
  - trailing unmatched `(`.

**Common wrong turn here:** thinking the answer is unique and comparing against one expected string.

## 3. Brute force
Try deleting 0, 1, 2, ... parentheses in every combination and return the first valid result. Exponential time, O(n) space [Certain].

**Common wrong turn here:** deleting only `)` characters, which leaves extra `(` behind.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** matching each `)` by scanning backwards for a free `(` (O(n^2)).

## 5. Redundancy
> The brute force tries many deletion sets, though a left-to-right scan identifies exactly the `)` with no partner and the `(` left over at the end, and deleting exactly those is forced and sufficient.

**Common wrong turn here:** "subsets are many" without saying which characters must go.

## 6. Tool and invariant
> Scan with a stack of indices of unmatched `(`: a `)` pops its partner or, if the stack is empty, is marked for deletion; whatever remains on the stack at the end is also deleted, and every deletion is forced because no valid result can keep those characters with the same characters kept elsewhere.

**Common wrong turn here:** pushing characters instead of indices, so the leftovers cannot be located.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `drop = set()`, `stack = []`.
2. For each i: on `(` push i; on `)` pop if possible, else add i to `drop`.
3. Add the remaining stack indices to `drop`; join the characters whose index is not in `drop`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "lee(t(c)o)de)"` | `"lee(t(c)o)de"` | one extra `)` (other answers of the same length are valid) |
| `s = "a)b(c)d"` | `"ab(c)d"` | `)` before any `(` |
| `s = "))(("` | `""` | everything removed |
| `s = "abc"` | `"abc"` | no parentheses |
| `s = "((("` | `""` | trailing `(` |
| `s = "())()((("` | `"()()"` | both kinds of leftovers |

**Common wrong turn here:** forgetting to remove the `(` still on the stack.

## If you got stuck
- **At step 3:** a comprehension gap. Scan the first example with a running balance and mark where it goes negative.
- **At step 5:** the real algorithmic difficulty here is small: unmatched `)` and leftover `(` are exactly the characters to delete.
- **At step 7:** an implementation problem. Indices on the stack, and a final pass that joins the kept characters.
