# 946. Validate Stack Sequences: model 7-step loop

[LeetCode 946](https://leetcode.com/problems/validate-stack-sequences/) · Day 11, mixed (unlabelled practice) · Best tool: simulate the stack, taught on Day 8.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 1000; `pushed` holds distinct values; `popped` is a permutation of `pushed` [Likely].
- Searching over all interleavings of pushes and pops is exponential; a direct simulation is O(n) [Certain].
- Distinct values make the top of the stack identifiable by value [Certain].

**Common wrong turn here:** treating it as a counting problem; the order of operations is everything.

## 2. Contract
- **Input:** `pushed` and `popped`.
- **Output:** `True` if some sequence of pushes (in `pushed` order) and pops on an empty stack produces exactly `popped` [Certain].
- **Edge cases the output must handle:**
  - pop order equal to push order (push, pop each time);
  - pop order reversed (push all, pop all);
  - an impossible order such as `[3, 1, 2]` after pushing 1, 2, 3;
  - one element.

**Common wrong turn here:** assuming all pushes happen before any pop.

## 3. Brute force
Explore every choice at each step (push the next value, or pop if the top matches the next expected value) with backtracking. Exponential time in the worst case, O(n) space [Certain].

**Common wrong turn here:** popping even when the top does not match the next value in `popped`.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** worrying about which choice to make; with distinct values the choice is forced.

## 5. Redundancy
> The backtracking explores choices that are already decided, because with distinct values the next value of `popped` can only leave the stack once it is on top, so popping whenever the top matches is never wrong.

**Common wrong turn here:** naming "deep recursion" as the waste; the waste is exploring a choice that is not a real choice.

## 6. Tool and invariant
> Simulate greedily: push values in order and, after each push, pop while the top equals the next expected value; the sequence is valid exactly when every value has been popped at the end.

**Common wrong turn here:** popping at most once per push instead of in a loop.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `st = []`, `j = 0`.
2. For each `x` in `pushed`: push `x`; while the stack is non-empty and its top equals `popped[j]`, pop and increment `j`.
3. Return `j == n` (equivalently, the stack is empty).

| Input | Expected | What it catches |
|---|---|---|
| `pushed = [1, 2, 3, 4, 5], popped = [4, 5, 3, 2, 1]` | `True` | the ordinary case |
| `pushed = [1, 2, 3, 4, 5], popped = [4, 3, 5, 1, 2]` | `False` | 1 is buried under 2 |
| `pushed = [1], popped = [1]` | `True` | one element |
| `pushed = [1, 2], popped = [1, 2]` | `True` | pop right after each push |
| `pushed = [1, 2], popped = [2, 1]` | `True` | push all, pop all |
| `pushed = [1, 2, 3], popped = [3, 1, 2]` | `False` | an impossible order |

**Common wrong turn here:** testing only valid sequences.

## If you got stuck
- **At step 3:** a comprehension gap. Act out the first example with a physical stack of cards.
- **At step 5:** the real algorithmic difficulty. Notice there is never a real choice: pop exactly when the top is the value that must come out next.
- **At step 7:** an implementation problem. Pop in a `while` loop after each push.
