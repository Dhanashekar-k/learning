# Python fluency, Part 5 of 5: the interview layer

*The LeetCode frame, Python for practical multi-part rounds, input and output for online assessments, testing, speed on CPython, error messages, reading C++ and Java solutions, comparison tables, and the closed-book drill.*

## 5.1 The LeetCode frame

> **Before you read.** In `def twoSum(self, nums: List[int], target: int) -> List[int]:`, what does `List[int]` do at run time? What happens if you return a tuple instead of a list?

### 5.1.1 `class Solution` and `self`

LeetCode gives you a class with one method. The method takes `self` first; you never pass it yourself. Helpers can be other methods (called as `self.helper(...)`) or functions nested inside the method (called by name). Nested functions are the usual choice, because they can read the method's variables directly.

```python
from typing import List, Optional

class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        seen = {}
        for i, x in enumerate(nums):
            if target - x in seen:
                return [seen[target - x], i]
            seen[x] = i
        return []

    def method_helper(self, x: int) -> int:     # a second method: call it as self.method_helper(...)
        return x * 2

    def uses_both(self, nums: List[int]) -> int:
        def nested(x):                          # a nested function: sees nums without being passed it
            return x + len(nums)
        return self.method_helper(nested(1))

s = Solution()
assert s.twoSum([2, 7, 11, 15], 9) == [0, 1]
assert s.uses_both([5, 5, 5]) == 8
```

### 5.1.2 Type hints are documentation, not checks

[Certain] Python does not enforce type hints at run time. `List[int]` tells the reader the shape; returning a tuple where `List[int]` is written still runs. LeetCode's judge compares values, and for most problems a tuple and a list with the same items are judged the same [Likely; it depends on the problem's checker, so return the type the signature says].

```python
from typing import List, Optional

def f(xs: List[int]) -> int:
    return "not an int"                         # no error: hints are not checked

assert f([1]) == "not an int"

# Since Python 3.9 the built-in names work as generics, and since 3.10 "X | None" means Optional[X].
def g(xs: list[int], d: dict[str, int], node: "int | None" = None) -> tuple[int, int]:
    return (len(xs), len(d))

assert g([1, 2], {"a": 1}) == (2, 1)

# Optional[X] means "X or None". It is how LeetCode writes "this pointer may be empty".
def h(head: Optional[list]) -> bool:
    return head is None

assert h(None) is True
```

On LeetCode, `List`, `Optional`, `Dict` and the node classes are already available [Likely: the template code uses them without an import]. In your own file you must import them: `from typing import List, Optional`.

### 5.1.3 The node classes LeetCode gives you

LeetCode shows these as comments above the template. They are defined for you on the site; in a local file you paste them in.

```python
from typing import List, Optional

class ListNode:                                  # singly linked list
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

class TreeNode:                                  # binary tree
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

class Node:                                      # graph node (Clone Graph, 133)
    def __init__(self, val=0, neighbors=None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []

class RandomNode:                                # list with a random pointer (138); LeetCode calls it Node
    def __init__(self, x: int, next=None, random=None):
        self.val = int(x)
        self.next = next
        self.random = random

class NaryNode:                                  # N-ary tree (429, 589, 590); LeetCode calls it Node
    def __init__(self, val=None, children=None):
        self.val = val
        self.children = children if children is not None else []

a = ListNode(1, ListNode(2))
assert a.next.val == 2 and a.next.next is None
t = TreeNode(1, TreeNode(2), None)
assert t.left.val == 2 and t.right is None
```

Notice `neighbors if neighbors is not None else []`: writing `neighbors=[]` as the default would share one list between every node (§1.12).

### 5.1.4 Testing locally: build the inputs LeetCode builds for you

LeetCode turns `[1,2,3]` into a linked list and `[3,9,20,null,null,15,7]` into a tree before calling your method. To test in your own file, write these four helpers once and keep them.

```python
from collections import deque
from typing import List, Optional

class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def build_list(values: List[int]) -> Optional[ListNode]:
    dummy = ListNode()
    tail = dummy
    for v in values:
        tail.next = ListNode(v)
        tail = tail.next
    return dummy.next

def list_values(head: Optional[ListNode]) -> List[int]:
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out

def build_tree(values: list) -> Optional[TreeNode]:
    """LeetCode's level-order format: None (null) marks a missing child."""
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    q = deque([root])
    i = 1
    while q and i < len(values):
        node = q.popleft()
        if i < len(values) and values[i] is not None:
            node.left = TreeNode(values[i]); q.append(node.left)
        i += 1
        if i < len(values) and values[i] is not None:
            node.right = TreeNode(values[i]); q.append(node.right)
        i += 1
    return root

def tree_values(root: Optional[TreeNode]) -> list:
    """Back to LeetCode's format, trailing Nones removed."""
    out, q = [], deque([root])
    while q:
        node = q.popleft()
        if node is None:
            out.append(None)
            continue
        out.append(node.val)
        q.append(node.left)
        q.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out

assert list_values(build_list([1, 2, 3])) == [1, 2, 3]
assert build_list([]) is None
r = build_tree([3, 9, 20, None, None, 15, 7])
assert r.right.left.val == 15
assert tree_values(r) == [3, 9, 20, None, None, 15, 7]
```

And the shape of a test file:

```python
class Solution:
    def add(self, a: int, b: int) -> int:
        return a + b

def run_tests():
    s = Solution()
    cases = [((1, 2), 3), ((0, 0), 0), ((-5, 5), 0)]
    for args, want in cases:
        got = s.add(*args)                      # *args unpacks the tuple into arguments
        assert got == want, f"{args}: got {got}, want {want}"

if __name__ == "__main__":                      # runs when you run the file, not when it is imported
    run_tests()
```

`assert cond, message` raises `AssertionError(message)` when `cond` is false. Printing is allowed on LeetCode and does not affect the verdict (its FAQ says so), so `print` is fine for debugging there; remove it before timing-sensitive submissions because output costs time [Likely].

### 5.1.5 Design problems: the class is the solution

Problems such as Min Stack (155), LRU Cache (146) or Implement Trie (208) give a class to fill in. LeetCode creates one object and calls its methods in order. The comment under the template shows how; test the same way locally.

```python
class MinStack:
    def __init__(self):
        self.stack = []                          # instance attributes live on self

    def push(self, val: int) -> None:
        low = min(val, self.stack[-1][1]) if self.stack else val
        self.stack.append((val, low))

    def pop(self) -> None:
        self.stack.pop()

    def top(self) -> int:
        return self.stack[-1][0]

    def getMin(self) -> int:
        return self.stack[-1][1]

# LeetCode's input for a design problem is two lists: method names and their arguments.
ops = ["MinStack", "push", "push", "push", "getMin", "pop", "top", "getMin"]
args = [[], [-2], [0], [-3], [], [], [], []]
out = []
obj = None
for op, a in zip(ops, args):
    if op == "MinStack":
        obj = MinStack(*a); out.append(None)
    else:
        out.append(getattr(obj, op)(*a))         # getattr(obj, "push") is obj.push
assert out == [None, None, None, None, -3, None, 0, -2]
```

**Traps (the LeetCode frame)**
- Returning `None` by forgetting `return` on one branch. A function that falls off its end returns `None`, and the judge reports a wrong answer, not an error.
- Mutating the input when the problem says not to, or when the caller reuses it. Copy first if unsure (§2.4).
- Writing `def __init__(self, neighbors=[])` in your own node classes (shared default).

---

## 5.2 Python for practical rounds

> **Before you read.** You are asked to build a small in-memory key-value store with expiring keys, then, in part 2, to add "list keys by prefix". What Python would you reach for, and how would you make part 2 easy to add?

Some interview rounds ask you to build a small working system in several parts instead of solving one puzzle: a key-value store, a bank ledger, a file system, a rate limiter, a log parser [Likely: this format is common in "practical" and multi-part rounds; ask your recruiter what yours looks like]. What is judged is different from a puzzle round: correct behaviour on every stated case, clean structure that survives the next part, sensible errors, and readable code. The Python you need is all in this course; this section shows how it fits together.

### 5.2.1 Shaping data: dataclasses, enums, type hints

```python
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

class Status(Enum):                               # a closed set of named values
    ACTIVE = "active"
    FROZEN = "frozen"

@dataclass
class Account:
    owner: str
    balance: int = 0                              # store money in integer cents, never floats (§1.4)
    status: Status = Status.ACTIVE
    history: list[tuple[int, int]] = field(default_factory=list)   # (timestamp, amount)

def find(accounts: dict[str, Account], name: str) -> Optional[Account]:
    return accounts.get(name)                     # the hints document the shape; Python does not enforce them

a = Account("ann")
a.balance += 500
a.history.append((1, 500))
assert a.status is Status.ACTIVE and Status("frozen") is Status.FROZEN and a.status.value == "active"
assert find({"ann": a}, "bob") is None
assert repr(a).startswith("Account(owner='ann', balance=500")   # a readable repr for free
```

### 5.2.2 Errors: raise with a message, or return a sentinel

Decide once per method and say which you chose. Raising suits "this should never happen with valid input"; returning `None` or `False` suits "this is an ordinary outcome" (a missing key on `get`, a rejected withdrawal), and is what most practical-round specifications ask for.

```python
class InsufficientFunds(Exception):
    pass

def withdraw(acct: dict, amount: int) -> int:
    if amount <= 0:
        raise ValueError(f"amount must be positive, got {amount}")   # invalid input: raise
    if acct["balance"] < amount:
        raise InsufficientFunds(acct["owner"])
    acct["balance"] -= amount
    return acct["balance"]

acct = {"owner": "ann", "balance": 100}
assert withdraw(acct, 30) == 70
for bad, exc in ((0, ValueError), (500, InsufficientFunds)):
    try:
        withdraw(acct, bad)
        assert False
    except exc:
        pass
```

### 5.2.3 Time: pass timestamps in

Multi-part tasks with expiry or rate limits usually pass a `timestamp` argument to every call. If they do not, take the current time in one place so tests can control it. `time.time()` is wall-clock seconds (can jump when the clock is adjusted); `time.monotonic()` only moves forward and is the right one for measuring intervals.

```python
import time
from datetime import datetime, timedelta

t0 = time.monotonic()
assert time.monotonic() >= t0
d = datetime.fromisoformat("2026-12-27T09:30:00")
assert (d + timedelta(hours=2)).hour == 11 and d.strftime("%Y-%m-%d") == "2026-12-27"
assert (datetime(2026, 12, 31) - datetime(2026, 12, 27)).days == 4
```

### 5.2.4 Files, JSON and `with`

```python
import json, io, os, tempfile

record = {"user": "ann", "scores": [3, 5], "active": True}
s = json.dumps(record, sort_keys=True)            # dict -> JSON text
assert s == '{"active": true, "scores": [3, 5], "user": "ann"}'
assert json.loads(s) == record                    # and back

path = os.path.join(tempfile.mkdtemp(), "log.txt")
with open(path, "w") as f:                        # "with" closes the file even if an exception happens
    f.write("GET /a 200\nGET /b 404\n")
with open(path) as f:
    statuses = [line.split()[2] for line in f]    # iterating a file yields lines, newline included
assert statuses == ["200", "404"]

buf = io.StringIO("x,1\ny,2\n")                   # an in-memory file: test parsing code without a real file
assert [line.strip().split(",") for line in buf] == [["x", "1"], ["y", "2"]]
```

### 5.2.5 Putting it together: a store with expiring keys

A shape that extends well: one class, one dict holding everything, small private helpers, and methods that each do one thing.

```python
from typing import Optional

class KVStore:
    def __init__(self):
        self._data: dict[str, tuple[str, Optional[int]]] = {}   # key -> (value, expires_at or None)

    def _alive(self, key: str, now: int) -> bool:
        item = self._data.get(key)
        if item is None:
            return False
        _, exp = item
        if exp is not None and now >= exp:
            del self._data[key]                   # expire lazily, when touched
            return False
        return True

    def set(self, key: str, value: str, now: int, ttl: Optional[int] = None) -> None:
        self._data[key] = (value, now + ttl if ttl is not None else None)

    def get(self, key: str, now: int) -> Optional[str]:
        return self._data[key][0] if self._alive(key, now) else None

    def delete(self, key: str, now: int) -> bool:
        if self._alive(key, now):
            del self._data[key]
            return True
        return False

    def keys_with_prefix(self, prefix: str, now: int) -> list[str]:       # "part 2" fits without rework
        return sorted(k for k in list(self._data) if k.startswith(prefix) and self._alive(k, now))

kv = KVStore()
kv.set("user:1", "ann", now=0, ttl=10)
kv.set("user:2", "bob", now=0)
kv.set("order:9", "x", now=1)
assert kv.get("user:1", now=5) == "ann" and kv.get("user:1", now=10) is None   # expired at t = 10
assert kv.keys_with_prefix("user:", now=11) == ["user:2"]
assert kv.delete("order:9", now=12) and not kv.delete("order:9", now=13)
```

Note `list(self._data)` in `keys_with_prefix`: `_alive` may delete keys, and deleting from a dict while iterating it raises (§2.4.6).

### 5.2.6 Thread safety in one paragraph

If a follow-up asks "what if several threads call this?", the answer in Python is a lock around each method's critical section (`threading.Lock()`, used as `with self._lock:`). [Certain for the standard CPython build] The global interpreter lock (GIL) lets only one thread run Python bytecode at a time, so threads do not speed up CPU-bound Python code, but a compound operation such as "check then update" can still be interrupted between steps, which is why the lock is needed. CPython 3.13 and later also offer an optional free-threaded build without the GIL [Certain that it exists; Unclear whether an interview environment uses it].

```python
import threading

class Counter:
    def __init__(self):
        self._n = 0
        self._lock = threading.Lock()
    def increment(self):
        with self._lock:                           # only one thread at a time runs this block
            self._n += 1
    @property
    def value(self):
        return self._n

c = Counter()
threads = [threading.Thread(target=lambda: [c.increment() for _ in range(1000)]) for _ in range(4)]
for t in threads: t.start()
for t in threads: t.join()
assert c.value == 4000
```

---

## 5.3 Input and output for online assessments

> **Before you read.** Which is fastest for reading 10^6 numbers: `input()` per line, `sys.stdin.readline`, or reading everything at once? Why does `print` in a loop cost so much?

### 5.3.1 Online assessments: function-style and full programs

LeetCode and most company assessments give a function to complete (as in §5.1). Some platforms (HackerRank-style "read from STDIN") want a full program that reads the input and prints the answer [Unclear which format a given company uses: read the first screen carefully]. The reading patterns:

```python
import io, sys
from contextlib import redirect_stdout

def solve():
    data = sys.stdin.read().split()               # every token in the whole input, as strings
    it = iter(data)
    n = int(next(it))
    nums = [int(next(it)) for _ in range(n)]
    print(sum(nums))

sys.stdin = io.StringIO("3\n1 2 3\n")             # pretend input, for this demonstration only
buf = io.StringIO()
with redirect_stdout(buf):
    solve()
assert buf.getvalue() == "6\n"

def solve_lines():
    n = int(input())                              # input() reads one line WITHOUT the newline
    grid = [input().strip() for _ in range(n)]
    a, b = map(int, input().split())              # two numbers on one line
    print(*grid, sep="|")                         # print with a separator
    print(a + b, end="")                          # no newline at the end

sys.stdin = io.StringIO("2\n#.\n.#\n4 5\n")
buf = io.StringIO()
with redirect_stdout(buf):
    solve_lines()
assert buf.getvalue() == "#.|.#\n9"

def solve_fast():
    readline = sys.stdin.readline                 # faster than input() for many lines
    n = int(readline())                           # readline KEEPS the newline; int() ignores it
    words = [readline().rstrip("\n") for _ in range(n)]   # strip it for strings
    out = []
    for w in words:
        out.append(w.upper())
    sys.stdout.write("\n".join(out) + "\n")       # one write: much faster than many prints

sys.stdin = io.StringIO("2\nab\ncd\n")
buf = io.StringIO()
with redirect_stdout(buf):
    solve_fast()
assert buf.getvalue() == "AB\nCD\n"

def until_eof():
    total = 0
    for line in sys.stdin:                        # read lines until the input ends
        total += sum(map(int, line.split()))
    return total
sys.stdin = io.StringIO("1 2\n3\n")
assert until_eof() == 6

nums = [1, 2, 3]
buf = io.StringIO()
with redirect_stdout(buf):
    print(*nums)                                  # 1 2 3
    print(" ".join(map(str, nums)))               # 1 2 3
    print(f"{2 / 3:.6f}")                         # fixed decimals: 0.666667
    print("YES" if nums else "NO")
assert buf.getvalue() == "1 2 3\n1 2 3\n0.666667\nYES\n"
sys.stdin = sys.__stdin__                         # restore the real input after the demonstration
```

`input()` raises `EOFError` when there are no more lines. `print(a, b)` puts one space between arguments; `sep` and `end` change that.

### 5.3.2 Line-oriented input

When lines matter (strings with spaces, grids of characters), read line by line with a fast `readline`:

```python
import sys, io

def solve():
    input = sys.stdin.readline                    # shadowing input on purpose: ~4x faster than the built-in
    n, m = map(int, input().split())
    grid = [input().rstrip("\n") for _ in range(n)]   # readline keeps the newline: strip it from strings
    words = input().split()
    return n, m, grid, words

sys.stdin = io.StringIO("2 3\n#.#\n..#\nhello big world\n")
assert solve() == (2, 3, ["#.#", "..#"], ["hello", "big", "world"])
```

`int(" 42\n")` ignores the newline, but a string read with `readline` must be stripped, or the last character of every row is `"\n"`. `input()` strips it for you and raises `EOFError` at the end of input; `readline()` returns `""` there.

### 5.3.3 Output

```python
import io, sys
from contextlib import redirect_stdout

buf = io.StringIO()
with redirect_stdout(buf):
    print(1, 2, 3)                                # spaces between arguments, newline at the end
    print(*[4, 5], sep=",")                       # custom separator
    print("no newline", end="")
    print()
    print(f"{2 / 3:.6f}")                         # fixed decimals
    print("YES" if True else "NO")
assert buf.getvalue() == "1 2 3\n4,5\nno newline\n0.666667\nYES\n"
```

### 5.3.4 A template for programs that read standard input

```python
import sys, io

def main():
    data = sys.stdin.buffer.read().split()        # every token in the input, as bytes, in one call
    pos = 0
    t = int(data[pos]); pos += 1                  # number of test cases
    out = []
    for _ in range(t):
        n = int(data[pos]); pos += 1
        a = list(map(int, data[pos:pos + n])); pos += n
        out.append(str(max(a) - min(a)))          # the answer for this case, as text
    sys.stdout.write("\n".join(out) + "\n")       # one write at the end

# --- demonstration harness: pretend the judge sent this input ---
sys.stdin = io.TextIOWrapper(io.BytesIO(b"2\n3\n1 5 3\n2\n-4 4\n"))
captured = io.StringIO()
real_stdout, sys.stdout = sys.stdout, captured
main()                                            # in a real file: just this call at the bottom
sys.stdout = real_stdout
assert captured.getvalue() == "4\n8\n"
```

Why this shape: `main()` makes every variable local (§1.11.2); one bulk read avoids a Python call per line (measured about 108 ns per number against 522 for `input()`); one write avoids a `print` call per line (80 against 201 ns per line on CPython). `int()` accepts the bytes tokens directly (§2.19).

---

## 5.4 Testing your solution

### 5.4.1 Asserts and edge cases

Write the samples as asserts first, then the edge cases the constraints allow: smallest input (n = 0 or 1), all elements equal, already sorted and reverse sorted, negative numbers and zeros, the maximum values (overflow is not a Python problem, but time is), duplicates.

### 5.4.2 Stress testing: a brute force against your solution

When a solution fails on a hidden test and you cannot see why, compare it with an obviously-correct brute force on thousands of small random inputs; the first disagreement is a counterexample you can debug by hand.

```python
import random

def brute(a):                                     # obviously correct, slow: best sum of a contiguous subarray
    return max(sum(a[i:j]) for i in range(len(a)) for j in range(i + 1, len(a) + 1))

def fast(a):                                      # the solution under test (deliberately buggy)
    best = cur = 0                                # bug: starts at 0, so an all-negative array returns 0
    for x in a:
        cur = max(x, cur + x)
        best = max(best, cur)
    return best

random.seed(0)
counterexample = None
for trial in range(2000):
    a = [random.randint(-5, 5) for _ in range(random.randint(1, 6))]   # small inputs: easy to read
    if brute(a) != fast(a):
        counterexample = a
        break
assert counterexample is not None and max(counterexample) < 0          # found: an all-negative array
```

### 5.4.3 Generating maximum-size input to check the time

```python
import random, time
n = 2 * 10**5
a = [random.randint(1, 10**9) for _ in range(n)]  # the largest input the constraints allow
t = time.perf_counter()
s = sorted(a)
assert time.perf_counter() - t < 5 and len(s) == n
```

Also try the worst structured cases: all equal values, sorted input, a path-shaped tree or graph (deep recursion), a star-shaped graph (one node with n neighbours).

---

## 5.5 Speed on CPython, measured

> **Before you read.** Rank these from cheapest to most expensive: a list index, a dict lookup, a function call, adding a tuple to a set, a heap push-and-pop.

### 5.5.1 The numbers

Every figure was measured in this workspace on CPython 3.14.6 (what LeetCode runs), 10^6 repetitions, best of three, on a two-core cloud machine. Read them as ratios: a judge's machine is faster or slower by a constant factor [Certain that absolute times differ; Likely that the ratios hold].

| Operation (per item or per step) | Time |
|---|---|
| empty `for i in range(n)` step | 9.5 ns |
| `s += i` on a local variable | 29 ns |
| `s += i` on a global variable | 39 ns |
| `while i < n: i += 1` step | 20 ns |
| `a.append(i)` | 37 ns |
| list comprehension, per item | 32 ns |
| `[0] * n`, per item | 1.0 ns |
| `s += a[i]` (indexed loop) | 21 ns |
| `for x in a: s += x` | 13 ns |
| `sum(a)`, per item | 5.5 ns |
| 2D read `g[i][j]` | 26 ns |
| 2D read with the row hoisted, `row[j]` | 20 ns |
| dict insert then lookup (int keys), per key | 93 ns |
| `d[k] = d.get(k, 0) + 1` | 82 ns |
| set add then membership (int), per key | 88 ns |
| set add of a `(r, c)` tuple | 323 ns |
| set add of an encoded int `r * C + c` | 70 ns |
| write `True` into a 2D bool list | 16 ns |
| call a trivial function (`def` or `lambda`) | 28 ns |
| `min(s, i)` | 37 ns |
| `s if s < i else i` | 21 ns |
| `i ** 2` versus `i * i` | 39 ns versus 29 ns |
| `x = x * c % MOD` | 53 ns |
| build a 2-tuple / a 2-element list | 23 ns / 35 ns |
| heap push plus pop, per item | 1,526 ns |
| deque append plus popleft, per item | 78 ns |
| `bisect_left` on a 10^6 list | 211 ns |
| one recursive call | 76 ns |
| memo with `@cache` / dict / list, per state | 180 / 121 / 77 ns |
| `s += "a"` building a 10^6-character string | 41 ns (an optimisation, §2.14) |
| `"".join(parts)`, per piece | 25 ns |
| counting with `try/except KeyError` (every key new) | 178 ns |
| counting with `if k in d` | 78 ns |
| `list.pop(0)` emptying a 10^5 list | 122,500 ns (13 s in total) |
| sort 10^6 ints / pairs, per item | 281 ns / 1,123 ns |
| read one int per line: `input()` / `sys.stdin.readline` / `read().split()` | 522 / 132 / 108 ns |
| `print(x)` per line / one `sys.stdout.write` of the joined lines | 201 / 80 ns |
| `str()` of a 100,000-digit int | 457 ms |

### 5.5.2 Budgets

About 3 × 10^7 of the simplest steps per second, about 10^7 "typical" steps (an index, an addition, a comparison), about 10^7 hash-table operations, about 10^6 heap operations. So for n = 10^5, an O(n log n) solution with a few operations per step takes well under a second; for n = 10^6 you need O(n) with light steps or work pushed into built-ins; O(n²) at n = 10^5 (10^10 steps) never finishes. [Likely] LeetCode's time limits are set per problem and are generous to Python for the intended complexity.

### 5.5.3 Rules

1. **Get the complexity right first.** No constant-factor trick rescues the wrong complexity.
2. **Push loops into C.** `sum`, `min`, `max`, `sorted`, `"".join`, `str.count`, `Counter(iterable)`, `set(iterable)`, slicing and comprehensions run their loops in C.
3. **Work on local variables inside a function** (29 against 39 ns per update).
4. **Hoist repeated lookups out of inner loops**: `row = grid[i]`, `nbrs = adj[u]`.
5. **Prefer cheap containers**: a list over a dict for dense integer keys, encoded ints over tuples in big sets, a 2D bool list over a set of cells.
6. **Avoid tiny helper calls in hot loops** (28 ns each); `a if a < b else b` beats `min(a, b)`; `x * x` beats `x ** 2`.
7. **Memo with a list when states are small integers**; `@cache` costs more than twice as much per state.
8. **Read input in bulk and write output once** when a program reads standard input (§5.3).
9. **Use exceptions only for rare events** (§1.14).

### 5.5.4 Measuring your own code

```python
import timeit, time

t = timeit.timeit("sum(a)", setup="a = list(range(1000))", number=2000)   # total seconds for 2000 runs
assert t > 0

def solve(n):
    return sum(i * i for i in range(n))
start = time.perf_counter()
solve(10**5)
elapsed = time.perf_counter() - start           # wall-clock seconds for one call
assert elapsed < 5
```

From a terminal, `python -m cProfile -s cumtime solution.py < input.txt` lists where the time goes, function by function, and `python -m timeit -s "setup" "statement"` times a one-liner. Time with the largest input the constraints allow (§5.4.3).

---

## 5.6 Error messages and judge verdicts

These are the exact messages on Python 3.14. When step 7 of the loop fails with one of them, the right-hand column is the first place to look.

| Message | Usual cause in a DSA solution |
|---|---|
| `IndexError: list index out of range` | an off-by-one bound, an empty input, or a neighbour index you did not bounds-check |
| `IndexError: pop from empty list` | popping or peeking a stack without `if stack` |
| `IndexError: pop from an empty deque` | the same for a queue |
| `IndexError: index out of range` | `heappop` on an empty heap |
| `KeyError: 'x'` | `d[k]` on a plain dict for a key never inserted: use `get`, `in`, or a `defaultdict` |
| `TypeError: cannot use 'list' as a dict key (unhashable type: 'list')` | a list as a key or set member, or an `@cache` argument: convert to a tuple |
| `TypeError: '<' not supported between instances of 'ListNode' and 'ListNode'` | heap entries tied on priority: add a counter (§3.11) |
| `TypeError: list indices must be integers or slices, not float` | `/` where you meant `//` |
| `TypeError: 'NoneType' object is not subscriptable` | `a = a.sort()` or a function that forgot to return |
| `AttributeError: 'NoneType' object has no attribute 'val'` | following `.next` or `.left` past the end: check the node before using it |
| `TypeError: 'int' object is not iterable` | `for x in n` instead of `range(n)`, or `sum(5)` |
| `TypeError: 'int' object is not callable` | you named a variable `max`, `min`, `sum`, `len` or `list` |
| `TypeError: can only concatenate str (not "int") to str` | `"a" + 1`: use `str(1)` or an f-string |
| `TypeError: 'str' object does not support item assignment` | editing a string: convert to a list |
| `UnboundLocalError: cannot access local variable 'x' where it is not associated with a value` | `x += 1` on an outer variable in a nested function: `nonlocal x` |
| `RecursionError: maximum recursion depth exceeded` | deep recursion: raise the limit, or iterate (§1.13); also an infinite recursion with no base case |
| `RuntimeError: dictionary changed size during iteration` | adding or deleting keys while looping over the dict |
| `RuntimeError: Set changed size during iteration` | the same for a set |
| `ValueError: max() iterable argument is empty` | `max([])`: pass `default=` |
| `ValueError: too many values to unpack (expected 2, got 3)` | unpacking the wrong shape |
| `TypeError: Solution.helper() takes 1 positional argument but 2 were given` | a method defined without `self` |
| `ZeroDivisionError: division by zero` | an average or ratio over an empty range |

```python
import heapq
from collections import deque

def message(f):
    try:
        f()
    except Exception as e:
        return f"{type(e).__name__}: {e}"

assert message(lambda: [].pop()) == "IndexError: pop from empty list"
assert message(lambda: deque().popleft()) == "IndexError: pop from an empty deque"
assert message(lambda: heapq.heappop([])) == "IndexError: index out of range"
assert message(lambda: max([])) == "ValueError: max() iterable argument is empty"
assert "unhashable type: 'list'" in message(lambda: {[1]: 0})
assert "by zero" in message(lambda: 1 // 0)
def no_self():
    class S:
        def helper(x):
            return x
    return S().helper(1)
assert "takes 1 positional argument but 2 were given" in message(no_self)
```

Judge verdicts that are not exceptions:

| Verdict | Usual cause |
|---|---|
| Time Limit Exceeded | the complexity is wrong (an O(n) call inside a loop: `in list`, `pop(0)`, slicing, `sorted`, `min`), or an infinite loop (a `while` whose pointer never moves) |
| Memory Limit Exceeded | a table larger than needed (keep two rows), copying lists at every recursion level, or a memo with far more states than expected |
| Wrong Answer with no error | aliasing (§2.4), a missing `return`, set order used as output order, `round()`, floor versus truncating division, or a shared default argument |

**Verdicts on assessment platforms.** "Runtime error" with no message is most often a `RecursionError` from deep recursion (§1.13), an `IndexError`, or a `MemoryError` (§2.23).

---

## 5.7 Reading C++ and Java solutions: the Python equivalents

Many published solutions and editorials are in C++ or Java, and an interviewer may think in one of them. The structures are mapped in §4.42; these are the functions, constants and habits.

| C++ / Java | Python | Watch out for |
|---|---|---|
| `a / b` on ints | `a // b` only when both are non-negative; otherwise truncation (§1.3) | Python floors |
| `a % b` with negative `a` | `a % b` is never negative for `b > 0` | C++ can give a negative remainder |
| `INT_MAX`, `LLONG_MAX`, `1e18` | `float("inf")`, `math.inf`, or `10**18` / `1 << 62` as an int | `1e18` is a float in both languages |
| `long long`, overflow, `__int128` | plain `int` (unbounded) | mask when the problem relies on 32-bit wrap-around (§3.25) |
| `sort(v.begin(), v.end())`, `Arrays.sort` | `v.sort()` | |
| `sort(..., greater<>())` | `v.sort(reverse=True)` | |
| `sort` with a comparator lambda | `key=` (or `cmp_to_key`) | a C++ comparator returns a bool; Python's `cmp` returns negative/zero/positive (§2.22.4) |
| `stable_sort` | `sort` (always stable) | |
| `reverse(v.begin(), v.end())` | `v.reverse()` or `v[::-1]` | |
| `lower_bound`, `upper_bound` | `bisect_left`, `bisect_right` (index, not iterator) | |
| `binary_search` | `i < len(a) and a[i] == x` after `bisect_left` | |
| `next_permutation` | no built-in; `itertools.permutations(sorted(a))` yields all in order | Next Permutation (31) asks you to derive it |
| `accumulate`, `partial_sum` | `sum`, `itertools.accumulate` | |
| `iota(v.begin(), v.end(), 0)` | `list(range(n))` | |
| `unique` after `sort` | `sorted(set(a))`; order-preserving: `list(dict.fromkeys(a))` | |
| `min_element` (index) | `min(range(n), key=a.__getitem__)` | |
| `count`, `find` | `a.count(x)`, `x in a`, `a.index(x)` | all O(n) |
| `fill`, `memset(a, 0, ...)` | `a = [0] * n` | |
| `swap(a, b)` | `a, b = b, a` | |
| `__builtin_popcount(x)` | `x.bit_count()` (3.10+) or `bin(x).count("1")` | |
| `__builtin_ctz(x)` (trailing zeros) | `(x & -x).bit_length() - 1` | x > 0 |
| `__builtin_clz(x)` (leading zeros in 32 bits) | `32 - x.bit_length()` | |
| `__gcd`, `gcd`, `lcm` | `math.gcd`, `math.lcm` | |
| modular `pow` loop | `pow(a, b, m)` | |
| `s.substr(i, len)` | `s[i:i + len]` | |
| `to_string`, `stoi`, `stoll` | `str`, `int` | |
| `c - 'a'`, `'a' + k` | `ord(c) - 97`, `chr(97 + k)` | |
| `vector<vector<int>> g(n)` | `[[] for _ in range(n)]` | never `[[]] * n` |
| `vector<int> dp(n + 1, INF)` | `[INF] * (n + 1)` | |
| `pair<int, int>`, `p.first` | tuple, `p[0]` | |
| `priority_queue<int>` | `heapq` with negated values | C++ is max-first, Python min-first |
| `priority_queue<..., greater<>>` | `heapq` directly | |
| `map`, `set`, `multiset` | `SortedDict`, `SortedSet`, `SortedList` | |
| `ios::sync_with_stdio(false)`, `cin >>` | `sys.stdin.buffer.read().split()` (§5.3) | |
| `cout << x << '\n'` in a loop | collect strings, one `sys.stdout.write` | |
| `for (int i = n - 1; i >= 0; --i)` | `for i in range(n - 1, -1, -1)` | |
| `for (auto& [k, v] : mp)` | `for k, v in mp.items()` | |
| recursion 10^5 or more deep | an explicit stack (§1.13.3) | C++ has a big stack; Python's limit is 1000 |

---

## 5.8 Comparing the data structures

### 5.8.1 Two tables: operations, then properties

| Structure | Create | Add | Remove | Membership / lookup | Min / max |
|---|---|---|---|---|---|
| `list` | `[]`, `[0]*n`, `list(it)` | `append` O(1), `insert` O(n) | `pop()` O(1), `pop(i)`/`remove` O(n) | `in` O(n) | `min`/`max` O(n) |
| `tuple` | `()`, `(x,)`, `tuple(it)` | none (immutable) | none | `in` O(n) | O(n) |
| `str` | `""`, `str(x)` | builds a new string, O(n) | new string | `in` substring | `min`/`max` O(n) |
| `dict` | `{}`, `dict(pairs)` | `d[k]=v` O(1) | `pop`/`del` O(1) | `k in d` O(1) | O(n) |
| `defaultdict` | `defaultdict(list)` | as dict | as dict | `in` O(1); `d[k]` inserts | O(n) |
| `Counter` | `Counter(it)` | `c[x]+=1` O(1) | `del c[x]` O(1) | `c[x]` is 0 if missing | `most_common` O(n log n) [Certain: it sorts], `most_common(k)` O(n log k) |
| `OrderedDict` | `OrderedDict()` | O(1) | O(1), also `popitem(last=False)` | O(1) | O(n) |
| `set` | `set()`, `{1,2}` | `add` O(1) | `remove`/`discard` O(1) | `in` O(1) | O(n) |
| `frozenset` | `frozenset(it)` | none | none | `in` O(1) | O(n) |
| `deque` | `deque()`, `deque(it, maxlen=k)` | both ends O(1) | both ends O(1) | `in` O(n) | O(n) |
| heap (`heapq` list) | `[]` + `heappush`, or `heapify` O(n) | O(log n) | min only, O(log n) | `in` O(n) | min O(1) (max: negate) |
| sorted `list` + `bisect` | `sorted(it)` | `insort` O(n) | `pop(i)` O(n) | `bisect` O(log n) | O(1) at the ends |
| `SortedList` | `SortedList(it)` | `add` ~O(log n) | `remove` ~O(log n) | `in` ~O(log n) | `sl[0]`, `sl[-1]` ~O(log n) |
| `SortedDict` / `SortedSet` | `SortedDict()` | ~O(log n) | ~O(log n) | `in` O(1): `SortedDict` is a `dict` subclass and `SortedSet` keeps a `set` inside [Certain] | `peekitem(0)`, `peekitem()` |
| count array | `[0] * 26` | `a[i] += 1` O(1) | O(1) | O(1) by index | O(26) |

| Structure | Ordered? | Duplicates? | Index `x[i]`? | Hashable? |
|---|---|---|---|---|
| `list` | by position | yes | O(1) | no |
| `tuple` | by position | yes | O(1) | yes* |
| `str` | by position | yes | O(1) | yes |
| `dict` | insertion order | keys no | by key | no |
| `defaultdict` | insertion | keys no | by key | no |
| `Counter` | insertion | counts | by key | no |
| `OrderedDict` | insertion, movable | keys no | by key | no |
| `set` | none | no | no | no |
| `frozenset` | none | no | no | yes |
| `deque` | by position | yes | ends O(1), middle O(n) | no |
| heap (`heapq` list) | heap order only | yes | `h[0]` only is meaningful | no |
| sorted `list` + `bisect` | sorted | yes | O(1) | no |
| `SortedList` | sorted | yes | ~O(log n) | no |
| `SortedDict` / `SortedSet` | sorted keys | keys no | `keys()[i]` | no |
| count array | by index | counts | O(1) | no (`tuple(a)` is) |

\* a tuple is hashable when everything in it is.

### 5.8.2 Which one to reach for

| You need | Use | Not | Why |
|---|---|---|---|
| a queue (first in, first out) | `deque`: `append`, `popleft` | `list.pop(0)` | O(1) versus O(n); measured in §5.5 |
| a stack (last in, first out) | `list`: `append`, `pop` | `deque` (works, but a list is the convention) | |
| "have I seen x?" | `set` | `list` | O(1) versus O(n) |
| "where did I see x?" or "what goes with x?" | `dict` | two parallel lists | |
| "how many of each?" | `Counter`, or `[0] * 26` for a fixed small alphabet | `list.count` in a loop | O(n) total versus O(n²) |
| group items by a key | `defaultdict(list)` | `if k not in d: d[k] = []` (works, just longer) | |
| the smallest (or largest) repeatedly, with inserts | heap | sorting after each insert | O(log n) versus O(n log n) per step |
| the k largest of n | heap of size k, or `heapq.nlargest(k, ...)` | `sorted(...)[-k:]` when n is huge and k small | O(n log k) versus O(n log n) |
| sorted order with inserts AND deletes of any value | `SortedList` | heap (no arbitrary delete), `insort` (O(n)) | |
| predecessor / successor of x in a fixed set | sorted list + `bisect` | a scan | O(log n) |
| recency order with move-to-front (LRU) | `OrderedDict`, or dict + doubly linked list | a list of keys | O(1) moves |
| a key made of several values | `tuple` | `list` (unhashable) or a string you build with separators (slower, collision-prone) | |
| a set of sets, or a set as a key | `frozenset` | `set` | hashable |
| visited cells on a grid | 2D `bool` list (dense) or `set` of `(r, c)` (sparse) | | measured in §5.5 |
| a fixed-length window of the last k items | `deque(maxlen=k)` | slicing a list each step | |

### 5.8.3 Missing keys, side by side

| | `x[k]` when missing | `x.get(k)` | `k in x` | Does `x[k]` insert? |
|---|---|---|---|---|
| `dict` | `KeyError` | `None` | `False` | no |
| `defaultdict(f)` | returns `f()` | `None` | `False` | **yes** |
| `Counter` | returns `0` | `None` | `False` | no |
| `OrderedDict` | `KeyError` | `None` | `False` | no |

```python
from collections import defaultdict, Counter, OrderedDict
for make, missing in ((dict, KeyError), (OrderedDict, KeyError)):
    d = make()
    try:
        d["k"]
    except missing:
        pass
    assert d.get("k") is None and "k" not in d
dd = defaultdict(int)
assert dd["k"] == 0 and "k" in dd                 # inserted
c = Counter()
assert c["k"] == 0 and "k" not in c               # not inserted
assert c.get("k") is None                         # get is the plain dict method: None, not 0
```

---

## 5.9 Closed-book drill (the Python fluency check)

Close the course. In a blank file, write each item from memory, run it, then check the section in brackets. Note what you missed in your day note and redo those items tomorrow before the warm-up: the spaced re-derivation queue revisits problems, not syntax.

**Core language (Part 1)**
1. The values of `-7 // 2`, `-7 % 2`, `int(-7 / 2)`, `round(2.5)`; exact truncating division and ceiling division. (§1.3)
2. Why `float(2**53 + 1) == 2**53`; what to use instead of `math.sqrt` for integers. (§1.4)
3. `MOD` written correctly; modular power; modular inverse two ways. (§1.5, §3.27)
4. How Python groups `not a == b`, `a & b == c`, `5 in [5] == True`, `1 << n - 1`. (§1.7)
5. The swap `a[i], a[a[i] - 1] = ...` that goes wrong, and the version that works. (§1.1.1)
6. `range` counting down over every index, two ways; leaving two nested loops at once. (§1.8)
7. A nested function that updates an outer counter, two ways; why `UnboundLocalError` happens. (§1.11)
8. The mutable-default trap and its fix. (§1.12)
9. Recursion 10^5 deep: what to change, why `@cache` still fails, and the iterative fallback. (§1.13)
10. `try / except / else / finally`: which runs when; why catching `KeyError` in a hot loop is slow. (§1.14)

**Memory, sequences, strings, sorting (Part 2)**
11. A 3 × 4 grid of zeros that does not alias rows, and the proof. (§2.4.1)
12. Recording every state of a changing `path` list. (§2.4.3)
13. Shallow versus deep copy of a grid. (§2.4.2)
14. `a[4:-1:-1]` versus `a[4::-1]`; the safe way to reverse `a[i..j]`. (§2.5.3)
15. Why `append` is O(1) amortised and `pop(0)` is O(n); how long 10^5 `pop(0)` calls took. (§2.10)
16. `"a  b".split()` versus `"a  b".split(" ")`; `strip` versus `removeprefix`; why `"-5".isdigit()` is False. (§2.15)
17. Build a long string the right way. (§2.14)
18. Every integer in a messy line with one regex. (§2.20)
19. Sort words by frequency descending, then word ascending; a two-pass stable sort; a `cmp_to_key` sort; a custom alphabet. (§2.22)
20. Roughly how many MB: 10^6 distinct ints, a 1000 × 1000 grid of zeros, 10^6 tuples. (§2.23)

**Containers and the library (Part 3)**
21. Count characters four ways: `dict.get`, `defaultdict(int)`, `Counter`, `[0] * 26`. (§3.1, §3.6, §3.7, §2.16)
22. Which inserts on a missing key: `Counter`, `defaultdict`, `dict.get`? (§5.8.3)
23. Delete zero counts so `len(counter)` is the number of distinct items. (§3.7)
24. Why a list cannot be a dict key; what happens when a key is mutated inside a set; the worst case of a lookup. (§3.4)
25. A queue loop and a level-by-level loop with `deque`. (§3.5)
26. `OrderedDict`: move to the end, pop the oldest. (§3.8)
27. Children and parent indices in a heap list; why `heapify` is O(n). (§3.10)
28. A max-heap of `(count, word)`; `ListNode`s in a heap with safe ties; `heappushpop` versus `heapreplace`. (§3.11)
29. `bisect_left` and `bisect_right` on `[1, 2, 2, 2, 5]` for 2 and 3; count in `[lo, hi]`; the largest value `<= x`. (§3.12)
30. `SortedList`: add, remove one copy, min, max, k-th, a range; what to use if it is not available. (§3.13)
31. `accumulate` with `initial=0`; `groupby` run lengths; `pairwise`; why `permutations("aab")` repeats. (§3.14)
32. A memoised function defined inside a method, and why not on the method. (§3.15)
33. Test, set, clear, toggle bit k; clear and isolate the lowest set bit; popcount two ways; -5 as a 32-bit pattern and back. (§3.22, §3.25)

**Iteration, classes, data structures (Part 4)**
34. A generator with `yield`; why a generator can be consumed only once. (§4.2)
35. A frozen dataclass as a dict key; a class usable in a heap; why defining only `__eq__` breaks sets. (§4.7, §4.8)
36. A doubly linked list with two sentinels, and why the sentinels remove special cases. (§4.15)
37. Monotonic stack: what it stores and what stays true about it. (§4.28)
38. A binary tree as node objects and as an array; the BST invariant. (§4.24)
39. The three trie representations. (§4.31)
40. Union-find's two arrays, and the order of targets in the path-compression line. (§4.32)
41. Prefix sums with a leading zero, two ways; coordinate compression in two lines. (§4.21, §4.39)
42. Array sizes for a Fenwick tree, a recursive and an iterative segment tree; which structure answers which query. (§4.40)
43. Undirected, weighted and 1-based adjacency lists; in-degrees; the edge direction in Course Schedule. (§4.23)
44. Grid neighbours with the bounds check first; encoded cells. (§4.22)
45. A DP table for two strings; the three memo forms and their costs. (§4.33)

**Interview layer (Part 5)**
46. The LeetCode helpers: build a linked list and a tree from LeetCode's format. (§5.1.4)
47. A small class for a practical round: dataclass, sentinel returns, an exception with a message, passed-in timestamps. (§5.2)
48. Read `n` and then `n` integers from standard input; print a list space-separated. (§5.3)
49. A stress test: brute force, solution, random small inputs, stop at the first difference. (§5.4.2)
50. Translate from C++: `lower_bound`, `priority_queue<int>`, `__builtin_popcount`, `-7 / 2`, `vector<vector<int>> g(n)`. (§5.7)

If more than ten of these needed the course, run the drill again tomorrow.

