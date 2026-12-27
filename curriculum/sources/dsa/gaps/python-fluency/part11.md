# Python fluency, Part 11: every data structure in Python

## 11.1 How to read this catalogue

For every data structure the plan and its tests use, this part gives: what it is in one line, the ways to represent it in Python and which to choose, how to build it, what each operation costs, and the Python-specific traps. Structures that are a built-in or library type point back to the part that covers the type in depth.

Several structures are themselves the subject of a later day: you are meant to *derive* their operations there from an invariant, not to remember them from here (your rule for DSA 50: "the most damaging thing is handing me a full solution, because I will memorise it"). For those, the representation is shown openly and the full working implementation sits inside a fold:

<details>
<summary>Spoiler fold: example</summary>

Inside a fold like this is a complete, tested implementation. Open it after you have derived the structure on its day, or when you need a working reference for a contest.

</details>

---

## 11.2 Arrays: fixed-size, dynamic, and counting arrays

| Need | Python |
|---|---|
| dynamic array (C++ `vector`, Java `ArrayList`) | `list`: append/pop at the end O(1), index O(1) (§4.1) |
| fixed-size array of n zeros | `[0] * n` |
| array of n empty lists | `[[] for _ in range(n)]` (never `[[]] * n`, §3.5.1) |
| counting array over a small alphabet | `[0] * 26` with `ord(c) - ord("a")` (§5.4) |
| array of raw machine numbers (memory) | `array("i", ...)`, `bytearray(n)` (§4.9) |
| 2D / 3D arrays | nested comprehensions (§4.5) |

```python
n = 5
dist = [float("inf")] * n                         # immutable fill value: safe to multiply
seen = [False] * n
buckets = [[] for _ in range(n)]                  # mutable fill value: build one per slot
freq = [0] * 26
for ch in "hello":
    freq[ord(ch) - 97] += 1
assert freq[ord("l") - 97] == 2 and buckets[0] is not buckets[1]
```

## 11.3 Strings as arrays

A `str` is an immutable array of characters: O(1) indexing, O(k) slicing (a copy), no item assignment. To edit characters, convert to a list and `"".join` back (§5.2). To compare characters fast in bulk, compare slices (`s[i:j] == t`, done in C) rather than looping character by character.

```python
s = "abcde"
chars = list(s)
chars[0], chars[-1] = chars[-1], chars[0]
assert "".join(chars) == "ebcda" and s[1:3] == "bc"
```

---

## 11.4 Linked lists

### 11.4.1 Singly linked list with node objects

```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next

head = ListNode(1, ListNode(2, ListNode(3)))
dummy = ListNode(0, head)                         # a node before the head: removing the head needs no special case
slow = fast = head                                # two pointers starting together
prev, cur = None, head                            # the usual pair when relinking
tail = head
while tail.next:                                  # walk to the last node
    tail = tail.next
assert tail.val == 3
tail.next = head.next                             # make a cycle for testing cycle detection (3 -> 2)
assert tail.next.next is tail                     # 3 -> 2 -> 3 -> ...
```

### 11.4.2 Doubly linked list with sentinels

Each node has `prev` and `next`; two dummy nodes (`head`, `tail`) that hold no data mean every real node always has both neighbours, so insertion and removal never need special cases. Given a node, removal is O(1). The node class (with `__slots__`) is in §10.6.

<details>
<summary>Spoiler fold: doubly linked list operations (Day 26 derives these for LRU Cache)</summary>

```python
class DNode:
    __slots__ = ("key", "val", "prev", "next")
    def __init__(self, key=0, val=0):
        self.key, self.val, self.prev, self.next = key, val, None, None

class DList:
    def __init__(self):
        self.head, self.tail = DNode(), DNode()
        self.head.next, self.tail.prev = self.tail, self.head
        self.size = 0
    def insert_after(self, node, new):           # O(1)
        new.prev, new.next = node, node.next
        node.next.prev = new
        node.next = new
        self.size += 1
    def push_front(self, new):
        self.insert_after(self.head, new)
    def remove(self, node):                       # O(1), given the node
        node.prev.next = node.next
        node.next.prev = node.prev
        node.prev = node.next = None
        self.size -= 1
    def pop_back(self):
        node = self.tail.prev
        self.remove(node)
        return node
    def values(self):
        out, cur = [], self.head.next
        while cur is not self.tail:
            out.append(cur.val); cur = cur.next
        return out

dl = DList()
nodes = [DNode(i, i) for i in range(4)]
for nd in nodes:
    dl.push_front(nd)
assert dl.values() == [3, 2, 1, 0]
dl.remove(nodes[2])
assert dl.values() == [3, 1, 0] and dl.pop_back().val == 0 and dl.values() == [3, 1] and dl.size == 2
```

</details>

### 11.4.3 Linked lists as arrays (the competitive-programming form)

Thousands of tiny node objects are slow to create and heavy in memory. When nodes are numbered 0..n-1 (as in "remove the k-th person" simulations), keep `nxt` and `prv` as integer lists: the same O(1) relinking, no objects.

```python
n = 6
nxt = list(range(1, n)) + [-1]                    # 0 -> 1 -> 2 -> 3 -> 4 -> 5 -> end
prv = [-1] + list(range(n - 1))
def unlink(i):                                    # remove node i in O(1)
    if prv[i] != -1: nxt[prv[i]] = nxt[i]
    if nxt[i] != -1: prv[nxt[i]] = prv[i]
unlink(2); unlink(4)
order, i = [], 0
while i != -1:
    order.append(i); i = nxt[i]
assert order == [0, 1, 3, 5]
```

---

## 11.5 Stack

`list` with `append` (push), `pop()` (pop), `[-1]` (peek), `if stack` (non-empty): all O(1) (§4.4). Never `pop(0)`.

## 11.6 Queue

`collections.deque` with `append` and `popleft`, both O(1) (§6.4). The classic interview variant builds a queue from two stacks, which gives amortised O(1) operations.

<details>
<summary>Spoiler fold: a queue from two stacks (Implement Queue using Stacks, 232)</summary>

```python
class TwoStackQueue:
    def __init__(self):
        self.inbox, self.outbox = [], []
    def push(self, x):
        self.inbox.append(x)
    def _shift(self):
        if not self.outbox:                       # only when empty: each item moves once, so amortised O(1)
            while self.inbox:
                self.outbox.append(self.inbox.pop())
    def pop(self):
        self._shift(); return self.outbox.pop()
    def peek(self):
        self._shift(); return self.outbox[-1]
    def empty(self):
        return not self.inbox and not self.outbox

q = TwoStackQueue()
for x in (1, 2, 3):
    q.push(x)
assert q.pop() == 1 and q.peek() == 2
q.push(4)
assert [q.pop(), q.pop(), q.pop()] == [2, 3, 4] and q.empty()
```

</details>

## 11.7 Deque

`collections.deque`: O(1) at both ends, O(n) in the middle, `maxlen` for bounded windows (§6.4).

## 11.8 Circular buffer (ring)

A fixed-capacity queue in a fixed list, with a head index and a size, wrapping with `%`. In Python, `deque(maxlen=k)` is the ready-made version when you only need "keep the last k".

<details>
<summary>Spoiler fold: circular queue in a fixed array (Design Circular Queue, 622)</summary>

```python
class Ring:
    def __init__(self, k):
        self.a, self.head, self.size, self.k = [0] * k, 0, 0, k
    def push(self, x):
        if self.size == self.k:
            return False
        self.a[(self.head + self.size) % self.k] = x
        self.size += 1
        return True
    def pop(self):
        if not self.size:
            return None
        x = self.a[self.head]
        self.head = (self.head + 1) % self.k
        self.size -= 1
        return x
    def front(self):
        return self.a[self.head] if self.size else None
    def rear(self):
        return self.a[(self.head + self.size - 1) % self.k] if self.size else None

r = Ring(3)
assert r.push(1) and r.push(2) and r.push(3) and not r.push(4)
assert r.pop() == 1 and r.push(4) and r.front() == 2 and r.rear() == 4
```

</details>

---

## 11.9 Hash map, hash set, multiset, bidirectional map

| Structure | Python | Section |
|---|---|---|
| hash map (`unordered_map`, `HashMap`) | `dict` | §6.1 |
| hash set (`unordered_set`, `HashSet`) | `set` | §6.3 |
| map with default values | `defaultdict` | §6.5 |
| multiset / frequency table | `Counter`, or `[0] * k` for small integer ranges | §6.6 |
| insertion-ordered map with moves | `OrderedDict` (or plain `dict` if you only need insertion order) | §6.7 |
| bidirectional map | two dicts kept in sync | below |
| hashable set (a set as a key) | `frozenset` | §6.3.1 |

```python
fwd, back = {}, {}
def link(a, b):                                   # a <-> b, one-to-one (Isomorphic Strings, 205)
    if fwd.get(a, b) != b or back.get(b, a) != a:
        return False
    fwd[a], back[b] = b, a
    return True
assert link("e", "a") and link("g", "d") and link("e", "a") and not link("g", "a")
```

---

## 11.10 Monotonic stack

A stack whose contents stay sorted (increasing or decreasing) because every push first pops the elements that would break the order. It stores **indices** so that both positions and values are available. Day 9 derives why each element is pushed and popped at most once.

```python
nums = [2, 1, 5]
stack = []                                        # monotonic stacks usually hold INDICES, so you can read both
for i, x in enumerate(nums):                      # the position (for distances) and the value (nums[i])
    stack.append(i)
assert [nums[i] for i in stack] == nums
ans = [-1] * len(nums)                            # "no next greater element" default
ans0 = [0] * len(nums)                            # "zero days to wait" default (Daily Temperatures)
```

<details>
<summary>Spoiler fold: next greater element with a monotonic stack (Day 9)</summary>

```python
def next_greater(nums):
    ans = [-1] * len(nums)
    stack = []                                    # indices whose next greater element is not yet known; values decreasing
    for i, x in enumerate(nums):
        while stack and nums[stack[-1]] < x:
            ans[stack.pop()] = x
        stack.append(i)
    return ans

import random
for _ in range(200):
    a = [random.randrange(5) for _ in range(random.randrange(8))]
    brute = [next((y for y in a[i + 1:] if y > a[i]), -1) for i in range(len(a))]
    assert next_greater(a) == brute
```

</details>

## 11.11 Monotonic deque

The same idea on a `deque`, so that indices that fall out of a sliding window can also leave from the front.

<details>
<summary>Spoiler fold: sliding-window maximum with a monotonic deque (Day 9)</summary>

```python
from collections import deque

def window_max(nums, k):
    q, out = deque(), []                          # indices; their values decrease from front to back
    for i, x in enumerate(nums):
        while q and nums[q[-1]] <= x:
            q.pop()
        q.append(i)
        if q[0] <= i - k:                         # the front index has left the window
            q.popleft()
        if i >= k - 1:
            out.append(nums[q[0]])
    return out

import random
for _ in range(200):
    a = [random.randrange(10) for _ in range(random.randrange(1, 12))]
    k = random.randrange(1, len(a) + 1)
    assert window_max(a, k) == [max(a[i:i + k]) for i in range(len(a) - k + 1)]
```

</details>

---

## 11.12 Priority queues

| Need | Python |
|---|---|
| repeated minimum | `heapq` on a list (§7.2) |
| repeated maximum | `heapq` with negated keys, or the 3.14 `*_max` functions (§7.2.2) |
| priority with ties among objects | `(priority, counter, obj)` tuples (§7.2.3) |
| merge k sorted lists lazily | `heapq.merge(*lists)` (§7.2.1) |
| top k of n | `heapq.nlargest(k, data)` or a size-k heap |
| delete arbitrary items / change priorities | lazy deletion (fold below), or `SortedList` (§7.4) |
| min and max of the same changing collection | two heaps with lazy deletion, or `SortedList` |

<details>
<summary>Spoiler fold: a heap with lazy deletion (Days 18, 25 and 38 use this idea)</summary>

```python
import heapq
from collections import Counter

class LazyHeap:
    """Min-heap supporting remove(x) for values currently in it."""
    def __init__(self):
        self.h, self.dead, self.n = [], Counter(), 0
    def push(self, x):
        heapq.heappush(self.h, x); self.n += 1
    def remove(self, x):                          # O(1) now; the real removal happens when x reaches the top
        self.dead[x] += 1; self.n -= 1
    def _clean(self):
        while self.h and self.dead[self.h[0]]:
            self.dead[heapq.heappop(self.h)] -= 1
    def top(self):
        self._clean(); return self.h[0]
    def pop(self):
        self._clean(); self.n -= 1; return heapq.heappop(self.h)
    def __len__(self):
        return self.n

import random
lh, ref = LazyHeap(), []
for _ in range(3000):
    if ref and random.random() < 0.4:
        x = random.choice(ref); ref.remove(x); lh.remove(x)
    elif ref and random.random() < 0.3:
        assert lh.pop() == min(ref); ref.remove(min(ref))
    else:
        x = random.randrange(50); ref.append(x); lh.push(x)
    assert len(lh) == len(ref) and (not ref or lh.top() == min(ref))
```

</details>

## 11.13 Ordered map and ordered set

C++ `std::map`/`std::set`/`std::multiset` and Java `TreeMap`/`TreeSet` are balanced search trees: sorted iteration, min/max, predecessor/successor and insert/delete, each O(log n). Python's standard library has none. Use:

| Need | Python |
|---|---|
| sorted multiset with insert/delete/k-th/rank | `sortedcontainers.SortedList` (§7.4), or the paste-in class (§7.5) |
| sorted set without duplicates | `SortedSet` |
| sorted map with predecessor/successor keys | `SortedDict` with `bisect_left`/`peekitem` |
| static sorted data, only queries | a sorted `list` + `bisect` (§7.3) |
| keys from a small integer range | a Fenwick tree over counts (§11.19) |

```python
from sortedcontainers import SortedDict
cal = SortedDict()                                # start -> end of booked intervals
for s, e in [(10, 20), (30, 40)]:
    cal[s] = e
i = cal.bisect_right(25)                          # first key > 25
prev_start = cal.keys()[i - 1] if i > 0 else None # predecessor key (C++: --upper_bound)
next_start = cal.keys()[i] if i < len(cal) else None   # successor key (C++: upper_bound)
assert (prev_start, next_start) == (10, 30)
```

---

## 11.14 Binary trees and binary search trees

**Representations.**
- Node objects (`TreeNode` with `val`, `left`, `right`): what LeetCode uses (§13.1.3); build from LeetCode's level-order list with `build_tree` (§13.1.4).
- An array, for *complete* binary trees (heaps, segment trees): with 1-indexing, node `i` has children `2*i` and `2*i + 1` and parent `i // 2`; with 0-indexing, children `2*i + 1`, `2*i + 2`, parent `(i - 1) // 2` (§7.1).
- Parallel arrays `left[i]`, `right[i]`, `val[i]` (with -1 for "none"), when a problem gives the tree as index lists.

```python
left, right, val = [1, -1, -1], [2, -1, -1], [5, 3, 8]   # node 0 has children 1 and 2
assert val[left[0]] == 3 and val[right[0]] == 8 and left[1] == -1
complete = [None, 1, 2, 3, 4, 5]                  # 1-indexed array tree: index 0 unused
i = 2
assert complete[2 * i] == 4 and complete[2 * i + 1] == 5 and complete[i // 2] == 1
```

A **binary search tree** keeps every left-subtree value smaller and every right-subtree value larger than the node (Day 17 is built on this invariant).

<details>
<summary>Spoiler fold: BST insert, search and delete (Day 17)</summary>

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right

def insert(root, x):
    if root is None:
        return TreeNode(x)
    if x < root.val:
        root.left = insert(root.left, x)
    elif x > root.val:
        root.right = insert(root.right, x)
    return root

def search(root, x):
    while root and root.val != x:
        root = root.left if x < root.val else root.right
    return root

def delete(root, x):
    if root is None:
        return None
    if x < root.val:
        root.left = delete(root.left, x)
    elif x > root.val:
        root.right = delete(root.right, x)
    else:
        if root.left is None:
            return root.right
        if root.right is None:
            return root.left
        succ = root.right                         # smallest value in the right subtree
        while succ.left:
            succ = succ.left
        root.val = succ.val
        root.right = delete(root.right, succ.val)
    return root

def inorder(root):
    return inorder(root.left) + [root.val] + inorder(root.right) if root else []

import random
for _ in range(100):
    vals = random.sample(range(50), 15)
    root = None
    for v in vals:
        root = insert(root, v)
    assert inorder(root) == sorted(vals)
    for v in random.sample(vals, 7):
        root = delete(root, v); vals.remove(v)
        assert inorder(root) == sorted(vals) and search(root, v) is None
```

</details>

Python has no built-in *balanced* BST; an unbalanced one degrades to O(n) per operation on sorted input. For ordered-set needs use §11.13.

## 11.15 Trees in general: parents, children, depths, Euler tours

```python
n = 5
edges = [[0, 1], [0, 2], [1, 3], [1, 4]]
adj = [[] for _ in range(n)]
for u, v in edges:
    adj[u].append(v); adj[v].append(u)
parent = [-1] * n                                 # filled by a traversal from the root
depth = [0] * n
children = [[] for _ in range(n)]

class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right
root = TreeNode(1, TreeNode(2), TreeNode(3))
par = {root: None, root.left: root, root.right: root}   # parent pointers kept in a dict (nodes hash by identity)
assert par[root.left] is root
```

```python
class NaryNode:                                   # N-ary tree node (LeetCode 429, 559, 589, 590)
    def __init__(self, val=None, children=None):
        self.val = val
        self.children = children if children is not None else []
root = NaryNode(1, [NaryNode(2), NaryNode(3, [NaryNode(4)])])
assert [c.val for c in root.children] == [2, 3] and root.children[1].children[0].val == 4

parent = [-1, 0, 0, 1, 1]                         # a tree given as a parent array (root has -1)
children = [[] for _ in parent]
for v, p in enumerate(parent):
    if p != -1:
        children[p].append(v)
assert children == [[1, 2], [3, 4], [], [], []]

tin, tout = [0] * 5, [0] * 5                      # Euler-tour arrays: entry and exit times of each node
# u is an ancestor of v exactly when tin[u] <= tin[v] and tout[v] <= tout[u]; the arrays are filled by a DFS (Day 40).
```

<details>
<summary>Spoiler fold: parent, depth and BFS order from an edge list, without recursion (Days 22 to 24 derive traversals)</summary>

```python
from collections import deque

def root_tree(n, edges, root=0):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v); adj[v].append(u)
    parent, depth, order = [-1] * n, [0] * n, []
    seen = [False] * n
    seen[root] = True
    q = deque([root])
    while q:
        u = q.popleft()
        order.append(u)                           # BFS order: every parent comes before its children
        for v in adj[u]:
            if not seen[v]:
                seen[v] = True
                parent[v], depth[v] = u, depth[u] + 1
                q.append(v)
    return parent, depth, order

parent, depth, order = root_tree(5, [[0, 1], [0, 2], [1, 3], [1, 4]])
assert parent == [-1, 0, 0, 1, 1] and depth == [0, 1, 1, 2, 2] and order[0] == 0
size = [1] * 5
for u in reversed(order):                         # children before parents: subtree sizes without recursion
    if parent[u] != -1:
        size[parent[u]] += size[u]
assert size == [5, 3, 1, 1, 1]
```

</details>

## 11.16 Heap

A complete binary tree in a list, managed by `heapq` (§7.1, §7.2).

---

## 11.17 Trie (prefix tree)

```python
root = {}                                         # dict of dicts, with a marker key for "a word ends here"
END = "$"
for word in ["app", "apple"]:
    node = root
    for ch in word:
        node = node.setdefault(ch, {})
    node[END] = True
node = root
for ch in "app":
    node = node[ch]
assert END in node and "l" in node                # "app" is a word and a prefix of another
# The class version (TrieNode with children and end) is in §10.6.
```

**Three representations**, from simplest to fastest:
1. dict of dicts with an end marker (above);
2. `TrieNode` objects with a `children` dict and an `end` flag (§10.6);
3. parallel arrays (competitive form): node `i` has `child[i][c]` (0 meaning "none", since the root is node 0 and is nobody's child) and `end[i]`; a new node is an append.

<details>
<summary>Spoiler fold: trie insert, search and prefix search, dict and array forms (Day 26)</summary>

```python
class Trie:                                       # dict-of-dicts form (Implement Trie, 208)
    END = "$"
    def __init__(self):
        self.root = {}
    def insert(self, word):
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node[self.END] = True
    def _walk(self, s):
        node = self.root
        for ch in s:
            if ch not in node:
                return None
            node = node[ch]
        return node
    def search(self, word):
        node = self._walk(word)
        return node is not None and self.END in node
    def startsWith(self, prefix):
        return self._walk(prefix) is not None

class ArrayTrie:                                  # parallel-array form: lowercase letters only
    def __init__(self):
        self.child = [[0] * 26]                   # node 0 is the root
        self.end = [False]
    def insert(self, word):
        u = 0
        for ch in word:
            c = ord(ch) - 97
            if not self.child[u][c]:
                self.child[u][c] = len(self.child)
                self.child.append([0] * 26)
                self.end.append(False)
            u = self.child[u][c]
        self.end[u] = True
    def search(self, word, prefix=False):
        u = 0
        for ch in word:
            u = self.child[u][ord(ch) - 97]
            if not u:
                return False
        return prefix or self.end[u]

import random
words = ["".join(random.choice("abc") for _ in range(random.randrange(1, 5))) for _ in range(60)]
t, at = Trie(), ArrayTrie()
for w in words[:30]:
    t.insert(w); at.insert(w)
for w in words:
    assert t.search(w) == at.search(w) == (w in words[:30])
    assert t.startsWith(w) == at.search(w, prefix=True) == any(x.startswith(w) for x in words[:30])
```

</details>

## 11.18 Union-find (disjoint set union)

```python
n = 5
parent = list(range(n))                           # each node starts as its own root
size = [1] * n                                    # or rank = [0] * n
components = n
assert parent == [0, 1, 2, 3, 4]

labels = ["a", "b"]                               # arbitrary labels: a dict, created on first sight
parent_d = {}
for x in labels:
    parent_d.setdefault(x, x)
assert parent_d == {"a": "a", "b": "b"}
```

<details>
<summary>Spoiler fold: union-find with path compression and union by size (Day 25)</summary>

```python
class DSU:
    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n
        self.count = n                            # number of components
    def find(self, x):                            # iterative: no recursion depth problems
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:             # path compression: point everything on the path at the root
            self.parent[x], x = root, self.parent[x]
        return root
    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra                      # attach the smaller tree under the larger
        self.size[ra] += self.size[rb]
        self.count -= 1
        return True

import random
for _ in range(50):
    n = 30
    d = DSU(n)
    comp = list(range(n))                         # brute force: a label per node
    for _ in range(40):
        a, b = random.randrange(n), random.randrange(n)
        merged = d.union(a, b)
        assert merged == (comp[a] != comp[b])
        old, new = comp[b], comp[a]
        comp = [new if c == old else c for c in comp]
        assert d.count == len(set(comp))
    for a in range(n):
        for b in range(n):
            assert (d.find(a) == d.find(b)) == (comp[a] == comp[b])
```

Note the tuple assignment `self.parent[x], x = root, self.parent[x]`: the right side is evaluated first, then `parent[x]` is assigned while `x` still has its old value, then `x` moves on. Reversing the order of the targets would break it (§1.4.1).

</details>

## 11.19 Range-query structures: Fenwick tree, segment tree, sparse table

```python
n = 8
fenwick = [0] * (n + 1)                           # a Fenwick tree is 1-indexed: index 0 unused
seg = [0] * (4 * n)                               # a recursive segment tree: 4n is always enough
seg_iter = [0] * (2 * n)                          # an iterative (bottom-up) segment tree: 2n
assert len(fenwick) == 9 and len(seg) == 32 and len(seg_iter) == 16
```

| Structure | Build | Point update | Range query | Typical use |
|---|---|---|---|---|
| prefix-sum array | O(n) | O(n) (rebuild) | O(1) | static sums (§11.22) |
| Fenwick tree (binary indexed tree) | O(n log n), or O(n) | O(log n) | O(log n) prefix, so range via two prefixes | sums and counts with updates |
| segment tree | O(n) | O(log n) | O(log n) for any associative operation | min, max, gcd, sums; lazy version for range updates |
| sparse table | O(n log n) | not supported | O(1) for idempotent operations (min, max, gcd) | static range minimum |

<details>
<summary>Spoiler fold: Fenwick tree, iterative segment tree, lazy segment tree, sparse table (Day 41)</summary>

```python
import random

class Fenwick:
    """Point add, prefix sum. Public indices are 0-based; the tree is 1-based internally."""
    def __init__(self, n):
        self.n, self.t = n, [0] * (n + 1)
    def add(self, i, delta):
        i += 1
        while i <= self.n:
            self.t[i] += delta
            i += i & -i                           # move to the next node responsible for i
    def prefix(self, i):                          # sum of a[0..i-1]
        s = 0
        while i > 0:
            s += self.t[i]
            i -= i & -i                           # drop the lowest set bit
        return s
    def range_sum(self, l, r):                    # sum of a[l..r], inclusive
        return self.prefix(r + 1) - self.prefix(l)

class SegTree:
    """Iterative (bottom-up) segment tree over any associative op with identity e."""
    def __init__(self, data, op=min, e=float("inf")):
        self.n, self.op, self.e = len(data), op, e
        self.t = [e] * self.n + list(data)        # leaves at n..2n-1, internal nodes at 1..n-1
        for i in range(self.n - 1, 0, -1):
            self.t[i] = op(self.t[2 * i], self.t[2 * i + 1])
    def update(self, i, value):
        i += self.n
        self.t[i] = value
        while i > 1:
            i //= 2
            self.t[i] = self.op(self.t[2 * i], self.t[2 * i + 1])
    def query(self, l, r):                        # op over data[l..r-1], half-open
        resl = resr = self.e
        l += self.n; r += self.n
        while l < r:
            if l & 1:
                resl = self.op(resl, self.t[l]); l += 1
            if r & 1:
                r -= 1; resr = self.op(self.t[r], resr)
            l //= 2; r //= 2
        return self.op(resl, resr)

class LazySegTree:
    """Range add, range sum (recursive, 4n arrays)."""
    def __init__(self, data):
        self.n = len(data)
        self.sum = [0] * (4 * self.n)
        self.lazy = [0] * (4 * self.n)
        self._build(1, 0, self.n - 1, data)
    def _build(self, node, lo, hi, data):
        if lo == hi:
            self.sum[node] = data[lo]; return
        mid = (lo + hi) // 2
        self._build(2 * node, lo, mid, data); self._build(2 * node + 1, mid + 1, hi, data)
        self.sum[node] = self.sum[2 * node] + self.sum[2 * node + 1]
    def _push(self, node, lo, hi):
        if self.lazy[node]:
            mid = (lo + hi) // 2
            for child, a, b in ((2 * node, lo, mid), (2 * node + 1, mid + 1, hi)):
                self.sum[child] += self.lazy[node] * (b - a + 1)
                self.lazy[child] += self.lazy[node]
            self.lazy[node] = 0
    def add(self, l, r, v, node=1, lo=0, hi=None):  # a[l..r] += v
        if hi is None: hi = self.n - 1
        if r < lo or hi < l: return
        if l <= lo and hi <= r:
            self.sum[node] += v * (hi - lo + 1); self.lazy[node] += v; return
        self._push(node, lo, hi)
        mid = (lo + hi) // 2
        self.add(l, r, v, 2 * node, lo, mid); self.add(l, r, v, 2 * node + 1, mid + 1, hi)
        self.sum[node] = self.sum[2 * node] + self.sum[2 * node + 1]
    def query(self, l, r, node=1, lo=0, hi=None):    # sum of a[l..r]
        if hi is None: hi = self.n - 1
        if r < lo or hi < l: return 0
        if l <= lo and hi <= r: return self.sum[node]
        self._push(node, lo, hi)
        mid = (lo + hi) // 2
        return self.query(l, r, 2 * node, lo, mid) + self.query(l, r, 2 * node + 1, mid + 1, hi)

class SparseTable:
    """Static range minimum in O(1) after O(n log n) build."""
    def __init__(self, a):
        self.t = [a[:]]
        j = 1
        while (1 << j) <= len(a):
            prev, half = self.t[-1], 1 << (j - 1)
            self.t.append([min(prev[i], prev[i + half]) for i in range(len(a) - (1 << j) + 1)])
            j += 1
    def query(self, l, r):                        # min of a[l..r], inclusive
        k = (r - l + 1).bit_length() - 1
        return min(self.t[k][l], self.t[k][r - (1 << k) + 1])

random.seed(3)
a = [random.randrange(-50, 50) for _ in range(40)]
fw, st, lz, sp = Fenwick(len(a)), SegTree(a), LazySegTree(a), SparseTable(a)
for i, x in enumerate(a):
    fw.add(i, x)
for l in range(len(a)):
    for r in range(l, len(a)):
        assert fw.range_sum(l, r) == sum(a[l:r + 1])
        assert st.query(l, r + 1) == min(a[l:r + 1]) == sp.query(l, r)
        assert lz.query(l, r) == sum(a[l:r + 1])
b = a[:]
for _ in range(300):
    if random.random() < 0.5:
        i, v = random.randrange(len(b)), random.randrange(-50, 50)
        fw.add(i, v - b[i]); st.update(i, v); b[i] = v
    l = random.randrange(len(b)); r = random.randrange(l, len(b))
    assert fw.range_sum(l, r) == sum(b[l:r + 1]) and st.query(l, r + 1) == min(b[l:r + 1])
c = a[:]
for _ in range(300):
    l = random.randrange(len(c)); r = random.randrange(l, len(c)); v = random.randrange(-5, 6)
    lz.add(l, r, v)
    for i in range(l, r + 1): c[i] += v
    ql = random.randrange(len(c)); qr = random.randrange(ql, len(c))
    assert lz.query(ql, qr) == sum(c[ql:qr + 1])
import math
gcd_tree = SegTree([12, 18, 8, 30], op=math.gcd, e=0)          # any associative op with an identity
assert gcd_tree.query(0, 2) == 6 and gcd_tree.query(0, 4) == 2
```

</details>

---

## 11.20 Graphs

> **Before you read.** Course Schedule (207) gives `prerequisites[i] = [a, b]`, meaning "take b before a". Which way does the edge point?

```python
from collections import defaultdict

n = 4
edges = [[0, 1], [1, 2], [2, 0], [2, 3]]

adj = [[] for _ in range(n)]                      # nodes are 0..n-1: a list of lists
for u, v in edges:
    adj[u].append(v)
    adj[v].append(u)                              # undirected: both directions
assert adj[2] == [1, 0, 3]

dadj = [[] for _ in range(n)]                     # directed: one direction
indeg = [0] * n
for u, v in edges:
    dadj[u].append(v)
    indeg[v] += 1
assert indeg == [1, 1, 1, 1]

prereq = [[1, 0], [2, 1]]                         # [a, b] = "b before a", so the edge is b -> a
course_adj = [[] for _ in range(3)]
for a, b in prereq:
    course_adj[b].append(a)
assert course_adj == [[1], [2], []]

wadj = [[] for _ in range(n)]                     # weighted: (neighbour, weight) pairs
for u, v, w in [(0, 1, 5), (1, 2, 2)]:
    wadj[u].append((v, w))
for v, w in wadj[0]:
    assert (v, w) == (1, 5)

one_based = [[1, 2], [2, 3]]                      # input numbered 1..n: allocate n + 1 and ignore slot 0
adj1 = [[] for _ in range(3 + 1)]
for u, v in one_based:
    adj1[u].append(v)
assert adj1[0] == [] and adj1[2] == [3]

tickets = [["JFK", "SFO"], ["JFK", "ATL"]]        # labels that are not 0..n-1: a defaultdict
g = defaultdict(list)
for a, b in tickets:
    g[a].append(b)
assert g["JFK"] == ["SFO", "ATL"] and "SFO" not in g   # a node with no outgoing edges has no key
nodes = {x for e in tickets for x in e}            # so keep the node set separately when you need all nodes
assert nodes == {"JFK", "SFO", "ATL"}

INF = float("inf")
mat = [[INF] * n for _ in range(n)]               # adjacency / distance matrix (all-pairs, Day 39)
for i in range(n):
    mat[i][i] = 0
mat[0][1] = 5
edge_set = {(u, v) for u, v in edges} | {(v, u) for u, v in edges}   # O(1) "is there an edge?"
assert (1, 0) in edge_set

dist = [INF] * n                                  # single-source distances
dist[0] = 0
parent = [-1] * n                                 # for rebuilding a path
color = [0] * n                                   # 0 unvisited, 1 in progress, 2 done (cycle detection)

word = "hit"                                      # implicit graph: neighbours generated on the fly (Word Ladder)
neighbours = [word[:i] + c + word[i + 1:] for i in range(len(word)) for c in "abcdefghijklmnopqrstuvwxyz" if c != word[i]]
assert len(neighbours) == 3 * 25 and "hot" in neighbours
```

### 11.20.1 Compressed adjacency (CSR): the fast form for large graphs

A list of 10^6 small lists is slow to build and heavy. Competitive programmers store all adjacency in three flat arrays: `start[u]` (where u's neighbours begin), and one array of neighbours sorted by source. Building it is a counting sort over the edges.

```python
n = 4
edges = [(0, 1), (2, 3), (0, 2), (1, 2)]          # directed u -> v
deg = [0] * (n + 1)
for u, _ in edges:
    deg[u + 1] += 1
start = deg[:]
for i in range(n):
    start[i + 1] += start[i]                      # prefix sums: start[u]..start[u+1]-1 are u's slots
nbr = [0] * len(edges)
fill = start[:]
for u, v in edges:
    nbr[fill[u]] = v
    fill[u] += 1
assert [nbr[start[u]:start[u + 1]] for u in range(n)] == [[1, 2], [2], [3], []]
```

[Likely] On PyPy, flat integer arrays like these are much faster and smaller than lists of lists; on CPython the gain is mostly memory.

## 11.21 Grids

```python
grid = [[1, 1, 0],
        [0, 1, 0],
        [1, 0, 1]]
R, C = len(grid), len(grid[0])
DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))         # down, up, right, left
DIRS8 = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0)]
assert len(DIRS8) == 8

def neighbours(r, c):
    for dr, dc in DIRS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < R and 0 <= nc < C:           # bounds check BEFORE indexing
            yield nr, nc
assert sorted(neighbours(0, 0)) == [(0, 1), (1, 0)]

ones = [(r, c) for r in range(R) for c in range(C) if grid[r][c] == 1]
assert len(ones) == 5

seen = [[False] * C for _ in range(R)]            # visited marks, separate from the input
g2 = [row[:] for row in grid]                     # or copy and overwrite cells in the copy
g2[0][0] = 2                                      # "mark visited" by changing the value
assert grid[0][0] == 1

assert grid[-1][0] == 1                           # a NEGATIVE index silently wraps to the last row:
r = -1                                            # that is why the bounds check must come first
assert not (0 <= r < R)

board = [list("ab"), list("cd")]                  # character grid from strings, editable
board[1][0] = "#"
assert board == [["a", "b"], ["#", "d"]]

diag, anti = {}, {}                               # cells on one diagonal share r - c; on an anti-diagonal r + c
for r in range(R):
    for c in range(C):
        diag.setdefault(r - c, []).append(grid[r][c])
        anti.setdefault(r + c, []).append(grid[r][c])
assert diag[0] == [1, 1, 1] and anti[2] == [0, 1, 1]
```

```python
R, C = 3, 4
code = lambda r, c: r * C + c                     # one integer per cell: cheap to hash, store in a deque or a set
decode = lambda k: divmod(k, C)
assert decode(code(2, 3)) == (2, 3)
padded = ["#" * (C + 2)] + ["#" + "...." + "#" for _ in range(R)] + ["#" * (C + 2)]   # a border of walls
assert padded[0][0] == "#" and padded[1][1] == "."  # neighbours of interior cells never fall outside: no bounds checks
```

## 11.22 Prefix-sum and difference arrays

```python
from itertools import accumulate
a = [3, 1, 4, 1, 5]
pre = [0] * (len(a) + 1)                          # pre[i] = sum of a[:i]
for i, x in enumerate(a):
    pre[i + 1] = pre[i] + x
assert pre == list(accumulate(a, initial=0)) == [0, 3, 4, 8, 9, 14]
assert pre[4] - pre[1] == sum(a[1:4])             # sum of a[1..3]
R, C = 2, 3
pre2 = [[0] * (C + 1) for _ in range(R + 1)]      # 2D: one extra row and column of zeros
diff = [0] * (len(a) + 1)                         # difference array: one extra slot for the "end + 1" write
```

## 11.23 LRU cache structure

A hash map from key to node plus a doubly linked list in recency order: lookup, move-to-front and evict-from-back are all O(1). `OrderedDict` packages both (§6.7).

<details>
<summary>Spoiler fold: LRU Cache with a dict and a doubly linked list (Day 26)</summary>

```python
class Node:
    __slots__ = ("key", "val", "prev", "next")
    def __init__(self, key=0, val=0):
        self.key, self.val, self.prev, self.next = key, val, None, None

class LRUCache:
    def __init__(self, capacity):
        self.cap, self.map = capacity, {}
        self.head, self.tail = Node(), Node()     # head.next = most recent, tail.prev = least recent
        self.head.next, self.tail.prev = self.tail, self.head
    def _unlink(self, node):
        node.prev.next, node.next.prev = node.next, node.prev
    def _push_front(self, node):
        node.prev, node.next = self.head, self.head.next
        self.head.next.prev = node
        self.head.next = node
    def get(self, key):
        node = self.map.get(key)
        if node is None:
            return -1
        self._unlink(node); self._push_front(node)
        return node.val
    def put(self, key, value):
        node = self.map.get(key)
        if node:
            node.val = value
            self._unlink(node); self._push_front(node)
            return
        if len(self.map) == self.cap:
            lru = self.tail.prev
            self._unlink(lru)
            del self.map[lru.key]
        node = Node(key, value)
        self.map[key] = node
        self._push_front(node)

from collections import OrderedDict
import random
for _ in range(50):
    cap = random.randrange(1, 5)
    mine, ref = LRUCache(cap), OrderedDict()
    for _ in range(200):
        k = random.randrange(8)
        if random.random() < 0.5:
            want = -1
            if k in ref:
                ref.move_to_end(k); want = ref[k]
            assert mine.get(k) == want
        else:
            v = random.randrange(100)
            mine.put(k, v)
            ref[k] = v; ref.move_to_end(k)
            if len(ref) > cap:
                ref.popitem(last=False)
```

</details>

## 11.24 Interval sets

A set of disjoint intervals kept sorted by start, as a list of `[start, end]` pairs (searched with `bisect`) or a `SortedDict` from start to end (§11.13). Inserting merges overlaps; queries find the interval containing a point with one binary search.

<details>
<summary>Spoiler fold: add an interval to a sorted disjoint list, merging overlaps (Insert Interval 57, Range Module 715)</summary>

```python
import bisect

def add_interval(starts, ends, s, e):
    """starts/ends: parallel sorted lists of disjoint closed intervals. Insert [s, e], merging overlaps."""
    i = bisect.bisect_left(ends, s)               # first interval that ends at or after s
    j = bisect.bisect_right(starts, e)            # first interval that starts after e
    if i < j:                                     # intervals i..j-1 overlap [s, e]: merge them
        s, e = min(s, starts[i]), max(e, ends[j - 1])
    starts[i:j], ends[i:j] = [s], [e]

def covered(starts, ends, x):
    i = bisect.bisect_right(starts, x) - 1
    return i >= 0 and ends[i] >= x

import random
for _ in range(200):
    starts, ends, cells = [], [], set()
    for _ in range(8):
        s = random.randrange(30); e = s + random.randrange(5)
        add_interval(starts, ends, s, e)
        cells |= set(range(s, e + 1))
        assert all(ends[k] < starts[k + 1] for k in range(len(starts) - 1))   # still sorted and disjoint
        assert all(covered(starts, ends, x) == (x in cells) for x in range(40))
```

</details>

## 11.25 Bitsets and bitmasks

An `int` is a bitset of any size with fast whole-set operations (§9.7); a `bytearray` is a byte-per-flag array with fast slice assignment (§4.9); a small `int` is a subset of up to about 20 items for bitmask DP (§9.4).

## 11.26 Intervals and events

```python
intervals = [[5, 7], [1, 3], [2, 4]]
intervals.sort()                                  # lists compare by start, then end
assert intervals == [[1, 3], [2, 4], [5, 7]]
merged = [intervals[0][:]]                        # keep LISTS (not tuples) if you will update the end in place
merged[-1][1] = max(merged[-1][1], 4)
assert merged == [[1, 4]]
assert intervals[0] == [1, 3]                     # the [:] copy protected the input

events = []                                       # sweep-line events as (time, kind) tuples
for s, e in [[1, 3], [3, 5]]:
    events.append((s, +1))
    events.append((e, -1))
events.sort()                                     # at equal times, -1 sorts before +1:
assert events == [(1, 1), (3, -1), (3, 1), (5, -1)]   # an interval ending at 3 is closed before one starting at 3
# Choosing the tie order is part of each problem (Days 13 and 38); the tuple's second field is how you encode it.

starts = sorted(s for s, _ in [[1, 3], [2, 4]])   # parallel sorted arrays of starts and ends
ends = sorted(e for _, e in [[1, 3], [2, 4]])
assert starts == [1, 2] and ends == [3, 4]
```

## 11.27 Dynamic-programming tables and memos

```python
n, m = 3, 4
INF = float("inf")
dp1 = [0] * (n + 1)                               # dp[i] for prefixes of length 0..n
dp2 = [[0] * (m + 1) for _ in range(n + 1)]       # dp[i][j] for s[:i] and t[:j]: one extra row and column
assert len(dp2) == n + 1 and len(dp2[0]) == m + 1
best = [INF] * (n + 1)                            # minimisation starts at infinity
best[0] = 0
worst = [-INF] * (n + 1)                          # maximisation starts at minus infinity
can = [False] * (n + 1)                           # reachability starts False
can[0] = True
dp3 = [[[0] * 2 for _ in range(m)] for _ in range(n)]   # dp[i][j][state]: build from the innermost size outward
assert len(dp3) == n and len(dp3[0]) == m and len(dp3[0][0]) == 2
prev_row, cur_row = [0] * (m + 1), [0] * (m + 1)  # two rows instead of the full table
prev_row, cur_row = cur_row, prev_row             # swap at the end of each row
order = list(range(n - 1, -1, -1))                # filling from the back: i = n-1 down to 0
assert order == [2, 1, 0]
memo = {}
memo[(2, 3)] = 7                                  # a memo keyed by the state tuple
assert memo.get((2, 3)) == 7 and memo.get((0, 0)) is None
k = 3
mask_dp = [[INF] * k for _ in range(1 << k)]      # dp[mask][last] for bitmask DP (Day 43)
assert len(mask_dp) == 8
```

**Memo forms, measured** (store-and-look-up of 10^6 states):

| Form | CPython 3.14 | PyPy 3.11 |
|---|---|---|
| `@cache` on a function | 180 ns per state | 108 ns |
| dict keyed by the state | 121 ns | 71 ns |
| list indexed by the state | 77 ns | 3.5 ns |

So when states are small integers (or tuples you can encode as one integer, `i * M + j`), a list memo is the fastest by far, and on PyPy by a factor of 30. `@cache` is the shortest to write and fine when the state count is modest; remember its recursion-depth limit (§2.5).

## 11.28 Matrices

```python
n = 3
I = [[int(i == j) for j in range(n)] for i in range(n)]          # identity
A = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
T = [list(r) for r in zip(*A)]                                   # transpose
assert T[0] == [1, 4, 7]
def matmul(X, Y, mod=None):
    Yt = list(zip(*Y))                                           # columns of Y as tuples: faster inner loop
    out = [[sum(a * b for a, b in zip(row, col)) for col in Yt] for row in X]
    return [[v % mod for v in r] for r in out] if mod else out
assert matmul(A, I) == A and matmul(I, A) == A
sparse = {(0, 2): 5, (100000, 7): 1}                             # a sparse matrix as a dict of keys
assert sparse.get((3, 3), 0) == 0
```

Raising a matrix to a large power (for linear recurrences) uses repeated squaring with `matmul`; the technique belongs to Day 36.

## 11.29 Coordinate compression

When values are huge but few (up to 10^9, at most 10^5 distinct), map them to ranks 0..k-1 so they can index arrays and Fenwick trees.

```python
import bisect
vals = [1000000000, 5, 70, 5, 3]
xs = sorted(set(vals))                            # the distinct values, sorted
rank = {v: i for i, v in enumerate(xs)}           # value -> rank, O(1) lookups
assert [rank[v] for v in vals] == [3, 1, 2, 1, 0]
assert bisect.bisect_left(xs, 70) == 2            # or binary search, for values not stored in the dict
```

## 11.30 Factorial tables for combinations modulo a prime

<details>
<summary>Spoiler fold: factorials and inverse factorials mod p, and nCr in O(1) (Day 36)</summary>

```python
MOD = 10**9 + 7
N = 1000
fact = [1] * (N + 1)
for i in range(1, N + 1):
    fact[i] = fact[i - 1] * i % MOD
inv_fact = [1] * (N + 1)
inv_fact[N] = pow(fact[N], MOD - 2, MOD)          # one modular inverse (Fermat), then walk down
for i in range(N, 0, -1):
    inv_fact[i - 1] = inv_fact[i] * i % MOD
def nCr(n, r):
    if r < 0 or r > n:
        return 0
    return fact[n] * inv_fact[r] % MOD * inv_fact[n - r] % MOD

import math
for n in range(0, 60, 7):
    for r in range(n + 1):
        assert nCr(n, r) == math.comb(n, r) % MOD
```

</details>

## 11.31 What Python lacks, and what to use instead

| C++ / Java structure | Python replacement |
|---|---|
| `std::vector`, `ArrayList` | `list` |
| `std::array`, raw arrays | `list`, or `array.array` for raw numbers |
| `std::pair`, `std::tuple`, small `struct` | `tuple`, `namedtuple`, `dataclass(slots=True)` |
| `std::stack`, `Stack` | `list` |
| `std::queue`, `ArrayDeque`, `std::deque` | `collections.deque` |
| `std::priority_queue` (max by default!), `PriorityQueue` (min) | `heapq` (always min: negate for max) |
| `std::set`, `std::multiset`, `TreeSet` | `SortedList` / `SortedSet` |
| `std::map`, `TreeMap` | `SortedDict` |
| `std::unordered_map`, `HashMap` | `dict` |
| `std::unordered_set`, `HashSet` | `set` |
| `std::bitset<N>` | `int` or `bytearray` |
| `lower_bound` / `upper_bound` | `bisect_left` / `bisect_right` |
| `std::list` (doubly linked) | node class with sentinels, or `prv`/`nxt` arrays |
| balanced BST, treap, skip list | `SortedList` (no need to write one) |

The full C++ to Python syntax map (functions such as `next_permutation`, `__builtin_popcount`, `LLONG_MAX`) is in §13.5.
