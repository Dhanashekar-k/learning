# Remove K Digits: model 7-step loop

[Remove K Digits (LeetCode 402, Striver A2Z item)](https://leetcode.com/problems/remove-k-digits/) · Day 9, optional · Tools allowed: Days 1 to 9 (monotonic stack and deque, Day 9)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ k ≤ len(num) ≤ 10^5; no leading zeros except '0' itself [Likely].
- Trying all removals is C(n, k); a monotonic stack is O(n) [Certain].

**Common wrong turn here:** removing the k largest digits, which ignores their positions.

## 2. Contract
- **Input:** `num`, k.
- **Output:** the smallest number (as a string without leading zeros, "0" if empty) after removing k digits [Certain].
- **Edge cases the output must handle:**
  - k = len(num) ("0");
  - leading zeros after removal;
  - non-decreasing digits (remove from the end).

**Common wrong turn here:** leaving leading zeros or returning "".

## 3. Brute force
Remove one digit at a time, each time choosing the removal that gives the smallest string (greedy by trial), k times. Time O(k · n^2), space O(n) [Certain].

**Common wrong turn here:** comparing strings of different lengths lexicographically without care (here all candidates have equal length).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** trying all C(n, k) subsets.

## 5. Redundancy
> Trying every single-digit removal rescans the number, though the best removal is always the first digit that is larger than its right neighbour, and a stack finds those digits in one pass.

**Common wrong turn here:** not naming the 'first descent' rule.

## 6. Tool and invariant
> The stack is non-decreasing; a new digit pops larger tops while removals remain; leftover removals come off the end.

**Common wrong turn here:** forgetting to remove leftover k from the end when the digits never decrease.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Stack scan with pops while k > 0 and top > digit.
2. Drop k more from the end.
3. Strip leading zeros; return "0" if empty.

| Input | Expected | What it catches |
|---|---|---|
| `num = "1432219", k = 3` | `"1219"` | the ordinary case |
| `num = "10200", k = 1` | `"200"` | leading zero |
| `num = "10", k = 2` | `"0"` | remove all |
| `num = "12345", k = 2` | `"123"` | increasing |
| `num = "112", k = 1` | `"11"` | equal digits |

**Common wrong turn here:** no increasing-digits test.

## If you got stuck
- **At step 3:** a comprehension gap. Remove 3 digits from 1432219 by hand.
- **At step 5:** the real algorithmic difficulty. Which single removal makes a number smallest?
- **At step 7:** an implementation problem. Handle leftover k and leading zeros.
