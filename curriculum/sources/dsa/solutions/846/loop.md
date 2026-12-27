# 846. Hand of Straights: model 7-step loop

[LeetCode 846](https://leetcode.com/problems/hand-of-straights/) · Day 35, coverage set · Tools allowed: Days 1 to 35 (counting, Day 3; greedy, Day 32).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(hand) ≤ 10^4; 0 ≤ hand[i] ≤ 10^9; 1 ≤ groupSize ≤ len(hand) [Likely].
- Values up to 10^9 rule out an array indexed by value; a Counter plus sorting is O(n log n) [Certain].

**Common wrong turn here:** starting groups at arbitrary cards, which can strand the smallest card.

## 2. Contract
- **Input:** `hand` and `groupSize`.
- **Output:** `True` if the cards can be split into groups of groupSize consecutive values [Certain].
- **Edge cases the output must handle:**
  - len(hand) not divisible by groupSize;
  - groupSize = 1 (always True);
  - duplicates that need several overlapping groups.

**Common wrong turn here:** skipping the divisibility check.

## 3. Brute force
Recursively pick any remaining card as the start of a group, remove the run start..start + groupSize − 1 if present, and backtrack. Time exponential, space O(n) [Certain].

**Common wrong turn here:** forming groups of equal values instead of consecutive values.

## 4. Target complexity
O(n log n) time, O(n) space [Certain].

**Common wrong turn here:** re-sorting after every group.

## 5. Redundancy
> Trying every card as a group start ignores that the smallest remaining card can only be the start of its group, so the choice is forced at every step.

**Common wrong turn here:** "choices branch" without the forced-start argument.

## 6. Tool and invariant
> Process distinct values in increasing order; when value x still has c copies, it must start c groups, so subtract c from the counts of x..x + groupSize − 1 and fail if any goes negative.

**Common wrong turn here:** starting only one group per value instead of c.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If `len(hand) % groupSize`, return False.
2. Counter; for x in sorted keys with count c > 0: subtract c from x .. x + groupSize − 1, failing on a shortage.
3. Return True.

| Input | Expected | What it catches |
|---|---|---|
| `hand = [1, 2, 3, 6, 2, 3, 4, 7, 8], groupSize = 3` | `True` | the ordinary case |
| `hand = [1, 2, 3, 4, 5], groupSize = 4` | `False` | not divisible |
| `hand = [1], groupSize = 1` | `True` | groupSize 1 |
| `hand = [1, 1, 2, 2, 3, 3], groupSize = 3` | `True` | duplicates |
| `hand = [1, 2, 4, 5, 6, 7], groupSize = 3` | `False` | a gap |
| `hand = [8, 10, 12], groupSize = 3` | `False` | divisible but not consecutive |

**Common wrong turn here:** no test with duplicate runs.

## If you got stuck
- **At step 3:** a comprehension gap. Form the groups of the first test by hand.
- **At step 5:** the real algorithmic difficulty. Which group can the smallest card belong to?
- **At step 7:** an implementation problem. Subtract the full count c from each value in the run.
