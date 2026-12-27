# 881. Boats to Save People: model 7-step loop

[LeetCode 881](https://leetcode.com/problems/boats-to-save-people/) · Day 4, optional · Tools allowed: Days 1 to 4 (two pointers, Day 4; hash maps, Day 3); Python's sort from the fluency course

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 5·10^4; 1 ≤ people[i] ≤ limit ≤ 3·10^4 [Likely].
- Sorting plus two pointers is O(n log n) [Certain].

**Common wrong turn here:** putting three people in a boat (at most two fit).

## 2. Contract
- **Input:** `people` (weights) and `limit`.
- **Output:** the fewest boats, each carrying at most two people with total weight ≤ limit [Certain].
- **Edge cases the output must handle:**
  - everyone at the limit (n boats);
  - everyone pairs up;
  - one person.

**Common wrong turn here:** allowing more than two per boat.

## 3. Brute force
Try every way to pair people (perfect matchings with singletons) by recursion and take the fewest boats. Time exponential, space O(n) [Certain].

**Common wrong turn here:** pairing adjacent people in input order.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** maximum matching on a general graph.

## 5. Redundancy
> Searching pairings ignores that, after sorting, the heaviest person should share with the lightest person if anyone can, so one pass with two pointers decides every boat.

**Common wrong turn here:** missing the heaviest-with-lightest exchange argument.

## 6. Tool and invariant
> With people sorted, the heaviest remaining (j) always takes a boat; the lightest remaining (i) joins if people[i] + people[j] ≤ limit.

**Common wrong turn here:** pairing the heaviest with the heaviest who fits, which wastes light people.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort.
2. i, j at the ends; each step uses one boat for j, adding i if it fits.
3. Count boats.

| Input | Expected | What it catches |
|---|---|---|
| `people = [1, 2], limit = 3` | `1` | one pair |
| `people = [3, 2, 2, 1], limit = 3` | `3` | the ordinary case |
| `people = [3, 5, 3, 4], limit = 5` | `4` | no pairs |
| `people = [2], limit = 5` | `1` | one person |
| `people = [1, 1, 1, 1], limit = 2` | `2` | all pair |

**Common wrong turn here:** no 'no pairs' test.

## If you got stuck
- **At step 3:** a comprehension gap. Pair the second test by hand.
- **At step 5:** the real algorithmic difficulty. Why should the heaviest share with the lightest?
- **At step 7:** an implementation problem. Move j every step; move i only when it fits.
