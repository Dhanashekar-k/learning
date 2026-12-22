"""VERIFY: hashing / prefix-sum doc."""
import random, itertools
from collections import Counter, defaultdict
OK=[]
def chk(name, got, want):
    good = got == want; OK.append((name,good))
    if not good: print(f"  FAIL {name}: got {got!r} want {want!r}")

# ---------- 1 Two Sum ----------
def twoSum(nums, target):
    seen = {}
    for i, x in enumerate(nums):
        if target - x in seen: return [seen[target - x], i]
        seen[x] = i
    return []
chk("1.a", twoSum([2,7,11,15],9), [0,1])
chk("1.b", twoSum([3,2,4],6), [1,2])
chk("1.c", twoSum([3,3],6), [0,1])
def twoSum_bug(nums, target):     # writes BEFORE checking
    seen = {}
    for i,x in enumerate(nums):
        seen[x] = i
        if target - x in seen: return [seen[target-x], i]
    return []
print(f"  [measured] write-before-check on [3,2,4],6 -> {twoSum_bug([3,2,4],6)}  (should be [1,2])")

# ---------- 49 Group Anagrams ----------
def groupAnagrams(strs):
    g = defaultdict(list)
    for s in strs:
        key = [0]*26
        for c in s: key[ord(c)-97] += 1
        g[tuple(key)].append(s)
    return list(g.values())
chk("49.a", sorted(map(sorted, groupAnagrams(["eat","tea","tan","ate","nat","bat"]))),
             sorted(map(sorted, [["bat"],["nat","tan"],["ate","eat","tea"]])))
chk("49.b", groupAnagrams([""]), [[""]])
chk("49.c", groupAnagrams(["a"]), [["a"]])

# ---------- 242 Valid Anagram ----------
def isAnagram(s, t): return len(s)==len(t) and Counter(s)==Counter(t)
chk("242.a", isAnagram("anagram","nagaram"), True)
chk("242.b", isAnagram("rat","car"), False)

# ---------- 217 Contains Duplicate ----------
def containsDuplicate(nums): return len(set(nums)) < len(nums)
chk("217.a", containsDuplicate([1,2,3,1]), True)
chk("217.b", containsDuplicate([1,2,3,4]), False)

# ---------- 387 First Unique Character ----------
def firstUniqChar(s):
    c = Counter(s)
    for i, ch in enumerate(s):
        if c[ch] == 1: return i
    return -1
chk("387.a", firstUniqChar("leetcode"), 0)
chk("387.b", firstUniqChar("loveleetcode"), 2)
chk("387.c", firstUniqChar("aabb"), -1)

# ---------- 268 Missing Number ----------
def missingNumber(nums):
    n = len(nums)
    return n*(n+1)//2 - sum(nums)
chk("268.a", missingNumber([3,0,1]), 2)
chk("268.b", missingNumber([0,1]), 2)
chk("268.c", missingNumber([9,6,4,2,3,5,7,0,1]), 8)
def missingNumber_xor(nums):
    x = len(nums)
    for i, v in enumerate(nums): x ^= i ^ v
    return x
bad=0
for _ in range(2000):
    n=random.randint(1,9); miss=random.randint(0,n)
    a=[v for v in range(n+1) if v!=miss]; random.shuffle(a)
    if missingNumber(a)!=miss or missingNumber_xor(a)!=miss: bad+=1
chk("268.random-both", bad, 0)

# ---------- 169 Majority Element (Boyer-Moore) ----------
def majorityElement(nums):
    cand = None; count = 0
    for x in nums:
        if count == 0: cand = x
        count += 1 if x == cand else -1
    return cand
chk("169.a", majorityElement([3,2,3]), 3)
chk("169.b", majorityElement([2,2,1,1,1,2,2]), 2)
bad=0
for _ in range(3000):
    n=random.randint(1,9); maj=random.randint(0,3)
    need=n//2+1
    a=[maj]*need + [random.choice([x for x in range(4) if x!=maj]) for _ in range(n-need)]
    random.shuffle(a)
    if majorityElement(a)!=maj: bad+=1
chk("169.random", bad, 0)
# what it does WITHOUT the guarantee
print(f"  [measured] no-majority input [1,2,3] -> Boyer-Moore returns {majorityElement([1,2,3])} (garbage; needs a 2nd pass to verify)")

# ---------- 128 Longest Consecutive Sequence ----------
def longestConsecutive(nums):
    s = set(nums); best = 0
    for x in s:
        if x - 1 in s: continue          # only start from a run's head
        y = x
        while y + 1 in s: y += 1
        best = max(best, y - x + 1)
    return best
chk("128.a", longestConsecutive([100,4,200,1,3,2]), 4)
chk("128.b", longestConsecutive([0,3,7,2,5,8,4,6,0,1]), 9)
chk("128.c", longestConsecutive([]), 0)
chk("128.d", longestConsecutive([1,1,1]), 1)
bad=0
def bf128(a):
    s=sorted(set(a)); best=0; run=0
    for i,x in enumerate(s):
        run = run+1 if i and x==s[i-1]+1 else 1
        best=max(best,run)
    return best
for _ in range(3000):
    a=[random.randint(0,12) for _ in range(random.randint(0,10))]
    if longestConsecutive(a)!=bf128(a): bad+=1
chk("128.random-vs-bruteforce", bad, 0)
# the trap: no `if x-1 in s: continue` guard
import time
def longestConsecutive_noguard(nums):
    s=set(nums); best=0
    for x in s:
        y=x
        while y+1 in s: y+=1
        best=max(best,y-x+1)
    return best
for N in (2000, 4000, 8000):
    big = list(range(N))
    t=time.perf_counter(); longestConsecutive(big); t1=time.perf_counter()-t
    t=time.perf_counter(); longestConsecutive_noguard(big); t2=time.perf_counter()-t
    print(f"  [measured] n={N:>5} one long run: guarded {t1*1000:7.2f}ms, unguarded {t2*1000:8.2f}ms  ({t2/t1:6.1f}x)")

# ---------- 238 Product of Array Except Self ----------
def productExceptSelf(nums):
    n = len(nums); out = [1]*n
    pre = 1
    for i in range(n):
        out[i] = pre; pre *= nums[i]
    suf = 1
    for i in range(n-1, -1, -1):
        out[i] *= suf; suf *= nums[i]
    return out
chk("238.a", productExceptSelf([1,2,3,4]), [24,12,8,6])
chk("238.b", productExceptSelf([-1,1,0,-3,3]), [0,0,9,0,0])
bad=0
for _ in range(2000):
    a=[random.randint(-3,3) for _ in range(random.randint(2,7))]
    want=[]
    for i in range(len(a)):
        p=1
        for j,v in enumerate(a):
            if j!=i: p*=v
        want.append(p)
    if productExceptSelf(a)!=want: bad+=1
chk("238.random-vs-bruteforce", bad, 0)

# ---------- 560 Subarray Sum Equals K ----------
def subarraySum_bf(nums,k):
    n=len(nums); c=0
    for i in range(n):
        s=0
        for j in range(i,n):
            s+=nums[j]
            if s==k: c+=1
    return c
def subarraySum(nums, k):
    seen = defaultdict(int); seen[0] = 1
    s = 0; count = 0
    for x in nums:
        s += x
        count += seen[s - k]     # how many earlier prefixes make this window equal k
        seen[s] += 1
    return count
chk("560.a", subarraySum([1,1,1],2), 2)
chk("560.b", subarraySum([1,2,3],3), 2)
chk("560.c", subarraySum([1,-1,0],0), 3)
bad=0
for _ in range(3000):
    a=[random.randint(-3,3) for _ in range(random.randint(0,9))]; k=random.randint(-3,3)
    if subarraySum(a,k)!=subarraySum_bf(a,k): bad+=1
chk("560.random-vs-bruteforce", bad, 0)
# the trap: seen[0]=1 missing
def subarraySum_no0(nums,k):
    seen=defaultdict(int); s=0; c=0
    for x in nums:
        s+=x; c+=seen[s-k]; seen[s]+=1
    return c
w=0
for _ in range(3000):
    a=[random.randint(-3,3) for _ in range(random.randint(0,9))]; k=random.randint(-3,3)
    if subarraySum_no0(a,k)!=subarraySum_bf(a,k): w+=1
print(f"  [measured] missing seen[0]=1 wrong on {w}/3000 random inputs; [1,1,1],k=2 -> {subarraySum_no0([1,1,1],2)} (want 2)")

# ---------- 523 Continuous Subarray Sum ----------
def checkSubarraySum(nums, k):
    first = {0: -1}
    s = 0
    for i, x in enumerate(nums):
        s = (s + x) % k
        if s in first:
            if i - first[s] >= 2: return True
        else:
            first[s] = i          # keep the EARLIEST index only
    return False
chk("523.a", checkSubarraySum([23,2,4,6,7],6), True)
chk("523.b", checkSubarraySum([23,2,6,4,7],6), True)
chk("523.c", checkSubarraySum([23,2,6,4,7],13), False)
chk("523.d", checkSubarraySum([0,0],1), True)
chk("523.e", checkSubarraySum([1,0],2), False)
def bf523(a,k):
    for i in range(len(a)):
        for j in range(i+2,len(a)+1):
            if sum(a[i:j])%k==0: return True
    return False
bad=0
for _ in range(3000):
    a=[random.randint(0,6) for _ in range(random.randint(0,8))]; k=random.randint(1,6)
    if checkSubarraySum(a,k)!=bf523(a,k): bad+=1
chk("523.random-vs-bruteforce", bad, 0)

# ---------- 974 Subarray Sums Divisible by K ----------
def subarraysDivByK(nums, k):
    seen = defaultdict(int); seen[0] = 1
    s = 0; c = 0
    for x in nums:
        s = (s + x) % k          # Python's % is already non-negative for k>0
        c += seen[s]; seen[s] += 1
    return c
chk("974.a", subarraysDivByK([4,5,0,-2,-3,1],5), 7)
chk("974.b", subarraysDivByK([5],9), 0)
bad=0
for _ in range(2000):
    a=[random.randint(-6,6) for _ in range(random.randint(0,8))]; k=random.randint(2,6)
    want=sum(1 for i in range(len(a)) for j in range(i+1,len(a)+1) if sum(a[i:j])%k==0)
    if subarraysDivByK(a,k)!=want: bad+=1
chk("974.random-vs-bruteforce", bad, 0)
print(f"  [measured] Python (-3) % 5 = {(-3)%5}  -- C/Java give -3, which is why other languages need ((s%k)+k)%k")

# ---------- 303 / 304 Range Sum ----------
class NumArray:
    def __init__(self, nums):
        self.pre = [0]*(len(nums)+1)
        for i, x in enumerate(nums): self.pre[i+1] = self.pre[i] + x
    def sumRange(self, l, r): return self.pre[r+1] - self.pre[l]
na = NumArray([-2,0,3,-5,2,-1])
chk("303.a", (na.sumRange(0,2), na.sumRange(2,5), na.sumRange(0,5)), (1,-1,-3))

class NumMatrix:
    def __init__(self, m):
        R, C = len(m), len(m[0])
        self.p = [[0]*(C+1) for _ in range(R+1)]
        for i in range(R):
            for j in range(C):
                self.p[i+1][j+1] = m[i][j] + self.p[i][j+1] + self.p[i+1][j] - self.p[i][j]
    def sumRegion(self, r1, c1, r2, c2):
        p = self.p
        return p[r2+1][c2+1] - p[r1][c2+1] - p[r2+1][c1] + p[r1][c1]
mtx = NumMatrix([[3,0,1,4,2],[5,6,3,2,1],[1,2,0,1,5],[4,1,0,1,7],[1,0,3,0,5]])
chk("304.a", (mtx.sumRegion(2,1,4,3), mtx.sumRegion(1,1,2,2), mtx.sumRegion(1,2,2,4)), (8,11,12))

# ---------- 36 Valid Sudoku ----------
def isValidSudoku(board):
    rows = [set() for _ in range(9)]
    cols = [set() for _ in range(9)]
    box  = [set() for _ in range(9)]
    for r in range(9):
        for c in range(9):
            v = board[r][c]
            if v == '.': continue
            b = (r // 3) * 3 + c // 3
            if v in rows[r] or v in cols[c] or v in box[b]: return False
            rows[r].add(v); cols[c].add(v); box[b].add(v)
    return True
B1=[["5","3",".",".","7",".",".",".","."],["6",".",".","1","9","5",".",".","."],
    [".","9","8",".",".",".",".","6","."],["8",".",".",".","6",".",".",".","3"],
    ["4",".",".","8",".","3",".",".","1"],["7",".",".",".","2",".",".",".","6"],
    [".","6",".",".",".",".","2","8","."],[".",".",".","4","1","9",".",".","5"],
    [".",".",".",".","8",".",".","7","9"]]
B2=[r[:] for r in B1]; B2[0][0]="8"
chk("36.a", isValidSudoku(B1), True)
chk("36.b", isValidSudoku(B2), False)
chk("36.box-index", [(r//3)*3+c//3 for r,c in [(0,0),(0,8),(4,4),(8,8),(3,1)]], [0,2,4,8,3])

# ---------- 73 Set Matrix Zeroes (O(1) space) ----------
def setZeroes(matrix):
    R, C = len(matrix), len(matrix[0])
    first_col = any(matrix[r][0] == 0 for r in range(R))
    for r in range(R):
        for c in range(1, C):
            if matrix[r][c] == 0:
                matrix[r][0] = 0; matrix[0][c] = 0
    for r in range(R-1, -1, -1):                 # bottom-up: row 0 is still a marker
        for c in range(C-1, 0, -1):
            if matrix[r][0] == 0 or matrix[0][c] == 0:
                matrix[r][c] = 0
        if first_col: matrix[r][0] = 0
m=[[1,1,1],[1,0,1],[1,1,1]]; setZeroes(m); chk("73.a", m, [[1,0,1],[0,0,0],[1,0,1]])
m=[[0,1,2,0],[3,4,5,2],[1,3,1,5]]; setZeroes(m); chk("73.b", m, [[0,0,0,0],[0,4,5,0],[0,3,1,0]])
def bf73(m):
    R,C=len(m),len(m[0])
    zr={r for r in range(R) for c in range(C) if m[r][c]==0}
    zc={c for r in range(R) for c in range(C) if m[r][c]==0}
    return [[0 if r in zr or c in zc else m[r][c] for c in range(C)] for r in range(R)]
bad=0
for _ in range(2000):
    R,C=random.randint(1,4),random.randint(1,4)
    m=[[random.choice([0,1,2]) for _ in range(C)] for _ in range(R)]
    want=bf73(m); got=[r[:] for r in m]; setZeroes(got)
    if got!=want: bad+=1
chk("73.random-vs-bruteforce", bad, 0)

# ---------- 41 First Missing Positive (index as hash) ----------
def firstMissingPositive(nums):
    n = len(nums)
    for i in range(n):
        while 1 <= nums[i] <= n and nums[nums[i] - 1] != nums[i]:
            j = nums[i] - 1
            nums[i], nums[j] = nums[j], nums[i]
    for i in range(n):
        if nums[i] != i + 1: return i + 1
    return n + 1
chk("41.a", firstMissingPositive([1,2,0]), 3)
chk("41.b", firstMissingPositive([3,4,-1,1]), 2)
chk("41.c", firstMissingPositive([7,8,9,11,12]), 1)
chk("41.d", firstMissingPositive([1]), 2)
bad=0
for _ in range(3000):
    a=[random.randint(-3,7) for _ in range(random.randint(1,8))]
    s=set(a); want=1
    while want in s: want+=1
    if firstMissingPositive(a[:])!=want: bad+=1
chk("41.random-vs-bruteforce", bad, 0)
# why the swap condition is `nums[nums[i]-1] != nums[i]` and not `!= i+1`
def fmp_bug(nums):
    n=len(nums)
    for i in range(n):
        while 1<=nums[i]<=n and nums[i]!=i+1:
            j=nums[i]-1; nums[i],nums[j]=nums[j],nums[i]
    for i in range(n):
        if nums[i]!=i+1: return i+1
    return n+1
import signal
def _to(*a): raise TimeoutError
signal.signal(signal.SIGALRM,_to); signal.alarm(2)
try:
    fmp_bug([1,1]); print("  [measured] fmp_bug([1,1]) terminated -- unexpected")
except TimeoutError:
    print("  [measured] `nums[i] != i+1` swap condition INFINITE-LOOPS on [1,1] (duplicates)")
finally:
    signal.alarm(0)

# ---------- 13 Roman to Integer ----------
def romanToInt(s):
    V = {'I':1,'V':5,'X':10,'L':50,'C':100,'D':500,'M':1000}
    tot = 0
    for i, c in enumerate(s):
        if i + 1 < len(s) and V[c] < V[s[i+1]]: tot -= V[c]
        else: tot += V[c]
    return tot
chk("13.a", romanToInt("III"), 3)
chk("13.b", romanToInt("LVIII"), 58)
chk("13.c", romanToInt("MCMXCIV"), 1994)

# ---------- 12 Integer to Roman ----------
def intToRoman(num):
    P = [(1000,"M"),(900,"CM"),(500,"D"),(400,"CD"),(100,"C"),(90,"XC"),
         (50,"L"),(40,"XL"),(10,"X"),(9,"IX"),(5,"V"),(4,"IV"),(1,"I")]
    out = []
    for v, sym in P:
        q, num = divmod(num, v)
        out.append(sym * q)
    return "".join(out)
chk("12.a", intToRoman(3749), "MMMDCCXLIX")
chk("12.b", intToRoman(58), "LVIII")
chk("12.c", intToRoman(1994), "MCMXCIV")
chk("12.roundtrip", all(romanToInt(intToRoman(v))==v for v in range(1,4000)), True)

# ---------- 819 Most Common Word ----------
import re
def mostCommonWord(paragraph, banned):
    ban = set(banned)
    words = re.findall(r"[a-z]+", paragraph.lower())
    c = Counter(w for w in words if w not in ban)
    return c.most_common(1)[0][0]
chk("819.a", mostCommonWord("Bob hit a ball, the hit BALL flew far after it was hit.", ["hit"]), "ball")
chk("819.b", mostCommonWord("a.", []), "a")

# ---------- 1152 Analyze User Website Visit Pattern ----------
def mostVisitedPattern(username, timestamp, website):
    rows = sorted(zip(timestamp, username, website))
    by_user = defaultdict(list)
    for _, u, w in rows: by_user[u].append(w)
    count = Counter()
    for u, seq in by_user.items():
        count.update(set(itertools.combinations(seq, 3)))   # set: one vote per user
    top = max(count.values())                           # tie-break: lexicographically SMALLEST
    return list(min(k for k, v in count.items() if v == top))
chk("1152.a", mostVisitedPattern(
      ["joe","joe","joe","james","james","james","james","mary","mary","mary"],
      [1,2,3,4,5,6,7,8,9,10],
      ["home","about","career","home","cart","maps","home","home","about","career"]),
      ["home","about","career"])
chk("1152.b", mostVisitedPattern(["ua","ua","ua","ub","ub","ub"],[1,2,3,4,5,6],
      ["a","b","c","a","b","a"]), ["a","b","a"])

# ---------- 347 Top K Frequent Elements (count + bucket, O(n)) ----------
def topKFrequent(nums, k):
    c = Counter(nums)
    buckets = [[] for _ in range(len(nums) + 1)]     # index = frequency
    for v, f in c.items(): buckets[f].append(v)
    out = []
    for f in range(len(nums), 0, -1):
        for v in buckets[f]:
            out.append(v)
            if len(out) == k: return out
    return out
chk("347.a", sorted(topKFrequent([1,1,1,2,2,3],2)), [1,2])
chk("347.b", topKFrequent([1],1), [1])
bad=0
for _ in range(2000):
    a=[random.randint(0,5) for _ in range(random.randint(1,12))]
    c=Counter(a); k=random.randint(1,len(c))
    got=topKFrequent(a,k)
    want_freqs = sorted((f for _,f in c.most_common()), reverse=True)[:k]
    if len(got)!=k or sorted((c[v] for v in got), reverse=True)!=want_freqs: bad+=1
chk("347.random", bad, 0)

# ---------- 1010 Pairs of Songs With Total Durations Divisible by 60 ----------
def numPairsDivisibleBy60(time):
    c = [0]*60; ans = 0
    for t in time:
        ans += c[-t % 60]          # partner residue
        c[t % 60] += 1
    return ans
chk("1010.a", numPairsDivisibleBy60([30,20,150,100,40]), 3)
chk("1010.b", numPairsDivisibleBy60([60,60,60]), 3)
bad=0
for _ in range(2000):
    a=[random.randint(1,200) for _ in range(random.randint(0,9))]
    want=sum(1 for i in range(len(a)) for j in range(i+1,len(a)) if (a[i]+a[j])%60==0)
    if numPairsDivisibleBy60(a)!=want: bad+=1
chk("1010.random-vs-bruteforce", bad, 0)

print(f"\n  hashing: {sum(g for _,g in OK)}/{len(OK)} checks pass")
assert all(g for _,g in OK), "FAILURES ABOVE"
