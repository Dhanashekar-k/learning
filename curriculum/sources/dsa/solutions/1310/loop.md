# 1310. XOR Queries of a Subarray: model 7-step loop

[LeetCode 1310](https://leetcode.com/problems/xor-queries-of-a-subarray/) · Test 6, cold · Best tool: prefix XOR (Days 6 and 36).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 3·10^4 elements and 3·10^4 queries; values up to 10^9 [Likely].
- Recomputing each range is O(n · q) = 9·10^8: too slow. Prefix XOR is O(n + q) [Certain].

**Common wrong turn here:** a segment tree, which works but is unnecessary for a static array.

## 2. Contract
- **Input:** `arr`, `queries = [left, right]` (inclusive).
- **Output:** the XOR of arr[left..right] for each query [Certain].
- **Edge cases the output must handle:**
  - left == right;
  - equal values cancelling to 0;
  - the full array.

**Common wrong turn here:** an exclusive right bound.

## 3. Brute force
XOR the range for each query. Time O(n · q), space O(q) [Certain].

**Common wrong turn here:** starting the accumulator at arr[left] and including it twice.

## 4. Target complexity
O(n + q) [Certain].

**Common wrong turn here:** sorting queries for an offline sweep, unnecessary here.

## 5. Redundancy
> Each query re-XORs overlapping ranges, though XOR is its own inverse, so with P[i] = XOR of arr[:i], every range XOR is P[right + 1] ^ P[left].

**Common wrong turn here:** "ranges overlap" without using that XOR undoes itself.

## 6. Tool and invariant
> P[0] = 0 and P[i + 1] = P[i] ^ arr[i]; XOR of arr[l..r] = P[r + 1] ^ P[l], because the common prefix cancels.

**Common wrong turn here:** P[r] ^ P[l], off by one.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build P of length n + 1.
2. Answer each query with one XOR.
3. Return the answers.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [1, 3, 4, 8], queries = [[0, 1], [1, 2], [0, 3], [3, 3]]` | `[2, 7, 14, 8]` | the ordinary case |
| `arr = [4, 8, 2, 10], queries = [[2, 3], [1, 3], [0, 0], [0, 3]]` | `[8, 0, 4, 4]` | a range cancelling to 0 |
| `arr = [5], queries = [[0, 0]]` | `[5]` | one element |
| `arr = [1, 1], queries = [[0, 1]]` | `[0]` | equal values |
| `arr = [0, 0, 0], queries = [[0, 2], [1, 1]]` | `[0, 0]` | zeros |

**Common wrong turn here:** no single-element query.

## If you got stuck
- **At step 3:** a comprehension gap. XOR 1 and 3 in binary.
- **At step 5:** the real algorithmic difficulty here is small: XOR is its own inverse.
- **At step 7:** an implementation problem. P has n + 1 entries.
