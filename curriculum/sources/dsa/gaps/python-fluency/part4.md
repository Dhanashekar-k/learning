# Python fluency, Part 4 of 5: iteration, classes and every data structure

*Comprehensions, generators and classes, then every data structure the plan uses: what it is, how to represent and build it in Python, what each operation costs.*

## 4.1 Comprehensions

> **Before you read.** In `[x for row in grid for x in row]`, which loop is the outer one? What does `sum(g)` return the second time for the same generator `g`?

```python
nums = [1, 2, 3, 4, 5, 6]
assert [x * x for x in nums] == [1, 4, 9, 16, 25, 36]
assert [x for x in nums if x % 2 == 0] == [2, 4, 6]                # "if" after the loop FILTERS
assert [x if x % 2 == 0 else 0 for x in nums] == [0, 2, 0, 4, 0, 6] # "if ... else" before the loop MAPS
grid = [[1, 2], [3, 4]]
assert [x for row in grid for x in row] == [1, 2, 3, 4]            # left-to-right = outer-to-inner
assert [[x * 10 for x in row] for row in grid] == [[10, 20], [30, 40]]   # nested: keeps the shape
assert [(i, j) for i in range(2) for j in range(2) if i != j] == [(0, 1), (1, 0)]
assert {x: x * x for x in range(3)} == {0: 0, 1: 1, 2: 4}
assert {c for c in "banana"} == {"b", "a", "n"}
i = "unchanged"
_ = [i for i in range(3)]
assert i == "unchanged"                                            # the loop variable does not leak (Python 3)
```

**Speed.** Measured on CPython 3.14: building a list of 10^6 items with a comprehension cost about 32 ns per item, a `for` loop with `append` about 37 ns, `[0] * n` about 1 ns. Comprehensions are both shorter and faster; `[x] * n` is fastest when every slot starts with the same immutable value.

## 4.2 Generators: lazy, one pass

A generator expression looks like a comprehension in parentheses and produces values one at a time without building a list. Good for `sum`, `min`, `max`, `any`, `all`, `"".join`. A generator can be consumed only once.

```python
nums = [3, -1, 4]
assert sum(x * x for x in nums) == 26                              # no extra brackets needed as the only argument
assert max((x for x in nums if x < 4), default=None) == 3
assert sum(1 for x in nums if x > 0) == 2                          # counting matches
assert sum(x > 0 for x in nums) == 2                               # same: True counts as 1

g = (x for x in nums)
assert sum(g) == 6
assert sum(g) == 0                                                 # exhausted: the second pass sees nothing

def countdown(n):                                                  # a generator function uses yield
    while n > 0:
        yield n
        n -= 1
assert list(countdown(3)) == [3, 2, 1]

class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right
def inorder(node):                                                 # recursive generator with yield from
    if node:
        yield from inorder(node.left)
        yield node.val
        yield from inorder(node.right)
root = TreeNode(2, TreeNode(1), TreeNode(3))
assert list(inorder(root)) == [1, 2, 3]
it = inorder(root)
assert next(it) == 1 and next(it) == 2                             # pull values one at a time
assert next(iter([]), "empty") == "empty"                          # next with a default never raises
```

### 4.2.1 `send`: generators that receive values

`yield` is an expression: `value = yield x` hands `x` to the caller and pauses; the caller's `gen.send(v)` resumes the generator with `value = v`. The deep-recursion trampoline in §1.13.3 is built on exactly this.

```python
def running_total():
    total = 0
    while True:
        x = yield total                          # hand out the total, wait for the next number
        total += x
g = running_total()
assert next(g) == 0                               # run to the first yield
assert g.send(5) == 5 and g.send(3) == 8
```

## 4.3 Iterators and the iterator protocol

```python
it = iter([10, 20])
assert next(it) == 10 and next(it) == 20
try:
    next(it)
except StopIteration:
    pass                                                           # the end of an iterator

class Countdown:                                                   # a class becomes iterable with two methods
    def __init__(self, n):
        self.n = n
    def __iter__(self):
        return self
    def __next__(self):
        if self.n <= 0:
            raise StopIteration
        self.n -= 1
        return self.n + 1
assert list(Countdown(3)) == [3, 2, 1]
```

LeetCode's iterator problems (Peeking Iterator 284, Flatten Nested List Iterator 341, BST Iterator 173) use their own `next()` and `hasNext()` methods rather than this protocol; read the template.

```python
import io
lines = io.StringIO("a\nb\nEND\nc\n")
got = list(iter(lines.readline, "END\n"))         # iter(callable, sentinel): call until it returns the sentinel
assert got == ["a\n", "b\n"]
pairs = zip([1, 2], "ab")                         # zip, map, filter, enumerate, reversed are lazy iterators
assert next(pairs) == (1, "a") and list(pairs) == [(2, "b")] and list(pairs) == []
```

## 4.4 `map`, `filter`, `any`, `all`

```python
assert list(map(int, ["1", "2"])) == [1, 2]
assert list(map(str, [1, 2])) == ["1", "2"]
assert list(map(lambda a, b: a + b, [1, 2], [10, 20])) == [11, 22]   # map over two sequences
assert list(filter(lambda x: x > 1, [0, 1, 2, 3])) == [2, 3]
assert list(filter(None, [0, 1, "", "a", None])) == [1, "a"]        # None: keep truthy items
m = map(int, "12")
assert list(m) == [1, 2] and list(m) == []                          # map is lazy and one-pass too
assert any(c.isdigit() for c in "ab3") and all(c.isalpha() for c in "abc")
```

---

## 4.5 Classes: the minimum

> **Before you read.** You define `__eq__` on a class so that two points with equal coordinates are equal. Can you still put the points in a set?

```python
class Counter2:
    step = 1                                      # CLASS attribute: one value shared by all instances

    def __init__(self, start=0):                  # runs when you write Counter2(...)
        self.value = start                        # INSTANCE attribute: one per object

    def bump(self):                               # methods take self first
        self.value += self.step
        return self.value

    def __repr__(self):                           # what print() and the debugger show
        return f"Counter2({self.value})"

c = Counter2(5)
assert c.bump() == 6 and repr(c) == "Counter2(6)"
assert isinstance(c, Counter2)

class Bad:
    items = []                                    # a mutable class attribute is shared by EVERY instance
    def add(self, x):
        self.items.append(x)
a, b = Bad(), Bad()
a.add(1)
assert b.items == [1]                             # b sees a's item

class Good:
    def __init__(self):
        self.items = []                           # create per-instance state in __init__
a, b = Good(), Good()
a.items.append(1)
assert b.items == []
```

## 4.6 Node classes you will instantiate

```python
class DNode:                                      # doubly linked list node (LRU Cache, Day 26)
    __slots__ = ("key", "val", "prev", "next")    # optional: fixed attributes, less memory, slightly faster
    def __init__(self, key=0, val=0):
        self.key, self.val = key, val
        self.prev = self.next = None

head, tail = DNode(), DNode()                     # two sentinels, linked to each other
head.next, tail.prev = tail, head
assert head.next is tail and tail.prev is head
try:
    head.extra = 1                                # __slots__ forbids new attributes
except AttributeError:
    pass

class TrieNode:                                   # trie node (Day 26)
    __slots__ = ("children", "end")
    def __init__(self):
        self.children = {}                        # char -> TrieNode
        self.end = False                          # does a word end here?

root = TrieNode()
node = root
for ch in "hi":
    node = node.children.setdefault(ch, TrieNode())
node.end = True
assert root.children["h"].children["i"].end is True
```

## 4.7 Ordering objects: `__lt__` and `dataclass`

A heap or `sorted` only needs `<`. Define `__lt__`, or use a dataclass with `order=True` and exclude the fields that should not be compared.

```python
import heapq
from dataclasses import dataclass, field

class Task:
    def __init__(self, pri, name):
        self.pri, self.name = pri, name
    def __lt__(self, other):                      # what heapq and sorted call
        return (self.pri, self.name) < (other.pri, other.name)

h = [Task(2, "b"), Task(1, "z"), Task(1, "a")]
heapq.heapify(h)
assert heapq.heappop(h).name == "a"
assert [t.name for t in sorted(h)] == ["z", "b"]

@dataclass(order=True)                            # generates __init__, __repr__, __eq__ and the comparisons
class Job:
    pri: int
    name: str = field(compare=False)              # not part of the ordering
j = [Job(3, "x"), Job(1, "y")]
assert min(j).name == "y" and Job(1, "p") == Job(1, "q")   # compare=False fields are ignored by == too
```

```python
from dataclasses import dataclass, field

@dataclass(frozen=True)                           # immutable and hashable: usable as a dict key or set member
class Point:
    x: int
    y: int
p = Point(1, 2)
assert {p: "here"}[Point(1, 2)] == "here"
try:
    p.x = 5
except Exception as e:
    assert type(e).__name__ == "FrozenInstanceError"

@dataclass(slots=True)                            # 3.10+: generates __slots__ (less memory, faster attributes)
class Edge:
    u: int
    v: int
    w: int = 1
    tags: list = field(default_factory=list)      # a mutable default needs default_factory (never "= []")
e = Edge(0, 1)
assert (e.u, e.v, e.w, e.tags) == (0, 1, 1, [])
```

## 4.8 Equality and hashing

[Certain] By default an object equals only itself and hashes by identity, so two separately created objects with the same fields are different set members. If you define `__eq__`, Python sets `__hash__` to `None` and the class becomes unhashable, unless you also define `__hash__`, consistently with `__eq__`.

```python
class P1:
    def __init__(self, x, y):
        self.x, self.y = x, y
assert len({P1(1, 2), P1(1, 2)}) == 2             # identity: two members

class P2:
    def __init__(self, x, y):
        self.x, self.y = x, y
    def __eq__(self, other):
        return (self.x, self.y) == (other.x, other.y)
try:
    {P2(1, 2)}
except TypeError as e:
    assert "unhashable type" in str(e)            # __eq__ without __hash__

class P3(P2):
    def __hash__(self):
        return hash((self.x, self.y))             # hash the same fields __eq__ compares
assert len({P3(1, 2), P3(1, 2)}) == 1

class Node:                                       # Clone Graph keys a dict by the ORIGINAL nodes:
    def __init__(self, val):                      # identity hashing is exactly what you want there
        self.val = val
a = Node(1)
copies = {a: Node(1)}
assert copies[a].val == 1 and copies[a] is not a
```

## 4.9 Small extras

```python
class Stack:
    def __init__(self):
        self._data = []                           # a leading underscore means "internal" (a convention only)
    def push(self, x):
        self._data.append(x)
    def __len__(self):                            # len(stack) and truthiness
        return len(self._data)
    def __contains__(self, x):                    # x in stack
        return x in self._data
    @staticmethod
    def describe():                               # no self: a plain function inside the class
        return "LIFO"

s = Stack()
assert not s                                      # __len__ == 0 makes it falsy
s.push(3)
assert len(s) == 1 and 3 in s and Stack.describe() == "LIFO"
```

`class Solution(object):` in LeetCode's "Python" (version 2) template and `class Solution:` in "Python3" mean the same thing in Python 3. Choose "Python3".

## 4.10 Every special method you are likely to write

| Method | Called by | Typical use |
|---|---|---|
| `__init__(self, ...)` | `Cls(...)` | set up instance attributes |
| `__repr__(self)` | `repr(x)`, debugger, printing a list of them | debugging output |
| `__lt__(self, other)` | `<`, `sorted`, `heapq`, `min`, `max` | ordering in heaps |
| `__eq__(self, other)`, `__hash__(self)` | `==`, `dict`, `set` | value-based keys (§4.8) |
| `__len__(self)` | `len(x)`, truthiness | container classes |
| `__bool__(self)` | `if x:` | truthiness |
| `__contains__(self, x)` | `x in obj` | membership |
| `__iter__(self)`, `__next__(self)` | `for`, `list(x)` | iteration (§4.3) |
| `__getitem__(self, k)`, `__setitem__(self, k, v)` | `obj[k]`, `obj[k] = v` | array-like classes |
| `__call__(self, ...)` | `obj(...)` | function-like objects |
| `__add__`, `__mul__`, ... | `+`, `*` | arithmetic types (matrices, modular ints) |
| `__missing__(self, k)` | `d[k]` on a dict subclass | computed defaults (§3.1.6) |

```python
class Matrix:
    def __init__(self, rows):
        self.a = rows
    def __getitem__(self, rc):                     # m[r, c] passes the tuple (r, c)
        r, c = rc
        return self.a[r][c]
    def __mul__(self, other):
        n, m, p = len(self.a), len(other.a), len(other.a[0])
        return Matrix([[sum(self.a[i][k] * other.a[k][j] for k in range(m)) for j in range(p)] for i in range(n)])
    def __eq__(self, other):
        return self.a == other.a
    __hash__ = None                                # explicit: mutable, so unhashable
    def __repr__(self):
        return f"Matrix({self.a})"

I = Matrix([[1, 0], [0, 1]])
F = Matrix([[1, 1], [1, 0]])
assert F * I == F and (F * F)[0, 0] == 2

class Counter3:
    def __init__(self):
        self.n = 0
    def __call__(self):                            # an object you can call like a function
        self.n += 1
        return self.n
tick = Counter3()
tick(); tick()
assert tick.n == 2

class Base:
    def area(self):
        raise NotImplementedError
    def describe(self):
        return f"{type(self).__name__} with area {self.area()}"
class Square(Base):                                # inheritance: Square gets describe() from Base
    def __init__(self, s):
        self.s = s
    def area(self):
        return self.s * self.s
assert Square(3).describe() == "Square with area 9" and isinstance(Square(1), Base)

class Temp:
    def __init__(self):
        self._c = 0
    @property
    def f(self):                                   # computed attribute: t.f, no parentheses
        return self._c * 9 / 5 + 32
    @classmethod
    def boiling(cls):                              # alternative constructor: receives the class
        t = cls(); t._c = 100; return t
assert Temp.boiling().f == 212.0
```

[Likely] Operator-overloading classes (a `ModInt` that reduces on every `+` and `*`) are clean but slow in CPython: every operation is a Python method call (§1.9.2). In timed code, write `x * y % MOD` inline.

## 4.11 `__slots__`: memory and speed, measured

```python
import tracemalloc

class Plain:
    def __init__(self, a, b):
        self.a, self.b = a, b
class Slotted:
    __slots__ = ("a", "b")
    def __init__(self, a, b):
        self.a, self.b = a, b

def measure(cls, n=100000):
    tracemalloc.start()
    objs = [cls(i, i) for i in range(n)]
    used = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    return used

assert measure(Slotted) < measure(Plain)          # each Plain object also carries a per-instance dict
```

[Likely] On recent CPython the per-instance dict is lazily created and compact, so the gap is smaller than in old Pythons. For very large inputs, parallel lists of numbers beat one object per node (§4.31).

**Traps (iteration and classes)**
- A generator or `map` object can be consumed only once (§4.2).
- A mutable class attribute is shared by every instance (§4.5).
- Defining `__eq__` without `__hash__` makes objects unhashable (§4.8).
- A dataclass field with a mutable default needs `default_factory` (§4.7).
- Comparing objects in a heap without `__lt__` (§3.11.3).

---

## 4.12 How to read this catalogue

For every data structure the plan and its tests use, this part gives: what it is in one line, the ways to represent it in Python and which to choose, how to build it, what each operation costs, and the Python-specific traps. Structures that are a built-in or library type point back to the part that covers the type in depth.

Several structures are themselves the subject of a later day: you are meant to *derive* their operations there from an invariant, not to remember them from here (your rule for DSA 50: "the most damaging thing is handing me a full solution, because I will memorise it"). For those, the representation is shown openly and the full working implementation sits inside a fold:

<details>
<summary>Spoiler fold: example</summary>

Inside a fold like this is a complete, tested implementation. Open it after you have derived the structure on its day, or when you need a working reference.

</details>

## 4.13 Arrays: fixed-size, dynamic, and counting arrays

| Need | Python |
|---|---|
| dynamic array (C++ `vector`, Java `ArrayList`) | `list`: append/pop at the end O(1), index O(1) (§2.10) |
| fixed-size array of n zeros | `[0] * n` |
| array of n empty lists | `[[] for _ in range(n)]` (never `[[]] * n`, §2.4.1) |
| counting array over a small alphabet | `[0] * 26` with `ord(c) - ord("a")` (§2.16) |
| array of raw machine numbers (memory) | `array("i", ...)`, `bytearray(n)` (§2.24) |
| 2D / 3D arrays | nested comprehensions (§2.8) |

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

## 4.14 Strings as arrays

A `str` is an immutable array of characters: O(1) indexing, O(k) slicing (a copy), no item assignment. To edit characters, convert to a list and `"".join` back (§2.14). To compare characters fast in bulk, compare slices (`s[i:j] == t`, done in C) rather than looping character by character.

```python
s = "abcde"
chars = list(s)
chars[0], chars[-1] = chars[-1], chars[0]
assert "".join(chars) == "ebcda" and s[1:3] == "bc"
```

## 4.15 Linked lists

### 4.15.1 Singly linked list with node objects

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

### 4.15.2 Doubly linked list with sentinels

Each node has `prev` and `next`; two dummy nodes (`head`, `tail`) that hold no data mean every real node always has both neighbours, so insertion and removal never need special cases. Given a node, removal is O(1). The node class (with `__slots__`) is in §4.6.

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

## 4.16 Stack

`list` with `append` (push), `pop()` (pop), `[-1]` (peek), `if stack` (non-empty): all O(1) (§2.7). Never `pop(0)`.

## 4.17 Queue

`collections.deque` with `append` and `popleft`, both O(1) (§3.5). The classic interview variant builds a queue from two stacks, which gives amortised O(1) operations.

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

## 4.18 Deque

`collections.deque`: O(1) at both ends, O(n) in the middle, `maxlen` for bounded windows (§3.5).

## 4.19 Circular buffer (ring)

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

## 4.20 Hash map, hash set, multiset, bidirectional map

| Structure | Python | Section |
|---|---|---|
| hash map (`unordered_map`, `HashMap`) | `dict` | §3.1 |
| hash set (`unordered_set`, `HashSet`) | `set` | §3.3 |
| map with default values | `defaultdict` | §3.6 |
| multiset / frequency table | `Counter`, or `[0] * k` for small integer ranges | §3.7 |
| insertion-ordered map with moves | `OrderedDict` (or plain `dict` if you only need insertion order) | §3.8 |
| bidirectional map | two dicts kept in sync | below |
| hashable set (a set as a key) | `frozenset` | §3.3.1 |

```python
fwd, back = {}, {}
def link(a, b):                                   # a <-> b, one-to-one (Isomorphic Strings, 205)
    if fwd.get(a, b) != b or back.get(b, a) != a:
        return False
    fwd[a], back[b] = b, a
    return True
assert link("e", "a") and link("g", "d") and link("e", "a") and not link("g", "a")
```

## 4.21 Prefix-sum and difference arrays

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

## 4.22 Grids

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

## 4.23 Graphs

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

---

## 4.24 Binary trees and binary search trees

**Representations.**
- Node objects (`TreeNode` with `val`, `left`, `right`): what LeetCode uses (§5.1.3); build from LeetCode's level-order list with `build_tree` (§5.1.4).
- An array, for *complete* binary trees (heaps, segment trees): with 1-indexing, node `i` has children `2*i` and `2*i + 1` and parent `i // 2`; with 0-indexing, children `2*i + 1`, `2*i + 2`, parent `(i - 1) // 2` (§3.10).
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

Python has no built-in *balanced* BST; an unbalanced one degrades to O(n) per operation on sorted input. For ordered-set needs use §4.37.

## 4.25 Trees in general: parents, children, depths, Euler tours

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

## 4.26 Heap

A complete binary tree in a list, managed by `heapq` (§3.10, §3.11).

## 4.27 Priority queues

| Need | Python |
|---|---|
| repeated minimum | `heapq` on a list (§3.11) |
| repeated maximum | `heapq` with negated keys, or the 3.14 `*_max` functions (§3.11.2) |
| priority with ties among objects | `(priority, counter, obj)` tuples (§3.11.3) |
| merge k sorted lists lazily | `heapq.merge(*lists)` (§3.11.1) |
| top k of n | `heapq.nlargest(k, data)` or a size-k heap |
| delete arbitrary items / change priorities | lazy deletion (fold below), or `SortedList` (§3.13) |
| min and max of the same changing collection | two heaps with lazy deletion, or `SortedList` |

**Lazy deletion, in plain words.** A heap cannot remove an arbitrary element, but it can remove the top. So instead of deleting x now, record "x is dead" (in a `Counter`), and whenever a dead value reaches the top, pop it and throw it away before answering. Every element is still pushed once and popped once, so the costs stay O(log n) amortised.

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

---

## 4.28 Monotonic stack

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

**How it works, in plain words.** Walk left to right through `[2, 1, 5, 3]`, looking for each element's next greater element. Keep a stack of the elements still waiting for their answer. When 5 arrives, every waiting element smaller than 5 has just found its answer, so they are popped (1, then 2), and 5 starts waiting. When 3 arrives it is smaller than the top (5), so it simply waits on top.

| Arrives | Popped (their answer is the arriving value) | Waiting, bottom to top |
|---|---|---|
| 2 | none | 2 |
| 1 | none | 2, 1 |
| 5 | 1, then 2 | 5 |
| 3 | none | 5, 3 |
| end | 5 and 3 never find one: -1 | |

At every moment the waiting values decrease from bottom to top: that is the "monotonic" part, and it is why a popped element's answer is final. Each index is pushed once and popped at most once, so the walk is O(n) even though there is a loop inside the loop.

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

## 4.29 Monotonic deque

The same idea on a `deque`, so that indices that fall out of a sliding window can also leave from the front.

**How it works, in plain words.** To report the maximum of every window of size k, keep only the elements that could still become a window's maximum, in decreasing order. When a new value arrives, every smaller value at the back can never be a maximum again while the new one is in the window (it is both larger and newer), so it is dropped. The front is therefore the current maximum; when the front's index slides out of the window, it leaves from the front. Each index enters once and leaves once: O(n) for the whole array.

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

## 4.30 Intervals and events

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

---

## 4.31 Trie (prefix tree)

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
# The class version (TrieNode with children and end) is in §4.6.
```

**Three representations**, from simplest to fastest:
1. dict of dicts with an end marker (above);
2. `TrieNode` objects with a `children` dict and an `end` flag (§4.6);
3. parallel arrays (fastest for huge inputs): node `i` has `child[i][c]` (0 meaning "none", since the root is node 0 and is nobody's child) and `end[i]`; a new node is an append.

**How it works, in plain words.** Each edge is a character, and the path from the root to a node spells a prefix. A marker on a node says "a word ends here", which is what separates "app is a stored word" from "ap is only a prefix":

```
(root)
  a
    p
      p  $        "app" ends here
        l
          e  $    "apple" ends here
```

Looking up a word or a prefix walks one edge per character, so it costs O(length of the word) no matter how many words are stored. Reach for a trie when a problem asks many prefix questions: autocomplete, "does any word start with ...", searching a grid for many words at once.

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

## 4.32 Union-find (disjoint set union)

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

**How it works, in plain words.** Union-find keeps items in disjoint groups and answers "are a and b in the same group?" while groups merge. Each group is a tree stored in the `parent` list: every item points to its parent, and the root (an item that is its own parent) names the group. `find(x)` follows parent pointers up to the root; `union(a, b)` makes one root point at the other.

```python
parent = [0, 0, 1, 3, 3]          # groups {0, 1, 2} with root 0, and {3, 4} with root 3
x, path = 2, [2]
while parent[x] != x:             # follow pointers up: 2 -> 1 -> 0
    x = parent[x]
    path.append(x)
assert path == [2, 1, 0] and x == 0
parent[3] = 0                     # union of the two groups: point root 3 at root 0
assert parent[4] == 3 and parent[parent[4]] == 0   # 4 now reaches root 0 too
```

Two tricks keep the trees flat. **Union by size** attaches the smaller tree under the larger, so no path is longer than log₂ n. **Path compression** makes every node visited by a `find` point straight at the root, so the next `find` is one step. With both, each operation costs about O(1) in practice (formally O(α(n)), where α grows so slowly that it is at most 4 for any input that fits in a computer) [Certain]. Reach for it when connections arrive over time: counting connected components, detecting a cycle in an undirected graph, Kruskal's minimum spanning tree, merging accounts that share an email.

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

Note the tuple assignment `self.parent[x], x = root, self.parent[x]`: the right side is evaluated first, then `parent[x]` is assigned while `x` still has its old value, then `x` moves on. Reversing the order of the targets would break it (§1.1.1).

</details>

## 4.33 Dynamic-programming tables and memos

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

| Form | CPython 3.14 |
|---|---|
| `@cache` on a function | 180 ns per state |
| dict keyed by the state | 121 ns |
| list indexed by the state | 77 ns |

So when states are small integers (or pairs you can index as `memo[i][j]`), a list memo is the fastest. `@cache` is the shortest to write and fine when the state count is modest; remember its recursion-depth limit (§1.13).

## 4.34 Matrices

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

## 4.35 Bitsets and bitmasks

An `int` works as a bitset: `|`, `&`, `^` and shifts act on whole sets at once (§3.24); a `bytearray` is a byte-per-flag array with fast slice assignment (§2.24); a small `int` is a subset of up to about 20 items for bitmask DP (§3.24).

---

## 4.36 LRU cache structure

A hash map from key to node plus a doubly linked list in recency order: lookup, move-to-front and evict-from-back are all O(1). `OrderedDict` packages both (§3.8).

**How it works, in plain words.**

```
map:  key -> node                       (find any node in O(1))
list: head <-> newest <-> ... <-> oldest <-> tail
```

`get(key)` finds the node through the map and moves it next to `head` (it is now the most recently used). `put(key, value)` updates or inserts the node next to `head`; if that makes the cache too big, the node just before `tail` (the least recently used) is unlinked and its key deleted from the map. Each step touches a constant number of pointers, so both operations are O(1). The node must store its key so that eviction can delete the right map entry.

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

## 4.37 Ordered map and ordered set

C++ `std::map`/`std::set`/`std::multiset` and Java `TreeMap`/`TreeSet` are balanced search trees: sorted iteration, min/max, predecessor/successor and insert/delete, each O(log n). Python's standard library has none. Use:

| Need | Python |
|---|---|
| sorted multiset with insert/delete/k-th/rank | `sortedcontainers.SortedList` (§3.13) |
| sorted set without duplicates | `SortedSet` |
| sorted map with predecessor/successor keys | `SortedDict` with `bisect_left`/`peekitem` |
| static sorted data, only queries | a sorted `list` + `bisect` (§3.12) |
| keys from a small integer range | a Fenwick tree over counts (§4.40) |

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

## 4.38 Interval sets

A set of disjoint intervals kept sorted by start, as a list of `[start, end]` pairs (searched with `bisect`) or a `SortedDict` from start to end (§4.37). Inserting merges overlaps; queries find the interval containing a point with one binary search.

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

## 4.39 Coordinate compression

When values are huge but few (up to 10^9, at most 10^5 distinct), map them to ranks 0..k-1 so they can index arrays and Fenwick trees.

```python
import bisect
vals = [1000000000, 5, 70, 5, 3]
xs = sorted(set(vals))                            # the distinct values, sorted
rank = {v: i for i, v in enumerate(xs)}           # value -> rank, O(1) lookups
assert [rank[v] for v in vals] == [3, 1, 2, 1, 0]
assert bisect.bisect_left(xs, 70) == 2            # or binary search, for values not stored in the dict
```

## 4.40 Range-query structures: Fenwick tree, segment tree, sparse table

```python
n = 8
fenwick = [0] * (n + 1)                           # a Fenwick tree is 1-indexed: index 0 unused
seg = [0] * (4 * n)                               # a recursive segment tree: 4n is always enough
seg_iter = [0] * (2 * n)                          # an iterative (bottom-up) segment tree: 2n
assert len(fenwick) == 9 and len(seg) == 32 and len(seg_iter) == 16
```

| Structure | Build | Point update | Range query | Typical use |
|---|---|---|---|---|
| prefix-sum array | O(n) | O(n) (rebuild) | O(1) | static sums (§4.21) |
| Fenwick tree (binary indexed tree) | O(n log n), or O(n) | O(log n) | O(log n) prefix, so range via two prefixes | sums and counts with updates |
| segment tree | O(n) | O(log n) | O(log n) for any associative operation | min, max, gcd, sums; lazy version for range updates |
| sparse table | O(n log n) | not supported | O(1) for idempotent operations (min, max, gcd) | static range minimum |

### 4.40.1 How these structures work, in plain words

**The problem they solve.** An array that keeps changing (point updates) and questions about ranges ("sum of `a[l..r]`", "minimum of `a[l..r]`"). Prefix sums answer a range sum in O(1), but one update forces an O(n) rebuild; a plain array updates in O(1), but a range query costs O(n). These structures make both operations O(log n), or make queries O(1) when there are no updates.

**Fenwick tree (binary indexed tree).** Use 1-based positions. Slot `i` stores the sum of a block of the array that **ends at i** and whose length is the lowest set bit of `i` (`i & -i`):

| Slot `i` | In binary | Block length `i & -i` | Covers |
|---|---|---|---|
| 1 | 0001 | 1 | a[1] |
| 2 | 0010 | 2 | a[1..2] |
| 3 | 0011 | 1 | a[3] |
| 4 | 0100 | 4 | a[1..4] |
| 5 | 0101 | 1 | a[5] |
| 6 | 0110 | 2 | a[5..6] |
| 7 | 0111 | 1 | a[7] |
| 8 | 1000 | 8 | a[1..8] |

To get the prefix sum up to `i`, take slot `i`, then jump to `i - (i & -i)` and repeat until 0. Each jump clears the lowest set bit, so there are at most log₂ n jumps. For example, prefix(7) = slot 7 + slot 6 + slot 4 = a[7] + a[5..6] + a[1..4]. To add to element `i`, update every block that contains `i`: slot `i`, then `i + (i & -i)`, and so on, also at most log₂ n slots. A range sum is two prefix sums: sum(l..r) = prefix(r) - prefix(l - 1). Because that last step needs subtraction, a Fenwick tree suits sums and counts, not minimums.

```python
def covers(i):                                    # the block of a[1..n] that slot i is responsible for
    return (i - (i & -i) + 1, i)

assert [covers(i) for i in (1, 2, 3, 4, 6, 8)] == [(1, 1), (1, 2), (3, 3), (1, 4), (5, 6), (1, 8)]

def prefix_slots(i):                              # the slots that add up to prefix(i)
    slots = []
    while i > 0:
        slots.append(i)
        i -= i & -i                               # clear the lowest set bit
    return slots

assert prefix_slots(7) == [7, 6, 4] and prefix_slots(13) == [13, 12, 8]
blocks = [covers(s) for s in prefix_slots(13)]
assert sorted(blocks) == [(1, 8), (9, 12), (13, 13)]   # disjoint blocks that tile 1..13 exactly
```

**Segment tree.** A binary tree over the array in which every node stores the answer (sum, min, max, gcd, ...) for a range: the root covers the whole array, its two children the two halves, and so on down to single elements.

```
                 [0..7]
         [0..3]           [4..7]
     [0..1]  [2..3]   [4..5]  [6..7]
     0   1   2   3    4   5   6   7

query [1..6] = node [1] + node [2..3] + node [4..5] + node [6]
```

A query combines the O(log n) nodes whose ranges exactly tile the requested range; an update changes one leaf and then recomputes its log₂ n ancestors. It works for any associative operation (the order of combining can change but the grouping can be anything), which is its advantage over a Fenwick tree. Stored as a list: the iterative version keeps the leaves at positions n..2n-1 and node `i`'s children at `2i` and `2i + 1` (§4.24).

**Lazy propagation.** For range updates ("add 5 to every element of `a[l..r]`"), touching every leaf would be O(n). Instead, when a node's whole range lies inside `[l, r]`, update that node's stored answer and leave a note on it ("children still owe +5"). The note is pushed down to the children only when a later operation needs to go below that node. Range updates and range queries both stay O(log n).

**Sparse table.** For an array that never changes and an operation where overlap does not matter (min, max, gcd: `min(x, x) == x`; such operations are called idempotent), precompute the answer for every range whose length is a power of two: `table[k][i]` is the minimum of `a[i .. i + 2^k - 1]`, built from two halves of the level below. Any range `[l, r]` is covered by two such blocks, which may overlap: with `k = floor(log2(r - l + 1))`, one block starts at `l` and one ends at `r`. So each query is two lookups, O(1), after O(n log n) preprocessing. Sums cannot use the overlap trick (the overlap would be counted twice).

**Which to use.**

| Situation | Structure |
|---|---|
| static array, range sums | prefix sums (§4.21) |
| sums or counts with point updates | Fenwick tree (shortest code) |
| min, max or gcd with point updates | segment tree |
| updates to whole ranges | segment tree with lazy propagation |
| static array, many min/max queries | sparse table |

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

## 4.41 Factorial tables for combinations modulo a prime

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

---

## 4.42 What Python lacks, and what to use instead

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

The full C++ to Python syntax map (functions such as `next_permutation`, `__builtin_popcount`, `LLONG_MAX`) is in §5.7.

