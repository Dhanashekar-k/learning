# Leaders in an Array: model 7-step loop

[Leaders in an Array (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/leaders-in-an-array-1587115620/1) · Day 9, optional · Tools allowed: Days 1 to 9 (monotonic stack and deque, Day 9); a running maximum from the right is enough

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: arr[i] is a leader if it is ≥ every element to its right (the last element is always a leader); return leaders in their original order; signature `leaders(self, arr)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5 [Unclear].
- One right-to-left pass [Certain].

**Common wrong turn here:** using strictly greater, which drops equal leaders (definitions vary; this page uses ≥).

## 2. Contract
- **Input:** `arr`.
- **Output:** the leaders, left to right [Certain].
- **Edge cases the output must handle:**
  - one element;
  - non-increasing array (all leaders);
  - equal values at the end.

**Common wrong turn here:** returning them right to left.

## 3. Brute force
For each i, check every element to its right. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** forgetting the last element.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** a monotonic stack (works, but a running maximum suffices).

## 5. Redundancy
> Checking every suffix again for each i repeats work, though scanning from the right with the running maximum of the suffix decides each element in O(1).

**Common wrong turn here:** not naming the suffix maximum.

## 6. Tool and invariant
> Scanning right to left, best = maximum of the elements already seen (to the right); arr[i] is a leader exactly when arr[i] ≥ best.

**Common wrong turn here:** updating best before the comparison.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. best = −∞, out = [].
2. From the right: if x ≥ best, record x; best = max(best, x).
3. Reverse out.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [16, 17, 4, 3, 5, 2]` | `[17, 5, 2]` | the ordinary case |
| `arr = [10, 4, 2, 4, 1]` | `[10, 4, 4, 1]` | equal leaders |
| `arr = [5, 4, 3]` | `[5, 4, 3]` | all leaders |
| `arr = [7]` | `[7]` | one element |

**Common wrong turn here:** no equal-values test.

## If you got stuck
- **At step 3:** a comprehension gap. Mark the leaders of the first test.
- **At step 5:** the real algorithmic difficulty. What do you need to know about the suffix?
- **At step 7:** an implementation problem. Compare before updating the maximum.
