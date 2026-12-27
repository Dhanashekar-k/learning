# 1105. Filling Bookcase Shelves: model 7-step loop

[LeetCode 1105](https://leetcode.com/problems/filling-bookcase-shelves/) · Day 50 (repair) · Tools allowed: Days 1 to 50 (1-D DP over the last group, Day 29).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 1000 books; thickness ≤ shelfWidth ≤ 1000; heights up to 1000 [Likely].
- Partitions into shelves are exponential; DP over the last shelf is O(n · w) at most O(n^2) = 10^6 [Certain].

**Common wrong turn here:** filling each shelf greedily as full as possible.

## 2. Contract
- **Input:** `books[i] = [thickness, height]` in fixed order, `shelfWidth`.
- **Output:** the minimum total height of the bookcase, where each shelf holds a contiguous run of books of total thickness ≤ shelfWidth and has the height of its tallest book [Certain].
- **Edge cases the output must handle:**
  - one book;
  - every book on its own shelf;
  - a tall book that should start a new shelf early.

**Common wrong turn here:** reordering books.

## 3. Brute force
Recursively choose how many books go on the next shelf, without memoisation. Time exponential, space O(n) [Certain].

**Common wrong turn here:** forgetting that the width limit stops the run.

## 4. Target complexity
O(n^2) worst case [Certain].

**Common wrong turn here:** 2-D DP over (book, used width).

## 5. Redundancy
> The recursion solves the same remaining suffix of books many times, though the best height of the first i books depends only on i, so `dp[i]` can be filled once by choosing where the last shelf starts.

**Common wrong turn here:** "subproblems repeat" without the prefix state.

## 6. Tool and invariant
> `dp[i]` = minimum height for the first i books; the last shelf holds books j..i−1 while their width fits; `dp[i] = min dp[j] + max height of books j..i−1`, scanning j downward and maintaining width and max height.

**Common wrong turn here:** scanning j upward, which cannot stop early when the width overflows.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. dp[0] = 0.
2. For each i, walk j from i − 1 down while width fits, tracking the tallest book.
3. Return dp[n].

| Input | Expected | What it catches |
|---|---|---|
| `books = [[1, 1], [2, 3], [2, 3], [1, 1], [1, 1], [1, 1], [1, 2]], shelfWidth = 4` | `6` | the ordinary case |
| `books = [[1, 3], [2, 4], [3, 2]], shelfWidth = 6` | `4` | everything on one shelf |
| `books = [[7, 3]], shelfWidth = 7` | `3` | one book |
| `books = [[2, 1], [2, 1]], shelfWidth = 2` | `2` | one book per shelf |
| `books = [[1, 1], [1, 1], [1, 9], [1, 9]], shelfWidth = 3` | `10` | greedy filling fails |

**Common wrong turn here:** no test where greedy filling is wrong.

## If you got stuck
- **At step 3:** a comprehension gap. Arrange the last test greedily and optimally.
- **At step 5:** the real algorithmic difficulty. Where does the last shelf start?
- **At step 7:** an implementation problem. Walk backwards; stop when the width overflows.
