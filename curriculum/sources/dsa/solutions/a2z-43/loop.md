# Second Largest Element: model 7-step loop

[Second Largest Element (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/second-largest3735/1) · Day 2, optional · Tools allowed: Days 1 to 2 (loops, arithmetic, lists and strings from the Python fluency course)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `getSecondLargest(self, arr)` returning the largest value strictly smaller than the maximum, or −1 if none [Unclear].

## 1. Constraints
- 2 ≤ n ≤ 10^5; values 1 to 10^5 [Unclear].
- One pass [Certain].

**Common wrong turn here:** sorting and taking arr[-2], which returns the maximum again when it repeats.

## 2. Contract
- **Input:** `arr`.
- **Output:** the second largest distinct value, or −1 when all values are equal [Certain].
- **Edge cases the output must handle:**
  - all equal (−1);
  - maximum repeated;
  - second largest before the largest.

**Common wrong turn here:** returning the second element of a sorted list without removing duplicates.

## 3. Brute force
Sort the distinct values and take the second from the top. Time O(n log n), space O(n) [Certain].

**Common wrong turn here:** forgetting the all-equal case.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** two passes are fine too, but sorting is not needed.

## 5. Redundancy
> Sorting orders every value, though only the top two distinct values matter, which two variables track in one pass.

**Common wrong turn here:** not naming the two running values.

## 6. Tool and invariant
> `first` > `second` are the two largest distinct values seen; a new x > first shifts first into second; first > x > second replaces second; x == first changes nothing.

**Common wrong turn here:** updating second when x equals first, which makes second equal to first.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. first = second = −1 (values are positive).
2. Update with the three cases.
3. Return second.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [12, 35, 1, 10, 34, 1]` | `34` | the ordinary case |
| `arr = [10, 5, 10]` | `5` | repeated maximum |
| `arr = [10, 10, 10]` | `-1` | all equal |
| `arr = [3, 9]` | `3` | two elements |

**Common wrong turn here:** no all-equal test.

## If you got stuck
- **At step 3:** a comprehension gap. What is the second largest of [10, 5, 10]?
- **At step 5:** the real algorithmic difficulty. What two values do you keep, and when does each change?
- **At step 7:** an implementation problem. Ignore values equal to first.
