# 990. Satisfiability of Equality Equations: model 7-step loop

[LeetCode 990](https://leetcode.com/problems/satisfiability-of-equality-equations/) · Day 30 (union-find review) · Tools allowed: Days 1 to 30 (union-find, Day 25).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 500 equations, each 4 characters: a lowercase variable, "==" or "!=", a lowercase variable [Likely].
- At most 26 variables; two passes over the equations with union-find is trivially fast [Certain].

**Common wrong turn here:** processing equations in input order and checking "!=" before all "==" have been merged.

## 2. Contract
- **Input:** `equations`.
- **Output:** `True` if integers can be assigned to the variables so that every equation holds [Certain].
- **Edge cases the output must handle:**
  - "a!=a" (always false);
  - "a==a" (always true);
  - an inequality contradicted only through a chain of equalities.

**Common wrong turn here:** treating "a==a" or "a!=a" as needing no special care; "a!=a" must fail.

## 3. Brute force
With k distinct variables, try every assignment of values 0..k − 1 (enough, since at most k distinct values are ever needed) and check all equations. Time O(k^k · E), space O(k) [Certain].

**Common wrong turn here:** trying only two values, which fails when three variables must all differ.

## 4. Target complexity
O(E · α(26)) [Certain].

**Common wrong turn here:** building a graph and running DFS per inequality, correct but more code.

## 5. Redundancy
> Searching assignments ignores that equalities only ever force variables into the same group, so merging the groups first and then checking each inequality against them decides the question.

**Common wrong turn here:** "assignments are many" without separating the two kinds of equation.

## 6. Tool and invariant
> After unioning every "==" pair, two variables are in the same set exactly when the equalities force them equal; the equations are satisfiable exactly when no "!=" pair lies within one set (give each set its own value).

**Common wrong turn here:** checking inequalities during the first pass.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Union-find on 26 letters; union every "==" equation.
2. For each "!=" equation, fail if both sides have the same root.
3. Return True.

| Input | Expected | What it catches |
|---|---|---|
| `equations = ["a==b", "b!=a"]` | `False` | direct contradiction |
| `equations = ["b==a", "a==b"]` | `True` | duplicates |
| `equations = ["a==b", "b!=c", "c==a"]` | `False` | contradiction through a chain, equality after the inequality |
| `equations = ["c==c", "b==d", "x!=z"]` | `True` | self-equality |
| `equations = ["a!=a"]` | `False` | self-inequality |
| `equations = ["a!=b", "b!=c", "c!=a"]` | `True` | three distinct values needed |

**Common wrong turn here:** no test with the contradicting equality after the inequality.

## If you got stuck
- **At step 3:** a comprehension gap. Assign values by hand to the third test.
- **At step 5:** the real algorithmic difficulty here is small: equalities first, inequalities second.
- **At step 7:** an implementation problem. Two passes; map letters with `ord(c) − 97`.
