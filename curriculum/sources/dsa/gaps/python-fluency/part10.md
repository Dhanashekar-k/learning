# Python fluency, Part 10: comprehensions, generators, iterators, and classes

## 10.1 Comprehensions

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

**Speed.** Measured on CPython 3.14: building a list of 10^6 items with a comprehension cost about 32 ns per item, a `for` loop with `append` about 37 ns, `[0] * n` about 1 ns. On PyPy: 2 ns, 11 ns and under 1 ns. Comprehensions are both shorter and faster; `[x] * n` is fastest when every slot starts with the same immutable value.

## 10.2 Generators: lazy, one pass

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

### 10.2.1 `send`: generators that receive values

`yield` is an expression: `value = yield x` hands `x` to the caller and pauses; the caller's `gen.send(v)` resumes the generator with `value = v`. The deep-recursion trampoline in §2.5.3 is built on exactly this.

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

## 10.3 Iterators and the iterator protocol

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

## 10.4 `map`, `filter`, `any`, `all`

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

## 10.5 Classes: the minimum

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

## 10.6 Node classes you will instantiate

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

## 10.7 Ordering objects: `__lt__` and `dataclass`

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

## 10.8 Equality and hashing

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

## 10.9 Small extras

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

## 10.10 Every special method you are likely to write

| Method | Called by | Typical use |
|---|---|---|
| `__init__(self, ...)` | `Cls(...)` | set up instance attributes |
| `__repr__(self)` | `repr(x)`, debugger, printing a list of them | debugging output |
| `__lt__(self, other)` | `<`, `sorted`, `heapq`, `min`, `max` | ordering in heaps |
| `__eq__(self, other)`, `__hash__(self)` | `==`, `dict`, `set` | value-based keys (§10.8) |
| `__len__(self)` | `len(x)`, truthiness | container classes |
| `__bool__(self)` | `if x:` | truthiness |
| `__contains__(self, x)` | `x in obj` | membership |
| `__iter__(self)`, `__next__(self)` | `for`, `list(x)` | iteration (§10.3) |
| `__getitem__(self, k)`, `__setitem__(self, k, v)` | `obj[k]`, `obj[k] = v` | array-like classes |
| `__call__(self, ...)` | `obj(...)` | function-like objects |
| `__add__`, `__mul__`, ... | `+`, `*` | arithmetic types (matrices, modular ints) |
| `__missing__(self, k)` | `d[k]` on a dict subclass | computed defaults (§6.1.6) |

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

[Likely] Operator-overloading classes (a `ModInt` that reduces on every `+` and `*`) are clean but slow in CPython: every operation is a Python method call (§2.1.2). In contests, write `x * y % MOD` inline.

## 10.11 `__slots__`: memory and speed, measured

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

[Likely] On recent CPython the per-instance dict is lazily created and compact, so the gap is smaller than in old Pythons; the bigger win in contests is not using one object per node at all, but parallel arrays (§11.4, §11.17).

**Traps (Part 10)**
- A generator or `map` object can be consumed only once (§10.2).
- A mutable class attribute is shared by every instance (§10.5).
- Defining `__eq__` without `__hash__` makes objects unhashable (§10.8).
- A dataclass field with a mutable default needs `default_factory` (§10.7).
- Comparing objects in a heap without `__lt__` (§7.2.3).
