# 241. Different Ways to Add Parentheses: model 7-step loop

[LeetCode 241](https://leetcode.com/problems/different-ways-to-add-parentheses/) · Day 15, optional · Tools allowed: Days 1 to 15 (recursion, Day 15; sorting, Day 13); memoisation previews Day 33

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(expression) ≤ 20; integers 0 to 99 and + − * [Likely].
- The number of results is a Catalan number of the operator count (at most 9 operators: 4862 trees) [Certain].

**Common wrong turn here:** evaluating with precedence (every parenthesisation counts, in any order).

## 2. Contract
- **Input:** `expression`.
- **Output:** every value obtained from some full parenthesisation, with repeats, in any order [Certain].
- **Edge cases the output must handle:**
  - a single number;
  - repeated values from different trees;
  - subtraction (order matters).

**Common wrong turn here:** removing duplicate values.

## 3. Brute force
Enumerate full binary trees over the operators by recursion without caching, evaluating each. Time O(Catalan · n), space O(n) [Certain].

**Common wrong turn here:** splitting at digit positions instead of operator positions.

## 4. Target complexity
O(Catalan(k) · k) with memoisation of substrings [Certain].

**Common wrong turn here:** trying to beat the output size (impossible: all values are returned).

## 5. Redundancy
> Plain recursion recomputes the value lists of the same substrings many times, though each substring's list of results depends only on the substring and can be cached.

**Common wrong turn here:** not naming the substring cache.

## 6. Tool and invariant
> ways(s) = [x op y for each operator position, x in ways(left), y in ways(right)], with a bare number as the base case.

**Common wrong turn here:** parsing multi-digit numbers digit by digit.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If s has no operator, return [int(s)].
2. For each operator, combine results of both sides.
3. Cache results per substring.

| Input | Expected | What it catches |
|---|---|---|
| `expression = "2-1-1"` | `[0, 2]` | the ordinary case |
| `expression = "2*3-4*5"` | `[-34, -14, -10, -10, 10]` | repeated values |
| `expression = "11"` | `[11]` | single number |
| `expression = "1+2"` | `[3]` | one operator |

**Common wrong turn here:** no single-number test.

## If you got stuck
- **At step 3:** a comprehension gap. List both parenthesisations of 2-1-1.
- **At step 5:** the real algorithmic difficulty. What does the last operator applied split the expression into?
- **At step 7:** an implementation problem. Cache by substring.
