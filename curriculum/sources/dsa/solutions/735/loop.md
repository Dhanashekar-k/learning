# 735. Asteroid Collision: model 7-step loop

[LeetCode 735](https://leetcode.com/problems/asteroid-collision/) · Day 1 cold set (baseline, unlabelled) · Best tool: a stack of survivors, taught on Day 8.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n is between 2 and 10^4; each value is a non-zero integer in [-1000, 1000] [Likely].
- O(n^2) = 10^8 steps is too slow in Python, so a repeated-pass simulation is out; aim for O(n) [Likely].

**Common wrong turn here:** reading the sign as a position or a size instead of a direction; the size is the absolute value.

## 2. Contract
- **Input:** a list `asteroids`; sign = direction (positive moves right), absolute value = size. All move at the same speed.
- **Output:** the asteroids left after every collision, in their original left-to-right order [Certain].
- **Rules:** only a right-mover on the left and a left-mover on the right can meet; the smaller one explodes; equal sizes both explode.
- **Edge cases the output must handle:**
  - left-movers on the left and right-movers on the right never meet (`[-2, -1, 1, 2]` is unchanged);
  - equal sizes cancel (`[8, -8]` gives `[]`);
  - one large left-mover destroys several right-movers (`[1, 2, 3, -10]` gives `[-10]`);
  - a left-mover is destroyed partway (`[10, 2, -5]` gives `[10]`).

**Common wrong turn here:** letting a left-mover collide with a left-mover ahead of it, or a right-mover with a left-mover that is to its left.

## 3. Brute force
Repeatedly scan for the first adjacent pair (positive, then negative), resolve it, and start again until no such pair exists. Each pass is O(n) and there can be O(n) passes: time O(n^2), space O(n) [Certain].

**Common wrong turn here:** resolving all pairs found in one pass at once, which can resolve a collision that should not happen because one of its asteroids was already destroyed.

## 4. Target complexity
O(n): each asteroid should be handled a constant number of times on average [Certain].

**Common wrong turn here:** thinking a nested `while` inside the `for` is automatically O(n^2); count pushes and pops instead.

## 5. Redundancy
> The brute force rescans the row from the start after every collision, though the only asteroid that can hit next is the survivor immediately to the left of the collision point.

**Common wrong turn here:** naming "simulating time steps" as the waste; no time simulation is needed, only the order of collisions.

## 6. Tool and invariant
> A stack holds the survivors of the prefix processed so far, and no two of them will ever collide; a new left-mover can only hit right-movers on top of the stack, so it pops smaller ones until it dies, ties or meets a left-mover or an empty stack.

**Common wrong turn here:** pushing every incoming asteroid first and resolving later, which breaks the "no collisions inside the stack" invariant.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For each asteroid `a`: if `a > 0`, push it (it cannot hit anything to its left).
2. Otherwise, while the top is a right-mover smaller than `-a`, pop it.
3. If the top is a right-mover equal to `-a`, pop it and drop `a` (both explode).
4. Else if the stack is empty or its top is a left-mover, push `a`; otherwise `a` explodes.
5. Return the stack.

| Input | Expected | What it catches |
|---|---|---|
| `asteroids = [5, 10, -5]` | `[5, 10]` | the left-mover dies at the first right-mover |
| `asteroids = [8, -8]` | `[]` | equal sizes cancel |
| `asteroids = [10, 2, -5]` | `[10]` | chain: pops 2, then dies at 10 |
| `asteroids = [-2, -1, 1, 2]` | `[-2, -1, 1, 2]` | no collisions at all |
| `asteroids = [1, -2, -2, -2]` | `[-2, -2, -2]` | a left-mover survives and later ones pass it |
| `asteroids = [1, 2, 3, -10]` | `[-10]` | one left-mover clears the whole stack |

**Common wrong turn here:** after a tie, still pushing the left-mover; a tie must drop both.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the line with arrows and decide which pairs can ever meet; only "right-mover, then left-mover" can.
- **At step 5:** the real algorithmic difficulty. Ask "after a collision, who can be hit next?" Only the most recent unresolved survivor: that is a stack.
- **At step 7:** an implementation problem. The three outcomes (the top dies, both die, the newcomer dies) need separate branches; test the tie and the empty-stack cases explicitly.
