# Count subarrays with given xor K: model 7-step loop

[Count subarrays with given XOR K (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/count-subarray-with-given-xor/1) · Day 6, optional · Tools allowed: Days 1 to 6 (prefix sums, Day 6, applied to XOR; XOR itself is reviewed on Day 36)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `subarrayXor(self, arr, k)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5; values 0 to 10^5 [Unclear].
- All subarrays is O(n^2); prefix XOR counts are O(n) [Certain].

**Common wrong turn here:** treating XOR like a sum that can only grow (it does not).

## 2. Contract
- **Input:** `arr`, k.
- **Output:** the number of subarrays whose XOR equals k [Certain].
- **Edge cases the output must handle:**
  - k = 0;
  - no such subarray;
  - repeated values.

**Common wrong turn here:** counting distinct XOR values instead of subarrays.

## 3. Brute force
Every subarray XOR by extending each start. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** recomputing each XOR from scratch.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Extending each start recomputes overlapping XORs, though the XOR of arr[i..j − 1] is X[j] ^ X[i], so it equals k exactly when X[i] = X[j] ^ k, which a counter of earlier prefix XORs answers.

**Common wrong turn here:** not stating the prefix-XOR identity.

## 6. Tool and invariant
> seen[x] counts earlier prefix XORs equal to x (seen[0] = 1 for the empty prefix); each j adds seen[X[j] ^ k] and then increments seen[X[j]].

**Common wrong turn here:** incrementing before counting when k = 0, which counts the empty subarray.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. seen = {0: 1}, X = 0.
2. For each x: X ^= x; total += seen.get(X ^ k, 0); seen[X] += 1.
3. Return total.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [4, 2, 2, 6, 4], k = 6` | `4` | the ordinary case |
| `arr = [5, 6, 7, 8, 9], k = 5` | `2` | another |
| `arr = [1, 1, 1], k = 0` | `2` | k = 0 |
| `arr = [3], k = 1` | `0` | none |

**Common wrong turn here:** no k = 0 test.

## If you got stuck
- **At step 3:** a comprehension gap. List the four subarrays of the first test.
- **At step 5:** the real algorithmic difficulty. What is the XOR of a subarray in terms of prefix XORs?
- **At step 7:** an implementation problem. Count before incrementing.
