# 1604. Alert Using Same Key-Card Three or More Times in a One Hour Period: model 7-step loop

[LeetCode 1604](https://leetcode.com/problems/alert-using-same-key-card-three-or-more-times-in-a-one-hour-period/) · Day 48 (live mock) · Tools allowed: Days 1 to 48 (grouping, sorting and a fixed-gap window, Days 3, 5 and 13).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5 entries; times "HH:MM" within one day; names lowercase [Likely].
- Checking every triple per person is O(m^3); sorting each person's times and checking i and i + 2 is O(n log n) [Certain].

**Common wrong turn here:** comparing times as strings with subtraction.

## 2. Contract
- **Input:** `keyName`, `keyTime` (parallel lists).
- **Output:** the sorted list of names that used their card three or more times within any one-hour period (times t and t + 60 both count as inside) [Certain].
- **Edge cases the output must handle:**
  - exactly 60 minutes apart (counts);
  - 61 minutes apart (does not);
  - unsorted input times.

**Common wrong turn here:** treating the window as half-open.

## 3. Brute force
Group times per name; for each name, test every triple of uses for max − min ≤ 60. Time O(Σ m^3), space O(n) [Certain].

**Common wrong turn here:** testing pairs instead of triples.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** a sliding window over all names mixed together.

## 5. Redundancy
> Testing every triple repeats comparisons, though after sorting a person's times, some three uses fit within an hour exactly when some consecutive three do, so checking t[i + 2] − t[i] ≤ 60 suffices.

**Common wrong turn here:** "triples repeat" without the consecutive-three argument.

## 6. Tool and invariant
> Per name, sorted minutes t; alert exactly when some i has t[i + 2] − t[i] ≤ 60 (any spread-≤-60 triple contains a consecutive triple with spread no larger).

**Common wrong turn here:** forgetting to sort each person's times.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Convert "HH:MM" to minutes; group by name.
2. Sort each group; scan i, i + 2.
3. Return the sorted alerted names.

| Input | Expected | What it catches |
|---|---|---|
| `keyName = ["daniel", "daniel", "daniel", "luis", "luis", "luis", "luis"], keyTime = ["10:00", "10:40", "11:00", "09:00", "11:00", "13:00", "15:00"]` | `["daniel"]` | the ordinary case |
| `keyName = ["alice", "alice", "alice", "bob", "bob", "bob", "bob"], keyTime = ["12:01", "12:00", "18:00", "21:00", "21:20", "21:30", "23:00"]` | `["bob"]` | unsorted times |
| `keyName = ["a", "a", "a"], keyTime = ["10:00", "10:30", "11:00"]` | `["a"]` | exactly 60 minutes |
| `keyName = ["a", "a", "a"], keyTime = ["10:00", "10:30", "11:01"]` | `[]` | 61 minutes |
| `keyName = ["z", "z", "z", "y", "y", "y"], keyTime = ["01:00", "01:10", "01:20", "02:00", "02:01", "02:02"]` | `["y", "z"]` | sorted output |

**Common wrong turn here:** no exactly-60 test.

## If you got stuck
- **At step 3:** a comprehension gap. Check bob's uses in the second test.
- **At step 5:** the real algorithmic difficulty here is small: consecutive triples after sorting.
- **At step 7:** an implementation problem. Convert to minutes; inclusive comparison.
