# 2260. Minimum Consecutive Cards to Pick Up: model 7-step loop

[LeetCode 2260](https://leetcode.com/problems/minimum-consecutive-cards-to-pick-up/) · Test 1 cold set (unlabelled) · Best tool: a hash map of last-seen positions, taught on Day 3 (a sliding window from Day 5 also works).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 cards; values between 0 and 10^6 [Likely].
- Comparing every pair is 5·10^9: too slow; O(n) fits [Certain].

**Common wrong turn here:** reading it as "the closest equal values" in value space rather than in position.

## 2. Contract
- **Input:** a list `cards`.
- **Output:** the minimum length of a contiguous stretch that contains two equal cards; −1 if no value repeats [Certain].
- **Edge cases the output must handle:**
  - no repeat: −1;
  - two equal neighbours: 2;
  - a value appearing three or more times (only consecutive copies matter);
  - a single card.

**Common wrong turn here:** returning the distance `j − i` instead of the length `j − i + 1`.

## 3. Brute force
Check every pair `i < j` with equal values and take the smallest `j − i + 1`. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** keeping the first index of each value and measuring from it, which gives the longest span, not the shortest.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** sorting values with their indices (O(n log n)); it works but is unnecessary.

## 5. Redundancy
> The brute force compares each card with every earlier card, though the only earlier copy that can give the shortest stretch ending here is the most recent one.

**Common wrong turn here:** "it compares unequal cards"; avoiding those comparisons is exactly what remembering positions does.

## 6. Tool and invariant
> A map from value to its most recent index before the current position; when `cards[j]` was last seen at i, the shortest stretch ending at j that contains a pair is `j − i + 1`, and updating the map to j keeps it correct for later cards.

**Common wrong turn here:** not updating the stored index after a match, so a third copy measures from the first.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `last = {}`, `best = infinity`.
2. For each index j and value v: if v is in `last`, `best = min(best, j − last[v] + 1)`; then `last[v] = j`.
3. Return `best` if finite, else −1.

| Input | Expected | What it catches |
|---|---|---|
| `cards = [3, 4, 2, 3, 4, 7]` | `4` | the ordinary case |
| `cards = [1, 0, 5, 3]` | `-1` | no repeat |
| `cards = [1, 1]` | `2` | equal neighbours |
| `cards = [5]` | `-1` | a single card |
| `cards = [2, 1, 2, 1, 1]` | `2` | a later, shorter pair wins |
| `cards = [7, 3, 7, 3, 3]` | `2` | three copies: measure from the latest |

**Common wrong turn here:** returning infinity or a large sentinel when nothing repeats.

## If you got stuck
- **At step 3:** a comprehension gap. Mark the shortest stretch in the first example: it starts at one copy and ends at the next copy of the same value.
- **At step 5:** the real algorithmic difficulty. For each card, only its previous copy matters; remembering the last index of each value is the Day 3 move.
- **At step 7:** an implementation problem. Length is `j − i + 1`, and update the index after every visit.
