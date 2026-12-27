# 1010. Pairs of Songs With Total Durations Divisible by 60: model 7-step loop

[LeetCode 1010](https://leetcode.com/problems/pairs-of-songs-with-total-durations-divisible-by-60/) · Day 2, optional · Tools allowed: Days 1 to 2 (loops, arithmetic, lists and strings from the Python fluency course); a 60-slot count list stands in for the Day 3 hash map

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 6·10^4; durations 1 to 500 [Likely].
- All pairs is 1.8·10^9: too slow; counting remainders is O(n) [Certain].

**Common wrong turn here:** testing every pair, which Day 2's operation count rules out.

## 2. Contract
- **Input:** `time`, a list of song lengths.
- **Output:** the number of index pairs i < j with (time[i] + time[j]) % 60 == 0 [Certain].
- **Edge cases the output must handle:**
  - remainder 0 pairs with remainder 0;
  - remainder 30 pairs with remainder 30;
  - no pairs at all.

**Common wrong turn here:** counting ordered pairs, which doubles the answer.

## 3. Brute force
Check every pair i < j. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** including i = j.

## 4. Target complexity
O(n) time, O(60) space [Certain].

**Common wrong turn here:** sorting, which does not help with a modulus condition.

## 5. Redundancy
> For each song the brute force rescans all earlier songs, though only the count of earlier songs with the complementary remainder (60 − r) % 60 matters.

**Common wrong turn here:** saying 'pairs repeat' without naming the complementary remainder.

## 6. Tool and invariant
> Scan left to right with `cnt[r]` = earlier songs with remainder r; each song adds `cnt[(60 - r) % 60]` and then increments `cnt[r]`.

**Common wrong turn here:** computing the complement as 60 − r, which is 60 for r = 0 and misses that slot.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `cnt = [0] * 60`.
2. For each t: r = t % 60, add cnt[(60 − r) % 60], then cnt[r] += 1.
3. Return the total.

| Input | Expected | What it catches |
|---|---|---|
| `time = [30, 20, 150, 100, 40]` | `3` | the ordinary case |
| `time = [60, 60, 60]` | `3` | remainder 0 pairs |
| `time = [30, 30]` | `1` | remainder 30 pairs |
| `time = [1]` | `0` | one song |
| `time = [10, 20]` | `0` | no pairs |

**Common wrong turn here:** no remainder-0 test.

## If you got stuck
- **At step 3:** a comprehension gap. Which pairs in the first test qualify?
- **At step 5:** the real algorithmic difficulty. What does a song need from the songs before it?
- **At step 7:** an implementation problem. Use (60 − r) % 60, and add before incrementing.
