# 155. Min Stack: model 7-step loop

[LeetCode 155](https://leetcode.com/problems/min-stack/) · Day 8, core · Tools allowed: Days 1 to 8 (stacks).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Values are 32-bit integers; up to 3·10^4 calls; `pop`, `top` and `getMin` are only called on a non-empty stack; every operation must be O(1) [Likely].
- Computing the minimum by scanning is O(n) per call, up to 4.5·10^8 in total: too slow [Certain].

**Common wrong turn here:** keeping a single `min` variable, which cannot recover the previous minimum after a pop.

## 2. Contract
- **Input:** a class `MinStack` with `push(val)`, `pop()`, `top()`, `getMin()`.
- **Output:** `top` returns the last pushed value still present; `getMin` returns the smallest value still present [Certain].
- **Edge cases the output must handle:**
  - the minimum pushed twice, then one copy popped;
  - popping the current minimum;
  - negative values;
  - one element.

**Common wrong turn here:** removing the minimum from a side structure when a different value is popped.

## 3. Brute force
A plain list; `getMin` scans it. `push`/`pop`/`top` O(1), `getMin` O(n); space O(n) [Certain].

**Common wrong turn here:** sorting on every push, which makes `top` wrong (the order of pushes is lost) as well as slow.

## 4. Target complexity
O(1) for every operation [Certain].

**Common wrong turn here:** a heap, which gives O(log n) and cannot delete the popped element cheaply.

## 5. Redundancy
> The brute force rescans the whole stack for the minimum on every call, though the minimum of the stack below any element never changes while that element is on the stack.

**Common wrong turn here:** "scanning is slow"; the reason it can be avoided is that the stack below an element is frozen.

## 6. Tool and invariant
> Store with each element the minimum of the stack up to and including it: the top entry's stored minimum is then always the minimum of the whole stack, and popping restores the previous minimum automatically.

**Common wrong turn here:** storing only the element and recomputing the minimum after each pop.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `st` holds pairs `(val, minSoFar)`.
2. `push(v)`: append `(v, min(v, st[-1][1]))` (or `(v, v)` when empty).
3. `pop()`: pop; `top()`: `st[-1][0]`; `getMin()`: `st[-1][1]`.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["MinStack", "push", "push", "push", "getMin", "pop", "top", "getMin"], args = [[], [-2], [0], [-3], [], [], [], []]` | `[None, None, None, None, -3, None, 0, -2]` | popping the minimum restores the old one |
| `ops = ["MinStack", "push", "push", "push", "getMin", "pop", "getMin"], args = [[], [0], [1], [0], [], [], []]` | `[None, None, None, None, 0, None, 0]` | the minimum pushed twice |
| `ops = ["MinStack", "push", "getMin", "top"], args = [[], [5], [], []]` | `[None, None, 5, 5]` | one element |
| `ops = ["MinStack", "push", "push", "getMin", "pop", "getMin"], args = [[], [2147483647], [-2147483648], [], [], []]` | `[None, None, None, -2147483648, None, 2147483647]` | extremes |
| `ops = ["MinStack", "push", "push", "pop", "push", "getMin"], args = [[], [3], [1], [], [2], []]` | `[None, None, None, None, None, 2]` | a new push after the old minimum left |

**Common wrong turn here:** a separate min stack that only pushes when `v < min` (strictly), which breaks the second test.

## If you got stuck
- **At step 3:** a comprehension gap. Track the minimum by hand after each operation in the first test.
- **At step 5:** the real algorithmic difficulty. Elements below the top never change, so their minimum can be computed once, at push time.
- **At step 7:** an implementation problem. Handle the empty stack in `push`, and keep `top` and `getMin` separate fields.
