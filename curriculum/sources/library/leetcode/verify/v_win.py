"""VERIFY: sliding-window doc."""
import random, time
from collections import Counter, defaultdict, deque
OK=[]
def chk(n,g,w):
    ok = g==w; OK.append((n,ok))
    if not ok: print(f"  FAIL {n}: got {g!r} want {w!r}")

# ---------- 3 Longest Substring Without Repeating Characters ----------
def lengthOfLongestSubstring_bf(s):
    best=0
    for i in range(len(s)):
        seen=set()
        for j in range(i,len(s)):
            if s[j] in seen: break
            seen.add(s[j]); best=max(best,j-i+1)
    return best
def lengthOfLongestSubstring(s):
    last = {}                     # char -> last index seen
    l = 0; best = 0
    for r, c in enumerate(s):
        if c in last and last[c] >= l:
            l = last[c] + 1       # jump, never step back
        last[c] = r
        best = max(best, r - l + 1)
    return best
chk("3.a", lengthOfLongestSubstring("abcabcbb"), 3)
chk("3.b", lengthOfLongestSubstring("bbbbb"), 1)
chk("3.c", lengthOfLongestSubstring("pwwkew"), 3)
chk("3.d", lengthOfLongestSubstring(""), 0)
bad=0
for _ in range(4000):
    s="".join(random.choice("abcd") for _ in range(random.randint(0,12)))
    if lengthOfLongestSubstring(s)!=lengthOfLongestSubstring_bf(s): bad+=1
chk("3.random-vs-bruteforce", bad, 0)
# the trap: no `last[c] >= l` guard -> l walks BACKWARDS
def lols_bug(s):
    last={}; l=0; best=0
    for r,c in enumerate(s):
        if c in last: l = last[c]+1        # BUG: stale index
        last[c]=r; best=max(best,r-l+1)
    return best
w=0
for _ in range(4000):
    s="".join(random.choice("abcd") for _ in range(random.randint(0,12)))
    if lols_bug(s)!=lengthOfLongestSubstring_bf(s): w+=1
print(f"  [measured] missing `last[c] >= l` guard wrong on {w}/4000 random strings; 'abba' -> {lols_bug('abba')} (want 2)")

# ---------- 424 Longest Repeating Character Replacement ----------
def characterReplacement_bf(s,k):
    best=0
    for i in range(len(s)):
        c=Counter()
        for j in range(i,len(s)):
            c[s[j]]+=1
            if (j-i+1)-max(c.values())<=k: best=max(best,j-i+1)
    return best
def characterReplacement(s, k):
    count = Counter(); l = 0; best = 0; maxf = 0
    for r, c in enumerate(s):
        count[c] += 1
        maxf = max(maxf, count[c])          # never decreased -- see note
        if (r - l + 1) - maxf > k:
            count[s[l]] -= 1; l += 1
        best = max(best, r - l + 1)
    return best
chk("424.a", characterReplacement("ABAB",2), 4)
chk("424.b", characterReplacement("AABABBA",1), 4)
bad=0
for _ in range(3000):
    s="".join(random.choice("ABC") for _ in range(random.randint(1,12))); k=random.randint(0,4)
    if characterReplacement(s,k)!=characterReplacement_bf(s,k): bad+=1
chk("424.random-vs-bruteforce", bad, 0)

# ---------- 340 / 159 Longest Substring with At Most K Distinct ----------
def lengthOfLongestSubstringKDistinct(s, k):
    if k == 0: return 0
    count = defaultdict(int); l = 0; best = 0
    for r, c in enumerate(s):
        count[c] += 1
        while len(count) > k:
            count[s[l]] -= 1
            if count[s[l]] == 0: del count[s[l]]
            l += 1
        best = max(best, r - l + 1)
    return best
chk("340.a", lengthOfLongestSubstringKDistinct("eceba",2), 3)
chk("340.b", lengthOfLongestSubstringKDistinct("aa",1), 2)
chk("340.c", lengthOfLongestSubstringKDistinct("a",0), 0)

# ---------- 904 Fruit Into Baskets (= at most 2 distinct) ----------
def totalFruit(fruits):
    return lengthOfLongestSubstringKDistinct(fruits, 2)
chk("904.a", totalFruit([1,2,1]), 3)
chk("904.b", totalFruit([0,1,2,2]), 3)
chk("904.c", totalFruit([1,2,3,2,2]), 4)

# ---------- 76 Minimum Window Substring ----------
def minWindow_bf(s,t):
    need=Counter(t); best=""
    for i in range(len(s)):
        for j in range(i+1,len(s)+1):
            if not (need - Counter(s[i:j])):
                if best=="" or j-i<len(best): best=s[i:j]

    return best
def minWindow(s, t):
    if not t or not s: return ""
    need = Counter(t)
    missing = len(t)                 # counts MULTIPLICITY, not distinct chars
    l = 0; best = (float('inf'), 0, 0)
    for r, c in enumerate(s):
        if need[c] > 0: missing -= 1
        need[c] -= 1                 # may go negative for surplus chars
        while missing == 0:
            if r - l + 1 < best[0]: best = (r - l + 1, l, r)
            need[s[l]] += 1
            if need[s[l]] > 0: missing += 1
            l += 1
    return "" if best[0] == float('inf') else s[best[1]:best[2]+1]
chk("76.a", minWindow("ADOBECODEBANC","ABC"), "BANC")
chk("76.b", minWindow("a","a"), "a")
chk("76.c", minWindow("a","aa"), "")
bad=0
for _ in range(2500):
    s="".join(random.choice("abc") for _ in range(random.randint(0,10)))
    t="".join(random.choice("abc") for _ in range(random.randint(1,4)))
    if minWindow(s,t)!=minWindow_bf(s,t): bad+=1
chk("76.random-vs-bruteforce", bad, 0)

# ---------- 567 Permutation in String ----------
def checkInclusion(s1, s2):
    n, m = len(s1), len(s2)
    if n > m: return False
    need = [0]*26; win = [0]*26
    for c in s1: need[ord(c)-97] += 1
    for i, c in enumerate(s2):
        win[ord(c)-97] += 1
        if i >= n: win[ord(s2[i-n])-97] -= 1
        if win == need: return True
    return False
chk("567.a", checkInclusion("ab","eidbaooo"), True)
chk("567.b", checkInclusion("ab","eidboaoo"), False)
chk("567.c", checkInclusion("adc","dcda"), True)
bad=0
import itertools
for _ in range(2000):
    a="".join(random.choice("abc") for _ in range(random.randint(1,4)))
    b="".join(random.choice("abc") for _ in range(random.randint(0,9)))
    want=any(Counter(b[i:i+len(a)])==Counter(a) for i in range(len(b)-len(a)+1))
    if checkInclusion(a,b)!=want: bad+=1
chk("567.random-vs-bruteforce", bad, 0)

# ---------- 438 Find All Anagrams in a String ----------
def findAnagrams(s, p):
    n, m = len(p), len(s)
    if n > m: return []
    need = [0]*26; win = [0]*26; out = []
    for c in p: need[ord(c)-97] += 1
    for i, c in enumerate(s):
        win[ord(c)-97] += 1
        if i >= n: win[ord(s[i-n])-97] -= 1
        if i >= n-1 and win == need: out.append(i-n+1)
    return out
chk("438.a", findAnagrams("cbaebabacd","abc"), [0,6])
chk("438.b", findAnagrams("abab","ab"), [0,1,2])
chk("438.c", findAnagrams("a","ab"), [])

# ---------- 209 Minimum Size Subarray Sum ----------
def minSubArrayLen(target, nums):
    l = 0; s = 0; best = float('inf')
    for r, x in enumerate(nums):
        s += x
        while s >= target:
            best = min(best, r - l + 1)
            s -= nums[l]; l += 1
    return 0 if best == float('inf') else best
chk("209.a", minSubArrayLen(7,[2,3,1,2,4,3]), 2)
chk("209.b", minSubArrayLen(4,[1,4,4]), 1)
chk("209.c", minSubArrayLen(11,[1,1,1,1,1,1,1,1]), 0)
bad=0
for _ in range(3000):
    a=[random.randint(1,6) for _ in range(random.randint(0,9))]; t=random.randint(1,15)
    want=min((j-i for i in range(len(a)) for j in range(i+1,len(a)+1) if sum(a[i:j])>=t), default=0)
    if minSubArrayLen(t,a)!=want: bad+=1
chk("209.random-vs-bruteforce", bad, 0)

# ---------- 1004 Max Consecutive Ones III ----------
def longestOnes(nums, k):
    l = 0; zeros = 0; best = 0
    for r, x in enumerate(nums):
        if x == 0: zeros += 1
        while zeros > k:
            if nums[l] == 0: zeros -= 1
            l += 1
        best = max(best, r - l + 1)
    return best
chk("1004.a", longestOnes([1,1,1,0,0,0,1,1,1,1,0],2), 6)
chk("1004.b", longestOnes([0,0,1,1,0,0,1,1,1,0,1,1,0,0,0,1,1,1,1],3), 10)

# ---------- 1456 Maximum Number of Vowels ----------
def maxVowels(s, k):
    V = set("aeiou")
    cur = sum(c in V for c in s[:k])
    best = cur
    for i in range(k, len(s)):
        cur += (s[i] in V) - (s[i-k] in V)
        best = max(best, cur)
    return best
chk("1456.a", maxVowels("abciiidef",3), 3)
chk("1456.b", maxVowels("aeiou",2), 2)
chk("1456.c", maxVowels("leetcode",3), 2)

# ---------- 643 Maximum Average Subarray I ----------
def findMaxAverage(nums, k):
    cur = sum(nums[:k]); best = cur
    for i in range(k, len(nums)):
        cur += nums[i] - nums[i-k]
        best = max(best, cur)
    return best / k
chk("643.a", findMaxAverage([1,12,-5,-6,50,3],4), 12.75)
chk("643.b", findMaxAverage([5],1), 5.0)

# ---------- 1423 Maximum Points You Can Obtain from Cards ----------
def maxScore(cardPoints, k):
    n = len(cardPoints)
    if k >= n: return sum(cardPoints)
    w = n - k                          # minimise the CONTIGUOUS window you leave behind
    cur = sum(cardPoints[:w]); best = cur
    for i in range(w, n):
        cur += cardPoints[i] - cardPoints[i-w]
        best = min(best, cur)
    return sum(cardPoints) - best
chk("1423.a", maxScore([1,2,3,4,5,6,1],3), 12)
chk("1423.b", maxScore([2,2,2],2), 4)
chk("1423.c", maxScore([9,7,7,9,7,7,9],7), 55)
chk("1423.d", maxScore([1,1000,1],1), 1)
bad=0
for _ in range(3000):
    a=[random.randint(0,9) for _ in range(random.randint(1,8))]; k=random.randint(1,len(a))
    want=max(sum(a[:i])+sum(a[len(a)-(k-i):] if k-i else []) for i in range(k+1))
    if maxScore(a,k)!=want: bad+=1
chk("1423.random-vs-bruteforce", bad, 0)

# ---------- 713 Subarray Product Less Than K ----------
def numSubarrayProductLessThanK(nums, k):
    if k <= 1: return 0
    prod = 1; l = 0; ans = 0
    for r, x in enumerate(nums):
        prod *= x
        while prod >= k:
            prod //= nums[l]; l += 1
        ans += r - l + 1               # every window ENDING at r
    return ans
chk("713.a", numSubarrayProductLessThanK([10,5,2,6],100), 8)
chk("713.b", numSubarrayProductLessThanK([1,2,3],0), 0)
bad=0
def bf713(a,k):
    c=0
    for i in range(len(a)):
        p=1
        for j in range(i,len(a)):
            p*=a[j]
            if p<k: c+=1
            else: break
    return c
for _ in range(3000):
    a=[random.randint(1,8) for _ in range(random.randint(0,8))]; k=random.randint(0,40)
    if numSubarrayProductLessThanK(a,k)!=bf713(a,k): bad+=1
chk("713.random-vs-bruteforce", bad, 0)

# ---------- 992 Subarrays with K Different Integers (atMost trick) ----------
def subarraysWithKDistinct(nums, k):
    def atMost(m):
        c = defaultdict(int); l = 0; ans = 0
        for r, x in enumerate(nums):
            c[x] += 1
            while len(c) > m:
                c[nums[l]] -= 1
                if c[nums[l]] == 0: del c[nums[l]]
                l += 1
            ans += r - l + 1
        return ans
    return atMost(k) - atMost(k - 1)
chk("992.a", subarraysWithKDistinct([1,2,1,2,3],2), 7)
chk("992.b", subarraysWithKDistinct([1,2,1,3,4],3), 3)
bad=0
for _ in range(2000):
    a=[random.randint(0,4) for _ in range(random.randint(0,9))]; k=random.randint(1,5)
    want=sum(1 for i in range(len(a)) for j in range(i+1,len(a)+1) if len(set(a[i:j]))==k)
    if subarraysWithKDistinct(a,k)!=want: bad+=1
chk("992.random-vs-bruteforce", bad, 0)

# ---------- 930 Binary Subarrays With Sum (same trick) ----------
def numSubarraysWithSum(nums, goal):
    def atMost(g):
        if g < 0: return 0
        l = 0; s = 0; ans = 0
        for r, x in enumerate(nums):
            s += x
            while s > g:
                s -= nums[l]; l += 1
            ans += r - l + 1
        return ans
    return atMost(goal) - atMost(goal - 1)
chk("930.a", numSubarraysWithSum([1,0,1,0,1],2), 4)
chk("930.b", numSubarraysWithSum([0,0,0,0,0],0), 15)

# ---------- 1838 Frequency of the Most Frequent Element ----------
def maxFrequency(nums, k):
    nums.sort()
    l = 0; s = 0; best = 1
    for r, x in enumerate(nums):
        s += x
        while x * (r - l + 1) - s > k:     # cost to raise the window to nums[r]
            s -= nums[l]; l += 1
        best = max(best, r - l + 1)
    return best
chk("1838.a", maxFrequency([1,2,4],5), 3)
chk("1838.b", maxFrequency([1,4,8,13],5), 2)
chk("1838.c", maxFrequency([3,9,6],2), 1)
bad=0
for _ in range(2000):
    a=[random.randint(1,9) for _ in range(random.randint(1,7))]; k=random.randint(0,12)
    b=sorted(a); want=1
    for i in range(len(b)):
        for j in range(i,len(b)):
            if b[j]*(j-i+1)-sum(b[i:j+1])<=k: want=max(want,j-i+1)
    if maxFrequency(a[:],k)!=want: bad+=1
chk("1838.random-vs-bruteforce", bad, 0)

# ---------- 239 Sliding Window Maximum (monotonic deque) ----------
def maxSlidingWindow(nums, k):
    dq = deque()          # holds INDICES, values decreasing
    out = []
    for i, x in enumerate(nums):
        while dq and nums[dq[-1]] <= x: dq.pop()
        dq.append(i)
        if dq[0] <= i - k: dq.popleft()      # expired
        if i >= k - 1: out.append(nums[dq[0]])
    return out
chk("239.a", maxSlidingWindow([1,3,-1,-3,5,3,6,7],3), [3,3,5,5,6,7])
chk("239.b", maxSlidingWindow([1],1), [1])
bad=0
for _ in range(3000):
    a=[random.randint(-5,5) for _ in range(random.randint(1,10))]; k=random.randint(1,len(a))
    if maxSlidingWindow(a,k)!=[max(a[i:i+k]) for i in range(len(a)-k+1)]: bad+=1
chk("239.random-vs-bruteforce", bad, 0)

# ---------- 862 Shortest Subarray with Sum at Least K (prefix + monotonic deque) ----------
def shortestSubarray(nums, k):
    n = len(nums)
    pre = [0]*(n+1)
    for i, x in enumerate(nums): pre[i+1] = pre[i] + x
    dq = deque()                     # indices into pre, values INCREASING
    best = n + 1
    for j in range(n+1):
        while dq and pre[j] - pre[dq[0]] >= k:
            best = min(best, j - dq.popleft())      # never useful again
        while dq and pre[dq[-1]] >= pre[j]:
            dq.pop()                                # j is a strictly better left end
        dq.append(j)
    return -1 if best == n + 1 else best
chk("862.a", shortestSubarray([1],1), 1)
chk("862.b", shortestSubarray([1,2],4), -1)
chk("862.c", shortestSubarray([2,-1,2],3), 3)
bad=0
for _ in range(2500):
    a=[random.randint(-5,5) for _ in range(random.randint(1,9))]; k=random.randint(1,12)
    want=min((j-i for i in range(len(a)) for j in range(i+1,len(a)+1) if sum(a[i:j])>=k), default=-1)
    if shortestSubarray(a,k)!=want: bad+=1
chk("862.random-vs-bruteforce", bad, 0)
# why the ordinary two-pointer FAILS with negatives
def shortest_twoptr(nums,k):
    l=0; s=0; best=len(nums)+1
    for r,x in enumerate(nums):
        s+=x
        while s>=k:
            best=min(best,r-l+1); s-=nums[l]; l+=1
    return -1 if best==len(nums)+1 else best
print(f"  [measured] plain two-pointer: [-3,1],k=1 -> {shortest_twoptr([-3,1],1)} (want 1);"
      f" [84,-37,32,40,95],k=167 -> {shortest_twoptr([84,-37,32,40,95],167)} (want 3)")
w=0
for _ in range(2500):
    a=[random.randint(-5,5) for _ in range(random.randint(1,9))]; k=random.randint(1,12)
    want=min((j-i for i in range(len(a)) for j in range(i+1,len(a)+1) if sum(a[i:j])>=k), default=-1)
    if shortest_twoptr(a,k)!=want: w+=1
print(f"  [measured] plain two-pointer wrong on {w}/2500 random arrays with negatives")

# ---------- 395 Longest Substring with At Least K Repeating Characters ----------
def longestSubstring(s, k):
    """Divide and conquer on a character that CANNOT be in the answer."""
    if len(s) < k: return 0
    c = Counter(s)
    for ch, f in c.items():
        if f < k:
            return max(longestSubstring(part, k) for part in s.split(ch))
    return len(s)
chk("395.a", longestSubstring("aaabb",3), 3)
chk("395.b", longestSubstring("ababbc",2), 5)
chk("395.c", longestSubstring("",1), 0)
def bf395(s,k):
    best=0
    for i in range(len(s)):
        for j in range(i+1,len(s)+1):
            t=s[i:j]
            if all(v>=k for v in Counter(t).values()): best=max(best,len(t))
    return best
bad=0
for _ in range(2000):
    s="".join(random.choice("abc") for _ in range(random.randint(0,10))); k=random.randint(1,4)
    if longestSubstring(s,k)!=bf395(s,k): bad+=1
chk("395.random-vs-bruteforce", bad, 0)

# ---------- 1658 Minimum Operations to Reduce X to Zero ----------
def minOperations(nums, x):
    target = sum(nums) - x           # find the LONGEST middle window summing to target
    if target < 0: return -1
    if target == 0: return len(nums)
    l = 0; s = 0; best = -1
    for r, v in enumerate(nums):
        s += v
        while s > target and l <= r:
            s -= nums[l]; l += 1
        if s == target: best = max(best, r - l + 1)
    return -1 if best < 0 else len(nums) - best
chk("1658.a", minOperations([1,1,4,2,3],5), 2)
chk("1658.b", minOperations([5,6,7,8,9],4), -1)
chk("1658.c", minOperations([3,2,20,1,1,3],10), 5)

# ---------- 30 Substring with Concatenation of All Words ----------
def findSubstring(s, words):
    if not s or not words: return []
    wl = len(words[0]); n = len(words); span = wl * n
    need = Counter(words); out = []
    for off in range(wl):                 # wl independent word-aligned tracks
        l = off; have = Counter(); cnt = 0
        for r in range(off, len(s) - wl + 1, wl):
            w = s[r:r+wl]
            if w in need:
                have[w] += 1; cnt += 1
                while have[w] > need[w]:
                    have[s[l:l+wl]] -= 1; cnt -= 1; l += wl
                if cnt == n:
                    out.append(l)
                    have[s[l:l+wl]] -= 1; cnt -= 1; l += wl
            else:
                have.clear(); cnt = 0; l = r + wl
    return sorted(out)
chk("30.a", findSubstring("barfoothefoobarman",["foo","bar"]), [0,9])
chk("30.b", findSubstring("wordgoodgoodgoodbestword",["word","good","best","word"]), [])
chk("30.c", findSubstring("barfoofoobarthefoobarman",["bar","foo","the"]), [6,9,12])
def bf30(s,words):
    wl=len(words[0]); span=wl*len(words); need=Counter(words); out=[]
    for i in range(len(s)-span+1):
        if Counter(s[i+j*wl:i+(j+1)*wl] for j in range(len(words)))==need: out.append(i)
    return out
bad=0
for _ in range(1200):
    wl=random.randint(1,2); k=random.randint(1,3)
    words=["".join(random.choice("ab") for _ in range(wl)) for _ in range(k)]
    s="".join(random.choice("ab") for _ in range(random.randint(0,12)))
    if findSubstring(s,words)!=bf30(s,words): bad+=1
chk("30.random-vs-bruteforce", bad, 0)

print(f"\n  sliding window: {sum(g for _,g in OK)}/{len(OK)} checks pass")
assert all(g for _,g in OK), "FAILURES ABOVE"
