"""VERIFY: binary-search doc."""
import random, bisect, math
OK=[]
def chk(n,g,w):
    ok=g==w; OK.append((n,ok))
    if not ok: print(f"  FAIL {n}: got {g!r} want {w!r}")

# ---------- 704 Binary Search (the exact-match template) ----------
def search(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target: return mid
        if nums[mid] < target: lo = mid + 1
        else: hi = mid - 1
    return -1
chk("704.a", search([-1,0,3,5,9,12],9), 4)
chk("704.b", search([-1,0,3,5,9,12],2), -1)
bad=0
for _ in range(4000):
    a=sorted(set(random.randint(0,15) for _ in range(random.randint(0,10))))
    t=random.randint(0,15)
    got=search(a,t); want=a.index(t) if t in a else -1
    if got!=want: bad+=1
chk("704.random", bad, 0)

# ---------- 35 Search Insert Position (lower_bound) ----------
def lower_bound(a, x):
    """first index i with a[i] >= x; len(a) if none"""
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x: lo = mid + 1
        else: hi = mid
    return lo
def upper_bound(a, x):
    """first index i with a[i] > x"""
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] <= x: lo = mid + 1
        else: hi = mid
    return lo
chk("35.a", lower_bound([1,3,5,6],5), 2)
chk("35.b", lower_bound([1,3,5,6],2), 1)
chk("35.c", lower_bound([1,3,5,6],7), 4)
bad=0
for _ in range(4000):
    a=sorted(random.randint(0,12) for _ in range(random.randint(0,10))); x=random.randint(-1,13)
    if lower_bound(a,x)!=bisect.bisect_left(a,x): bad+=1
    if upper_bound(a,x)!=bisect.bisect_right(a,x): bad+=1
chk("35.bounds-vs-bisect", bad, 0)

# ---------- 34 Find First and Last Position ----------
def searchRange(nums, target):
    lo = lower_bound(nums, target)
    if lo == len(nums) or nums[lo] != target: return [-1, -1]
    return [lo, upper_bound(nums, target) - 1]
chk("34.a", searchRange([5,7,7,8,8,10],8), [3,4])
chk("34.b", searchRange([5,7,7,8,8,10],6), [-1,-1])
chk("34.c", searchRange([],0), [-1,-1])
bad=0
for _ in range(3000):
    a=sorted(random.randint(0,8) for _ in range(random.randint(0,10))); t=random.randint(0,8)
    want=[a.index(t), len(a)-1-a[::-1].index(t)] if t in a else [-1,-1]
    if searchRange(a,t)!=want: bad+=1
chk("34.random", bad, 0)

# ---------- 33 Search in Rotated Sorted Array ----------
def searchRotated(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target: return mid
        if nums[lo] <= nums[mid]:                    # LEFT half is sorted
            if nums[lo] <= target < nums[mid]: hi = mid - 1
            else: lo = mid + 1
        else:                                        # RIGHT half is sorted
            if nums[mid] < target <= nums[hi]: lo = mid + 1
            else: hi = mid - 1
    return -1
chk("33.a", searchRotated([4,5,6,7,0,1,2],0), 4)
chk("33.b", searchRotated([4,5,6,7,0,1,2],3), -1)
chk("33.c", searchRotated([1],0), -1)
bad=0
for _ in range(4000):
    n=random.randint(1,10)
    base=sorted(random.sample(range(30), n)); k=random.randint(0,n-1)
    a=base[k:]+base[:k]; t=random.randint(0,30)
    got=searchRotated(a,t); want=a.index(t) if t in a else -1
    if got!=want: bad+=1
chk("33.random-all-rotations", bad, 0)

# ---------- 81 Search in Rotated Sorted Array II (duplicates) ----------
def searchRotatedII(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target: return True
        if nums[lo] == nums[mid] == nums[hi]:
            lo += 1; hi -= 1                        # cannot tell which half; shrink
        elif nums[lo] <= nums[mid]:
            if nums[lo] <= target < nums[mid]: hi = mid - 1
            else: lo = mid + 1
        else:
            if nums[mid] < target <= nums[hi]: lo = mid + 1
            else: hi = mid - 1
    return False
chk("81.a", searchRotatedII([2,5,6,0,0,1,2],0), True)
chk("81.b", searchRotatedII([2,5,6,0,0,1,2],3), False)
chk("81.c", searchRotatedII([1,0,1,1,1],0), True)
bad=0
for _ in range(4000):
    n=random.randint(1,10)
    base=sorted(random.randint(0,4) for _ in range(n)); k=random.randint(0,n-1)
    a=base[k:]+base[:k]; t=random.randint(0,4)
    if searchRotatedII(a,t)!=(t in a): bad+=1
chk("81.random-with-duplicates", bad, 0)

# ---------- 153 Find Minimum in Rotated Sorted Array ----------
def findMin(nums):
    lo, hi = 0, len(nums) - 1
    while lo < hi:                       # NOT <=; we converge to one cell
        mid = (lo + hi) // 2
        if nums[mid] > nums[hi]: lo = mid + 1     # min is strictly right
        else: hi = mid                            # mid could BE the min
    return nums[lo]
chk("153.a", findMin([3,4,5,1,2]), 1)
chk("153.b", findMin([4,5,6,7,0,1,2]), 0)
chk("153.c", findMin([11,13,15,17]), 11)
bad=0
for _ in range(4000):
    n=random.randint(1,10); base=sorted(random.sample(range(30),n)); k=random.randint(0,n-1)
    a=base[k:]+base[:k]
    if findMin(a)!=base[0]: bad+=1
chk("153.random-all-rotations", bad, 0)
# the trap: comparing to nums[lo]
def findMin_bug(nums):
    lo,hi=0,len(nums)-1
    while lo<hi:
        mid=(lo+hi)//2
        if nums[mid]>nums[lo]: lo=mid+1
        else: hi=mid
    return nums[lo]
w=0; ex=None
for _ in range(4000):
    n=random.randint(1,8); base=sorted(random.sample(range(20),n)); k=random.randint(0,n-1)
    a=base[k:]+base[:k]
    if findMin_bug(a)!=base[0]:
        w+=1
        if ex is None: ex=(a, findMin_bug(a), base[0])
print(f"  [measured] findMin comparing to nums[lo] wrong on {w}/4000; example {ex}")

# ---------- 162 Find Peak Element ----------
def findPeakElement(nums):
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] < nums[mid + 1]: lo = mid + 1   # uphill: a peak lies right
        else: hi = mid                               # downhill or equal: mid may be it
    return lo
chk("162.a", findPeakElement([1,2,3,1]), 2)
chk("162.b", findPeakElement([1,2,1,3,5,6,4]) in (1,5), True)
chk("162.c", findPeakElement([1]), 0)
bad=0
for _ in range(4000):
    a=[random.randint(0,8) for _ in range(random.randint(1,10))]
    # LC guarantees nums[i] != nums[i+1]
    a=[a[0]]+[v for i,v in enumerate(a[1:],1) if v!=a[i-1]]
    i=findPeakElement(a)
    L = a[i-1] if i>0 else -math.inf
    R = a[i+1] if i+1<len(a) else -math.inf
    if not (a[i]>L and a[i]>R): bad+=1
chk("162.random-is-a-peak", bad, 0)

# ---------- 852 Peak Index in a Mountain Array ----------
def peakIndexInMountainArray(arr):
    lo, hi = 0, len(arr) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if arr[mid] < arr[mid + 1]: lo = mid + 1
        else: hi = mid
    return lo
chk("852.a", peakIndexInMountainArray([0,1,0]), 1)
chk("852.b", peakIndexInMountainArray([0,2,1,0]), 1)
chk("852.c", peakIndexInMountainArray([0,10,5,2]), 1)

# ---------- 540 Single Element in a Sorted Array ----------
def singleNonDuplicate(nums):
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if mid % 2 == 1: mid -= 1          # force mid EVEN
        if nums[mid] == nums[mid + 1]: lo = mid + 2   # pairing intact -> single is right
        else: hi = mid
    return nums[lo]
chk("540.a", singleNonDuplicate([1,1,2,3,3,4,4,8,8]), 2)
chk("540.b", singleNonDuplicate([3,3,7,7,10,11,11]), 10)
chk("540.c", singleNonDuplicate([1]), 1)
bad=0
for _ in range(4000):
    n=random.randint(0,6)
    vals=sorted(random.sample(range(30), n+1))
    single=random.choice(vals)
    a=[]
    for v in vals:
        a += [v] if v==single else [v,v]
    if singleNonDuplicate(a)!=single: bad+=1
chk("540.random", bad, 0)

# ---------- 74 Search a 2D Matrix ----------
def searchMatrix(matrix, target):
    R, C = len(matrix), len(matrix[0])
    lo, hi = 0, R*C - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        v = matrix[mid // C][mid % C]           # flatten
        if v == target: return True
        if v < target: lo = mid + 1
        else: hi = mid - 1
    return False
M=[[1,3,5,7],[10,11,16,20],[23,30,34,60]]
chk("74.a", searchMatrix(M,3), True)
chk("74.b", searchMatrix(M,13), False)

# ---------- 240 Search a 2D Matrix II (staircase, NOT binary search) ----------
def searchMatrixII(matrix, target):
    r, c = 0, len(matrix[0]) - 1            # start top-RIGHT
    while r < len(matrix) and c >= 0:
        v = matrix[r][c]
        if v == target: return True
        if v > target: c -= 1
        else: r += 1
    return False
M2=[[1,4,7,11,15],[2,5,8,12,19],[3,6,9,16,22],[10,13,14,17,24],[18,21,23,26,30]]
chk("240.a", searchMatrixII(M2,5), True)
chk("240.b", searchMatrixII(M2,20), False)
bad=0
for _ in range(2000):
    R,C=random.randint(1,5),random.randint(1,5)
    m=[[0]*C for _ in range(R)]
    v=0
    for c in range(C):
        v=random.randint(0,3)
        for r in range(R):
            m[r][c]=v; v+=random.randint(0,2)
    for r in range(R): m[r].sort()
    for c in range(C):
        col=sorted(m[r][c] for r in range(R))
        for r in range(R): m[r][c]=col[r]
    for r in range(R): m[r].sort()
    t=random.randint(0,12)
    want=any(t in row for row in m)
    if searchMatrixII(m,t)!=want: bad+=1
chk("240.random", bad, 0)

# ---------- 69 Sqrt(x) ----------
def mySqrt(x):
    lo, hi = 0, x
    while lo <= hi:
        mid = (lo + hi) // 2
        if mid * mid <= x: lo = mid + 1
        else: hi = mid - 1
    return hi                     # hi is the last mid whose square was <= x
chk("69.a", mySqrt(4), 2)
chk("69.b", mySqrt(8), 2)
chk("69.c", mySqrt(0), 0)
chk("69.d", mySqrt(1), 1)
chk("69.all", all(mySqrt(v)==math.isqrt(v) for v in range(0,5000)), True)

# ---------- 875 Koko Eating Bananas (binary search on the ANSWER) ----------
def minEatingSpeed(piles, h):
    def hours(k): return sum((p + k - 1) // k for p in piles)   # ceil division
    lo, hi = 1, max(piles)
    while lo < hi:
        mid = (lo + hi) // 2
        if hours(mid) <= h: hi = mid          # feasible: try slower
        else: lo = mid + 1
    return lo
chk("875.a", minEatingSpeed([3,6,7,11],8), 4)
chk("875.b", minEatingSpeed([30,11,23,4,20],5), 30)
chk("875.c", minEatingSpeed([30,11,23,4,20],6), 23)
bad=0
for _ in range(2000):
    p=[random.randint(1,20) for _ in range(random.randint(1,6))]; h=random.randint(len(p),25)
    k=1
    while sum((v+k-1)//k for v in p) > h: k+=1
    if minEatingSpeed(p,h)!=k: bad+=1
chk("875.random-vs-linear-scan", bad, 0)

# ---------- 1011 Capacity To Ship Packages Within D Days ----------
def shipWithinDays(weights, days):
    def need(cap):
        d, cur = 1, 0
        for w in weights:
            if cur + w > cap: d += 1; cur = 0
            cur += w
        return d
    lo, hi = max(weights), sum(weights)
    while lo < hi:
        mid = (lo + hi) // 2
        if need(mid) <= days: hi = mid
        else: lo = mid + 1
    return lo
chk("1011.a", shipWithinDays([1,2,3,4,5,6,7,8,9,10],5), 15)
chk("1011.b", shipWithinDays([3,2,2,4,1,4],3), 6)
chk("1011.c", shipWithinDays([1,2,3,1,1],4), 3)
bad=0
for _ in range(1500):
    w=[random.randint(1,10) for _ in range(random.randint(1,8))]; d=random.randint(1,len(w))
    def need(cap):
        c,cur=1,0
        for x in w:
            if cur+x>cap: c+=1; cur=0
            cur+=x
        return c
    cap=max(w)
    while need(cap)>d: cap+=1
    if shipWithinDays(w,d)!=cap: bad+=1
chk("1011.random-vs-linear-scan", bad, 0)

# ---------- 410 Split Array Largest Sum (identical to 1011) ----------
def splitArray(nums, k):
    return shipWithinDays(nums, k)
chk("410.a", splitArray([7,2,5,10,8],2), 18)
chk("410.b", splitArray([1,2,3,4,5],2), 9)
chk("410.c", splitArray([1,4,4],3), 4)

# ---------- 1482 Minimum Number of Days to Make m Bouquets ----------
def minDays(bloomDay, m, k):
    if m * k > len(bloomDay): return -1
    def made(day):
        b = run = 0
        for d in bloomDay:
            if d <= day:
                run += 1
                if run == k: b += 1; run = 0
            else: run = 0
        return b
    lo, hi = min(bloomDay), max(bloomDay)
    while lo < hi:
        mid = (lo + hi) // 2
        if made(mid) >= m: hi = mid
        else: lo = mid + 1
    return lo
chk("1482.a", minDays([1,10,3,10,2],3,1), 3)
chk("1482.b", minDays([1,10,3,10,2],3,2), -1)
chk("1482.c", minDays([7,7,7,7,12,7,7],2,3), 12)

# ---------- 4 Median of Two Sorted Arrays ----------
def findMedianSortedArrays(A, B):
    if len(A) > len(B): A, B = B, A          # binary search on the SHORTER
    m, n = len(A), len(B)
    half = (m + n + 1) // 2
    lo, hi = 0, m
    while lo <= hi:
        i = (lo + hi) // 2                   # take i from A
        j = half - i                         # take j from B
        Aleft  = A[i-1] if i > 0 else -math.inf
        Aright = A[i]   if i < m else  math.inf
        Bleft  = B[j-1] if j > 0 else -math.inf
        Bright = B[j]   if j < n else  math.inf
        if Aleft <= Bright and Bleft <= Aright:
            if (m + n) % 2: return float(max(Aleft, Bleft))
            return (max(Aleft, Bleft) + min(Aright, Bright)) / 2
        if Aleft > Bright: hi = i - 1        # took too many from A
        else: lo = i + 1
    return 0.0
chk("4.a", findMedianSortedArrays([1,3],[2]), 2.0)
chk("4.b", findMedianSortedArrays([1,2],[3,4]), 2.5)
chk("4.c", findMedianSortedArrays([],[1]), 1.0)
chk("4.d", findMedianSortedArrays([2],[]), 2.0)
bad=0
for _ in range(4000):
    a=sorted(random.randint(0,20) for _ in range(random.randint(0,7)))
    b=sorted(random.randint(0,20) for _ in range(random.randint(0,7)))
    if not a and not b: continue
    merged=sorted(a+b); n=len(merged)
    want = float(merged[n//2]) if n%2 else (merged[n//2-1]+merged[n//2])/2
    if findMedianSortedArrays(a,b)!=want: bad+=1
chk("4.random-vs-merge", bad, 0)

# ---------- 287 Find the Duplicate Number, binary search on the VALUE ----------
def findDuplicate_bs(nums):
    lo, hi = 1, len(nums) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if sum(x <= mid for x in nums) > mid: hi = mid    # pigeonhole: dup is <= mid
        else: lo = mid + 1
    return lo
chk("287bs.a", findDuplicate_bs([1,3,4,2,2]), 2)
chk("287bs.b", findDuplicate_bs([3,1,3,4,2]), 3)
bad=0
for _ in range(2000):
    n=random.randint(1,8); base=list(range(1,n+1)); d=random.choice(base)
    arr=base+[d]; random.shuffle(arr)
    if findDuplicate_bs(arr)!=d: bad+=1
chk("287bs.random", bad, 0)

# ---------- 981 Time Based Key-Value Store ----------
class TimeMap:
    def __init__(self):
        self.d = {}                    # key -> (timestamps[], values[])
    def set(self, key, value, timestamp):
        if key not in self.d: self.d[key] = ([], [])
        self.d[key][0].append(timestamp); self.d[key][1].append(value)
    def get(self, key, timestamp):
        if key not in self.d: return ""
        ts, vs = self.d[key]
        i = bisect.bisect_right(ts, timestamp) - 1     # last ts <= timestamp
        return vs[i] if i >= 0 else ""
tm=TimeMap(); tm.set("foo","bar",1)
chk("981.a", tm.get("foo",1), "bar")
chk("981.b", tm.get("foo",3), "bar")
tm.set("foo","bar2",4)
chk("981.c", tm.get("foo",4), "bar2")
chk("981.d", tm.get("foo",5), "bar2")
chk("981.e", tm.get("foo",0), "")
chk("981.f", tm.get("nope",1), "")

# ---------- 528 Random Pick with Weight ----------
class RandomPick:
    def __init__(self, w):
        self.pre = []
        s = 0
        for x in w: s += x; self.pre.append(s)
        self.total = s
    def pickIndex(self):
        t = random.randint(1, self.total)
        return bisect.bisect_left(self.pre, t)
rp = RandomPick([1,3])
from collections import Counter
c = Counter(rp.pickIndex() for _ in range(40000))
chk("528.range", set(c) <= {0,1}, True)
chk("528.ratio", abs(c[1]/40000 - 0.75) < 0.02, True)
rp1 = RandomPick([1]); chk("528.single", set(rp1.pickIndex() for _ in range(100)), {0})

# ---------- 658 Find K Closest Elements ----------
def findClosestElements(arr, k, x):
    lo, hi = 0, len(arr) - k              # search over WINDOW START positions
    while lo < hi:
        mid = (lo + hi) // 2
        if x - arr[mid] > arr[mid + k] - x: lo = mid + 1
        else: hi = mid
    return arr[lo:lo+k]
chk("658.a", findClosestElements([1,2,3,4,5],4,3), [1,2,3,4])
chk("658.b", findClosestElements([1,2,3,4,5],4,-1), [1,2,3,4])
chk("658.c", findClosestElements([1,1,2,3,4,5],4,-1), [1,1,2,3])
def bf658(arr,k,x):
    return sorted(sorted(arr, key=lambda v:(abs(v-x), v))[:k])
bad=0
for _ in range(3000):
    a=sorted(random.randint(0,15) for _ in range(random.randint(1,9)))
    k=random.randint(1,len(a)); x=random.randint(-2,17)
    if findClosestElements(a,k,x)!=bf658(a,k,x): bad+=1
chk("658.random-vs-bruteforce", bad, 0)

# ---------- 493 Reverse Pairs (merge sort) ----------
def reversePairs(nums):
    def sort_count(a):
        if len(a) < 2: return a, 0
        mid = len(a)//2
        L, cl = sort_count(a[:mid]); R, cr = sort_count(a[mid:])
        cnt = cl + cr
        j = 0
        for x in L:                              # count BEFORE merging
            while j < len(R) and x > 2*R[j]: j += 1
            cnt += j
        # merge
        out=[]; i=k=0
        while i < len(L) and k < len(R):
            if L[i] <= R[k]: out.append(L[i]); i+=1
            else: out.append(R[k]); k+=1
        out += L[i:] + R[k:]
        return out, cnt
    return sort_count(nums)[1]
chk("493.a", reversePairs([1,3,2,3,1]), 2)
chk("493.b", reversePairs([2,4,3,5,1]), 3)
bad=0
for _ in range(2000):
    a=[random.randint(-5,5) for _ in range(random.randint(0,9))]
    want=sum(1 for i in range(len(a)) for j in range(i+1,len(a)) if a[i]>2*a[j])
    if reversePairs(a)!=want: bad+=1
chk("493.random-vs-bruteforce", bad, 0)

# ---------- 1268 Search Suggestions System ----------
def suggestedProducts(products, searchWord):
    products.sort()
    res = []; prefix = ""
    lo = 0
    for c in searchWord:
        prefix += c
        lo = bisect.bisect_left(products, prefix, lo)      # narrow the start each step
        res.append([p for p in products[lo:lo+3] if p.startswith(prefix)])
    return res
chk("1268.a", suggestedProducts(["mobile","mouse","moneypot","monitor","mousepad"],"mouse"),
    [["mobile","moneypot","monitor"],["mobile","moneypot","monitor"],
     ["mouse","mousepad"],["mouse","mousepad"],["mouse","mousepad"]])
chk("1268.b", suggestedProducts(["havana"],"havana"),
    [["havana"]]*6)
chk("1268.c", suggestedProducts(["bags","baggage","banner","box","cloths"],"bags"),
    [["baggage","bags","banner"],["baggage","bags","banner"],["baggage","bags"],["bags"]])

# ---------- the overflow note ----------
print(f"  [measured] Python has no int overflow: (2**62 + 2**62)//2 = {(2**62 + 2**62)//2} == 2**62 -> {(2**62+2**62)//2 == 2**62}")

print(f"\n  binary search: {sum(g for _,g in OK)}/{len(OK)} checks pass")
assert all(g for _,g in OK), "FAILURES ABOVE"
