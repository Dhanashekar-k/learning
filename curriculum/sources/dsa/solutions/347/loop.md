# 347. Top K Frequent Elements: model 7-step loop

[LeetCode 347](https://leetcode.com/problems/top-k-frequent-elements/) · Day 3, core · Tools allowed: Days 1 to 3 (hash maps, counting, Python lists and sorting). Heaps come on Day 18, so the model loop uses buckets; the solutions show the heap too.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5; values in [-10^4, 10^4]; k is between 1 and the number of distinct values; the answer is unique [Likely].
- The follow-up asks for better than O(n log n) [Likely]; O(n log n) itself would pass the time limit [Certain].
- A frequency is an integer between 1 and n, which makes frequencies usable as list indices [Certain].

**Common wrong turn here:** missing that counts are bounded by n, which is what makes a linear method possible.

## 2. Contract
- **Input:** a list `nums` and an integer `k`.
- **Output:** the k values with the highest counts, in any order [Certain].
- **Edge cases the output must handle:**
  - k equals the number of distinct values (return them all);
  - a single element;
  - negative values;
  - the most frequent value is not the first or the largest.

**Common wrong turn here:** returning the k largest values, or the k counts, instead of the k most frequent values.

## 3. Brute force
Count every value in a dict, then sort the distinct values by count descending and take the first k. Time O(n + d log d), space O(d) [Certain].

**Common wrong turn here:** counting each value with `nums.count(v)`, which turns the counting step into O(n·d).

## 4. Target complexity
O(n), as the follow-up's "better than O(n log n)" suggests [Certain].

**Common wrong turn here:** jumping to a heap before Day 18; O(n log k) is better than O(n log n) but needs a tool this day has not taught.

## 5. Redundancy
> The brute force sorts all distinct values by comparing counts, though counts are integers between 1 and n that can serve directly as bucket indices.

**Common wrong turn here:** naming the counting pass as the waste; counting is necessary, the comparison sort is not.

## 6. Tool and invariant
> Buckets indexed by frequency: `bucket[f]` holds exactly the values that occur f times, so walking the buckets from f = n down to 1 visits values in order of decreasing frequency.

**Common wrong turn here:** allocating `n` buckets and indexing with `f`, which overflows when a value occurs n times; the list needs n + 1 slots.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Count frequencies in a dict.
2. Make `bucket = [[] for _ in range(n + 1)]`; put each value in `bucket[count]`.
3. Walk `f` from n down to 1, appending values to the result until it has k of them; return it.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 1, 1, 2, 2, 3], k = 2` | `[1, 2]` | the ordinary case |
| `nums = [1], k = 1` | `[1]` | a single element (frequency n = 1 needs slot n) |
| `nums = [4, 4, -1, -1, -1, 2], k = 1` | `[-1]` | a negative value wins |
| `nums = [5, 3, 5, 3, 5, 7], k = 2` | `[5, 3]` | answer order is by frequency, not by value |
| `nums = [1, 2], k = 2` | `[1, 2]` | k equals the number of distinct values |

**Common wrong turn here:** stopping when the bucket index reaches k instead of when the result holds k values.

## If you got stuck
- **At step 3:** a comprehension gap. Write the counts of the first example and circle the two largest counts; the answer is the values next to them.
- **At step 5:** the real algorithmic difficulty. Ask what you sort by: small integers bounded by n. Values bounded by n can be bucketed instead of compared.
- **At step 7:** an implementation problem. Size the bucket list n + 1, walk downward, and stop on the result's length.
