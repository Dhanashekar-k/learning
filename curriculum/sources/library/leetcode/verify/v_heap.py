"""VERIFY: heaps / intervals doc."""
import random, heapq
from collections import Counter, defaultdict
OK=[]
def chk(n,g,w):
    ok=g==w; OK.append((n,ok))
    if not ok: print(f"  FAIL {n}: got {g!r} want {w!r}")

# ---------- 215 Kth Largest Element in an Array ----------
def findKthLargest(nums, k):
    h = []                               # MIN-heap of size k
    for x in nums:
        heapq.heappush(h, x)
        if len(h) > k: heapq.heappop(h)  # evict the smallest
    return h[0]
chk("215.a", findKthLargest([3,2,1,5,6,4],2), 5)
chk("215.b", findKthLargest([3,2,3,1,2,4,5,5,6],4), 4)
def quickselect(nums, k):
    """kth LARGEST == index n-k in ascending order"""
    a = nums[:]; target = len(a) - k
    lo, hi = 0, len(a) - 1
    while True:
        p = random.randint(lo, hi)
        a[p], a[hi] = a[hi], a[p]
        store = lo
        for i in range(lo, hi):
            if a[i] < a[hi]:
                a[i], a[store] = a[store], a[i]; store += 1
        a[store], a[hi] = a[hi], a[store]
        if store == target: return a[store]
        if store < target: lo = store + 1
        else: hi = store - 1
chk("215.qs.a", quickselect([3,2,1,5,6,4],2), 5)
bad=0
for _ in range(3000):
    a=[random.randint(-9,9) for _ in range(random.randint(1,10))]; k=random.randint(1,len(a))
    want=sorted(a)[-k]
    if findKthLargest(a,k)!=want or quickselect(a,k)!=want: bad+=1
chk("215.random-both", bad, 0)

# ---------- 347 Top K Frequent, heap variant ----------
def topKFrequent_heap(nums, k):
    c = Counter(nums)
    return [v for v, _ in heapq.nlargest(k, c.items(), key=lambda kv: kv[1])]
chk("347h.a", sorted(topKFrequent_heap([1,1,1,2,2,3],2)), [1,2])
chk("347h.b", topKFrequent_heap([1],1), [1])

# ---------- 973 K Closest Points to Origin ----------
def kClosest(points, k):
    h = []                                    # MAX-heap by negating
    for x, y in points:
        heapq.heappush(h, (-(x*x + y*y), x, y))
        if len(h) > k: heapq.heappop(h)
    return [[x, y] for _, x, y in h]
chk("973.a", kClosest([[1,3],[-2,2]],1), [[-2,2]])
chk("973.b", sorted(kClosest([[3,3],[5,-1],[-2,4]],2)), sorted([[3,3],[-2,4]]))
bad=0
for _ in range(2000):
    pts=[[random.randint(-9,9),random.randint(-9,9)] for _ in range(random.randint(1,8))]
    k=random.randint(1,len(pts))
    got=sorted(x*x+y*y for x,y in kClosest([p[:] for p in pts],k))
    want=sorted(x*x+y*y for x,y in pts)[:k]
    if got!=want: bad+=1
chk("973.random", bad, 0)

# ---------- 703 Kth Largest Element in a Stream ----------
class KthLargest:
    def __init__(self, k, nums):
        self.k = k; self.h = nums[:]
        heapq.heapify(self.h)
        while len(self.h) > k: heapq.heappop(self.h)
    def add(self, val):
        heapq.heappush(self.h, val)
        if len(self.h) > self.k: heapq.heappop(self.h)
        return self.h[0]
kl=KthLargest(3,[4,5,8,2])
chk("703.a", [kl.add(v) for v in [3,5,10,9,4]], [4,5,5,8,8])

# ---------- 295 Find Median from Data Stream (two heaps) ----------
class MedianFinder:
    def __init__(self):
        self.lo = []      # MAX-heap (negated) -- the smaller half
        self.hi = []      # MIN-heap           -- the larger half
    def addNum(self, num):
        heapq.heappush(self.lo, -num)                    # always into lo first
        heapq.heappush(self.hi, -heapq.heappop(self.lo)) # move lo's max to hi
        if len(self.hi) > len(self.lo):                  # rebalance: lo may be 1 bigger
            heapq.heappush(self.lo, -heapq.heappop(self.hi))
    def findMedian(self):
        if len(self.lo) > len(self.hi): return float(-self.lo[0])
        return (-self.lo[0] + self.hi[0]) / 2
mf=MedianFinder(); mf.addNum(1); mf.addNum(2)
chk("295.a", mf.findMedian(), 1.5); mf.addNum(3)
chk("295.b", mf.findMedian(), 2.0)
bad=0
for _ in range(600):
    m=MedianFinder(); seen=[]
    for _ in range(random.randint(1,12)):
        v=random.randint(-9,9); m.addNum(v); seen.append(v)
        s=sorted(seen); n=len(s)
        want=float(s[n//2]) if n%2 else (s[n//2-1]+s[n//2])/2
        if m.findMedian()!=want: bad+=1; break
chk("295.random-stream", bad, 0)

# ---------- 23 Merge k Sorted Lists ----------
class ListNode:
    def __init__(self, val=0, nxt=None): self.val=val; self.next=nxt
def build(a):
    head=None
    for v in reversed(a): head=ListNode(v,head)
    return head
def unroll(h):
    out=[]
    while h: out.append(h.val); h=h.next
    return out
def mergeKLists(lists):
    h = []
    for i, node in enumerate(lists):
        if node: heapq.heappush(h, (node.val, i, node))   # i breaks ties: nodes aren't comparable
    dummy = tail = ListNode()
    while h:
        _, i, node = heapq.heappop(h)
        tail.next = node; tail = node
        if node.next: heapq.heappush(h, (node.next.val, i, node.next))
    tail.next = None
    return dummy.next
chk("23.a", unroll(mergeKLists([build([1,4,5]),build([1,3,4]),build([2,6])])), [1,1,2,3,4,4,5,6])
chk("23.b", unroll(mergeKLists([])), [])
chk("23.c", unroll(mergeKLists([None])), [])
bad=0
for _ in range(1500):
    ls=[sorted(random.randint(0,9) for _ in range(random.randint(0,5))) for _ in range(random.randint(0,5))]
    got=unroll(mergeKLists([build(x) if x else None for x in ls]))
    if got!=sorted(v for x in ls for v in x): bad+=1
chk("23.random", bad, 0)

# ---------- 621 Task Scheduler ----------
def leastInterval(tasks, n):
    c = Counter(tasks)
    mx = max(c.values())
    ties = sum(1 for v in c.values() if v == mx)
    return max(len(tasks), (mx - 1) * (n + 1) + ties)
chk("621.a", leastInterval(["A","A","A","B","B","B"],2), 8)
chk("621.b", leastInterval(["A","C","A","B","D","B"],1), 6)
chk("621.c", leastInterval(["A","A","A","B","B","B"],0), 6)
chk("621.d", leastInterval(["A","A","A","A","A","A","B","C","D","E","F","G"],2), 16)
def leastInterval_heap(tasks, n):
    """the simulation, as a cross-check"""
    from collections import deque
    c = Counter(tasks)
    h = [-v for v in c.values()]; heapq.heapify(h)
    q = deque()                 # (ready_time, remaining_count)
    t = 0
    while h or q:
        t += 1
        if h:
            cnt = heapq.heappop(h) + 1
            if cnt: q.append((t + n, cnt))
        if q and q[0][0] == t:
            heapq.heappush(h, q.popleft()[1])
    return t
bad=0
for _ in range(2000):
    ts=[random.choice("ABCDE") for _ in range(random.randint(1,12))]; n=random.randint(0,4)
    if leastInterval(ts,n)!=leastInterval_heap(ts,n): bad+=1
chk("621.formula-vs-simulation", bad, 0)

# ---------- 767 Reorganize String ----------
def reorganizeString(s):
    c = Counter(s); n = len(s)
    if max(c.values()) > (n + 1) // 2: return ""
    h = [(-v, ch) for ch, v in c.items()]; heapq.heapify(h)
    out = []
    while len(h) > 1:
        v1, c1 = heapq.heappop(h); v2, c2 = heapq.heappop(h)
        out.append(c1); out.append(c2)
        if v1 + 1: heapq.heappush(h, (v1 + 1, c1))
        if v2 + 1: heapq.heappush(h, (v2 + 1, c2))
    if h: out.append(h[0][1])           # the single leftover, count must be 1
    return "".join(out)
chk("767.a", reorganizeString("aab") in ("aba",), True)
chk("767.b", reorganizeString("aaab"), "")
bad=0
for _ in range(3000):
    s="".join(random.choice("abc") for _ in range(random.randint(1,10)))
    r=reorganizeString(s)
    c=Counter(s); feasible = max(c.values()) <= (len(s)+1)//2
    if not feasible:
        if r!="": bad+=1
    else:
        if Counter(r)!=c or any(r[i]==r[i+1] for i in range(len(r)-1)): bad+=1
chk("767.random-valid-or-empty", bad, 0)

# ---------- 56 Merge Intervals ----------
def merge_intervals(intervals):
    intervals.sort(key=lambda x: x[0])          # sort by START
    out = []
    for s, e in intervals:
        if out and s <= out[-1][1]: out[-1][1] = max(out[-1][1], e)
        else: out.append([s, e])
    return out
chk("56.a", merge_intervals([[1,3],[2,6],[8,10],[15,18]]), [[1,6],[8,10],[15,18]])
chk("56.b", merge_intervals([[1,4],[4,5]]), [[1,5]])
chk("56.c", merge_intervals([[1,4],[2,3]]), [[1,4]])
def bf56(iv):
    """transitive-closure merge: repeatedly fuse any two overlapping intervals"""
    cur=[x[:] for x in iv]; changed=True
    while changed:
        changed=False
        for i in range(len(cur)):
            for j in range(i+1,len(cur)):
                a,b=cur[i],cur[j]
                if a[0]<=b[1] and b[0]<=a[1]:          # closed intervals overlap
                    cur[i]=[min(a[0],b[0]),max(a[1],b[1])]; cur.pop(j)
                    changed=True; break
            if changed: break
    return sorted(cur)
bad=0
for _ in range(3000):
    iv=[]
    for _ in range(random.randint(1,6)):
        s=random.randint(0,10); iv.append([s, s+random.randint(0,4)])
    if merge_intervals([x[:] for x in iv])!=bf56(iv): bad+=1
chk("56.random-vs-pointset", bad, 0)
# the trap: sorting by END
def merge_byend(intervals):
    intervals.sort(key=lambda x: x[1])
    out=[]
    for s,e in intervals:
        if out and s<=out[-1][1]: out[-1][1]=max(out[-1][1],e)
        else: out.append([s,e])
    return out
w=0; ex=None
for _ in range(3000):
    iv=[]
    for _ in range(random.randint(1,5)):
        s=random.randint(0,8); iv.append([s, s+random.randint(0,3)])
    if merge_byend([x[:] for x in iv])!=bf56(iv):
        w+=1
        if ex is None: ex=([x[:] for x in iv], merge_byend([x[:] for x in iv]), bf56(iv))
print(f"  [measured] 56 sorted by END wrong on {w}/3000; example {ex}")

# ---------- 57 Insert Interval ----------
def insert_interval(intervals, newInterval):
    out = []; i = 0; n = len(intervals)
    s, e = newInterval
    while i < n and intervals[i][1] < s:          # strictly before
        out.append(intervals[i]); i += 1
    while i < n and intervals[i][0] <= e:         # overlapping
        s = min(s, intervals[i][0]); e = max(e, intervals[i][1]); i += 1
    out.append([s, e])
    out.extend(intervals[i:])
    return out
chk("57.a", insert_interval([[1,3],[6,9]],[2,5]), [[1,5],[6,9]])
chk("57.b", insert_interval([[1,2],[3,5],[6,7],[8,10],[12,16]],[4,8]), [[1,2],[3,10],[12,16]])
chk("57.c", insert_interval([],[5,7]), [[5,7]])
bad=0
for _ in range(3000):
    base=merge_intervals([[s:=random.randint(0,10), s+random.randint(0,3)] for _ in range(random.randint(0,5))])
    ns=random.randint(0,10); ni=[ns, ns+random.randint(0,4)]
    if insert_interval([x[:] for x in base], ni)!=merge_intervals([x[:] for x in base]+[ni[:]]): bad+=1
chk("57.random-vs-merge", bad, 0)

# ---------- 252 / 253 Meeting Rooms I & II ----------
def canAttendMeetings(intervals):
    intervals.sort()
    return all(intervals[i][1] <= intervals[i+1][0] for i in range(len(intervals)-1))
chk("252.a", canAttendMeetings([[0,30],[5,10],[15,20]]), False)
chk("252.b", canAttendMeetings([[7,10],[2,4]]), True)

def minMeetingRooms(intervals):
    if not intervals: return 0
    starts = sorted(i[0] for i in intervals)
    ends   = sorted(i[1] for i in intervals)
    rooms = best = 0; j = 0
    for s in starts:
        while j < len(ends) and ends[j] <= s:      # <= : a room freed exactly at s is reusable
            j += 1; rooms -= 1
        rooms += 1; best = max(best, rooms)
    return best
def minMeetingRooms_heap(intervals):
    if not intervals: return 0
    intervals.sort()
    h = []
    for s, e in intervals:
        if h and h[0] <= s: heapq.heappop(h)
        heapq.heappush(h, e)
    return len(h)
chk("253.a", minMeetingRooms([[0,30],[5,10],[15,20]]), 2)
chk("253.b", minMeetingRooms([[7,10],[2,4]]), 1)
chk("253.c", minMeetingRooms([]), 0)
def bf253(iv):
    if not iv: return 0
    pts=sorted(set([x for s,e in iv for x in (s,e)]))
    best=0
    for i in range(len(pts)-1):
        m=(pts[i]+pts[i+1])/2
        best=max(best, sum(1 for s,e in iv if s<=m<e))
    return best
bad=0
for _ in range(3000):
    iv=[[s:=random.randint(0,10), s+random.randint(1,4)] for _ in range(random.randint(0,6))]
    w1=minMeetingRooms([x[:] for x in iv]); w2=minMeetingRooms_heap([x[:] for x in iv])
    if w1!=bf253(iv) or w2!=bf253(iv): bad+=1
chk("253.random-both-vs-sweep", bad, 0)

# ---------- 435 Non-overlapping Intervals ----------
def eraseOverlapIntervals(intervals):
    intervals.sort(key=lambda x: x[1])          # sort by END -- the greedy that works
    keep = 0; last = float('-inf')
    for s, e in intervals:
        if s >= last: keep += 1; last = e
    return len(intervals) - keep
chk("435.a", eraseOverlapIntervals([[1,2],[2,3],[3,4],[1,3]]), 1)
chk("435.b", eraseOverlapIntervals([[1,2],[1,2],[1,2]]), 2)
chk("435.c", eraseOverlapIntervals([[1,2],[2,3]]), 0)
import itertools
def bf435(iv):
    n=len(iv)
    for keep in range(n,-1,-1):
        for sub in itertools.combinations(iv,keep):
            s=sorted(sub)
            if all(s[i][1]<=s[i+1][0] for i in range(len(s)-1)): return n-keep
    return n
bad=0
for _ in range(1200):
    iv=[[s:=random.randint(0,8), s+random.randint(1,3)] for _ in range(random.randint(0,7))]
    if eraseOverlapIntervals([x[:] for x in iv])!=bf435(iv): bad+=1
chk("435.random-vs-bruteforce", bad, 0)
# the trap: sorting by START
def eoi_bystart(iv):
    iv.sort(); keep=0; last=float('-inf')
    for s,e in iv:
        if s>=last: keep+=1; last=e
    return len(iv)-keep
w=0; ex=None
for _ in range(1200):
    iv=[[s:=random.randint(0,8), s+random.randint(1,3)] for _ in range(random.randint(1,6))]
    if eoi_bystart([x[:] for x in iv])!=bf435(iv):
        w+=1
        if ex is None: ex=([x[:] for x in iv], eoi_bystart([x[:] for x in iv]), bf435(iv))
print(f"  [measured] 435 sorted by START wrong on {w}/1200; example {ex}")

# ---------- 986 Interval List Intersections ----------
def intervalIntersection(A, B):
    i = j = 0; out = []
    while i < len(A) and j < len(B):
        lo = max(A[i][0], B[j][0])
        hi = min(A[i][1], B[j][1])
        if lo <= hi: out.append([lo, hi])
        if A[i][1] < B[j][1]: i += 1              # advance whichever ENDS first
        else: j += 1
    return out
chk("986.a", intervalIntersection([[0,2],[5,10],[13,23],[24,25]],[[1,5],[8,12],[15,24],[25,26]]),
    [[1,2],[5,5],[8,10],[15,23],[24,24],[25,25]])
chk("986.b", intervalIntersection([[1,3],[5,9]],[]), [])

# ---------- 1094 Car Pooling (sweep line) ----------
def carPooling(trips, capacity):
    delta = defaultdict(int)
    for num, s, e in trips:
        delta[s] += num; delta[e] -= num      # drop-off frees the seat AT e
    cur = 0
    for t in sorted(delta):
        cur += delta[t]
        if cur > capacity: return False
    return True
chk("1094.a", carPooling([[2,1,5],[3,3,7]],4), False)
chk("1094.b", carPooling([[2,1,5],[3,3,7]],5), True)
chk("1094.c", carPooling([[2,1,5],[3,5,7]],3), True)

# ---------- 1353 Maximum Number of Events That Can Be Attended ----------
def maxEvents(events):
    events.sort()
    h = []; i = 0; n = len(events); day = 0; count = 0
    while i < n or h:
        if not h: day = max(day, events[i][0])
        while i < n and events[i][0] <= day:
            heapq.heappush(h, events[i][1]); i += 1     # heap of END days
        while h and h[0] < day: heapq.heappop(h)        # expired
        if h:
            heapq.heappop(h); count += 1; day += 1
    return count
chk("1353.a", maxEvents([[1,2],[2,3],[3,4]]), 3)
chk("1353.b", maxEvents([[1,2],[2,3],[3,4],[1,2]]), 4)

# ---------- 1834 / 1642-style: 1851 skipped; 253 covers the sweep ----------

# ---------- 632 Smallest Range Covering Elements from K Lists ----------
def smallestRange(nums):
    h = [(row[0], i, 0) for i, row in enumerate(nums)]
    heapq.heapify(h)
    hi = max(row[0] for row in nums)
    best = [h[0][0], hi]
    while True:
        lo, i, j = heapq.heappop(h)
        if hi - lo < best[1] - best[0]: best = [lo, hi]
        if j + 1 == len(nums[i]): return best      # a list is exhausted -> stop
        nxt = nums[i][j+1]
        hi = max(hi, nxt)
        heapq.heappush(h, (nxt, i, j+1))
chk("632.a", smallestRange([[4,10,15,24,26],[0,9,12,20],[5,18,22,30]]), [20,24])
chk("632.b", smallestRange([[1,2,3],[1,2,3],[1,2,3]]), [1,1])

# ---------- 1235 Maximum Profit in Job Scheduling ----------
import bisect
def jobScheduling(startTime, endTime, profit):
    jobs = sorted(zip(endTime, startTime, profit))
    ends = [0]; dp = [0]                          # dp[i] = best profit using jobs ending <= ends[i]
    for e, s, p in jobs:
        i = bisect.bisect_right(ends, s) - 1       # last job that finishes by s
        cand = dp[i] + p
        if cand > dp[-1]:
            ends.append(e); dp.append(cand)
    return dp[-1]
chk("1235.a", jobScheduling([1,2,3,3],[3,4,5,6],[50,10,40,70]), 120)
chk("1235.b", jobScheduling([1,2,3,4,6],[3,5,10,6,9],[20,20,100,70,60]), 150)
chk("1235.c", jobScheduling([1,1,1],[2,3,4],[5,6,4]), 6)
def bf1235(s,e,p):
    n=len(s); best=0
    for mask in range(1<<n):
        sel=[(s[i],e[i],p[i]) for i in range(n) if mask>>i & 1]
        sel.sort()
        if all(sel[i][1]<=sel[i+1][0] for i in range(len(sel)-1)):
            best=max(best,sum(x[2] for x in sel))
    return best
bad=0
for _ in range(600):
    n=random.randint(0,8)
    s=[random.randint(0,8) for _ in range(n)]; e=[s[i]+random.randint(1,4) for i in range(n)]
    p=[random.randint(1,20) for _ in range(n)]
    if jobScheduling(s[:],e[:],p[:])!=bf1235(s,e,p): bad+=1
chk("1235.random-vs-bruteforce", bad, 0)

# ---------- heapq facts worth measuring ----------
import time
a=[random.randint(0,10**6) for _ in range(300000)]
t=time.perf_counter(); h=a[:]; heapq.heapify(h); t_heapify=time.perf_counter()-t
t=time.perf_counter(); h2=[]; [heapq.heappush(h2,x) for x in a]; t_push=time.perf_counter()-t
t=time.perf_counter(); sorted(a); t_sort=time.perf_counter()-t
print(f"  [measured] n=300,000: heapify {t_heapify*1000:.0f}ms (O(n)), "
      f"n pushes {t_push*1000:.0f}ms (O(n log n)), sorted() {t_sort*1000:.0f}ms")
print(f"  [measured] heapq is a MIN-heap; max-heap = push -x. heapq.nlargest(k, it) is O(n log k).")

print(f"\n  heaps/intervals: {sum(g for _,g in OK)}/{len(OK)} checks pass")
assert all(g for _,g in OK), "FAILURES ABOVE"
