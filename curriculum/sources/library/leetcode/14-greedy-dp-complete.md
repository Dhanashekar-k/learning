# Greedy & Dynamic Programming — Complete Reference

**Revision notes. Amazon SDE I (L4).** Every code block was executed before it was written down. Frequency numbers are Amazon all-time from your CSVs.

**535 problems in your CSVs carry a DP or Greedy tag** — the largest bucket of any topic. But Amazon L4 asks a narrow slice of it: 1-D DP, the classic knapsack family, two-string DP, and about eight greedy problems. This file covers that slice completely and marks what is out of scope.

Companions: `03-two-pointers-complete.md` (expand-around-center for LC 5), `07-sliding-window-complete.md`, `11-heaps-intervals-complete.md` (interval greedy), `13-backtracking-complete.md` (when memoization replaces enumeration).

---

## Part 0a — How to tell greedy from DP

**Greedy works when a local choice provably cannot be regretted.** DP is needed when it can.

The test is the **exchange argument**: *"take any optimal solution that disagrees with my greedy choice; can I transform it to agree, without getting worse?"* If yes, greedy is correct. If you can't construct that argument, don't use greedy — write the DP.

| Problem | Greedy works? | Why |
|---|---|---|
| 435 Non-overlapping intervals | ✅ | earliest finish leaves the most room |
| 1235 Job scheduling *with profits* | ❌ | a long high-profit job can beat two short ones |
| 55 Jump Game (reachability) | ✅ | maximum reach is all that matters |
| 322 Coin Change | ❌ | `[1,3,4]`, amount 6: greedy takes 4+1+1 = 3 coins; optimal is 3+3 = 2 |
| 122 Buy/Sell Stock II (unlimited) | ✅ | every up-move can be captured independently |
| 121 Buy/Sell Stock (one transaction) | ✅ (running min) | only one pair matters |
| 135 Candy | ✅ (two passes) | each constraint is local and directional |

**"Coin Change is not greedy" is the single most useful fact in this file** — say it unprompted when the problem comes up, and give the `[1,3,4]` counterexample.

## Part 0b — The five DP shapes at L4

### 1. Linear, O(1) rolling state

`dp[i]` depends on `dp[i-1]` and `dp[i-2]`. Keep two variables, not an array.
Problems: 70, 746, 198, 213, 91, 53, 152, 121, 918.

### 2. Unbounded / 0-1 knapsack

A 1-D array over the "capacity" axis. **The loop order decides the semantics** — see the boxed rule under LC 518.
Problems: 322, 518, 416, 494, 139.

### 3. Grid DP

`dp[i][j]` from `dp[i-1][j]` and `dp[i][j-1]`. Compresses to one row.
Problems: 62, 63, 64, 1143, 72.

### 4. Two-string DP

A 2-D table over the two lengths. Match → diagonal; mismatch → best of the neighbours.
Problems: 1143, 72, 10, 44, 583.

### 5. Interval / substring DP

`dp[i][j]` over a substring, **filled by increasing length** so the inner subproblem is already computed.
Problems: 5, 516, 647, 312.

### The four questions to answer before writing a line

1. **What is the state?** ("the best answer considering the first i items with capacity c")
2. **What is the transition?** (the recurrence)
3. **What is the base case?**
4. **What order fills the table so every dependency is ready?**

Say those four out loud. That is the DP interview.

---

# Part A — Linear DP with rolling state

## LC 70 · Climbing Stairs · Easy · 67.0%

```python
def climbStairs(n):
    a, b = 1, 1                     # ways to reach step 0 and step 1
    for _ in range(n - 1): a, b = b, a + b
    return b
```

**It is Fibonacci** — say that. **O(n) time, O(1) space.** The naive recursion is O(2ⁿ); memoized it's O(n) time and O(n) stack; the rolling version is strictly best. Verified `climbStairs(45) == 1836311903`.

**LC 509 (Fibonacci Number, 51.1%) is the same function.** LC 746 is the weighted version:

```python
def minCostClimbingStairs(cost):
    a = b = 0                        # cost to STAND on step i-2 and i-1
    for c in cost: a, b = b, min(a, b) + c
    return min(a, b)
```

**Return `min(a, b)`** — you may start the final step from either of the last two.

## LC 53 · Maximum Subarray · Medium · 72.0% — Kadane's

**Brute force.** All O(n²) subarrays with a running sum. n = 10⁵ → 10¹⁰.

**The DP state:** `cur` = the best subarray sum *ending exactly at i*. Then the answer is `max(cur)` over all i.

```python
def maxSubArray(nums):
    best = cur = nums[0]
    for x in nums[1:]:
        cur = max(x, cur + x)       # extend the previous run, or restart HERE
        best = max(best, cur)
    return best
```

**`max(x, cur + x)` is the whole recurrence:** if the previous run has a negative sum, dragging it along makes things worse, so start fresh at `x`.

**The trap, measured.** Seeding `best = cur = 0` (and clamping `cur = max(0, cur+x)`) is the version most people half-remember. It returns **0** on `[-3,-1,-2]` where the answer is **−1**, and is wrong on **359 of 4,000** random arrays — about 9%, i.e. exactly the all-negative ones. **Seed from `nums[0]`, not from 0.**

**Time O(n) · Space O(1).** Verified against O(n²) brute force on 4,000 random arrays.

**The divide-and-conquer follow-up** (O(n log n), the "return the best prefix, suffix, total and answer" merge) is worth mentioning — LeetCode explicitly asks for it — but Kadane is the answer.

## LC 918 · Maximum Sum Circular Subarray · Medium

**The reframe:** the best circular subarray is either an ordinary subarray, **or** the complement of the *minimum* subarray.

```python
def maxSubarraySumCircular(nums):
    total = sum(nums)
    cur_max = best_max = nums[0]
    cur_min = best_min = nums[0]
    for x in nums[1:]:
        cur_max = max(x, cur_max + x); best_max = max(best_max, cur_max)
        cur_min = min(x, cur_min + x); best_min = min(best_min, cur_min)
    if best_max < 0: return best_max            # ALL negative -- see below
    return max(best_max, total - best_min)
```

**The `if best_max < 0` guard is essential.** When every element is negative, the minimum subarray is the whole array, so `total - best_min == 0` — which would be the empty subarray, and the problem requires a non-empty one. Verified `[-3,-2,-3]` → **−2**, not 0.

**Time O(n) · Space O(1).** Verified against a full O(n²) circular brute force on 3,000 random arrays.

## LC 152 · Maximum Product Subarray · Medium · 53.8%

**Why Kadane doesn't transfer directly:** multiplying by a negative turns the largest product into the smallest and vice versa. **So you track both.**

```python
def maxProduct(nums):
    best = cur_max = cur_min = nums[0]
    for x in nums[1:]:
        cands = (x, cur_max * x, cur_min * x)   # a negative x swaps the roles
        cur_max = max(cands); cur_min = min(cands)
        best = max(best, cur_max)
    return best
```

**Compute both from the *old* values.** Writing `cur_max = max(...)` then using `cur_max` in the `cur_min` line is a real bug — build the `cands` tuple first.

**Measured:** tracking only the maximum gives **3** on `[-2,3,-4]` where the answer is **24** (the whole array: −2 × 3 × −4). Two negatives multiply to a positive, which is exactly what `cur_min` is there to remember.

**Zeros need no special case** — `x` itself is one of the candidates, so the running products reset naturally.

**Time O(n) · Space O(1).** Verified against O(n²) brute force on 3,000 random arrays.

## LC 121 / 122 · Best Time to Buy and Sell Stock · 83.8% / 58.8%

```python
def maxProfit(prices):
    lo = float('inf'); best = 0
    for p in prices:
        lo = min(lo, p)                 # cheapest price seen so far
        best = max(best, p - lo)
    return best
```

**One pass, O(1) space.** Note `best` starts at 0 — you may decline to trade, so profit is never negative.

**This is Kadane in disguise:** the maximum profit is the maximum subarray sum of the daily differences. Saying that connects the two problems and is worth a mark.

```python
def maxProfitII(prices):
    return sum(max(0, prices[i+1] - prices[i]) for i in range(len(prices)-1))
```

**Unlimited transactions → capture every up-move.** The exchange argument: any optimal set of trades can be decomposed into single-day up-moves without losing profit. Verified `[7,1,5,3,6,4]` → 7 (= 4 + 3).

## LC 198 / 213 · House Robber · Medium · 67.3%

```python
def rob(nums):
    prev = cur = 0                      # best through i-2, best through i-1
    for x in nums:
        prev, cur = cur, max(cur, prev + x)     # skip this house, or take it
    return cur
```

**The recurrence is `dp[i] = max(dp[i-1], dp[i-2] + nums[i])`** — the cleanest 1-D DP there is. **Handles `[]` → 0 for free.**

**Time O(n) · Space O(1).** Verified against a `2ⁿ` bitmask brute force (rejecting masks with adjacent bits) on 3,000 random arrays.

**LC 213 — circular:**

```python
def robII(nums):
    if len(nums) == 1: return nums[0]
    return max(rob(nums[:-1]), rob(nums[1:]))   # drop the last, or drop the first
```

**The reframe: houses 0 and n−1 are adjacent, so at most one of them is robbed.** Run the linear version twice, excluding one end each time. The `len == 1` guard is needed because both slices would be empty.

## LC 91 · Decode Ways · Medium

```python
def numDecodings(s):
    if not s or s[0] == '0': return 0
    prev, cur = 1, 1                        # ways(i-2), ways(i-1)
    for i in range(1, len(s)):
        nxt = 0
        if s[i] != '0': nxt += cur                       # take one digit
        if 10 <= int(s[i-1:i+1]) <= 26: nxt += prev      # take two digits
        if nxt == 0: return 0                            # dead end
        prev, cur = cur, nxt
    return cur
```

**Zeros are the whole problem.** `'0'` cannot stand alone; it can only be the second digit of `"10"` or `"20"`. The `10 <=` lower bound rejects `"01"` through `"09"` as two-digit codes.

**`if nxt == 0: return 0`** exits early on an impossible prefix — without it, `prev` and `cur` both become 0 and you'd still return 0, but only by luck. Verified `"100"` → 0, `"2101"` → 1, `"06"` → 0.

**Time O(n) · Space O(1).** Verified against a memoized recursion on 3,000 random digit strings.

---

# Part B — Knapsack

## LC 322 · Coin Change · Medium · 63.1%

**Lead with why greedy fails.** With coins `[1, 3, 4]` and amount 6, greedy takes 4 + 1 + 1 = **3 coins**; the optimum is 3 + 3 = **2 coins**. Greedy is correct only for "canonical" coin systems (like real currency), and you can't assume that.

```python
def coinChange(coins, amount):
    INF = float('inf')
    dp = [0] + [INF]*amount             # dp[a] = fewest coins making amount a
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a: dp[a] = min(dp[a], dp[a-c] + 1)
    return -1 if dp[amount] == INF else dp[amount]
```

**State:** `dp[a]` = fewest coins for amount `a`. **Base:** `dp[0] = 0`. **Transition:** try every coin as the last one. **Order:** increasing `a`, so `dp[a-c]` is always ready.

**Time O(amount × len(coins)) · Space O(amount).** Verified against an independent DP on 1,500 random inputs.

**`dp[0] = 0` and `INF` elsewhere** — using 0 as the "unreachable" sentinel makes every amount look free.

## LC 518 · Coin Change II · Medium

Count **combinations**, not permutations. Same array, and **the loop order is the entire difference.**

```python
def coinChangeII(amount, coins):
    dp = [1] + [0]*amount               # dp[a] = number of combinations
    for c in coins:                     # COINS OUTSIDE
        for a in range(c, amount + 1):
            dp[a] += dp[a-c]
    return dp[amount]
```

> **The loop-order rule — memorise this.**
> **Coins outer, amount inner → combinations** (order doesn't matter). Each coin is considered once, so `[1,2]` and `[2,1]` are the same.
> **Amount outer, coins inner → permutations** (order matters). That's LC 377, Combination Sum IV.
>
> **Measured:** with the loops swapped, `amount=5, coins=[1,2,5]` gives **9** instead of **4**. Nine is the number of ordered sequences; four is the number of multisets.

`dp[0] = 1` — there is exactly one way to make zero: take nothing.

## LC 416 · Partition Equal Subset Sum · Medium · 52.0%

**The reframe: "can I split into two equal halves" = "is there a subset summing to `total/2`".** That's 0-1 subset-sum.

```python
def canPartition(nums):
    total = sum(nums)
    if total % 2: return False           # odd total: impossible, exit immediately
    target = total // 2
    dp = 1                               # BITSET: bit k set == sum k is reachable
    for x in nums: dp |= dp << x
    return bool(dp >> target & 1)
```

**The bitset version is two lines and genuinely fast in Python** — a shift-and-or on a big integer does 64 subset-sum updates per machine word. Python's arbitrary-precision integers make this free.

**The explicit version, if the bitset feels too clever to explain:**

```python
def canPartition_set(nums):
    total = sum(nums)
    if total % 2: return False
    target = total // 2
    reach = {0}
    for x in nums:
        reach |= {r + x for r in reach if r + x <= target}
    return target in reach
```

**Time O(n · total / 64) for the bitset, O(n · total) for the set version · Space O(total).**

Both verified against exhaustive subset enumeration on 3,000 random arrays.

**The classic 2-D form** `dp[i][t]` compresses to 1-D **iterated backwards** (`for t in range(target, x-1, -1)`) so each item is used at most once. Know that the backwards iteration is what makes it 0-1 rather than unbounded — it's the mirror image of the 518 loop-order rule.

## LC 139 · Word Break · Medium · 60.2%

```python
def wordBreak(s, wordDict):
    words = set(wordDict); n = len(s)
    dp = [False]*(n+1); dp[0] = True                  # empty prefix is breakable
    for i in range(1, n+1):
        for j in range(i):
            if dp[j] and s[j:i] in words: dp[i] = True; break
    return dp[n]
```

**`dp[i]` = "the first i characters can be broken".** `dp[0] = True` is the seed that makes everything work.

**`words` must be a set**, not the list — otherwise each membership test is O(len(wordDict)).

**Time O(n² · L) · Space O(n).** The memoized top-down version is in `13-backtracking-complete.md`, along with the `"a"*60 + "b"` test case that kills the un-memoized version.

## LC 494 · Target Sum · Medium · 44.1%

Full treatment in `13-backtracking-complete.md`. The DP framing worth knowing here: let `P` be the sum of the positively-signed elements. `P − (total − P) = target`, so **`P = (total + target) / 2`** — turning it into "count subsets summing to `P`", an O(n · total) knapsack. Feasible only when `total + target` is even and non-negative.

---

# Part C — Grid DP

## LC 62 / 63 · Unique Paths · Medium · 61.4%

```python
def uniquePaths(m, n):
    dp = [1]*n
    for _ in range(m - 1):
        for j in range(1, n): dp[j] += dp[j-1]
    return dp[-1]
```

**Row compression:** when you write `dp[j] += dp[j-1]`, the `dp[j]` on the right is still the *previous row's* value and `dp[j-1]` is already the *current* row's. That's exactly `dp[i][j] = dp[i-1][j] + dp[i][j-1]` with one array.

**The closed form:** `C(m+n-2, m-1)` — you make `m+n-2` moves and choose which `m-1` are downward. **Verified for all `m, n` in 1..8.** Say the combinatorial answer; it's O(1) and shows you saw the structure.

**With obstacles (LC 63) the closed form dies** and you need the DP:

```python
def uniquePathsWithObstacles(grid):
    m, n = len(grid), len(grid[0])
    dp = [0]*n; dp[0] = 1 if grid[0][0] == 0 else 0
    for i in range(m):
        for j in range(n):
            if grid[i][j] == 1: dp[j] = 0                 # blocked: zero it out
            elif j: dp[j] += dp[j-1]
    return dp[-1]
```

**`if grid[i][j] == 1: dp[j] = 0`** — an obstacle isn't "skip", it's "no paths reach here". Verified `[[1]]` → 0 (the start itself is blocked).

## LC 64 · Minimum Path Sum · Medium

```python
def minPathSum(grid):
    m, n = len(grid), len(grid[0])
    dp = [float('inf')]*n; dp[0] = 0
    for i in range(m):
        dp[0] += grid[i][0]                              # first column accumulates
        for j in range(1, n): dp[j] = min(dp[j], dp[j-1]) + grid[i][j]
    return dp[-1]
```

**Same compression, `min` instead of `+`.** The `inf` seed plus `dp[0] = 0` makes the first row work without a special case.

## LC 1143 · Longest Common Subsequence · Medium

**The canonical two-string DP. If you know only one 2-D DP, know this one** — Edit Distance is a variation of it.

```python
def longestCommonSubsequence(text1, text2):
    m, n = len(text1), len(text2)
    dp = [[0]*(n+1) for _ in range(m+1)]
    for i in range(1, m+1):
        for j in range(1, n+1):
            if text1[i-1] == text2[j-1]: dp[i][j] = dp[i-1][j-1] + 1
            else: dp[i][j] = max(dp[i-1][j], dp[i][j-1])
    return dp[m][n]
```

**`dp[i][j]` = the LCS of the first `i` and first `j` characters.** The `+1` offset is why `text1[i-1]` (not `text1[i]`) is the character being considered — get this wrong and everything is shifted.

**Match → take the diagonal and add one. Mismatch → drop one character from either string and take the better.**

**Time O(m·n) · Space O(m·n)**, compressible to O(min(m,n)) with two rows. Verified against a `2^m` subsequence brute force on 500 random string pairs.

## LC 72 · Edit Distance · Medium · 52.7%

```python
def minDistance(word1, word2):
    m, n = len(word1), len(word2)
    dp = [[0]*(n+1) for _ in range(m+1)]
    for i in range(m+1): dp[i][0] = i          # delete i characters
    for j in range(n+1): dp[0][j] = j          # insert j characters
    for i in range(1, m+1):
        for j in range(1, n+1):
            if word1[i-1] == word2[j-1]: dp[i][j] = dp[i-1][j-1]
            else: dp[i][j] = 1 + min(dp[i-1][j],      # delete from word1
                                     dp[i][j-1],      # insert into word1
                                     dp[i-1][j-1])    # replace
    return dp[m][n]
```

**Name the three neighbours out loud** — `dp[i-1][j]` = delete, `dp[i][j-1]` = insert, `dp[i-1][j-1]` = replace. That mapping is what the interviewer is checking; the code is mechanical once you have it.

**The base row and column are not zeros.** `dp[i][0] = i` because turning a length-i string into the empty string costs i deletions. Initialising them to 0 is the most common error here.

**Time O(m·n) · Space O(m·n)** → O(n) with two rows. Verified against a memoized recursion on 1,500 random pairs.

## LC 10 · Regular Expression Matching · Hard · 53.6%

Top-down with memoization is far easier to get right than the bottom-up table.

```python
from functools import lru_cache

def isMatch(s, p):
    @lru_cache(None)
    def go(i, j):
        if j == len(p): return i == len(s)
        first = i < len(s) and p[j] in (s[i], '.')
        if j + 1 < len(p) and p[j+1] == '*':
            return go(i, j+2) or (first and go(i+1, j))   # zero copies, or one more
        return first and go(i+1, j+1)
    r = go(0, 0); go.cache_clear()
    return r
```

**The `*` case has exactly two branches:**
- **`go(i, j+2)`** — use the starred element zero times; skip both `p[j]` and the `*`.
- **`first and go(i+1, j)`** — consume one character of `s` and **stay at `j`**, so the star can match again.

**Look ahead at `p[j+1]`, not back.** A `*` binds to the character *before* it, so you must decide the star case before consuming `p[j]`.

**`first` must be computed with the `i < len(s)` guard** — `s` can run out while `p` still has starred groups to nullify.

**Time O(m·n) · Space O(m·n).** Verified against the un-memoized recursion on 2,000 random `(s, p)` pairs over `{a, b, ., *}`.

**LC 44 (Wildcard Matching)** is easier: `*` matches any sequence, so the recurrence is `go(i+1, j) or go(i, j+1)`.

---

# Part D — Interval / substring DP

## LC 5 · Longest Palindromic Substring · Medium · 78.5%

**Expand-around-center is the answer to give** — same O(n²) time but O(1) space. It's in `03-two-pointers-complete.md`. The DP table is here because it's the gateway to interval DP:

```python
def longestPalindrome_dp(s):
    n = len(s)
    if n == 0: return ""
    dp = [[False]*n for _ in range(n)]
    start = 0; length = 1
    for i in range(n): dp[i][i] = True
    for L in range(2, n+1):                        # by LENGTH -- the crucial order
        for i in range(n - L + 1):
            j = i + L - 1
            if s[i] != s[j]: continue
            if L == 2 or dp[i+1][j-1]:
                dp[i][j] = True
                if L > length: start, length = i, L
    return s[start:start+length]
```

**Iterating by length is the whole point of interval DP.** `dp[i][j]` depends on `dp[i+1][j-1]`, an interval two shorter — so all shorter intervals must be filled first. Iterating `i` then `j` in the natural order reads uninitialised entries.

**`L == 2` is a separate base case** because `dp[i+1][j-1]` would be an inverted (empty) interval.

**Time O(n²) · Space O(n²)** — worse space than expand-around-center, which is why that's preferred. Verified against an O(n³) brute force on 2,000 random binary strings.

**LC 516 (Longest Palindromic *Subsequence*)** is the same shape with `dp[i][j] = dp[i+1][j-1] + 2` on a match, else `max(dp[i+1][j], dp[i][j-1])`. **LC 647 (Palindromic Substrings)** counts instead of maximising.

## LC 300 · Longest Increasing Subsequence · Medium · 52.7%

**Two solutions, and the O(n log n) one is the point of the question.**

```python
def lengthOfLIS_dp(nums):
    n = len(nums); dp = [1]*n
    for i in range(n):
        for j in range(i):
            if nums[j] < nums[i]: dp[i] = max(dp[i], dp[j] + 1)
    return max(dp) if dp else 0
```

**O(n²).** `dp[i]` = the length of the longest increasing subsequence *ending at i*.

```python
import bisect

def lengthOfLIS(nums):
    tails = []          # tails[k] = smallest possible tail of an increasing subseq of length k+1
    for x in nums:
        i = bisect.bisect_left(tails, x)
        if i == len(tails): tails.append(x)      # x extends the longest run
        else: tails[i] = x                       # x gives a better tail at that length
    return len(tails)
```

**The invariant is the whole thing: `tails[k]` is the smallest value that can end an increasing subsequence of length `k+1`.** `tails` is therefore sorted, which is what licenses the binary search.

**The honest caveat, measured:** `tails` is **not** itself an LIS. On `[1,3,5,2]` it ends as `[1,2,5]` — but 5 occurs *before* 2 in the input, so `[1,2,5]` isn't a valid subsequence at all. The true LIS is `[1,3,5]`. Only the **length** is correct. Across 4,000 random arrays, `tails` was not a valid in-order subsequence **1,104 times (28%)**. If you need the actual sequence, you must keep parent pointers.

**`bisect_left` for strictly increasing; `bisect_right` for non-decreasing.** That one-character change is the difference between LC 300 and its variants. Verified `[7,7,7,7,7,7,7]` → 1.

**O(n log n) time, O(n) space.** Verified against the O(n²) DP on 3,000 random arrays.

---

# Part E — The greedy problems

## LC 55 · Jump Game · Medium · 67.9%

```python
def canJump(nums):
    reach = 0
    for i, x in enumerate(nums):
        if i > reach: return False      # a gap you cannot cross
        reach = max(reach, i + x)
    return True
```

**The exchange argument:** only the *furthest reachable index* matters — how you got there is irrelevant. So tracking a single number is sufficient.

**Time O(n) · Space O(1).** Verified against a reachability BFS on 3,000 random arrays.

## LC 45 · Jump Game II · Medium · 59.4%

**It is a BFS by levels, written without a queue.**

```python
def jump(nums):
    jumps = 0; cur_end = 0; farthest = 0
    for i in range(len(nums) - 1):      # stop BEFORE the last index
        farthest = max(farthest, i + nums[i])
        if i == cur_end:                # exhausted this jump's range -> must jump
            jumps += 1; cur_end = farthest
    return jumps
```

**`cur_end` is the end of the current BFS level; `farthest` is the end of the next one.** Reaching `cur_end` means the level is exhausted and you commit to another jump.

**`range(len(nums) - 1)` — stop before the last index.** Otherwise arriving exactly at the end triggers one extra jump. Verified `[0]` → 0.

**Time O(n) · Space O(1).** Verified against a BFS shortest-path reference on 3,000 random arrays.

## LC 134 · Gas Station · Medium · 53.8%

```python
def canCompleteCircuit(gas, cost):
    if sum(gas) < sum(cost): return -1          # global feasibility
    start = tank = 0
    for i in range(len(gas)):
        tank += gas[i] - cost[i]
        if tank < 0: start = i + 1; tank = 0    # nothing in [start..i] can work
    return start
```

**Two facts, and you need both:**
1. **If total gas ≥ total cost, a solution exists** — and it is unique. This is what lets the loop return `start` without verifying it.
2. **If you run dry at station `i` starting from `start`, then no station in `[start, i]` works either.** Any later start has *less* accumulated fuel arriving at `i`. So you skip the whole block, which is why one pass suffices.

**Time O(n) · Space O(1).** Verified against a brute force that simulates every starting station on 3,000 random inputs.

## LC 135 · Candy · Hard · 53.3%

**Two passes, one per direction.** Each constraint ("a higher rating than my neighbour means more candy than my neighbour") is directional, so one pass in each direction satisfies both.

```python
def candy(ratings):
    n = len(ratings)
    c = [1]*n
    for i in range(1, n):                        # left to right
        if ratings[i] > ratings[i-1]: c[i] = c[i-1] + 1
    for i in range(n-2, -1, -1):                 # right to left
        if ratings[i] > ratings[i+1]: c[i] = max(c[i], c[i+1] + 1)
    return sum(c)
```

**`max(c[i], c[i+1] + 1)` in the second pass** — you must not destroy what the first pass established. Plain assignment breaks the left-to-right constraint.

**Measured:** the left-to-right pass alone gives **4** on `[1,0,2]` where the answer is **5** (the correct distribution is `[2,1,2]`). One pass cannot see a descending run.

**Time O(n) · Space O(n).** Verified against a repeat-until-fixpoint reference on 3,000 random rating arrays.

## LC 179 · Largest Number · Medium · 51.4%

**The greedy is a custom comparator: `a` before `b` iff `a+b > b+a` as strings.**

```python
import functools

def largestNumber(nums):
    strs = list(map(str, nums))
    strs.sort(key=functools.cmp_to_key(lambda a, b: (a+b < b+a) - (a+b > b+a)))
    return "0" if strs[0] == "0" else "".join(strs)
```

**Why `a+b` vs `b+a` and not plain string comparison:** `"3"` vs `"30"` — lexicographically `"3" < "30"`, but `"330" > "303"`, so 3 must come first. Comparing the two concatenations is the only ordering that respects what you actually build.

**`cmp_to_key`** because this is a genuine comparator, not a key function — there is no single value you can extract that induces this order. Being able to say *that* is the point of the question.

**The `"0"` guard:** `[0, 0]` sorts to `"00"`, which must be `"0"`. Checking `strs[0] == "0"` works because if the largest element is "0" then everything is.

**Time O(n log n · L) · Space O(n).** **Verified against `max()` over all permutations** on 1,500 random inputs — the strongest available reference for a comparator.

## LC 118 · Pascal's Triangle · Easy · 60.6%

```python
def generate(numRows):
    res = [[1]]
    for i in range(1, numRows):
        prev = res[-1]
        res.append([1] + [prev[j] + prev[j+1] for j in range(len(prev)-1)] + [1])
    return res[:numRows]
```

**`res[:numRows]` handles `numRows` ≥ 1** without a special case for the seeded first row.

---

# What is out of scope for L4

Don't spend the remaining time here. If one of these appears, say the recurrence and the complexity — the interviewer will usually accept that.

| Topic | Why it's out of scope |
|---|---|
| Bitmask DP over subsets (TSP-style) | rare below senior |
| Digit DP | essentially never asked at L4 |
| Convex hull trick / divide-and-conquer optimisation | competitive-programming only |
| Matrix-exponentiation Fibonacci | a party trick |
| Tree DP beyond LC 124 | LC 124 is in `05-trees-complete.md` and is enough |
| Interval DP beyond 5 / 516 / 647 | Burst Balloons (312) is the boundary; know it exists |

---

# The trap table

| # | Trap | Symptom | Fix |
|---|---|---|---|
| 1 | Kadane seeded with 0 | **9% of random arrays wrong**; all-negative → 0 | seed from `nums[0]` |
| 2 | 152 tracking only the max | `[-2,3,-4]` → 3, want 24 | track `cur_min` too |
| 3 | 152 computing max then min from the new max | subtle wrong answers | build the candidate tuple first |
| 4 | 918 without the all-negative guard | returns 0 (the empty subarray) | `if best_max < 0: return best_max` |
| 5 | 322 solved greedily | `[1,3,4]`, 6 → 3 coins, want 2 | it's DP |
| 6 | 518 loops swapped | 9 instead of 4 (permutations) | **coins outer** for combinations |
| 7 | 416 1-D loop iterated forwards | items reused; unbounded not 0-1 | iterate capacity backwards |
| 8 | 72 base row/column set to 0 | wrong distances everywhere | `dp[i][0]=i`, `dp[0][j]=j` |
| 9 | 1143 / 72 using `s[i]` not `s[i-1]` | off by one throughout | the table is 1-indexed |
| 10 | 5-DP iterating i,j instead of by length | reads uninitialised cells | outer loop over interval length |
| 11 | 300 assuming `tails` is the LIS | **28% of arrays**: not a valid subsequence | only the length is correct |
| 12 | 300 `bisect_right` for strictly increasing | duplicates counted | `bisect_left` |
| 13 | 45 looping to the last index | one jump too many | `range(len(nums)-1)` |
| 14 | 135 with one pass only | `[1,0,2]` → 4, want 5 | two passes, and `max()` in the second |
| 15 | 134 without the global feasibility check | returns a bogus start | `sum(gas) < sum(cost)` first |
| 16 | 179 sorting strings lexicographically | `[3,30]` → "303" not "330" | compare `a+b` vs `b+a` |
| 17 | 179 without the `"0"` guard | `[0,0]` → "00" | check `strs[0] == "0"` |
| 18 | 91 not handling `'0'` | wrong counts, or crashes | `'0'` only survives inside 10/20 |
| 19 | 63 treating an obstacle as "skip" | paths leak through walls | set `dp[j] = 0` |
| 20 | 10 looking back at `p[j-1]` for `*` | wrong binding | look ahead at `p[j+1]` |

---

# Complexity summary

| Problem | Brute | Optimal | Space | Shape |
|---|---|---|---|---|
| 70 / 746 Climbing Stairs | O(2ⁿ) | O(n) | O(1) | linear |
| 53 Maximum Subarray | O(n²) | O(n) | O(1) | Kadane |
| 918 Circular Subarray | O(n²) | O(n) | O(1) | Kadane ×2 |
| 152 Maximum Product | O(n²) | O(n) | O(1) | linear, 2 states |
| 121 / 122 Stock | O(n²) | O(n) | O(1) | linear / greedy |
| 198 House Robber | O(2ⁿ) | O(n) | O(1) | linear |
| 213 House Robber II | O(2ⁿ) | O(n) | O(1) | linear ×2 |
| 91 Decode Ways | O(2ⁿ) | O(n) | O(1) | linear |
| 322 Coin Change | O(cᵃ) | O(a·c) | O(a) | unbounded knapsack |
| 518 Coin Change II | O(cᵃ) | O(a·c) | O(a) | unbounded, coins outer |
| 416 Partition Equal Subset | O(2ⁿ) | O(n·sum) | O(sum) | 0-1 knapsack |
| 139 Word Break | O(2ⁿ) | O(n²·L) | O(n) | linear + set |
| 494 Target Sum | O(2ⁿ) | O(n·sum) | O(n·sum) | knapsack |
| 62 Unique Paths | O(2^(m+n)) | O(m·n), **O(1)** formula | O(n) | grid |
| 63 With Obstacles | O(2^(m+n)) | O(m·n) | O(n) | grid |
| 64 Minimum Path Sum | O(2^(m+n)) | O(m·n) | O(n) | grid |
| 1143 LCS | O(2^m) | O(m·n) | O(min(m,n)) | two-string |
| 72 Edit Distance | O(3^m) | O(m·n) | O(n) | two-string |
| 10 Regex Matching | exponential | O(m·n) | O(m·n) | two-string |
| 5 Longest Palindromic Substring | O(n³) | O(n²) | O(n²) DP / **O(1)** expand | interval |
| 300 LIS | O(2ⁿ) | **O(n log n)** | O(n) | patience |
| 55 Jump Game | O(2ⁿ) | O(n) | O(1) | greedy |
| 45 Jump Game II | O(n²) | O(n) | O(1) | greedy / BFS levels |
| 134 Gas Station | O(n²) | O(n) | O(1) | greedy |
| 135 Candy | O(n²) | O(n) | O(n) | greedy, 2 passes |
| 179 Largest Number | O(n!) | O(n log n · L) | O(n) | greedy comparator |

---

# Five sentences to have ready

1. **"Coin Change isn't greedy — with coins `[1,3,4]` and amount 6, greedy gives 3 coins and the optimum is 2."**
2. **"For combinations the coin loop goes outside; for permutations the amount loop goes outside. Swapping them turns 4 into 9 on `amount=5, coins=[1,2,5]`."**
3. **"Kadane's state is 'the best subarray ending exactly here', and it must be seeded from `nums[0]`, not from 0, or every all-negative input returns 0."**
4. **"In Edit Distance the three neighbours are delete, insert and replace, and the base row and column are `i` and `j`, not zeros."**
5. **"Before choosing greedy I try to state the exchange argument. If I can't, I write the DP."**

---

# A note on method

Every code block was executed. 103 checks: LeetCode's own examples plus randomized differential testing — 4,000 random arrays for Kadane against an O(n²) reference, 3,000 each for 918 (against a full circular brute force), 152, 121, 55, 45, 134, 198 (against a `2ⁿ` bitmask enumeration), 416 and 135 (against a repeat-until-fixpoint reference), 2,000 for regex matching against the un-memoized recursion, 1,500 each for Edit Distance and **Largest Number against `max()` over all permutations**, and every `uniquePaths(m,n)` for m,n in 1..8 against the binomial closed form.

Two claims execution corrected:
- I wrote that the `tails` array in the patience-sorting LIS "is not an LIS", and gave `[10,9,2,5,3,7,101,18]` as the example. **That example doesn't demonstrate it** — `[2,3,7,18]` genuinely *is* a valid increasing subsequence there. The real counterexample is `[1,3,5,2]`, whose `tails` ends as `[1,2,5]` while 5 precedes 2 in the input. Across 4,000 random arrays `tails` fails to be a valid subsequence 28% of the time — but the specific example I reached for first was one of the 72%.
- I expected zero-seeded Kadane to be wrong only on strictly all-negative inputs. It is wrong on 9% of random arrays over `[-8, 8]`, which is the all-negative rate for those lengths — so the intuition held, but only after measuring did I have a number to quote instead of a hand-wave.

The verification script is `v_dp.py`.
