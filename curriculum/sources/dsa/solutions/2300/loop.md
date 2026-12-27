# 2300. Successful Pairs of Spells and Potions: model 7-step loop

[LeetCode 2300](https://leetcode.com/problems/successful-pairs-of-spells-and-potions/) · Day 11, core · Tools allowed: Days 1 to 11 (sorting, binary search on boundaries).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n spells and m potions, each up to 10^5; strengths up to 10^5; success up to 10^10 [Likely].
- All pairs is n·m = 10^10: impossible; sorting potions once and binary-searching per spell is O((n + m) log m) [Certain].
- Products reach 10^10, beyond 32 bits; Python is fine, other languages need 64-bit [Certain].

**Common wrong turn here:** computing `success / spell` in floating point and comparing, which can be off by one at exact boundaries.

## 2. Contract
- **Input:** `spells`, `potions`, `success`.
- **Output:** for each spell (in input order), the number of potions p with `spell · p >= success` [Certain].
- **Edge cases the output must handle:**
  - no potion is strong enough (0);
  - every potion works (m);
  - products exactly equal to success (they count);
  - duplicate potion strengths.

**Common wrong turn here:** sorting the spells and returning answers in sorted order.

## 3. Brute force
For each spell, test every potion. Time O(n·m), space O(1) beyond the output [Certain].

**Common wrong turn here:** none; it is the oracle.

## 4. Target complexity
O((n + m) log m) [Certain].

**Common wrong turn here:** a hash map of potion counts, which does not answer "how many are at least x" quickly.

## 5. Redundancy
> The brute force tests every potion for every spell, though in sorted order the successful potions for a spell are a suffix that starts at the first potion of strength at least `ceil(success / spell)`.

**Common wrong turn here:** "multiplying is slow"; the per-spell scan is the waste.

## 6. Tool and invariant
> Sort the potions; for a spell s the qualifying potions are exactly those at or after `lower(ceil(success / s))`, the first index with strength at least that threshold, so the count is `m − lower(...)`.

**Common wrong turn here:** using `success // s` without rounding up, which admits a potion one too weak.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort `potions`.
2. For each spell s: `need = (success + s − 1) // s`; `i = bisect_left(potions, need)`; answer `m − i`.
3. Return the answers in spell order.

| Input | Expected | What it catches |
|---|---|---|
| `spells = [5, 1, 3], potions = [1, 2, 3, 4, 5], success = 7` | `[4, 0, 3]` | the ordinary case |
| `spells = [3, 1, 2], potions = [8, 5, 8], success = 16` | `[2, 0, 2]` | unsorted potions, duplicates |
| `spells = [1], potions = [1], success = 1` | `[1]` | product exactly equal |
| `spells = [1], potions = [1], success = 2` | `[0]` | nothing qualifies |
| `spells = [100000], potions = [100000], success = 10000000000` | `[1]` | the largest product |

**Common wrong turn here:** testing only thresholds that divide evenly, where floor and ceiling agree.

## If you got stuck
- **At step 3:** a comprehension gap. For spell 3 in the first example, list which potions work and notice they form a suffix of the sorted potions.
- **At step 5:** the real algorithmic difficulty. "How many values are at least x" in a sorted list is one boundary search.
- **At step 7:** an implementation problem. Ceiling division with integers, `bisect_left`, answers in input order.
