# Lemonade Change: model 7-step loop

[Lemonade Change (LeetCode 860, Striver A2Z item)](https://leetcode.com/problems/lemonade-change/) · Day 32, optional · Tools allowed: Days 1 to 32 (greedy with an exchange argument, Day 32)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 customers paying 5, 10 or 20 [Likely].
- One pass with two counters [Certain].

**Common wrong turn here:** giving three 5s for a 20 when a 10 is available.

## 2. Contract
- **Input:** `bills`.
- **Output:** `True` if every customer can get correct change [Certain].
- **Edge cases the output must handle:**
  - first customer pays 10 (False);
  - a 20 when only 5s remain;
  - all 5s.

**Common wrong turn here:** counting 20s as change.

## 3. Brute force
Search over every way to give change (for a 20: 10 + 5 or 5 + 5 + 5), memoised on (customer, fives, tens). Time O(n³) states worst case, space O(n³) [Certain].

**Common wrong turn here:** trying only one option per 20.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster: every bill is read.

## 5. Redundancy
> The search tries both change options for each 20, though giving 10 + 5 is never worse: a 10 can only ever be used for a 20, while a 5 is useful for both 10s and 20s.

**Common wrong turn here:** not naming why 10 + 5 dominates.

## 6. Tool and invariant
> After each customer, fives and tens are the counts in the drawer; for a 20 prefer 10 + 5, else 5 + 5 + 5, else fail.

**Common wrong turn here:** decrementing before checking availability.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. fives = tens = 0.
2. 5: fives += 1; 10: need a 5; 20: prefer 10 + 5, else three 5s.
3. Return True if nobody failed.

| Input | Expected | What it catches |
|---|---|---|
| `bills = [5, 5, 5, 10, 20]` | `True` | the ordinary case |
| `bills = [5, 5, 10, 10, 20]` | `False` | runs out |
| `bills = [10]` | `False` | no change at start |
| `bills = [5, 10, 5, 20]` | `True` | prefer 10 + 5 |

**Common wrong turn here:** no test where the preference matters.

## If you got stuck
- **At step 3:** a comprehension gap. Track the drawer for the second test.
- **At step 5:** the real algorithmic difficulty. Which bill is more useful to keep, a 5 or a 10?
- **At step 7:** an implementation problem. Check before decrementing.
