# 692. Top K Frequent Words: model 7-step loop

[LeetCode 692](https://leetcode.com/problems/top-k-frequent-words/) · Day 18, core · Tools allowed: Days 1 to 18 (hash counting, Day 3; heaps, Day 18).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 500 words of up to 10 lowercase letters; k is at most the number of distinct words; the follow-up asks for O(n log k) [Likely].
- Counting then sorting is O(n log n) and passes; the heap version answers the follow-up [Certain].

**Common wrong turn here:** using a min-heap of size k with keys `(count, word)`, which breaks ties in the wrong direction.

## 2. Contract
- **Input:** `words` and k.
- **Output:** the k most frequent words, ordered by frequency descending and, for equal frequency, alphabetically [Certain].
- **Edge cases the output must handle:**
  - ties in frequency (alphabetical order decides);
  - a word that is a prefix of another (`"a"` before `"aa"`);
  - k equal to the number of distinct words.

**Common wrong turn here:** returning ties in first-seen order.

## 3. Brute force
For each distinct word, count it with a scan of the whole list; sort by (−count, word). Time O(n^2 + n log n), space O(n) [Certain].

**Common wrong turn here:** sorting by count only.

## 4. Target complexity
O(n log k) for the follow-up; O(n log n) is fine at this size [Certain].

**Common wrong turn here:** pushing all words into a heap and popping k (O(n + k log n)); fine, but not the follow-up's bound.

## 5. Redundancy
> The brute force rescans the list for every word, though one pass with a hash map counts everything, and after that only the k best (count, word) pairs need ordering.

**Common wrong turn here:** "counting is slow" without separating counting from selection.

## 6. Tool and invariant
> Count with a hash map, then order distinct words by the key `(−count, word)`: smaller keys are better, so the first k by that key (via sorting or `heapq.nsmallest`) are the answer in the required order.

**Common wrong turn here:** keying by `(count, word)` and reversing, which reverses the alphabetical tie-break too.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `cnt = Counter(words)`.
2. Rank distinct words by `(−cnt[w], w)`.
3. Return the first k.

| Input | Expected | What it catches |
|---|---|---|
| `words = ["x", "y", "x", "z", "y", "x"], k = 2` | `["x", "y"]` | the ordinary case |
| `words = ["cat", "dog", "cat", "ant", "dog", "bee"], k = 3` | `["cat", "dog", "ant"]` | ties broken alphabetically |
| `words = ["a"], k = 1` | `["a"]` | one word |
| `words = ["b", "a", "c"], k = 2` | `["a", "b"]` | all tied |
| `words = ["aa", "a", "aa", "a"], k = 1` | `["a"]` | prefix tie |

**Common wrong turn here:** no all-tied test.

## If you got stuck
- **At step 3:** a comprehension gap. Count the second test by hand and order it.
- **At step 5:** the real algorithmic difficulty here is small: count once, then select by a composite key.
- **At step 7:** an implementation problem. Key `(−count, word)`, ascending.
