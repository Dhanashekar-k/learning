# Find the repeating and missing number: model 7-step loop

[Find the repeating and missing number (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/find-missing-and-repeating2512/1) · Day 3, optional · Tools allowed: Days 1 to 3 (hash maps, sets and counting, Day 3); the XOR method needs Day 36

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: arr has n values from 1 to n, one value appears twice and one is missing; return [repeating, missing]. Signature `findTwoElement(self, arr)` [Unclear].

## 1. Constraints
- 2 ≤ n ≤ 10^6 [Unclear].
- Counting is O(n); the sum equations are O(n) with O(1) space [Certain].

**Common wrong turn here:** sorting and scanning, which works but costs O(n log n).

## 2. Contract
- **Input:** `arr` of length n.
- **Output:** [repeating, missing] [Certain].
- **Edge cases the output must handle:**
  - n = 2;
  - the missing value is n;
  - the repeated value is 1.

**Common wrong turn here:** returning them in the other order.

## 3. Brute force
For each v from 1 to n, count it with a scan. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** stopping after finding only one of the two.

## 4. Target complexity
O(n) time; O(1) extra space with the sum equations [Certain].

**Common wrong turn here:** nested loops over pairs.

## 5. Redundancy
> Counting each candidate value by a full scan repeats the pass n times, though one counting array (or two sums) captures every count at once.

**Common wrong turn here:** not naming either the count array or the sum equations.

## 6. Tool and invariant
> With S = Σ arr − n(n + 1)/2 = r − m and Q = Σ arr² − Σ k² = r² − m², we get r + m = Q / S, so r = (S + Q / S) / 2 and m = r − S.

**Common wrong turn here:** dividing by S without noting S ≠ 0 (it is nonzero because r ≠ m).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Compute S and Q.
2. r = (S + Q // S) // 2, m = r − S.
3. Return [r, m].

| Input | Expected | What it catches |
|---|---|---|
| `arr = [2, 2]` | `[2, 1]` | n = 2 |
| `arr = [1, 3, 3]` | `[3, 2]` | the ordinary case |
| `arr = [4, 3, 6, 2, 1, 1]` | `[1, 5]` | repeat is 1 |
| `arr = [1, 2, 2]` | `[2, 3]` | missing is n |

**Common wrong turn here:** no 'missing is n' test.

## If you got stuck
- **At step 3:** a comprehension gap. What do the sum and the sum of squares tell you here?
- **At step 5:** the real algorithmic difficulty. Which two equations pin down r and m?
- **At step 7:** an implementation problem. Integer division is exact here; check S ≠ 0.
