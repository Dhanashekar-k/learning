# Ninja's training: model 7-step loop

[Geek's Training (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/geeks-training/1) · Day 29, optional · Tools allowed: Days 1 to 29 (recursion with memoisation and 1-D DP, Day 29)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: n days × 3 activities with points; pick one activity per day, never the same on two consecutive days, maximise the total; signature `maximumPoints(self, arr)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5, points up to 100 [Unclear].
- DP with 3 states per day is O(n) [Certain].

**Common wrong turn here:** taking each day's maximum and fixing clashes afterwards.

## 2. Contract
- **Input:** `arr`, n rows of 3 values.
- **Output:** the maximum total [Certain].
- **Edge cases the output must handle:**
  - one day;
  - the same activity best on every day;
  - ties.

**Common wrong turn here:** forbidding an activity on all later days instead of only the next.

## 3. Brute force
Try every valid sequence: 3 · 2^(n−1) of them. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** allowing the same activity twice in a row.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster: every value is read.

## 5. Redundancy
> Enumerating sequences repeats the same suffix choices for every prefix, though the best total ending with activity a on day i depends only on the best totals of the other two activities on day i − 1.

**Common wrong turn here:** not naming the (day, last activity) state.

## 6. Tool and invariant
> best[a] = maximum total for days 0..i ending with activity a; new_best[a] = arr[i][a] + max(best[b] for b ≠ a).

**Common wrong turn here:** using max over all three including a.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. best = arr[0].
2. For each later day: new[a] = arr[i][a] + max of the other two.
3. Return max(best).

| Input | Expected | What it catches |
|---|---|---|
| `arr = [[1, 2, 5], [3, 1, 1], [3, 3, 3]]` | `11` | the ordinary case |
| `arr = [[1, 1, 1], [2, 2, 2], [3, 3, 3]]` | `6` | ties |
| `arr = [[4, 2, 6]]` | `6` | one day |
| `arr = [[10, 40, 70], [20, 50, 80], [30, 60, 90]]` | `210` | best column clashes |

**Common wrong turn here:** no test where the same activity is best every day.

## If you got stuck
- **At step 3:** a comprehension gap. Enumerate the sequences of the first test.
- **At step 5:** the real algorithmic difficulty. What do you need to know about yesterday?
- **At step 7:** an implementation problem. Exclude only yesterday's activity.
