# 20. Valid Parentheses: model 7-step loop

[LeetCode 20](https://leetcode.com/problems/valid-parentheses/) · Day 8, core · Tools allowed: Days 1 to 8 (stacks).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Length up to 10^4; only the six characters `()[]{}` [Likely].
- Repeated rescans are O(n^2) = 10^8: too slow in Python; one pass is O(n) [Certain].

**Common wrong turn here:** counting each bracket type separately, which accepts `"([)]"`.

## 2. Contract
- **Input:** a string `s` of brackets.
- **Output:** `True` if every opener is closed by the same type, in the right order, and every closer has an opener [Certain].
- **Edge cases the output must handle:**
  - interleaved types (`"([)]"`): `False`;
  - a closer with nothing open (`"]"`);
  - openers left at the end (`"("`);
  - nesting (`"{[]}"`).

**Common wrong turn here:** returning `True` when the scan ends without checking that nothing is still open.

## 3. Brute force
Repeatedly delete any adjacent matching pair `()`, `[]` or `{}` until none is left; valid exactly when the string becomes empty. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** deleting only one kind of pair per pass and stopping too early.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** worrying about O(n) space being "too much"; it is required in the worst case (all openers).

## 5. Redundancy
> The brute force rescans the whole string after every deletion, though the only opener a new closer can match is the most recent one still unmatched.

**Common wrong turn here:** saying "it deletes characters slowly"; the rescans are the cost.

## 6. Tool and invariant
> A stack of the openers not yet matched, most recent on top: a closer is valid exactly when the top is its own opener, and the string is valid when every closer pops a match and the stack ends empty.

**Common wrong turn here:** popping without first checking that the stack is non-empty.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `pair = {')': '(', ']': '[', '}': '{'}`, `st = []`.
2. For each character: if it is an opener, push it; else if the stack is empty or its top is not `pair[c]`, return `False`; else pop.
3. Return `not st`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "()[]{}"` | `True` | consecutive pairs |
| `s = "([)]"` | `False` | interleaved types |
| `s = "{[]}"` | `True` | nesting |
| `s = "("` | `False` | an opener left at the end |
| `s = "]"` | `False` | a closer with an empty stack |
| `s = "(]"` | `False` | wrong type |

**Common wrong turn here:** testing only valid strings.

## If you got stuck
- **At step 3:** a comprehension gap. Write why `"([)]"` is invalid: `)` arrives while `[` is the most recent open bracket.
- **At step 5:** the real algorithmic difficulty. "The most recent unresolved thing" is the lesson's definition of a stack.
- **At step 7:** an implementation problem. Guard the pop, and check the stack is empty at the end.
