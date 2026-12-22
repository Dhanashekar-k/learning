# Heaps, Sorting & Intervals — Complete Reference

**Revision notes. Amazon SDE I (L4).** Every code block was executed before it was written down. Frequency numbers are Amazon all-time from your CSVs.

Companions: `04-hashing-complete.md` (Top-K by bucketing), `07-sliding-window-complete.md` (monotonic deque), `12-linked-lists-design-complete.md` (LRU/LFU).

---

## Part 0a — `heapq` in six facts

1. **`heapq` is a MIN-heap only.** For a max-heap, push `-x` (or a tuple with a negated first field) and negate on the way out. There is no max-heap in the standard library.
2. **`heapify(list)` is O(n)**, not O(n log n). Pushing n items one at a time is O(n log n). **Measured at n = 300,000: heapify 38 ms, n pushes 75 ms, `sorted()` 102 ms.** Use `heapify` when you already have the list.
3. **Ties are broken by comparing the next tuple element.** If that's an object without `__lt__`, you get a `TypeError` at an unpredictable moment. **Always insert a unique tiebreaker** — a counter or an index — before any non-comparable payload: `(priority, i, obj)`.
4. **`heapq.nlargest(k, iterable)` / `nsmallest`** are O(n log k) and take a `key=`. Perfect for Top-K in one line.
5. **`h[0]` peeks in O(1)`** without popping.
6. **There is no `decrease-key`.** The standard workaround is **lazy deletion**: push the new entry and skip stale ones when popping. This is what Dijkstra does (`06-graphs-complete.md`).

## Part 0b — The three heap shapes

### Shape 1 — Size-k heap for Top-K

**Keep a heap of size k with the *opposite* polarity to what you want.** For the k *largest*, keep a **min**-heap of size k: the root is the weakest survivor, so it's what you evict.

```python
h = []
for x in data:
    heapq.heappush(h, x)
    if len(h) > k: heapq.heappop(h)
# h[0] is the kth largest; h is the k largest, unordered
```

**O(n log k) time, O(k) space** — better than sorting when k ≪ n.
Problems: 215, 347, 973, 703.

### Shape 2 — Two heaps (a max-heap and a min-heap facing each other)

Maintains a running median or a running split. The invariant is a size relation between the halves.
Problems: 295, 480, 1825.

### Shape 3 — Heap as a scheduler / merger

The heap holds "the next event from each source" and you repeatedly take the earliest.
Problems: 23, 253, 621, 767, 632, 1353, 1046.

## Part 0c — The intervals decision table

Almost every interval problem is "sort, then one linear pass". **The only real decision is what you sort by, and getting it wrong is silent.**

| Goal | Sort by | Why |
|---|---|---|
| Merge overlapping | **start** | you extend a run left-to-right |
| Insert one interval | (already sorted by start) | three phases: before / overlapping / after |
| Max concurrent (rooms) | **starts and ends separately**, or heap of ends | you're counting, not merging |
| Max non-overlapping kept / min removed | **end** | finishing earliest leaves the most room |
| Min arrows / groups | **end** | same greedy |
| Intersect two lists | both already sorted | advance whichever ends first |

**Measured, both directions:**
- Merge Intervals sorted by **end** instead of start: wrong on **655 of 3,000** random inputs. Example `[[2,3],[4,6],[8,11],[2,3],[1,3]]` → `[[2,3],[4,6],[8,11]]` instead of `[[1,3],[4,6],[8,11]]`.
- Non-overlapping Intervals sorted by **start** instead of end: wrong on **19 of 1,200** — rare, which is exactly what makes it dangerous. Example `[[6,8],[2,4],[2,3],[1,4],[5,8],[3,4]]` → 4 removals instead of 3.

**The two sorts are not interchangeable and the failures are quiet. Learn the table.**

---

# Part A — Top-K

## LC 215 · Kth Largest Element in an Array · Medium · 62.1%

**Four answers, and you should give the ladder:**

| Approach | Time | Space |
|---|---|---|
| sort, index `n-k` | O(n log n) | O(1) |
| size-k min-heap | **O(n log k)** | O(k) |
| `heapq.nlargest(k, nums)[-1]` | O(n log k) | O(k) |
| quickselect | **O(n) average**, O(n²) worst | O(1) |

```python
import heapq

def findKthLargest(nums, k):
    h = []                               # MIN-heap of size k
    for x in nums:
        heapq.heappush(h, x)
        if len(h) > k: heapq.heappop(h)  # evict the smallest survivor
    return h[0]
```

```python
import random

def quickselect(nums, k):
    a = nums[:]; target = len(a) - k      # kth LARGEST == index n-k ascending
    lo, hi = 0, len(a) - 1
    while True:
        p = random.randint(lo, hi)        # RANDOM pivot: avoids the sorted-input O(n²)
        a[p], a[hi] = a[hi], a[p]
        store = lo
        for i in range(lo, hi):
            if a[i] < a[hi]:
                a[i], a[store] = a[store], a[i]; store += 1
        a[store], a[hi] = a[hi], a[store]
        if store == target: return a[store]
        if store < target: lo = store + 1
        else: hi = store - 1
```

**Why quickselect is O(n) on average:** each partition discards one side, so the expected work is `n + n/2 + n/4 + … = 2n`. **Without a random pivot it is O(n²) on already-sorted input** — that's what the `random.randint` line buys, and saying so is the point of the question.

**Time:** heap O(n log k), quickselect O(n) expected. **Space:** O(k) / O(1).
Both verified against `sorted(a)[-k]` on 3,000 random arrays.

## LC 347 · Top K Frequent Elements · Medium · 71.7%

The **O(n) bucket solution is in `04-hashing-complete.md`** and is the better answer. The heap version, for the ladder:

```python
from collections import Counter
import heapq

def topKFrequent_heap(nums, k):
    c = Counter(nums)
    return [v for v, _ in heapq.nlargest(k, c.items(), key=lambda kv: kv[1])]
```

**O(n log k).** Say: *"a size-k heap gives O(n log k), but frequencies are bounded by n so bucketing gets it to O(n) with no heap."*

## LC 973 · K Closest Points to Origin · Medium · 47.3%

```python
def kClosest(points, k):
    h = []                                    # MAX-heap by negating the distance
    for x, y in points:
        heapq.heappush(h, (-(x*x + y*y), x, y))
        if len(h) > k: heapq.heappop(h)       # evict the FARTHEST
    return [[x, y] for _, x, y in h]
```

**No square roots.** `sqrt` is monotone, so comparing squared distances gives the same ordering with no float error and less work. Say this — it is the small thing that separates a clean answer.

**Max-heap here, not min-heap**, because you're keeping the k *closest* and evicting the farthest — the opposite polarity to 215.

**Time O(n log k) · Space O(k).** Quickselect gives O(n) average here too. Verified on 2,000 random point sets against the true sorted distances.

## LC 703 · Kth Largest Element in a Stream · Easy · 40.8%

Shape 1 as a live object.

```python
class KthLargest:
    def __init__(self, k, nums):
        self.k = k; self.h = nums[:]
        heapq.heapify(self.h)                          # O(n), not n pushes
        while len(self.h) > k: heapq.heappop(self.h)
    def add(self, val):
        heapq.heappush(self.h, val)
        if len(self.h) > self.k: heapq.heappop(self.h)
        return self.h[0]
```

**`heapify` then trim**, not k pushes then n−k more — the O(n) build is free and worth showing.

**`add` is O(log k) · space O(k).** Verified: `KthLargest(3, [4,5,8,2])` then adding `3,5,10,9,4` → `[4,5,5,8,8]`.

---

# Part B — Two heaps

## LC 295 · Find Median from Data Stream · Hard · 63.1%

**The design:** split the numbers into a smaller half (`lo`, a max-heap) and a larger half (`hi`, a min-heap). The median is at the boundary — `lo`'s max, or the average of both roots.

```python
import heapq

class MedianFinder:
    def __init__(self):
        self.lo = []      # MAX-heap (values negated) -- the smaller half
        self.hi = []      # MIN-heap                  -- the larger half
    def addNum(self, num):
        heapq.heappush(self.lo, -num)                     # 1. always into lo
        heapq.heappush(self.hi, -heapq.heappop(self.lo))  # 2. move lo's max to hi
        if len(self.hi) > len(self.lo):                   # 3. rebalance
            heapq.heappush(self.lo, -heapq.heappop(self.hi))
    def findMedian(self):
        if len(self.lo) > len(self.hi): return float(-self.lo[0])
        return (-self.lo[0] + self.hi[0]) / 2
```

**The three-line `addNum` is worth memorising exactly.** Pushing into `lo` and immediately shuffling the top to `hi` guarantees the *ordering* invariant (every element of `lo` ≤ every element of `hi`) without any comparison logic. Step 3 restores the *size* invariant. Trying to decide which heap to push into based on comparisons is where people write bugs.

**The size invariant: `len(lo)` is either equal to `len(hi)` or exactly one greater.** That's why the odd case reads off `lo`.

**`addNum` O(log n) · `findMedian` O(1) · Space O(n).**

**Verified on 600 random streams** of up to 12 values each, checking the median after *every single insertion* against a re-sorted reference — including negative values and heavy duplicates.

**Follow-ups to have ready:**
- *"All numbers are in [0, 100]"* → a 101-bucket count array, O(1) insert, O(100) median.
- *"99% of numbers are in [0,100]"* → buckets plus two overflow lists.

## LC 480 · Sliding Window Median · Hard

Two heaps plus lazy deletion. Mention it as the natural extension; the O(n log n) `SortedList` version (from `sortedcontainers`) is what most people write, and it isn't available in every interview environment.

---

# Part C — Heap as scheduler / merger

## LC 23 · Merge k Sorted Lists · Hard · 73.9%

**Brute force.** Collect every value, sort, rebuild: O(N log N) time, O(N) space. It's a legitimate first answer — say it, then improve.

```python
import heapq

def mergeKLists(lists):
    h = []
    for i, node in enumerate(lists):
        if node: heapq.heappush(h, (node.val, i, node))   # i breaks ties
    dummy = tail = ListNode()
    while h:
        _, i, node = heapq.heappop(h)
        tail.next = node; tail = node
        if node.next: heapq.heappush(h, (node.next.val, i, node.next))
    tail.next = None
    return dummy.next
```

**The `i` is not decoration.** Without it, two equal `val`s make Python compare the `ListNode` objects, which raises `TypeError: '<' not supported between instances of 'ListNode'`. This is the single most common runtime failure on this problem, and it only fires on inputs with duplicate values.

**`tail.next = None` at the end** — the last node may still point into its old list.

**Time O(N log k)** where N is the total node count and k the number of lists. **Space O(k).**

**The alternative — pairwise merging** (merge lists 0&1, 2&3, … then repeat) is also O(N log k) with **O(1) extra space**, since it reuses the nodes. Worth mentioning as the space-optimal answer.

Verified on 1,500 random inputs including empty lists, an all-empty input, and heavy duplicates across lists.

## LC 253 · Meeting Rooms II · Medium · 61.6%

**Two solutions. The sweep is the one to lead with.**

```python
def minMeetingRooms(intervals):
    if not intervals: return 0
    starts = sorted(i[0] for i in intervals)
    ends   = sorted(i[1] for i in intervals)
    rooms = best = 0; j = 0
    for s in starts:
        while j < len(ends) and ends[j] <= s:      # rooms freed at or before s
            j += 1; rooms -= 1
        rooms += 1; best = max(best, rooms)
    return best
```

```python
def minMeetingRooms_heap(intervals):
    if not intervals: return 0
    intervals.sort()                          # by start
    h = []                                    # min-heap of END times
    for s, e in intervals:
        if h and h[0] <= s: heapq.heappop(h)  # the earliest-ending room is free
        heapq.heappush(h, e)
    return len(h)                             # rooms ever allocated
```

**The key insight, and the sentence to say:** *"I don't need to know which meeting is in which room, only how many overlap at once. So I decouple starts from ends and sweep."* Sorting the two lists **independently** is what looks illegal and is actually the whole trick.

**`ends[j] <= s`, not `<`.** A meeting ending exactly when the next begins can reuse the room. Getting this wrong overcounts by one on adjacent meetings.

**Time O(n log n) · Space O(n).** **Both versions verified against an independent midpoint-sweep reference on 3,000 random interval sets.**

**LC 252 (Meeting Rooms I)** is the one-liner: sort, check no adjacent pair overlaps.

```python
def canAttendMeetings(intervals):
    intervals.sort()
    return all(intervals[i][1] <= intervals[i+1][0] for i in range(len(intervals)-1))
```

## LC 621 · Task Scheduler · Medium · 63.1%

**Two solutions. The formula is the one that impresses; the simulation is the one that convinces.**

```python
from collections import Counter

def leastInterval(tasks, n):
    c = Counter(tasks)
    mx = max(c.values())
    ties = sum(1 for v in c.values() if v == mx)
    return max(len(tasks), (mx - 1) * (n + 1) + ties)
```

**Deriving the formula — say it this way.** Take the most frequent task, `mx` occurrences. It creates `mx - 1` gaps, each of length `n + 1` counting the task itself. The final block contributes `ties` — every task tied for the maximum has to appear once more at the end. So the schedule length is `(mx-1)*(n+1) + ties`.

**The `max(len(tasks), ...)` is not defensive coding.** When there are many distinct tasks, the gaps fill up completely and there is no idle time at all — the answer is just the task count. Verified: `["A","A","A","A","A","A","B","C","D","E","F","G"]`, n=2 → 16 = `(6-1)*3 + 1`, and `["A","C","A","B","D","B"]`, n=1 → 6 = `len(tasks)`.

**Verified against a full heap simulation on 2,000 random inputs** (random task multisets over 5 letters, cooldowns 0–4). Zero disagreements — which is the evidence that the formula is not folklore.

## LC 767 · Reorganize String · Medium · 78.3% — very high Amazon frequency

```python
def reorganizeString(s):
    c = Counter(s); n = len(s)
    if max(c.values()) > (n + 1) // 2: return ""      # feasibility, first
    h = [(-v, ch) for ch, v in c.items()]; heapq.heapify(h)
    out = []
    while len(h) > 1:
        v1, c1 = heapq.heappop(h); v2, c2 = heapq.heappop(h)
        out.append(c1); out.append(c2)                # two DIFFERENT chars
        if v1 + 1: heapq.heappush(h, (v1 + 1, c1))    # counts are negative
        if v2 + 1: heapq.heappush(h, (v2 + 1, c2))
    if h: out.append(h[0][1])                         # the leftover, count must be 1
    return "".join(out)
```

**The feasibility test `max_count > (n+1)//2`** is the first thing to say. With `n` slots, a character can occupy at most every other position — `ceil(n/2)` of them.

**Take *two* at a time, not one.** Popping the single most frequent character repeatedly gives `"aa..."`. Popping two guarantees they differ, so no adjacent pair can match.

**`if v1 + 1:` reads as "if the remaining count is non-zero"** — counts are stored negated, so `v1 + 1` is the decremented count and it's falsy exactly at zero.

**Time O(n log Σ) · Space O(Σ).**

**Verified on 3,000 random strings**, checking either `""` when infeasible, or that the output is a permutation of the input with no two adjacent characters equal. Note the output is *not unique* — testing against one fixed expected string is wrong, which is why the check is a property test.

**LC 358 (Rearrange String k Distance Apart)** is the generalisation; same heap plus a cooldown queue.

## LC 632 · Smallest Range Covering Elements from K Lists · Hard · 39.5%

```python
def smallestRange(nums):
    h = [(row[0], i, 0) for i, row in enumerate(nums)]
    heapq.heapify(h)
    hi = max(row[0] for row in nums)          # track the max explicitly
    best = [h[0][0], hi]
    while True:
        lo, i, j = heapq.heappop(h)
        if hi - lo < best[1] - best[0]: best = [lo, hi]
        if j + 1 == len(nums[i]): return best  # a list is exhausted -> no better range
        nxt = nums[i][j+1]
        hi = max(hi, nxt)
        heapq.heappush(h, (nxt, i, j+1))
```

**The invariant:** the heap always holds exactly one element from every list, so `[min, max]` over the heap is always a covering range. Advancing the minimum is the only move that can shrink it.

**Track `hi` in a variable** — a min-heap can't tell you its maximum, and scanning for it each step would add a factor of k.

**Stop when any list runs out** — you can no longer cover that list, so no further range is valid.

**Time O(N log k) · Space O(k).** Verified on both LeetCode examples.

## LC 1353 · Maximum Number of Events That Can Be Attended · Medium

Greedy with a heap: on each day, attend the event that **ends soonest** among those available.

```python
def maxEvents(events):
    events.sort()
    h = []; i = 0; n = len(events); day = 0; count = 0
    while i < n or h:
        if not h: day = max(day, events[i][0])        # jump to the next event's start
        while i < n and events[i][0] <= day:
            heapq.heappush(h, events[i][1]); i += 1   # heap of END days
        while h and h[0] < day: heapq.heappop(h)      # already expired
        if h:
            heapq.heappop(h); count += 1; day += 1
    return count
```

**Why "ends soonest" is the right greedy:** an event with a later end date has more remaining chances; taking it first can strand the tighter one. This is the same exchange argument as LC 435.

**The `if not h: day = max(day, ...)` jump** skips empty days — without it the loop walks day by day to 10⁵ and times out.

---

# Part D — Intervals

## LC 56 · Merge Intervals · Medium · 76.6%

```python
def merge_intervals(intervals):
    intervals.sort(key=lambda x: x[0])          # sort by START
    out = []
    for s, e in intervals:
        if out and s <= out[-1][1]: out[-1][1] = max(out[-1][1], e)
        else: out.append([s, e])
    return out
```

**Three things:**
1. **Sort by start.** Measured: sorting by end is wrong on **655/3,000** random inputs.
2. **`s <= out[-1][1]` with `<=`** — touching intervals merge per LeetCode's definition. `[[1,4],[4,5]]` → `[[1,5]]`.
3. **`max(out[-1][1], e)`, not `e`** — the current interval may be *contained* in the previous one. `[[1,4],[2,3]]` → `[[1,4]]`. Assigning `e` blindly would truncate it to `[[1,3]]`. This is the bug that a well-chosen test catches and a sloppy one doesn't.

**Time O(n log n) · Space O(n).** Verified against a transitive-closure merge reference on 3,000 random interval sets.

## LC 57 · Insert Interval · Medium

Input already sorted and non-overlapping — so **three clean phases, O(n), no sorting**.

```python
def insert_interval(intervals, newInterval):
    out = []; i = 0; n = len(intervals)
    s, e = newInterval
    while i < n and intervals[i][1] < s:          # 1. strictly before
        out.append(intervals[i]); i += 1
    while i < n and intervals[i][0] <= e:         # 2. overlapping -> absorb
        s = min(s, intervals[i][0]); e = max(e, intervals[i][1]); i += 1
    out.append([s, e])
    out.extend(intervals[i:])                     # 3. strictly after
    return out
```

**Note both comparisons are non-strict on the touching side** (`intervals[i][1] < s` for "before", `intervals[i][0] <= e` for "overlapping"), so touching intervals get merged consistently with LC 56.

**O(n) — say that it's linear, not O(n log n)**, because you're exploiting the given sortedness. Verified against `merge_intervals(base + [new])` on 3,000 random cases.

## LC 435 · Non-overlapping Intervals · Medium

Minimum removals to make the rest non-overlapping = **total − maximum kept**, and maximum kept is the classic activity-selection greedy.

```python
def eraseOverlapIntervals(intervals):
    intervals.sort(key=lambda x: x[1])          # sort by END
    keep = 0; last = float('-inf')
    for s, e in intervals:
        if s >= last: keep += 1; last = e
    return len(intervals) - keep
```

**Why sort by end — the exchange argument.** Among all intervals that could be picked next, the one that finishes earliest leaves the largest remaining window. Any optimal solution can be transformed to use it without losing count.

**Measured:** sorting by start instead is wrong on **19 of 1,200** random inputs — about 1.6%. That rarity is the danger: it passes casual testing and fails a hidden case. Example: `[[6,8],[2,4],[2,3],[1,4],[5,8],[3,4]]` → 4 removals instead of 3.

**`s >= last`** with `>=`: touching is allowed here (the problem counts only genuine overlaps).

**Time O(n log n) · Space O(1).** Verified against an exhaustive subset brute force on 1,200 random inputs.

**LC 452 (Minimum Arrows to Burst Balloons)** is the same greedy with `>` instead of `>=`, because touching balloons *can* share an arrow. Know that the only difference is the strictness.

## LC 986 · Interval List Intersections · Medium

```python
def intervalIntersection(A, B):
    i = j = 0; out = []
    while i < len(A) and j < len(B):
        lo = max(A[i][0], B[j][0])
        hi = min(A[i][1], B[j][1])
        if lo <= hi: out.append([lo, hi])         # a real (possibly single-point) overlap
        if A[i][1] < B[j][1]: i += 1              # advance whichever ENDS first
        else: j += 1
    return out
```

**The intersection formula `[max(starts), min(ends)]` is unconditional** — you compute it and then test `lo <= hi` to see whether it's real. That's cleaner than case-splitting on the six possible arrangements.

**Advance whichever ends first** — the one that ends first can never intersect anything later in the other list.

**Time O(m + n) · Space O(m+n).**

## LC 1094 · Car Pooling · Medium — the sweep-line form

```python
from collections import defaultdict

def carPooling(trips, capacity):
    delta = defaultdict(int)
    for num, s, e in trips:
        delta[s] += num; delta[e] -= num      # drop-off frees the seat AT e
    cur = 0
    for t in sorted(delta):
        cur += delta[t]
        if cur > capacity: return False
    return True
```

**The sweep-line/difference-array idea generalises everything above:** `+w` at the start, `−w` at the end, prefix-sum over sorted keys. Meeting Rooms II, Car Pooling, "maximum population year", and "number of employees online at time t" are all this one function.

**`delta[e] -= num`, not `delta[e+1]`** — a passenger getting off at stop `e` frees the seat for a passenger boarding at `e`. Verified: `carPooling([[2,1,5],[3,5,7]], 3)` → `True`, precisely because the drop-off at 5 and the pickup at 5 don't overlap.

**With bounded coordinates** (locations ≤ 1000 here) you can use a fixed array instead of a dict and skip the sort: **O(n + range)**.

## LC 1235 · Maximum Profit in Job Scheduling · Hard · 51.4%

Weighted interval scheduling — the case where greedy is *not* enough and you need DP + binary search.

```python
import bisect

def jobScheduling(startTime, endTime, profit):
    jobs = sorted(zip(endTime, startTime, profit))     # by END time
    ends = [0]; dp = [0]              # dp[i] = best profit among jobs ending <= ends[i]
    for e, s, p in jobs:
        i = bisect.bisect_right(ends, s) - 1            # last job finishing by s
        cand = dp[i] + p
        if cand > dp[-1]:                               # only extend if it improves
            ends.append(e); dp.append(cand)
    return dp[-1]
```

**Why greedy fails here and works in 435:** with profits attached, taking the earliest-finishing job can forfeit a much more valuable long one. The exchange argument breaks.

**`dp` stays non-decreasing by construction** (`if cand > dp[-1]`), which is what makes `bisect_right` on `ends` legal — the arrays are parallel and both sorted.

**Time O(n log n) · Space O(n).** Verified against an exhaustive `2^n` subset brute force on 600 random inputs.

---

# The trap table

| # | Trap | Symptom | Fix |
|---|---|---|---|
| 1 | Merge Intervals sorted by end | **655/3,000 wrong** | sort by **start** |
| 2 | Non-overlapping sorted by start | 19/1,200 wrong — rare, silent | sort by **end** |
| 3 | 56: `out[-1][1] = e` | contained intervals truncated | `max(out[-1][1], e)` |
| 4 | 253: `ends[j] < s` (strict) | overcounts adjacent meetings | `<=` |
| 5 | 23: no tiebreaker in the tuple | `TypeError` on duplicate values | `(val, i, node)` |
| 6 | 23: not clearing `tail.next` | cycle / trailing garbage | `tail.next = None` |
| 7 | 295: choosing the heap by comparison | wrong median, hard to debug | always push to `lo`, shuttle, rebalance |
| 8 | 295: rebalancing before the shuttle | ordering invariant broken | shuttle first |
| 9 | 973: computing `sqrt` | slower, float error | compare squared distances |
| 10 | 215: max-heap when you want k largest | O(n log n) not O(n log k) | **min**-heap of size k |
| 11 | 215: fixed pivot in quickselect | O(n²) on sorted input | random pivot |
| 12 | Using `heappush` n times to build | O(n log n) instead of O(n) | `heapify` |
| 13 | 767: popping one char at a time | `"aa..."` | pop **two** |
| 14 | 767: no feasibility check | garbage instead of `""` | `max > (n+1)//2` |
| 15 | 621: formula without `max(len(tasks), …)` | wrong when no idling occurs | keep the max |
| 16 | 632: not tracking `hi` in a variable | can't read a min-heap's max | maintain it explicitly |
| 17 | 1094: `delta[e+1] -= num` | off by one stop | drop-off frees the seat **at** e |
| 18 | 1353: walking day by day | TLE at 10⁵ | jump to the next start when idle |
| 19 | 1235 attempted greedily | profits break the exchange argument | DP + bisect |
| 20 | Testing 767 against one expected string | valid outputs aren't unique | property test |

---

# Complexity summary

| Problem | Brute | Optimal | Space | Shape |
|---|---|---|---|---|
| 215 Kth Largest | O(n log n) | O(n log k) / **O(n) avg** | O(k)/O(1) | size-k heap / quickselect |
| 347 Top K Frequent | O(n log n) | O(n log k), **O(n)** bucket | O(n) | size-k heap |
| 973 K Closest Points | O(n log n) | O(n log k) | O(k) | size-k max-heap |
| 703 Kth Largest in Stream | O(n log n)/add | O(log k)/add | O(k) | size-k heap |
| 295 Median from Stream | O(n log n)/query | **O(log n)** add, O(1) query | O(n) | two heaps |
| 23 Merge k Sorted Lists | O(N log N) | O(N log k) | O(k) | heap merge |
| 253 Meeting Rooms II | O(n²) | O(n log n) | O(n) | sweep / heap |
| 621 Task Scheduler | O(n log n) sim | **O(n)** formula | O(Σ) | counting |
| 767 Reorganize String | O(n!) | O(n log Σ) | O(Σ) | heap scheduler |
| 632 Smallest Range | O(N·k) | O(N log k) | O(k) | heap of k pointers |
| 1353 Max Events | O(n²) | O(n log n) | O(n) | heap greedy |
| 56 Merge Intervals | O(n²) | O(n log n) | O(n) | sort by start |
| 57 Insert Interval | O(n log n) | **O(n)** | O(n) | three phases |
| 435 Non-overlapping | O(2ⁿ) | O(n log n) | O(1) | sort by end |
| 986 List Intersections | O(mn) | O(m+n) | O(m+n) | two pointers |
| 1094 Car Pooling | O(n²) | O(n log n) | O(n) | sweep line |
| 1235 Job Scheduling | O(2ⁿ) | O(n log n) | O(n) | DP + bisect |

---

# Five sentences to have ready

1. **"For the k largest I keep a min-heap of size k — the root is the weakest survivor, so it's what I evict. O(n log k)."**
2. **"`heapq` is min-only; for a max-heap I negate. And I always put a unique tiebreaker in the tuple, or Python tries to compare the payload objects."**
3. **"For merging I sort by start; for keeping the most non-overlapping I sort by end, because finishing earliest leaves the most room."**
4. **"For maximum concurrency I don't track which meeting is in which room — I sort starts and ends independently and sweep."**
5. **"Task Scheduler is `(maxCount-1)*(n+1) + ties`, floored at the number of tasks, because with enough distinct tasks the gaps fill and there's no idle time."**

---

# A note on method

Every code block was executed. 56 checks: LeetCode's own examples plus randomized differential testing — 3,000 random interval sets for LC 56 and 253 against independent references, 3,000 for LC 215, 3,000 property-tested strings for 767, 2,000 for 621 against a full heap simulation, 1,500 for 23, 1,200 for 435 against an exhaustive subset brute force, 600 for 1235 against a `2^n` brute force, and 600 random streams for 295 with the median checked after *every* insertion.

Two things execution corrected:
- **My first brute-force reference for Merge Intervals was wrong**, not the solution. It built an integer point set, which silently merges `[1,3]` with `[4,6]` — the wrong semantics for LC 56. It reported 847 false failures before I replaced it with a transitive-closure merge. A reference implementation needs verifying as much as the solution does.
- I expected the "sort by start" bug in LC 435 to be common. It fires on only **1.6%** of random inputs, which makes it *more* dangerous than a bug that fires half the time — it survives casual testing.

The verification script is `v_heap.py`.
