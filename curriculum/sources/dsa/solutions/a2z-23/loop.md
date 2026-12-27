# Majority Element-II: model 7-step loop

[Majority Element II (LeetCode 229, Striver A2Z item)](https://leetcode.com/problems/majority-element-ii/) · Day 3, optional · Tools allowed: Days 1 to 3 (hash maps, sets and counting, Day 3)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 5·10^4; values within ±10^9 [Likely].
- Counting is O(n); the follow-up asks for O(1) space [Likely].

**Common wrong turn here:** returning elements appearing at least n/3 times (the bound is strictly more than ⌊n/3⌋).

## 2. Contract
- **Input:** `nums`.
- **Output:** every value occurring more than ⌊n/3⌋ times, in any order (at most two) [Certain].
- **Edge cases the output must handle:**
  - no such value ([]);
  - two such values;
  - n = 1 or 2.

**Common wrong turn here:** using ≥ instead of >.

## 3. Brute force
For each distinct value, count it with a scan. Time O(n · d), space O(d) [Certain].

**Common wrong turn here:** forgetting that at most two values can qualify.

## 4. Target complexity
O(n) time; O(1) space with the voting method [Certain].

**Common wrong turn here:** sorting, O(n log n).

## 5. Redundancy
> Counting each value by a separate scan repeats the pass, though one hash-map pass counts all values at once (and a two-candidate vote needs only O(1) memory).

**Common wrong turn here:** not naming either the frequency map or the voting idea.

## 6. Tool and invariant
> Count every value once; keep those with count > n // 3.

**Common wrong turn here:** appending a value once per occurrence.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Count with a dict.
2. Collect values with count > n // 3.
3. Return them.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [3, 2, 3]` | `[3]` | the ordinary case |
| `nums = [1]` | `[1]` | one element |
| `nums = [1, 2]` | `[1, 2]` | two qualifiers |
| `nums = [1, 2, 3]` | `[]` | none qualify |
| `nums = [2, 2, 1, 3, 1, 2, 2]` | `[2]` | a value at exactly n // 3 does not qualify |

**Common wrong turn here:** no 'none qualify' test.

## If you got stuck
- **At step 3:** a comprehension gap. What is ⌊n/3⌋ for the first test?
- **At step 5:** the real algorithmic difficulty. Why can at most two values qualify?
- **At step 7:** an implementation problem. Use a strict comparison.
