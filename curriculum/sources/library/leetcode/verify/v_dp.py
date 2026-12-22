"""VERIFY: greedy / DP doc."""
import random, itertools
from functools import lru_cache
OK=[]
def chk(n,g,w):
    ok=g==w; OK.append((n,ok))
    if not ok: print(f"  FAIL {n}: got {g!r} want {w!r}")

# ---------- 509 Fibonacci / 70 Climbing Stairs ----------
def climbStairs(n):
    a, b = 1, 1                     # ways to reach step 0 and step 1
    for _ in range(n - 1): a, b = b, a + b
    return b
chk("70.a", climbStairs(2), 2)
chk("70.b", climbStairs(3), 3)
chk("70.c", climbStairs(1), 1)
chk("70.d", climbStairs(45), 1836311903)

# ---------- 53 Maximum Subarray (Kadane) ----------
def maxSubArray(nums):
    best = cur = nums[0]
    for x in nums[1:]:
        cur = max(x, cur + x)       # extend, or restart HERE
        best = max(best, cur)
    return best
chk("53.a", maxSubArray([-2,1,-3,4,-1,2,1,-5,4]), 6)
chk("53.b", maxSubArray([1]), 1)
chk("53.c", maxSubArray([5,4,-1,7,8]), 23)
chk("53.d", maxSubArray([-3,-1,-2]), -1)
bad=0
for _ in range(4000):
    a=[random.randint(-8,8) for _ in range(random.randint(1,10))]
    want=max(sum(a[i:j]) for i in range(len(a)) for j in range(i+1,len(a)+1))
    if maxSubArray(a)!=want: bad+=1
chk("53.random-vs-bruteforce", bad, 0)
# the trap: initialising to 0
def kadane_zero(nums):
    best=cur=0
    for x in nums:
        cur=max(0,cur+x); best=max(best,cur)
    return best
print(f"  [measured] Kadane seeded with 0 on all-negative [-3,-1,-2] -> {kadane_zero([-3,-1,-2])} (want -1)")
w=0
for _ in range(4000):
    a=[random.randint(-8,8) for _ in range(random.randint(1,10))]
    want=max(sum(a[i:j]) for i in range(len(a)) for j in range(i+1,len(a)+1))
    if kadane_zero(a)!=want: w+=1
print(f"  [measured] zero-seeded Kadane wrong on {w}/4000 random arrays")

# ---------- 918 Maximum Sum Circular Subarray ----------
def maxSubarraySumCircular(nums):
    total = sum(nums)
    cur_max = best_max = nums[0]
    cur_min = best_min = nums[0]
    for x in nums[1:]:
        cur_max = max(x, cur_max + x); best_max = max(best_max, cur_max)
        cur_min = min(x, cur_min + x); best_min = min(best_min, cur_min)
    if best_max < 0: return best_max            # ALL negative: wrapping empties the array
    return max(best_max, total - best_min)
chk("918.a", maxSubarraySumCircular([1,-2,3,-2]), 3)
chk("918.b", maxSubarraySumCircular([5,-3,5]), 10)
chk("918.c", maxSubarraySumCircular([-3,-2,-3]), -2)
bad=0
for _ in range(3000):
    a=[random.randint(-6,6) for _ in range(random.randint(1,9))]
    n=len(a); best=None
    for i in range(n):
        for L in range(1,n+1):
            s=sum(a[(i+k)%n] for k in range(L))
            best = s if best is None else max(best,s)
    if maxSubarraySumCircular(a)!=best: bad+=1
chk("918.random-vs-bruteforce", bad, 0)

# ---------- 152 Maximum Product Subarray ----------
def maxProduct(nums):
    best = cur_max = cur_min = nums[0]
    for x in nums[1:]:
        cands = (x, cur_max * x, cur_min * x)   # a negative flips max and min
        cur_max = max(cands); cur_min = min(cands)
        best = max(best, cur_max)
    return best
chk("152.a", maxProduct([2,3,-2,4]), 6)
chk("152.b", maxProduct([-2,0,-1]), 0)
chk("152.c", maxProduct([-2,3,-4]), 24)
bad=0
for _ in range(3000):
    a=[random.randint(-4,4) for _ in range(random.randint(1,9))]
    want=max(eval("*".join(map(str,a[i:j])) ) for i in range(len(a)) for j in range(i+1,len(a)+1))
    if maxProduct(a)!=want: bad+=1
chk("152.random-vs-bruteforce", bad, 0)
# the trap: forgetting cur_min
def maxProduct_nomin(nums):
    best=cur=nums[0]
    for x in nums[1:]:
        cur=max(x,cur*x); best=max(best,cur)
    return best
print(f"  [measured] tracking only the max on [-2,3,-4] -> {maxProduct_nomin([-2,3,-4])} (want 24)")

# ---------- 121 / 122 Best Time to Buy and Sell Stock ----------
def maxProfit(prices):
    lo = float('inf'); best = 0
    for p in prices:
        lo = min(lo, p)                 # cheapest price so far
        best = max(best, p - lo)
    return best
chk("121.a", maxProfit([7,1,5,3,6,4]), 5)
chk("121.b", maxProfit([7,6,4,3,1]), 0)
bad=0
for _ in range(3000):
    a=[random.randint(0,15) for _ in range(random.randint(1,10))]
    want=max([a[j]-a[i] for i in range(len(a)) for j in range(i,len(a))]+[0])
    if maxProfit(a)!=want: bad+=1
chk("121.random-vs-bruteforce", bad, 0)

def maxProfitII(prices):
    return sum(max(0, prices[i+1] - prices[i]) for i in range(len(prices)-1))
chk("122.a", maxProfitII([7,1,5,3,6,4]), 7)
chk("122.b", maxProfitII([1,2,3,4,5]), 4)
chk("122.c", maxProfitII([7,6,4,3,1]), 0)

# ---------- 55 / 45 Jump Game ----------
def canJump(nums):
    reach = 0
    for i, x in enumerate(nums):
        if i > reach: return False      # a gap you cannot cross
        reach = max(reach, i + x)
    return True
chk("55.a", canJump([2,3,1,1,4]), True)
chk("55.b", canJump([3,2,1,0,4]), False)
chk("55.c", canJump([0]), True)
bad=0
for _ in range(3000):
    a=[random.randint(0,4) for _ in range(random.randint(1,9))]
    n=len(a); ok=[False]*n; ok[0]=True
    for i in range(n):
        if ok[i]:
            for s in range(1,a[i]+1):
                if i+s<n: ok[i+s]=True
    if canJump(a)!=ok[n-1]: bad+=1
chk("55.random-vs-bruteforce", bad, 0)

def jump(nums):
    jumps = 0; cur_end = 0; farthest = 0
    for i in range(len(nums) - 1):      # stop BEFORE the last index
        farthest = max(farthest, i + nums[i])
        if i == cur_end:                # exhausted this jump's range
            jumps += 1; cur_end = farthest
    return jumps
chk("45.a", jump([2,3,1,1,4]), 2)
chk("45.b", jump([2,3,0,1,4]), 2)
chk("45.c", jump([0]), 0)
bad=0
for _ in range(3000):
    a=[random.randint(1,4) for _ in range(random.randint(1,9))]
    n=len(a); INF=10**9; d=[INF]*n; d[0]=0
    for i in range(n):
        if d[i]<INF:
            for s in range(1,a[i]+1):
                if i+s<n: d[i+s]=min(d[i+s],d[i]+1)
    if jump(a)!=d[n-1]: bad+=1
chk("45.random-vs-bfs", bad, 0)

# ---------- 134 Gas Station ----------
def canCompleteCircuit(gas, cost):
    if sum(gas) < sum(cost): return -1          # feasibility, globally
    start = tank = 0
    for i in range(len(gas)):
        tank += gas[i] - cost[i]
        if tank < 0: start = i + 1; tank = 0    # nothing in [start..i] can be the start
    return start
chk("134.a", canCompleteCircuit([1,2,3,4,5],[3,4,5,1,2]), 3)
chk("134.b", canCompleteCircuit([2,3,4],[3,4,3]), -1)
bad=0
for _ in range(3000):
    n=random.randint(1,8)
    g=[random.randint(0,6) for _ in range(n)]; c=[random.randint(0,6) for _ in range(n)]
    want=-1
    for s in range(n):
        t=0; ok=True
        for k in range(n):
            i=(s+k)%n; t+=g[i]-c[i]
            if t<0: ok=False; break
        if ok: want=s; break
    if canCompleteCircuit(g,c)!=want: bad+=1
chk("134.random-vs-bruteforce", bad, 0)

# ---------- 198 / 213 House Robber ----------
def rob(nums):
    prev = cur = 0                      # best up to i-2, best up to i-1
    for x in nums:
        prev, cur = cur, max(cur, prev + x)
    return cur
chk("198.a", rob([1,2,3,1]), 4)
chk("198.b", rob([2,7,9,3,1]), 12)
chk("198.c", rob([]), 0)
bad=0
for _ in range(3000):
    a=[random.randint(0,9) for _ in range(random.randint(0,10))]
    want=0
    for mask in range(1<<len(a)):
        if mask & (mask<<1): continue          # adjacent bits
        want=max(want, sum(a[i] for i in range(len(a)) if mask>>i&1))
    if rob(a)!=want: bad+=1
chk("198.random-vs-bruteforce", bad, 0)

def robII(nums):
    if len(nums) == 1: return nums[0]
    return max(rob(nums[:-1]), rob(nums[1:]))   # drop the first, or drop the last
chk("213.a", robII([2,3,2]), 3)
chk("213.b", robII([1,2,3,1]), 4)
chk("213.c", robII([1,2,3]), 3)

# ---------- 322 / 518 Coin Change ----------
def coinChange(coins, amount):
    INF = float('inf')
    dp = [0] + [INF]*amount             # dp[a] = fewest coins for amount a
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a: dp[a] = min(dp[a], dp[a-c] + 1)
    return -1 if dp[amount] == INF else dp[amount]
chk("322.a", coinChange([1,2,5],11), 3)
chk("322.b", coinChange([2],3), -1)
chk("322.c", coinChange([1],0), 0)
bad=0
for _ in range(1500):
    c=sorted(set(random.randint(1,7) for _ in range(random.randint(1,3)))); amt=random.randint(0,25)
    INF=10**9; d=[0]+[INF]*amt
    for a in range(1,amt+1):
        for x in c:
            if x<=a: d[a]=min(d[a],d[a-x]+1)
    want=-1 if d[amt]>=INF else d[amt]
    if coinChange(c,amt)!=want: bad+=1
chk("322.random", bad, 0)
def coinChangeII(amount, coins):
    dp = [1] + [0]*amount               # dp[a] = number of COMBINATIONS
    for c in coins:                     # coins OUTSIDE: combinations, not permutations
        for a in range(c, amount + 1):
            dp[a] += dp[a-c]
    return dp[amount]
chk("518.a", coinChangeII(5,[1,2,5]), 4)
chk("518.b", coinChangeII(3,[2]), 0)
chk("518.c", coinChangeII(10,[10]), 1)
def coinChange_wrongorder(amount, coins):
    dp=[1]+[0]*amount
    for a in range(1,amount+1):
        for c in coins:
            if c<=a: dp[a]+=dp[a-c]
    return dp[amount]
print(f"  [measured] 518 with the loops swapped: amount=5 coins=[1,2,5] -> "
      f"{coinChange_wrongorder(5,[1,2,5])} (that counts PERMUTATIONS; want 4)")

# ---------- 139 Word Break (DP form) ----------
def wordBreak(s, wordDict):
    words = set(wordDict); n = len(s)
    dp = [False]*(n+1); dp[0] = True
    for i in range(1, n+1):
        for j in range(i):
            if dp[j] and s[j:i] in words: dp[i] = True; break
    return dp[n]
chk("139.a", wordBreak("leetcode",["leet","code"]), True)
chk("139.b", wordBreak("applepenapple",["apple","pen"]), True)
chk("139.c", wordBreak("catsandog",["cats","dog","sand","and","cat"]), False)

# ---------- 300 Longest Increasing Subsequence ----------
def lengthOfLIS_dp(nums):
    n = len(nums); dp = [1]*n
    for i in range(n):
        for j in range(i):
            if nums[j] < nums[i]: dp[i] = max(dp[i], dp[j] + 1)
    return max(dp) if dp else 0
import bisect
def lengthOfLIS(nums):
    tails = []                       # tails[k] = smallest tail of an increasing subseq of length k+1
    for x in nums:
        i = bisect.bisect_left(tails, x)
        if i == len(tails): tails.append(x)
        else: tails[i] = x
    return len(tails)
chk("300.a", lengthOfLIS([10,9,2,5,3,7,101,18]), 4)
chk("300.b", lengthOfLIS([0,1,0,3,2,3]), 4)
chk("300.c", lengthOfLIS([7,7,7,7,7,7,7]), 1)
bad=0
for _ in range(3000):
    a=[random.randint(0,9) for _ in range(random.randint(0,11))]
    if lengthOfLIS(a)!=lengthOfLIS_dp(a): bad+=1
chk("300.patience-vs-dp", bad, 0)
def lis_tails(nums):
    tails=[]
    for x in nums:
        i=bisect.bisect_left(tails,x)
        if i==len(tails): tails.append(x)
        else: tails[i]=x
    return tails
print(f"  [measured] `tails` has the right LENGTH but is not itself a valid subsequence: "
      f"[1,3,5,2] -> tails {lis_tails([1,3,5,2])}; 5 occurs before 2 in the input, "
      f"so [1,2,5] is not an increasing subsequence. The true LIS is [1,3,5].")

# ---------- 1143 Longest Common Subsequence ----------
def longestCommonSubsequence(text1, text2):
    m, n = len(text1), len(text2)
    dp = [[0]*(n+1) for _ in range(m+1)]
    for i in range(1, m+1):
        for j in range(1, n+1):
            if text1[i-1] == text2[j-1]: dp[i][j] = dp[i-1][j-1] + 1
            else: dp[i][j] = max(dp[i-1][j], dp[i][j-1])
    return dp[m][n]
chk("1143.a", longestCommonSubsequence("abcde","ace"), 3)
chk("1143.b", longestCommonSubsequence("abc","abc"), 3)
chk("1143.c", longestCommonSubsequence("abc","def"), 0)
def bf1143(a,b):
    best=0
    for r in range(len(a)+1):
        for sub in itertools.combinations(a,r):
            it=iter(b)
            if all(c in it for c in sub): best=max(best,r)
    return best
bad=0
for _ in range(500):
    a="".join(random.choice("abc") for _ in range(random.randint(0,7)))
    b="".join(random.choice("abc") for _ in range(random.randint(0,7)))
    if longestCommonSubsequence(a,b)!=bf1143(a,b): bad+=1
chk("1143.random-vs-bruteforce", bad, 0)

# ---------- 72 Edit Distance ----------
def minDistance(word1, word2):
    m, n = len(word1), len(word2)
    dp = [[0]*(n+1) for _ in range(m+1)]
    for i in range(m+1): dp[i][0] = i          # delete everything
    for j in range(n+1): dp[0][j] = j          # insert everything
    for i in range(1, m+1):
        for j in range(1, n+1):
            if word1[i-1] == word2[j-1]: dp[i][j] = dp[i-1][j-1]
            else: dp[i][j] = 1 + min(dp[i-1][j],      # delete
                                     dp[i][j-1],      # insert
                                     dp[i-1][j-1])    # replace
    return dp[m][n]
chk("72.a", minDistance("horse","ros"), 3)
chk("72.b", minDistance("intention","execution"), 5)
chk("72.c", minDistance("","abc"), 3)
def bf72(a,b):
    @lru_cache(None)
    def go(i,j):
        if i==len(a): return len(b)-j
        if j==len(b): return len(a)-i
        if a[i]==b[j]: return go(i+1,j+1)
        return 1+min(go(i+1,j),go(i,j+1),go(i+1,j+1))
    r=go(0,0); go.cache_clear(); return r
bad=0
for _ in range(1500):
    a="".join(random.choice("ab") for _ in range(random.randint(0,7)))
    b="".join(random.choice("ab") for _ in range(random.randint(0,7)))
    if minDistance(a,b)!=bf72(a,b): bad+=1
chk("72.random-vs-memo", bad, 0)

# ---------- 62 / 63 Unique Paths ----------
def uniquePaths(m, n):
    dp = [1]*n
    for _ in range(m - 1):
        for j in range(1, n): dp[j] += dp[j-1]
    return dp[-1]
chk("62.a", uniquePaths(3,7), 28)
chk("62.b", uniquePaths(3,2), 3)
from math import comb
chk("62.combinatorial", all(uniquePaths(m,n)==comb(m+n-2,m-1)
                            for m in range(1,9) for n in range(1,9)), True)
def uniquePathsWithObstacles(grid):
    m, n = len(grid), len(grid[0])
    dp = [0]*n; dp[0] = 1 if grid[0][0] == 0 else 0
    for i in range(m):
        for j in range(n):
            if grid[i][j] == 1: dp[j] = 0                 # blocked: zero it
            elif j: dp[j] += dp[j-1]
    return dp[-1]
chk("63.a", uniquePathsWithObstacles([[0,0,0],[0,1,0],[0,0,0]]), 2)
chk("63.b", uniquePathsWithObstacles([[0,1],[0,0]]), 1)
chk("63.c", uniquePathsWithObstacles([[1]]), 0)

# ---------- 64 Minimum Path Sum ----------
def minPathSum(grid):
    m, n = len(grid), len(grid[0])
    dp = [float('inf')]*n; dp[0] = 0
    for i in range(m):
        dp[0] += grid[i][0]
        for j in range(1, n): dp[j] = min(dp[j], dp[j-1]) + grid[i][j]
    return dp[-1]
chk("64.a", minPathSum([[1,3,1],[1,5,1],[4,2,1]]), 7)
chk("64.b", minPathSum([[1,2,3],[4,5,6]]), 12)

# ---------- 416 Partition Equal Subset Sum ----------
def canPartition(nums):
    total = sum(nums)
    if total % 2: return False
    target = total // 2
    dp = 1                                 # bitset: bit k set == sum k is reachable
    for x in nums: dp |= dp << x
    return bool(dp >> target & 1)
chk("416.a", canPartition([1,5,11,5]), True)
chk("416.b", canPartition([1,2,3,5]), False)
def canPartition_set(nums):
    total=sum(nums)
    if total%2: return False
    target=total//2
    reach={0}
    for x in nums:
        reach |= {r+x for r in reach if r+x<=target}
    return target in reach
bad=0
for _ in range(3000):
    a=[random.randint(1,9) for _ in range(random.randint(1,9))]
    want=any(sum(s)*2==sum(a) for r in range(len(a)+1) for s in itertools.combinations(a,r))
    if canPartition(a)!=want or canPartition_set(a)!=want: bad+=1
chk("416.random-both", bad, 0)

# ---------- 5 Longest Palindromic Substring, the DP table ----------
def longestPalindrome_dp(s):
    n = len(s)
    if n == 0: return ""
    dp = [[False]*n for _ in range(n)]
    start = 0; length = 1
    for i in range(n): dp[i][i] = True
    for L in range(2, n+1):                        # by LENGTH, so dp[i+1][j-1] is ready
        for i in range(n - L + 1):
            j = i + L - 1
            if s[i] != s[j]: continue
            if L == 2 or dp[i+1][j-1]:
                dp[i][j] = True
                if L > length: start, length = i, L
    return s[start:start+length]
def bf5(s):
    best=""
    for i in range(len(s)):
        for j in range(i,len(s)):
            t=s[i:j+1]
            if t==t[::-1] and len(t)>len(best): best=t
    return best
chk("5dp.a", longestPalindrome_dp("babad") in ("bab","aba"), True)
chk("5dp.b", longestPalindrome_dp("cbbd"), "bb")
chk("5dp.c", longestPalindrome_dp(""), "")
bad=0
for _ in range(2000):
    s="".join(random.choice("ab") for _ in range(random.randint(0,10)))
    if len(longestPalindrome_dp(s))!=len(bf5(s)): bad+=1
chk("5dp.random-vs-bruteforce", bad, 0)

# ---------- 91 Decode Ways ----------
def numDecodings(s):
    if not s or s[0] == '0': return 0
    prev, cur = 1, 1                        # ways(i-2), ways(i-1)
    for i in range(1, len(s)):
        nxt = 0
        if s[i] != '0': nxt += cur                       # single digit
        if 10 <= int(s[i-1:i+1]) <= 26: nxt += prev      # two digits
        if nxt == 0: return 0                            # dead end
        prev, cur = cur, nxt
    return cur
chk("91.a", numDecodings("12"), 2)
chk("91.b", numDecodings("226"), 3)
chk("91.c", numDecodings("06"), 0)
chk("91.d", numDecodings("100"), 0)
chk("91.e", numDecodings("2101"), 1)
def bf91(s):
    @lru_cache(None)
    def go(i):
        if i==len(s): return 1
        if s[i]=='0': return 0
        t=go(i+1)
        if i+1<len(s) and 10<=int(s[i:i+2])<=26: t+=go(i+2)
        return t
    r=go(0); go.cache_clear(); return r
bad=0
for _ in range(3000):
    s="".join(random.choice("0123") for _ in range(random.randint(1,8)))
    if numDecodings(s)!=bf91(s): bad+=1
chk("91.random-vs-memo", bad, 0)

# ---------- 10 Regular Expression Matching ----------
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
chk("10.a", isMatch("aa","a"), False)
chk("10.b", isMatch("aa","a*"), True)
chk("10.c", isMatch("ab",".*"), True)
chk("10.d", isMatch("aab","c*a*b"), True)
chk("10.e", isMatch("mississippi","mis*is*p*."), False)
def bf10(s,p):
    if not p: return not s
    first = bool(s) and p[0] in (s[0],'.')
    if len(p)>=2 and p[1]=='*':
        return bf10(s,p[2:]) or (first and bf10(s[1:],p))
    return first and bf10(s[1:],p[1:])
bad=0
for _ in range(2000):
    s="".join(random.choice("ab") for _ in range(random.randint(0,5)))
    p="".join(random.choice("ab.*") for _ in range(random.randint(0,5)))
    if p.startswith("*") or "**" in p: continue
    if isMatch(s,p)!=bf10(s,p): bad+=1
chk("10.random-vs-recursion", bad, 0)

# ---------- 135 Candy ----------
def candy(ratings):
    n = len(ratings)
    c = [1]*n
    for i in range(1, n):                        # left to right
        if ratings[i] > ratings[i-1]: c[i] = c[i-1] + 1
    for i in range(n-2, -1, -1):                 # right to left
        if ratings[i] > ratings[i+1]: c[i] = max(c[i], c[i+1] + 1)
    return sum(c)
chk("135.a", candy([1,0,2]), 5)
chk("135.b", candy([1,2,2]), 4)
chk("135.c", candy([1,3,2,2,1]), 7)
def bf135(r):
    n=len(r); c=[1]*n; changed=True
    while changed:
        changed=False
        for i in range(n):
            if i and r[i]>r[i-1] and c[i]<=c[i-1]: c[i]=c[i-1]+1; changed=True
            if i+1<n and r[i]>r[i+1] and c[i]<=c[i+1]: c[i]=c[i+1]+1; changed=True
    return sum(c)
bad=0
for _ in range(3000):
    r=[random.randint(0,4) for _ in range(random.randint(1,10))]
    if candy(r)!=bf135(r): bad+=1
chk("135.random-vs-fixpoint", bad, 0)
def candy_oneway(r):
    n=len(r); c=[1]*n
    for i in range(1,n):
        if r[i]>r[i-1]: c[i]=c[i-1]+1
    return sum(c)
print(f"  [measured] Candy with only the left-to-right pass on [1,0,2] -> {candy_oneway([1,0,2])} (want 5)")

# ---------- 179 Largest Number ----------
import functools
def largestNumber(nums):
    strs = list(map(str, nums))
    strs.sort(key=functools.cmp_to_key(lambda a, b: (a+b < b+a) - (a+b > b+a)))
    return "0" if strs[0] == "0" else "".join(strs)
chk("179.a", largestNumber([10,2]), "210")
chk("179.b", largestNumber([3,30,34,5,9]), "9534330")
chk("179.c", largestNumber([0,0]), "0")
chk("179.d", largestNumber([1]), "1")
bad=0
for _ in range(1500):
    a=[random.randint(0,50) for _ in range(random.randint(1,6))]
    want=max("".join(map(str,p)) for p in itertools.permutations(a))
    want = "0" if set(want)=={"0"} else want
    if largestNumber(a[:])!=want: bad+=1
chk("179.random-vs-permutations", bad, 0)

# ---------- 118 Pascal's Triangle ----------
def generate(numRows):
    res = [[1]]
    for i in range(1, numRows):
        prev = res[-1]
        res.append([1] + [prev[j] + prev[j+1] for j in range(len(prev)-1)] + [1])
    return res[:numRows]
chk("118.a", generate(5), [[1],[1,1],[1,2,1],[1,3,3,1],[1,4,6,4,1]])
chk("118.b", generate(1), [[1]])

# ---------- 746 Min Cost Climbing Stairs ----------
def minCostClimbingStairs(cost):
    a = b = 0                        # cost to STAND on step i-2 and i-1
    for c in cost: a, b = b, min(a, b) + c
    return min(a, b)
chk("746.a", minCostClimbingStairs([10,15,20]), 15)
chk("746.b", minCostClimbingStairs([1,100,1,1,1,100,1,1,100,1]), 6)

print(f"\n  greedy/DP: {sum(g for _,g in OK)}/{len(OK)} checks pass")
assert all(g for _,g in OK), "FAILURES ABOVE"
