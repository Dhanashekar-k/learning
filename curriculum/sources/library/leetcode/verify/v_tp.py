"""VERIFY: two-pointers doc. Every solution here is copied verbatim into 03-two-pointers-complete.md."""
import random, itertools
from typing import List
OK = []
def chk(name, got, want):
    good = got == want
    OK.append((name, good, got, want))
    if not good: print(f"  FAIL {name}: got {got!r} want {want!r}")

# ---------- 42 Trapping Rain Water : two pointer ----------
def trap_bf(h):
    n = len(h); tot = 0
    for i in range(n):
        L = max(h[:i+1]); R = max(h[i:])
        tot += min(L, R) - h[i]
    return tot

def trap(height):
    l, r = 0, len(height) - 1
    lmax = rmax = tot = 0
    while l < r:
        if height[l] < height[r]:
            lmax = max(lmax, height[l])
            tot += lmax - height[l]
            l += 1
        else:
            rmax = max(rmax, height[r])
            tot += rmax - height[r]
            r -= 1
    return tot

chk("42.a", trap([0,1,0,2,1,0,1,3,2,1,2,1]), 6)
chk("42.b", trap([4,2,0,3,2,5]), 9)
chk("42.c", trap([]), 0)
chk("42.d", trap([5]), 0)
chk("42.e", trap([3,3,3]), 0)
bad = 0
for _ in range(3000):
    h = [random.randint(0,6) for _ in range(random.randint(0,9))]
    if trap(h) != trap_bf(h): bad += 1
chk("42.random-vs-bruteforce", bad, 0)

# ---------- 5 Longest Palindromic Substring : expand around center ----------
def longest_pal_bf(s):
    best = ""
    for i in range(len(s)):
        for j in range(i, len(s)):
            t = s[i:j+1]
            if t == t[::-1] and len(t) > len(best): best = t
    return best

def longestPalindrome(s):
    if not s: return ""
    start = end = 0
    def expand(l, r):
        while l >= 0 and r < len(s) and s[l] == s[r]:
            l -= 1; r += 1
        return l + 1, r - 1            # last valid pair
    for i in range(len(s)):
        a, b = expand(i, i)
        if b - a > end - start: start, end = a, b
        a, b = expand(i, i + 1)
        if b - a > end - start: start, end = a, b
    return s[start:end+1]

chk("5.a", longestPalindrome("babad") in ("bab","aba"), True)
chk("5.b", longestPalindrome("cbbd"), "bb")
chk("5.c", longestPalindrome("a"), "a")
chk("5.d", longestPalindrome(""), "")
bad = 0
for _ in range(2000):
    s = "".join(random.choice("ab") for _ in range(random.randint(0,10)))
    if len(longestPalindrome(s)) != len(longest_pal_bf(s)): bad += 1
chk("5.len-matches-bruteforce", bad, 0)

# ---------- 15 3Sum ----------
def threeSum_bf(nums):
    n = len(nums); out = set()
    for i in range(n):
        for j in range(i+1, n):
            for k in range(j+1, n):
                if nums[i]+nums[j]+nums[k] == 0:
                    out.add(tuple(sorted((nums[i],nums[j],nums[k]))))
    return sorted(out)

def threeSum(nums):
    nums.sort(); res = []; n = len(nums)
    for i in range(n - 2):
        if nums[i] > 0: break
        if i and nums[i] == nums[i-1]: continue
        l, r = i + 1, n - 1
        while l < r:
            s = nums[i] + nums[l] + nums[r]
            if s < 0: l += 1
            elif s > 0: r -= 1
            else:
                res.append([nums[i], nums[l], nums[r]])
                l += 1; r -= 1
                while l < r and nums[l] == nums[l-1]: l += 1
                while l < r and nums[r] == nums[r+1]: r -= 1
    return res

chk("15.a", sorted(map(tuple, threeSum([-1,0,1,2,-1,-4]))), [(-1,-1,2),(-1,0,1)])
chk("15.b", threeSum([0,1,1]), [])
chk("15.c", threeSum([0,0,0]), [[0,0,0]])
chk("15.d", threeSum([0,0,0,0]), [[0,0,0]])
bad = 0
for _ in range(1500):
    a = [random.randint(-4,4) for _ in range(random.randint(0,9))]
    if sorted(map(tuple, threeSum(a[:]))) != threeSum_bf(a): bad += 1
chk("15.random-vs-bruteforce", bad, 0)

# ---------- 16 3Sum Closest ----------
def threeSumClosest(nums, target):
    nums.sort(); n = len(nums)
    best = nums[0] + nums[1] + nums[2]
    for i in range(n - 2):
        l, r = i + 1, n - 1
        while l < r:
            s = nums[i] + nums[l] + nums[r]
            if abs(s - target) < abs(best - target): best = s
            if s < target: l += 1
            elif s > target: r -= 1
            else: return s
    return best
chk("16.a", threeSumClosest([-1,2,1,-4], 1), 2)
chk("16.b", threeSumClosest([0,0,0], 1), 0)

# ---------- 18 4Sum (generic kSum) ----------
def fourSum(nums, target):
    nums.sort(); n = len(nums); res = []
    def ksum(k, start, tgt, path):
        if k == 2:
            l, r = start, n - 1
            while l < r:
                s = nums[l] + nums[r]
                if s < tgt: l += 1
                elif s > tgt: r -= 1
                else:
                    res.append(path + [nums[l], nums[r]])
                    l += 1
                    while l < r and nums[l] == nums[l-1]: l += 1
            return
        for i in range(start, n - k + 1):
            if i > start and nums[i] == nums[i-1]: continue
            # prune: smallest and largest reachable sums
            if nums[i] * k > tgt: break
            if nums[n-1] * k < tgt: break
            ksum(k - 1, i + 1, tgt - nums[i], path + [nums[i]])
    ksum(4, 0, target, [])
    return res
chk("18.a", sorted(map(tuple, fourSum([1,0,-1,0,-2,2], 0))),
             [(-2,-1,1,2),(-2,0,0,2),(-1,0,0,1)])
chk("18.b", fourSum([2,2,2,2,2], 8), [[2,2,2,2]])

# ---------- 11 Container With Most Water ----------
def maxArea_bf(h):
    return max((min(h[i],h[j])*(j-i) for i in range(len(h)) for j in range(i+1,len(h))), default=0)
def maxArea(height):
    l, r, best = 0, len(height) - 1, 0
    while l < r:
        best = max(best, min(height[l], height[r]) * (r - l))
        if height[l] < height[r]: l += 1
        else: r -= 1
    return best
chk("11.a", maxArea([1,8,6,2,5,4,8,3,7]), 49)
chk("11.b", maxArea([1,1]), 1)
bad = 0
for _ in range(3000):
    h = [random.randint(0,8) for _ in range(random.randint(2,9))]
    if maxArea(h) != maxArea_bf(h): bad += 1
chk("11.random-vs-bruteforce", bad, 0)

# ---------- 88 Merge Sorted Array (write from the back) ----------
def merge(nums1, m, nums2, n):
    i, j, w = m - 1, n - 1, m + n - 1
    while j >= 0:
        if i >= 0 and nums1[i] > nums2[j]:
            nums1[w] = nums1[i]; i -= 1
        else:
            nums1[w] = nums2[j]; j -= 1
        w -= 1
a = [1,2,3,0,0,0]; merge(a,3,[2,5,6],3); chk("88.a", a, [1,2,2,3,5,6])
a = [1];           merge(a,1,[],0);      chk("88.b", a, [1])
a = [0];           merge(a,0,[1],1);     chk("88.c", a, [1])
bad = 0
for _ in range(2000):
    m, n = random.randint(0,5), random.randint(0,5)
    x = sorted(random.randint(0,9) for _ in range(m)); y = sorted(random.randint(0,9) for _ in range(n))
    z = x + [0]*n; merge(z, m, y, n)
    if z != sorted(x+y): bad += 1
chk("88.random", bad, 0)

# ---------- 26 / 80 Remove Duplicates ----------
def removeDuplicates(nums):
    if not nums: return 0
    w = 1
    for r in range(1, len(nums)):
        if nums[r] != nums[w-1]:
            nums[w] = nums[r]; w += 1
    return w
a = [1,1,2]; k = removeDuplicates(a); chk("26.a", (k, a[:k]), (2,[1,2]))
a = [0,0,1,1,1,2,2,3,3,4]; k = removeDuplicates(a); chk("26.b", (k, a[:k]), (5,[0,1,2,3,4]))
a = []; chk("26.c", removeDuplicates(a), 0)

def removeDuplicatesII(nums):
    w = 0
    for x in nums:
        if w < 2 or x != nums[w-2]:
            nums[w] = x; w += 1
    return w
a = [1,1,1,2,2,3]; k = removeDuplicatesII(a); chk("80.a", (k, a[:k]), (5,[1,1,2,2,3]))
a = [0,0,1,1,1,1,2,3,3]; k = removeDuplicatesII(a); chk("80.b", (k, a[:k]), (7,[0,0,1,1,2,3,3]))

# ---------- 27 Remove Element ----------
def removeElement(nums, val):
    w = 0
    for x in nums:
        if x != val:
            nums[w] = x; w += 1
    return w
a = [3,2,2,3]; k = removeElement(a,3); chk("27.a", (k, sorted(a[:k])), (2,[2,2]))
a = [0,1,2,2,3,0,4,2]; k = removeElement(a,2); chk("27.b", (k, sorted(a[:k])), (5,[0,0,1,3,4]))

# ---------- 283 Move Zeroes ----------
def moveZeroes(nums):
    w = 0
    for r in range(len(nums)):
        if nums[r]:
            nums[w], nums[r] = nums[r], nums[w]; w += 1
a = [0,1,0,3,12]; moveZeroes(a); chk("283.a", a, [1,3,12,0,0])
a = [0]; moveZeroes(a); chk("283.b", a, [0])

# ---------- 75 Sort Colors (Dutch national flag) ----------
def sortColors(nums):
    lo, i, hi = 0, 0, len(nums) - 1
    while i <= hi:
        if nums[i] == 0:
            nums[lo], nums[i] = nums[i], nums[lo]; lo += 1; i += 1
        elif nums[i] == 2:
            nums[hi], nums[i] = nums[i], nums[hi]; hi -= 1     # do NOT advance i
        else:
            i += 1
a = [2,0,2,1,1,0]; sortColors(a); chk("75.a", a, [0,0,1,1,2,2])
a = [2,0,1];       sortColors(a); chk("75.b", a, [0,1,2])
bad = 0
for _ in range(3000):
    x = [random.randint(0,2) for _ in range(random.randint(0,8))]
    y = x[:]; sortColors(y)
    if y != sorted(x): bad += 1
chk("75.random", bad, 0)

# the trap: advancing i after the 2-swap
def sortColors_bug(nums):
    lo, i, hi = 0, 0, len(nums) - 1
    while i <= hi:
        if nums[i] == 0:
            nums[lo], nums[i] = nums[i], nums[lo]; lo += 1; i += 1
        elif nums[i] == 2:
            nums[hi], nums[i] = nums[i], nums[hi]; hi -= 1; i += 1   # BUG
        else: i += 1
wrong = 0
for _ in range(3000):
    x = [random.randint(0,2) for _ in range(random.randint(0,8))]
    y = x[:]; sortColors_bug(y)
    if y != sorted(x): wrong += 1
print(f"  [measured] sortColors i+=1-after-2-swap wrong on {wrong}/3000 random inputs")
y = [2,0]; sortColors_bug(y); print(f"  [measured] minimal counterexample [2,0] -> {y}")

# ---------- 189 Rotate Array (three reversals) ----------
def rotate(nums, k):
    n = len(nums); k %= n
    def rev(i, j):
        while i < j:
            nums[i], nums[j] = nums[j], nums[i]; i += 1; j -= 1
    rev(0, n-1); rev(0, k-1); rev(k, n-1)
a = [1,2,3,4,5,6,7]; rotate(a,3); chk("189.a", a, [5,6,7,1,2,3,4])
a = [-1,-100,3,99];  rotate(a,2); chk("189.b", a, [3,99,-1,-100])
a = [1,2];           rotate(a,3); chk("189.c", a, [2,1])
a = [1];             rotate(a,0); chk("189.d", a, [1])

# ---------- 31 Next Permutation ----------
def nextPermutation(nums):
    n = len(nums)
    i = n - 2
    while i >= 0 and nums[i] >= nums[i+1]: i -= 1
    if i >= 0:
        j = n - 1
        while nums[j] <= nums[i]: j -= 1
        nums[i], nums[j] = nums[j], nums[i]
    nums[i+1:] = reversed(nums[i+1:])
a=[1,2,3]; nextPermutation(a); chk("31.a", a, [1,3,2])
a=[3,2,1]; nextPermutation(a); chk("31.b", a, [1,2,3])
a=[1,1,5]; nextPermutation(a); chk("31.c", a, [1,5,1])
a=[1];     nextPermutation(a); chk("31.d", a, [1])
# exhaustive against itertools over all permutations of 0..4
perms = sorted(itertools.permutations(range(5)))
bad = 0
for idx, p in enumerate(perms):
    a = list(p); nextPermutation(a)
    want = list(perms[(idx+1) % len(perms)])
    if a != want: bad += 1
chk("31.exhaustive-120-perms", bad, 0)

# ---------- 287 Find the Duplicate Number (Floyd) ----------
def findDuplicate(nums):
    slow = fast = nums[0]
    while True:
        slow = nums[slow]; fast = nums[nums[fast]]
        if slow == fast: break
    slow = nums[0]
    while slow != fast:
        slow = nums[slow]; fast = nums[fast]
    return slow
chk("287.a", findDuplicate([1,3,4,2,2]), 2)
chk("287.b", findDuplicate([3,1,3,4,2]), 3)
chk("287.c", findDuplicate([2,2,2,2,2]), 2)
bad = 0
for _ in range(2000):
    n = random.randint(1,8)
    base = list(range(1, n+1)); d = random.choice(base)
    arr = base + [d]; random.shuffle(arr)
    if findDuplicate(arr) != d: bad += 1
chk("287.random", bad, 0)

# ---------- 167 Two Sum II ----------
def twoSumII(numbers, target):
    l, r = 0, len(numbers) - 1
    while l < r:
        s = numbers[l] + numbers[r]
        if s == target: return [l+1, r+1]
        if s < target: l += 1
        else: r -= 1
    return []
chk("167.a", twoSumII([2,7,11,15], 9), [1,2])
chk("167.b", twoSumII([2,3,4], 6), [1,3])
chk("167.c", twoSumII([-1,0], -1), [1,2])

# ---------- 125 / 680 Valid Palindrome ----------
def isPalindrome(s):
    l, r = 0, len(s) - 1
    while l < r:
        while l < r and not s[l].isalnum(): l += 1
        while l < r and not s[r].isalnum(): r -= 1
        if s[l].lower() != s[r].lower(): return False
        l += 1; r -= 1
    return True
chk("125.a", isPalindrome("A man, a plan, a canal: Panama"), True)
chk("125.b", isPalindrome("race a car"), False)
chk("125.c", isPalindrome(" "), True)

def validPalindromeII(s):
    def ok(i, j):
        while i < j:
            if s[i] != s[j]: return False
            i += 1; j -= 1
        return True
    l, r = 0, len(s) - 1
    while l < r:
        if s[l] != s[r]:
            return ok(l+1, r) or ok(l, r-1)
        l += 1; r -= 1
    return True
chk("680.a", validPalindromeII("aba"), True)
chk("680.b", validPalindromeII("abca"), True)
chk("680.c", validPalindromeII("abc"), False)
bad = 0
def bf680(s):
    if s == s[::-1]: return True
    return any((s[:i]+s[i+1:]) == (s[:i]+s[i+1:])[::-1] for i in range(len(s)))
for _ in range(3000):
    s = "".join(random.choice("abc") for _ in range(random.randint(1,9)))
    if validPalindromeII(s) != bf680(s): bad += 1
chk("680.random-vs-bruteforce", bad, 0)

# ---------- 443 String Compression ----------
def compress(chars):
    w = r = 0
    n = len(chars)
    while r < n:
        c = chars[r]; run = 0
        while r < n and chars[r] == c:
            r += 1; run += 1
        chars[w] = c; w += 1
        if run > 1:
            for d in str(run):
                chars[w] = d; w += 1
    return w
a=list("aabbccc"); k=compress(a); chk("443.a",(k,a[:k]),(6,list("a2b2c3")))
a=list("a");       k=compress(a); chk("443.b",(k,a[:k]),(1,list("a")))
a=list("a"*12);    k=compress(a); chk("443.c",(k,a[:k]),(3,list("a12")))

# ---------- 151 Reverse Words in a String ----------
def reverseWords(s):
    return " ".join(reversed(s.split()))
chk("151.a", reverseWords("the sky is blue"), "blue is sky the")
chk("151.b", reverseWords("  hello world  "), "world hello")
chk("151.c", reverseWords("a good   example"), "example good a")

def reverseWords_inplace(s):
    """O(1) extra beyond the char list -- the version an interviewer asks for."""
    a = list(s)
    def rev(i, j):
        while i < j:
            a[i], a[j] = a[j], a[i]; i += 1; j -= 1
    # 1. strip and squeeze spaces in place
    w = 0; i = 0; n = len(a)
    while i < n:
        if a[i] != ' ':
            if w: a[w] = ' '; w += 1
            start = w
            while i < n and a[i] != ' ':
                a[w] = a[i]; w += 1; i += 1
            rev(start, w - 1)                 # reverse each word
        else:
            i += 1
    del a[w:]
    a.reverse()                                # then the whole thing
    return "".join(a)
for t in ["the sky is blue", "  hello world  ", "a good   example", "", "   ", "x"]:
    chk(f"151.inplace[{t!r}]", reverseWords_inplace(t), reverseWords(t))

# ---------- 977 Squares of a Sorted Array ----------
def sortedSquares(nums):
    n = len(nums); out = [0]*n
    l, r = 0, n - 1
    for w in range(n - 1, -1, -1):
        if abs(nums[l]) > abs(nums[r]):
            out[w] = nums[l] * nums[l]; l += 1
        else:
            out[w] = nums[r] * nums[r]; r -= 1
    return out
chk("977.a", sortedSquares([-4,-1,0,3,10]), [0,1,9,16,100])
chk("977.b", sortedSquares([-7,-3,2,3,11]), [4,9,9,49,121])
bad = 0
for _ in range(2000):
    x = sorted(random.randint(-9,9) for _ in range(random.randint(1,8)))
    if sortedSquares(x) != sorted(v*v for v in x): bad += 1
chk("977.random", bad, 0)

# ---------- 28 strStr ----------
def strStr(haystack, needle):
    n, m = len(haystack), len(needle)
    for i in range(n - m + 1):
        if haystack[i:i+m] == needle: return i
    return -1
chk("28.a", strStr("sadbutsad","sad"), 0)
chk("28.b", strStr("leetcode","leeto"), -1)
chk("28.c", strStr("abc",""), 0)

# ---------- 2149 / helper: partition-style write pointer is covered above ----------

print(f"\n  two-pointers: {sum(g for _,g,_,_ in OK)}/{len(OK)} checks pass")
assert all(g for _,g,_,_ in OK), "FAILURES ABOVE"
