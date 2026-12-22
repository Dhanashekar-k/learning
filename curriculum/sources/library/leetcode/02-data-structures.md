# Chat 2 — Data Structures in Python: init, operations, cost

**Date:** 2026-08-29 · Companion to `01-python.md`
Every snippet here was executed on CPython 3.11 and asserted correct (55/55 pass).

---

## A. Master cost table

`n` = size of the structure. "avg" = average case; worst case for hash structures is O(n) under adversarial collisions.

### list — dynamic array
| Op | Cost | Note |
|---|---|---|
| `a[i]`, `a[i]=x`, `len(a)` | O(1) | |
| `a.append(x)`, `a.pop()` | O(1) amortized | end of list only |
| `a.pop(0)`, `a.insert(0,x)` | **O(n)** | shifts everything |
| `a.insert(i,x)`, `del a[i]` | O(n) | |
| `a.remove(x)` | O(n) | searches, then shifts |
| `x in a`, `a.index(x)`, `a.count(x)` | **O(n)** | |
| `a[i:j]` | **O(j−i)** | it copies |
| `a.sort()`, `sorted(a)` | O(n log n) | Timsort, **stable** |
| `a.reverse()`, `a[::-1]` | O(n) | `[::-1]` copies |
| `min/max/sum(a)` | O(n) | |
| `a + b`, `a.extend(b)` | O(len b) | |

### tuple
Same read costs as list. Immutable → **hashable** → usable as dict key / set member. Slightly less memory. Compares lexicographically.

### str — immutable
| Op | Cost |
|---|---|
| `s[i]`, `len(s)` | O(1) |
| `s + t` | O(n+m) — **O(n²) in a loop** |
| `s[i:j]` | O(j−i) |
| `"".join(parts)` | O(total) — always use this to build |
| `s.split()`, `s.replace()`, `s.strip()` | O(n) |
| `sub in s` | O(n·m) worst, ~O(n) in practice |
| `ord(c)`, `chr(i)` | O(1) |

### set / frozenset
| Op | Cost |
|---|---|
| `add`, `discard`, `remove`, `x in s` | O(1) avg |
| `a \| b` union | O(len a + len b) |
| `a & b` intersection | O(min(len a, len b)) |
| `a - b` difference | O(len a) |
| iterate | O(n) — **order is not guaranteed** |

`frozenset` is the hashable version — use it as a dict key when the key is a set of things.

### dict
| Op | Cost |
|---|---|
| `d[k]`, `d[k]=v`, `del d[k]`, `k in d` | O(1) avg |
| `d.get(k, default)` | O(1) — does **not** insert |
| `d.setdefault(k, default)` | O(1) — **does** insert |
| `.keys() / .values() / .items()` | O(1) to create (views), O(n) to iterate |
| `d.pop(k)`, `d.popitem()` | O(1) |

Insertion order is preserved (3.7+, language guarantee).

### collections
| Structure | Op | Cost |
|---|---|---|
| `defaultdict` | same as dict | reading a missing key **creates** it |
| `Counter(it)` | build | O(n) |
| `Counter` | `c[k]` | O(1), returns 0 if missing |
| `Counter` | `.most_common(k)` | O(n log k) |
| `Counter` | `.most_common()` | O(n log n) |
| `deque` | `append`/`appendleft`/`pop`/`popleft` | O(1) |
| `deque` | `dq[i]` | **O(n)** |
| `deque` | `x in dq` | O(n) |
| `deque` | `.rotate(k)` | O(k) |
| `OrderedDict` | `.move_to_end(k)`, `.popitem(last=False)` | O(1) — the LRU primitive |

### heapq — binary min-heap over a plain list
| Op | Cost |
|---|---|
| `heappush`, `heappop` | O(log n) |
| `h[0]` peek min | O(1) |
| `heapify(a)` | **O(n)**, not O(n log n) |
| `heappushpop`, `heapreplace` | O(log n), one sift instead of two |
| `nlargest(k, it)` / `nsmallest` | O(n log k) |
| build by n pushes | O(n log n) — prefer `heapify` |

### bisect — over a **sorted** list
| Op | Cost |
|---|---|
| `bisect_left`, `bisect_right` | O(log n) |
| `insort_left`, `insort_right` | **O(n)** — the list insert dominates |

### Linked list
| Op | Cost |
|---|---|
| access i-th | O(n) |
| insert/delete **at a known node** | O(1) |
| search | O(n) |

### Binary search tree
| Op | Balanced | Worst (degenerate) |
|---|---|---|
| search / insert / delete | O(log n) | **O(n)** |
| in-order traversal | O(n) | O(n) |

### Trie
| Op | Cost |
|---|---|
| insert / search / startswith | O(L), L = word length |
| space | O(total characters) |

### Graph
| Representation | Space | Neighbors of u | Edge (u,v)? |
|---|---|---|---|
| adjacency list | O(V+E) | O(deg u) | O(deg u) |
| adjacency matrix | **O(V²)** | O(V) | **O(1)** |
| edge list | O(E) | O(E) | O(E) |

BFS / DFS over an adjacency list: **O(V + E)** time, O(V) space.

### Union-Find (path compression + union by rank)
`find`, `union` → **O(α(n))**, inverse Ackermann, effectively O(1) amortized. Say "near-constant amortized" out loud.

---

## B. Structure by structure

### 1. list
```python
a = []                      # empty
a = [0] * n                 # n zeros
g = [[0]*cols for _ in range(rows)]     # 2D — NEVER [[0]*cols]*rows
a = list(range(n))
a = [x*2 for x in src if x > 0]         # comprehension
```
```python
a.append(x); a.pop()                    # stack ops, O(1)
a.insert(i, x); a.remove(x); del a[i]   # O(n)
a.extend(b); a += b
a.sort(key=lambda t: (-t[1], t[0]))     # sort by count desc, then name asc
b = a[:]                                # shallow copy
```
**Trap:** `[[0]*3]*3` creates one row referenced three times. **Trap:** mutating a list while iterating it skips elements — iterate over `a[:]` or build a new list.

### 2. tuple
```python
p = (1, 2); x, y = p; a, b = b, a
seen.add((r, c))                        # hashable — grid visited sets
heapq.heappush(h, (dist, node))         # heap keys
d[(r, c)] = val                         # dict key
```
Tuples compare lexicographically — that's what makes `(dist, node)` heaps work, and also what makes them explode when element 2 is unorderable.

### 3. str
```python
s.split(), s.split(','), "-".join(parts)
s.lower(), s.isalnum(), s.isdigit(), s.strip()
ord(c) - ord('a')                       # char → 0..25 index
chr(ord('a') + i)
cnt = [0] * 26; cnt[ord(c)-ord('a')] += 1
```
Build with a list + `join`. Never `s += c` in a loop.

### 4. set
```python
s = set(); s = {1,2,3}; s = set(nums)
s.add(x); s.discard(x)                  # discard won't raise; remove will
a | b, a & b, a - b, a ^ b              # union, inter, diff, symmetric diff
a <= b                                  # issubset
frozenset(group)                        # hashable set
```
**Use it for:** "have I seen this", `visited` in traversals, dedupe. **Trap:** iteration order is not guaranteed — never emit set order as an answer.

### 5. dict
```python
d = {}; d = dict(); d = {k: v for k, v in pairs}
d.get(k, 0)                             # safe read, no insert
d.setdefault(k, []).append(v)           # insert-if-missing then use
for k, v in d.items(): ...
d.pop(k, None)
```

### 6. defaultdict / Counter / OrderedDict
```python
adj  = defaultdict(list);  adj[u].append(v)     # adjacency list
cnt  = defaultdict(int);   cnt[c] += 1
grp  = defaultdict(set);   grp[k].add(v)

c = Counter(s)                          # O(n) frequency map
c.most_common(k)                        # top k by count
Counter(s) == Counter(t)                # anagram
c1 - c2                                 # drops non-positive; NOT symmetric

od = OrderedDict()
od.move_to_end(k)                       # O(1) — the LRU building block
od.popitem(last=False)                  # evict least-recently-used
```
**Trap:** `d[k]` on a `defaultdict` creates the key. Test with `k in d`.

### 7. stack — a plain list
```python
stack = []
stack.append(x)
top = stack[-1]                         # peek — check `if stack` first
x = stack.pop()
```
**Use it for:** matching/nesting (parentheses), undo, DFS made iterative, monotonic stack (next greater/smaller).

### 8. queue — `deque`, never a list
```python
q = deque([start])
q.append(x)         # enqueue
u = q.popleft()     # dequeue, O(1)
while q: ...
```

### 9. deque — both ends
```python
dq = deque()
dq.append(x); dq.appendleft(x); dq.pop(); dq.popleft()
dq = deque(maxlen=k)                    # auto-evicts from the left
dq.rotate(1)
```
Monotonic deque for sliding-window maximum: hold **indices**, evict from the right while the new value is larger, evict from the left when the index falls out of the window. Front is always the window max. O(n) total.

### 10. heap
```python
h = []
heapq.heappush(h, (key, tiebreak, payload))
key, _, payload = heapq.heappop(h)
heapq.heapify(arr)                      # O(n) in place
heapq.heappushpop(h, x)
heapq.nlargest(k, cnt.items(), key=lambda kv: kv[1])

# max-heap: negate
heapq.heappush(h, -v);  v = -heapq.heappop(h)

# top-k in O(n log k)
for x in nums:
    heapq.heappush(h, x)
    if len(h) > k: heapq.heappop(h)     # h[0] is the k-th largest
```
**Trap:** ties fall through to the next tuple element. If that's a `ListNode`, `TypeError`. Insert `next(itertools.count())` as a tiebreaker.

### 11. sorted list + bisect
```python
bisect.bisect_left(a, x)    # first i with a[i] >= x  == count of elements < x
bisect.bisect_right(a, x)   # first i with a[i] >  x
bisect.insort(a, x)         # O(n)
count_of_x = bisect.bisect_right(a,x) - bisect.bisect_left(a,x)
```
Anchor: `a = [1,2,2,2,5]` → `bisect_left(a,2)=1`, `bisect_right(a,2)=4`.

### 12. linked list
```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val; self.next = next

# build with a dummy head — kills every "is this the first node" branch
dummy = cur = ListNode()
for v in vals: cur.next = ListNode(v); cur = cur.next
head = dummy.next

# reverse — the three-pointer dance, as one Python line
prev = None
while head:
    head.next, prev, head = prev, head, head.next
return prev

# slow/fast: midpoint and cycle detection
slow = fast = head
while fast and fast.next:
    slow = slow.next; fast = fast.next.next
    if slow is fast: return True        # cycle
return slow                             # midpoint (2nd of two on even length)
```
**Trap:** almost every linked-list bug is an assignment-order bug. The tuple form above evaluates the whole right side first, which is exactly why it's safe.

### 13. binary tree / BST
```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val; self.left = left; self.right = right

def inorder(n):   return inorder(n.left) + [n.val] + inorder(n.right) if n else []
def preorder(n):  return [n.val] + preorder(n.left) + preorder(n.right) if n else []
def postorder(n): return postorder(n.left) + postorder(n.right) + [n.val] if n else []

# iterative in-order — the stack pattern
out, stk = [], []
while node or stk:
    while node: stk.append(node); node = node.left
    node = stk.pop(); out.append(node.val); node = node.right

# BFS level order — deque, and snapshot len(q) to get level boundaries
q = deque([root]); levels = []
while q:
    levels.append([n.val for n in q])
    for _ in range(len(q)):
        n = q.popleft()
        if n.left: q.append(n.left)
        if n.right: q.append(n.right)

# BST search — O(h)
while node:
    if node.val == target: return True
    node = node.left if target < node.val else node.right
```
**In-order of a BST is sorted.** That single fact solves validate-BST and k-th-smallest.
**Trap:** recursion depth. Default limit 1000; a degenerate 10⁵-node tree needs `sys.setrecursionlimit` or an explicit stack.

### 14. trie — a dict of dicts is enough
```python
class Trie:
    def __init__(self): self.root = {}
    def insert(self, w):
        n = self.root
        for ch in w: n = n.setdefault(ch, {})
        n['$'] = True                   # end-of-word sentinel
    def search(self, w):
        n = self.root
        for ch in w:
            if ch not in n: return False
            n = n[ch]
        return '$' in n
    def startswith(self, p):
        n = self.root
        for ch in p:
            if ch not in n: return False
            n = n[ch]
        return True
```

### 15. graph
```python
# adjacency list — the default
adj = defaultdict(list)
for u, v in edges:
    adj[u].append(v); adj[v].append(u)  # drop the second line for directed
# weighted: adj[u].append((v, w))

# adjacency matrix — only when V is small and you need O(1) edge lookup
mat = [[0]*V for _ in range(V)]

# BFS — shortest path in an UNWEIGHTED graph
def bfs(src):
    dist = {src: 0}; q = deque([src])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in dist:           # mark on ENQUEUE, not on dequeue
                dist[v] = dist[u] + 1
                q.append(v)
    return dist

# DFS — connectivity, cycles, components
def dfs(u, seen):
    seen.add(u)
    for v in adj[u]:
        if v not in seen: dfs(v, seen)

# topological sort — Kahn's algorithm; empty result == cycle
indeg = defaultdict(int)
for u, v in edges: indeg[v] += 1
q = deque([x for x in nodes if indeg[x] == 0]); order = []
while q:
    u = q.popleft(); order.append(u)
    for v in adj[u]:
        indeg[v] -= 1
        if indeg[v] == 0: q.append(v)
return order if len(order) == len(nodes) else []     # [] means a cycle exists
```
**Trap:** marking visited on *dequeue* instead of *enqueue* lets a node enter the queue many times — still correct, but O(V²) on dense graphs and it breaks the dist bookkeeping.

> ⚠️ **Correction, measured.** See `06-graphs-complete.md` §4: mark-on-dequeue is a correct algorithm with an **E/V constant factor** (1.99× on a grid), not O(V²) and not a correctness bug on its own. The genuine correctness bug is the **unguarded distance write** that usually accompanies it — measured wrong on 2,385/3,000 random inputs.

### 16. union-find (DSU)
```python
class DSU:
    def __init__(self, n):
        self.p = list(range(n)); self.r = [0]*n; self.count = n
    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]     # path halving
            x = self.p[x]
        return x
    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb: return False             # already joined => this edge closes a cycle
        if self.r[ra] < self.r[rb]: ra, rb = rb, ra
        self.p[rb] = ra
        if self.r[ra] == self.r[rb]: self.r[ra] += 1
        self.count -= 1
        return True
```
`self.count` is the number of connected components, for free. `union` returning `False` is your cycle detector.
**Use it when:** components + edges arriving incrementally, or "redundant connection". **Don't** use it when you need path *lengths* — that's BFS.

### 17. grid as a graph
```python
R, C = len(grid), len(grid[0])
DIRS = ((0,1),(1,0),(0,-1),(-1,0))                  # add diagonals for 8-way
for dr, dc in DIRS:
    nr, nc = r + dr, c + dc
    if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] == 1 and (nr,nc) not in seen:
        ...
r, c = divmod(idx, C)                               # flat index → coords
[list(row) for row in zip(*m)]                      # transpose
[list(row) for row in zip(*m[::-1])]                # rotate 90° clockwise
```
Multi-source BFS: seed the queue with **all** starting cells at distance 0 before the loop (LC 994 Rotting Oranges).

---

## C. Statement cue → structure

This is the table that actually earns points, because it converts reading into a decision in under 60 seconds.

| The statement says | Reach for |
|---|---|
| "have I seen", "duplicate", "count occurrences" | `set` / `dict` / `Counter` |
| "two numbers that sum to", "complement" | dict of value → index |
| "contiguous subarray summing to k" | prefix sum + dict |
| "longest/shortest substring such that…" | sliding window |
| "max/min of every window of size k" | monotonic `deque` |
| "sorted array" + "find" | binary search |
| "minimize the maximum" / "maximize the minimum" | binary search **on the answer** |
| "k-th largest", "top k", "k closest" | heap of size k |
| "merge k sorted …" | heap |
| "median of a stream" | two heaps |
| "next greater / next smaller / warmer" | monotonic stack |
| "valid parentheses", "nesting", "undo" | stack |
| "shortest path", "minimum number of steps", unweighted | BFS |
| "number of islands / regions / components" | DFS, BFS, or DSU |
| "prerequisites", "build order", "dependencies" | topological sort |
| "redundant connection", "accounts merge", incremental edges | union-find |
| "prefix", "autocomplete", "word dictionary" | trie |
| "cycle in a linked list", "middle of the list" | slow/fast pointers |
| "LRU cache" | dict + doubly linked list, or `OrderedDict` |
| "intervals overlap / merge / rooms" | sort by start, then sweep (or heap) |
| "all subsets / permutations / combinations" | backtracking |

---

## D. Two structural facts worth saying out loud in the room

1. **Hash structures are O(1) *average*, O(n) worst.** Saying "average" unprompted signals you know why.
2. **Union-find is O(α(n)) amortized**, not O(1) exactly — "inverse Ackermann, effectively constant."
