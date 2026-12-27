# 2225. Find Players With Zero or One Losses: model 7-step loop

[LeetCode 2225](https://leetcode.com/problems/find-players-with-zero-or-one-losses/) · Day 4, mixed (unlabelled practice) · Best tool: a hash map of loss counts, taught on Day 3.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 matches; player ids between 1 and 10^5; no match is repeated and nobody plays themselves [Likely].
- Counting each player's losses by scanning all matches is up to 10^10 steps; one pass over matches plus sorting the output is O(m log m) [Certain].
- Ids are bounded by 10^5, so a counting array indexed by id also works [Certain].

**Common wrong turn here:** assuming ids are 1..number of players with no gaps, and reporting players who never played.

## 2. Contract
- **Input:** `matches`, a list of `[winner, loser]` pairs.
- **Output:** `[A, B]` where A lists players with no losses and B players with exactly one loss, both in increasing order, counting only players who played at least one match [Certain].
- **Edge cases the output must handle:**
  - a player who only ever won (must appear in A);
  - nobody with exactly one loss (B is empty);
  - everybody lost at least once (A is empty);
  - one match.

**Common wrong turn here:** forgetting winners who never lost, because only losers were counted.

## 3. Brute force
Collect all players; for each, scan every match and count losses. Time O(p·m), up to 10^10; space O(p) [Certain].

**Common wrong turn here:** counting wins instead of losses for the second list.

## 4. Target complexity
O(m log m): one counting pass plus sorting the two output lists; O(m + max id) with a counting array [Certain].

**Common wrong turn here:** sorting the matches first, which costs the same as sorting the output but does not help counting.

## 5. Redundancy
> The brute force rescans every match to count each player's losses, though one pass over the matches can tally every player's losses at once.

**Common wrong turn here:** naming the sort as the waste; sorting the output is required.

## 6. Tool and invariant
> A dict from player to number of losses in which every player who appears in a match is a key (winners added with 0); after one pass `losses[p]` is p's loss count, so the two answer lists are the keys with 0 and with 1.

**Common wrong turn here:** adding only losers to the dict, which drops undefeated players.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `losses = {}`.
2. For each `[w, l]`: `losses.setdefault(w, 0)`; `losses[l] = losses.get(l, 0) + 1`.
3. Return `[sorted(p for p with 0 losses), sorted(p for p with 1 loss)]`.

| Input | Expected | What it catches |
|---|---|---|
| `matches = [[1, 3], [2, 3], [3, 6], [5, 6], [5, 7], [4, 5], [4, 8], [4, 9], [10, 4], [10, 9]]` | `[[1, 2, 10], [4, 5, 7, 8]]` | the ordinary case |
| `matches = [[2, 3], [1, 3], [5, 4], [6, 4]]` | `[[1, 2, 5, 6], []]` | nobody with exactly one loss |
| `matches = [[1, 2]]` | `[[1], [2]]` | a single match |
| `matches = [[1, 2], [2, 1]]` | `[[], [1, 2]]` | nobody undefeated |
| `matches = [[3, 1], [3, 2], [1, 2]]` | `[[3], [1]]` | a player with two losses is in neither list |

**Common wrong turn here:** returning the lists unsorted; the dict's insertion order is not numeric order.

## If you got stuck
- **At step 3:** a comprehension gap. Make the loss table for the first example by hand, including the players with zero losses.
- **At step 5:** the real algorithmic difficulty here is small: it is the counting move of Day 3. Recognising that it is counting is the step.
- **At step 7:** an implementation problem. Register winners with 0, and sort both lists.
