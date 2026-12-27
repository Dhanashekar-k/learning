# Maximum Xor with an element from an array: model 7-step loop

[Maximum XOR With an Element From Array (LeetCode 1707, Striver A2Z item)](https://leetcode.com/problems/maximum-xor-with-an-element-from-array/) · Day 36, optional · Tools allowed: Days 1 to 36 (bits, Day 36; tries, Day 26); offline sorting from Day 13

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n, q ≤ 10^5, values ≤ 10^9 (30 bits) [Likely].
- Sorting queries offline plus a trie: O((n + q) · 30 + sorting) [Certain].

**Common wrong turn here:** answering each query by scanning all numbers ≤ m.

## 2. Contract
- **Input:** `nums`, `queries` of [x, m].
- **Output:** for each query, max x ^ v over v ≤ m in nums, or −1 if none [Certain].
- **Edge cases the output must handle:**
  - no number ≤ m (−1);
  - m below every value;
  - duplicate values.

**Common wrong turn here:** ignoring the bound m.

## 3. Brute force
For each query scan all numbers ≤ m. Time O(n · q), space O(1) [Certain].

**Common wrong turn here:** returning 0 instead of −1 when nothing qualifies.

## 4. Target complexity
O((n + q) · 30 + n log n + q log q) [Certain].

**Common wrong turn here:** online answers need a trie with subtree minimums (also fine).

## 5. Redundancy
> Each query rescans the array, though sorting queries by m lets the trie grow monotonically: insert numbers ≤ m as m increases, then each query is one greedy walk.

**Common wrong turn here:** not naming the offline order.

## 6. Tool and invariant
> When a query with bound m is answered, the trie holds exactly the numbers ≤ m; the greedy walk then gives the best XOR among them.

**Common wrong turn here:** answering in sorted order but writing answers to the wrong positions.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort nums; sort query indices by m.
2. Insert numbers while nums[p] ≤ m; answer by the trie walk (−1 if empty).
3. Write each answer at its original index.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [0, 1, 2, 3, 4], queries = [[3, 1], [1, 3], [5, 6]]` | `[3, 3, 7]` | the ordinary case |
| `nums = [5, 2, 4, 6, 6, 3], queries = [[12, 4], [8, 1], [6, 3]]` | `[15, -1, 5]` | a query with no candidates |
| `nums = [1], queries = [[1, 0]]` | `[-1]` | bound below all |
| `nums = [7], queries = [[0, 7]]` | `[7]` | bound equals a value |

**Common wrong turn here:** no −1 test.

## If you got stuck
- **At step 3:** a comprehension gap. Answer the second test's queries by hand.
- **At step 5:** the real algorithmic difficulty. Which numbers are allowed as m grows?
- **At step 7:** an implementation problem. Process queries in order of m.
