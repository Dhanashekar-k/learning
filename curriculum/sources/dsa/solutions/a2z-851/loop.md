# Print Longest Increasing Subsequence: model 7-step loop

[Print Longest Increasing Subsequence](https://takeuforward.org/practice/dsa/print-longest-increasing-subsequence?category=lis-dp&source=strivers-a2z-dsa-sheet) (takeUforward, Striver A2Z item) · Day 49 (coverage) · Tools allowed: Days 1 to 49 (LIS DP with parents, Day 30; patience sorting, Day 44).

The exact input limits and which LIS the site expects when several exist are not checked [Unclear]; here any longest strictly increasing subsequence is accepted. The method name `longestIncreasingSubsequence(arr)` is chosen here [Unclear].

## 1. Constraints
- n up to about 10^3 or more [Unclear].
- Subsequences are 2^n; the O(n^2) DP with parents or O(n log n) patience sorting with parents both work [Certain].

**Common wrong turn here:** printing the patience `tails` array, which is generally not a subsequence.

## 2. Contract
- **Input:** `arr`.
- **Output:** the values of one longest strictly increasing subsequence, in order [Certain].
- **Edge cases the output must handle:**
  - all equal (any single element);
  - strictly decreasing (any single element);
  - several longest answers.

**Common wrong turn here:** returning the length instead of the sequence.

## 3. Brute force
Try every subsequence and keep a longest strictly increasing one. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** allowing equal neighbours.

## 4. Target complexity
O(n^2) is enough for small n; O(n log n) with patience sorting [Certain].

**Common wrong turn here:** storing a full list per index, O(n^2) memory.

## 5. Redundancy
> Enumerating subsequences repeats shared prefixes, though each index needs only its best length and the index before it in one best chain, so the whole sequence can be rebuilt by following parents back from the best end.

**Common wrong turn here:** "subsequences repeat" without parent pointers.

## 6. Tool and invariant
> `length[i]` = LIS length ending at i and `parent[i]` = the previous index of one such LIS; following parents from an index of maximum length and reversing gives a valid LIS.

**Common wrong turn here:** reading parents forward instead of reversing the collected chain.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. length = 1, parent = −1 for all.
2. Double loop to update length and parent.
3. Rebuild from the argmax and reverse.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [10, 9, 2, 5, 3, 7, 101, 18]` | `[2, 5, 7, 101]` | the ordinary case (other answers of length 4 are accepted) |
| `arr = [5, 5, 5]` | `[5]` | all equal |
| `arr = [3, 2, 1]` | `[3]` | decreasing (any single element) |
| `arr = [1, 2, 3, 4]` | `[1, 2, 3, 4]` | increasing |
| `arr = [0, 8, 4, 12, 2, 10, 6, 14, 1, 9]` | `[0, 4, 6, 9]` | tails is not a subsequence here |

**Common wrong turn here:** no test where printing the patience tails would be wrong.

## If you got stuck
- **At step 3:** a comprehension gap. Find two different LIS in the first test.
- **At step 5:** the real algorithmic difficulty here is small: keep one parent per index.
- **At step 7:** an implementation problem. Rebuild backwards, then reverse.
