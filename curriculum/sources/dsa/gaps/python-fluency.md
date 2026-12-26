# Python fluency for DSA 50: the revision sheet

*New (Dec 26, 2026), added at your request. It sits on Day 1 between the solving loop and the cold problems. It is the Python you need for all 50 days and the 7 tests: how to create each data structure, the syntax and library calls you will type, what each operation costs, and the traps that produce wrong answers. It teaches no algorithm. Where a section shows a container being used, the use is there to show the syntax, not the technique; each technique is taught on its own day.*

## How to use this sheet

- **Type every block yourself** in a scratch file and run it. Reading syntax does not put it in your fingers; typing it does. Every block here is self-contained: copy it, run it, and it should finish silently.
- **The `assert` lines are the facts.** Each one states something about Python that is true. Every block was run on Python 3.14.6, the version LeetCode runs (LeetCode's environment page says Python 3.14, with most libraries such as `collections`, `bisect` and `heapq` already imported, and `sortedcontainers` available). So a fact inside an `assert` is [Certain] for that version. Claims in prose that no block checks carry a label: [Certain], [Likely], [Unclear], [Guessing].
- **Before you read** boxes ask you to predict first. Predict, then read. A wrong prediction is the useful part.
- **Later today**, the "Python fluency check" block asks you to write the core calls from memory. Do that with this sheet closed; the drill at the end (section 25) is the list. Come back here only for the ones you missed.
- **Version notes.** Features newer than Python 3.8 are marked with the version that added them (for example *3.10+*). LeetCode has all of them. An online assessment on another site may run an older Python [Unclear: it varies by site and company]; when a section marks a feature, it also gives the portable spelling.

The sheet is long because it is complete. On a revision pass, read the headings and the "Traps" lists, and open a section only when its traps surprise you.

## Contents

1. The LeetCode frame: `class Solution`, type hints, the node classes, testing locally
2. Names, assignment and unpacking
3. Numbers: `int`, `float`, division, rounding, infinity, big integers
4. Booleans, truthiness, `and`, `or`, `None`
5. Control flow: `if`, `for`, `range`, `while`, `break`, `else` on loops, `enumerate`, `zip`
6. Functions, scope, closures, `nonlocal`, recursion limits
7. References, mutability, hashability and copies (the section that causes the most wrong answers)
8. `list`: creating, indexing, slicing, every method, stacks, 2D grids
9. Sorting: `sort`, `sorted`, keys, stability, descending, custom comparators
10. `tuple`
11. `str`: immutability, building, every method you need, characters and codes, formatting
12. `dict`
13. `set` and `frozenset`
14. `collections`: `deque`, `defaultdict`, `Counter`, `OrderedDict`, `namedtuple`
15. `heapq`: min-heaps, max-heaps, tuples and tie-breaking
16. `bisect`: searching and inserting in a sorted list
17. `sortedcontainers`: `SortedList`, `SortedDict`, `SortedSet`
18. `itertools`, `functools`, `math`, `operator`, `random`, `string`
19. Integers as bits: operators, masks, conversions, 32-bit emulation
20. Comprehensions, generators, iterators, `map`, `filter`, `any`, `all`
21. Classes: nodes, design problems, `__lt__`, `__eq__` and `__hash__`
22. Representations: how to instantiate graphs, grids, trees, tries, DP tables, intervals, events
23. Comparing the data structures: one table of operations and costs, and which one to reach for
24. Input and output for online assessments; error messages and what they mean
25. Closed-book drill (for the Python fluency check)

---

## 1. The LeetCode frame

> **Before you read.** In `def twoSum(self, nums: List[int], target: int) -> List[int]:`, what does `List[int]` do at run time? What happens if you return a tuple instead of a list?

### 1.1 `class Solution` and `self`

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

### 1.2 Type hints are documentation, not checks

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

### 1.3 The node classes LeetCode gives you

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

Notice `neighbors if neighbors is not None else []`: writing `neighbors=[]` as the default would share one list between every node (section 6.3).

### 1.4 Testing locally: build the inputs LeetCode builds for you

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

### 1.5 Design problems: the class is the solution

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

**Traps (section 1)**
- Returning `None` by forgetting `return` on one branch. A function that falls off its end returns `None`, and the judge reports a wrong answer, not an error.
- Mutating the input when the problem says not to, or when the caller reuses it. Copy first if unsure (section 7).
- Writing `def __init__(self, neighbors=[])` in your own node classes (shared default).

---

## 2. Names, assignment and unpacking

> **Before you read.** After `a, b = 1, 2` then `a, b = b, a + b`, what are `a` and `b`?

A name is a label stuck on an object. `=` moves the label; it never copies the object (section 7). The right-hand side is evaluated completely before any name on the left is rebound, which is why the swap and the Fibonacci step work without a temporary.

```python
a, b = 1, 2
a, b = b, a + b                                  # right side becomes (2, 3) first, then both are bound
assert (a, b) == (2, 3)

x = y = 0                                        # chained assignment: both names, one object
assert x == 0 and y == 0

first, *rest = [1, 2, 3, 4]                      # starred unpacking takes "the rest" as a list
assert first == 1 and rest == [2, 3, 4]
*init, last = [1, 2, 3, 4]
assert init == [1, 2, 3] and last == 4
head, *_ = "abc"                                 # _ is just a name; by convention "ignored"
assert head == "a"

(r, c), d = (3, 4), 5                            # nested unpacking
assert (r, c, d) == (3, 4, 5)

try:
    p, q = [1, 2, 3]                             # counts must match
except ValueError as e:
    assert "too many values to unpack" in str(e)

n = 10
n += 1; n -= 2; n *= 3; n //= 2; n %= 7; n **= 2  # augmented assignment
assert n == 36

# Chained comparison: 0 <= r < R means (0 <= r) and (r < R), with r evaluated once.
R = 5
assert (0 <= 3 < R) is True
assert (0 <= 5 < R) is False
assert (1 < 3 > 2) is True                       # legal, and means (1 < 3) and (3 > 2)

# The walrus operator := assigns inside an expression (3.8+).
data = [3, 1, 4]
if (k := len(data)) > 2:
    assert k == 3
```

Names are case-sensitive, cannot start with a digit, and should not shadow built-ins. `list = [1, 2]` makes `list(...)` unusable for the rest of that scope; the same goes for `sum`, `max`, `min`, `len`, `dict`, `set`, `str`, `input`, `id`, `map`, `filter`, `next`, `iter`, `hash`, `type`.

```python
def bad():
    max = 5                                      # shadows the built-in max in this function
    try:
        return max([1, 2])
    except TypeError as e:
        return str(e)

assert bad() == "'int' object is not callable"
```

---

## 3. Numbers: `int`, `float`, division, rounding, infinity, big integers

> **Before you read.** What are `-7 // 2`, `-7 % 2`, `int(-7 / 2)` and `round(2.5)`?

### 3.1 Integers are unbounded

[Certain] Python's `int` has no fixed width: `2**100` is exact and never overflows. That makes overflow problems vanish, and it makes problems that *ask* about 32-bit overflow need an explicit check.

```python
assert 2**100 == 1267650600228229401496703205376
assert 10**18 + 1 - 10**18 == 1                  # exact, no rounding

INT_MAX, INT_MIN = 2**31 - 1, -2**31             # Reverse Integer (7) style limits
x = 1534236469
rev = int(str(x)[::-1])
assert rev == 9646324351 and rev > INT_MAX       # Python happily holds it; the problem wants 0
```

### 3.2 The four division-like operators

| Expression | Meaning | `7, 2` | `-7, 2` | `7, -2` |
|---|---|---|---|---|
| `a / b` | true division, always a `float` | 3.5 | -3.5 | -3.5 |
| `a // b` | floor division, rounds toward minus infinity | 3 | -4 | -4 |
| `a % b` | remainder, takes the sign of `b` | 1 | 1 | -1 |
| `int(a / b)` | truncates toward zero (via a float) | 3 | -3 | -3 |

The identity that always holds is `(a // b) * b + a % b == a`.

```python
assert 7 / 2 == 3.5 and 6 / 2 == 3.0 and isinstance(6 / 2, float)
assert -7 // 2 == -4 and -7 % 2 == 1
assert 7 // -2 == -4 and 7 % -2 == -1
assert divmod(-7, 2) == (-4, 1)
for a in (-7, 7):
    for b in (-2, 2):
        assert (a // b) * b + a % b == a

# Truncation toward zero (what C, Java and Evaluate Reverse Polish Notation (150) want):
assert int(-7 / 2) == -3
# int(a / b) goes through a float, which loses exactness for large values:
a, b = 10**18 + 1, 1
assert int(a / b) != a                           # the float rounded 10**18 + 1 to 10**18
def trunc_div(a, b):                             # exact for any size
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q
assert trunc_div(-7, 2) == -3 and trunc_div(7, -2) == -3 and trunc_div(10**18 + 1, 1) == 10**18 + 1

# Ceiling division without floats:
def ceil_div(a, b):                              # b > 0
    return -(-a // b)
assert ceil_div(7, 2) == 4 and ceil_div(8, 2) == 4 and ceil_div(0, 3) == 0
assert (7 + 2 - 1) // 2 == 4                     # the other spelling, for a >= 0, b > 0

# Python's % of a negative number is never negative when the divisor is positive.
# That is exactly what you want for wrap-around indices and for keys of prefix-sum remainders.
assert -1 % 5 == 4
n = 5
assert (0 - 1) % n == 4                          # one step left from index 0 wraps to index 4
```

### 3.3 Floats are approximate

```python
import math

assert 0.1 + 0.2 != 0.3                          # binary floating point
assert math.isclose(0.1 + 0.2, 0.3)
assert round(2.5) == 2 and round(3.5) == 4 and round(0.5) == 0   # rounds half to even ("banker's")
assert round(2.675, 2) == 2.67                   # 2.675 is stored as 2.67499999...
assert int(3.9) == 3 and int(-3.9) == -3         # int() truncates toward zero
assert math.floor(-3.5) == -4 and math.ceil(-3.5) == -3
assert math.log(10**15, 10) != 15                # 14.999999999999998: never use float logs to count digits
assert len(str(10**15)) == 16                    # count digits exactly instead
assert math.isqrt(10**30) == 10**15              # exact integer square root (3.8+)
assert int(math.sqrt(10**30 + 1)) == 10**15      # happens to be right here, but sqrt is a float:
big = 10**16 - 1                                 # one less than the perfect square (10**8)**2
assert math.isqrt(big) == 10**8 - 1              # exact
assert int(math.sqrt(big)) == 10**8              # the float answer is one too big
```

Rule: in DSA, keep everything an integer unless the problem's answer is a float (averages, Champagne Tower). Compare floats with a tolerance, never with `==`.

### 3.4 Infinity, exponents and the modulus constant

```python
import math

INF = float("inf")                               # or math.inf; the same value
assert INF == math.inf and -INF < -10**100 < 10**100 < INF
assert INF + 1 == INF and min(5, INF) == 5
try:
    int(INF)
except OverflowError:
    pass                                         # infinity is not an integer
BIG = 10**18                                     # an integer "infinity" when you need ints throughout

assert 2 ** 10 == 1024 and pow(2, 10) == 1024
assert -2 ** 2 == -4                             # ** binds tighter than unary minus: -(2 ** 2)
assert (-2) ** 2 == 4
assert 2 ** -1 == 0.5                            # negative exponent gives a float
assert 2 ** 3 ** 2 == 512                        # right-associative: 2 ** (3 ** 2)

MOD = 10**9 + 7                                  # an int
assert MOD == 1000000007 and isinstance(MOD, int)
bad = 1e9 + 7                                    # a FLOAT: 1000000007.0
assert isinstance(bad, float)
x = 10**12
assert x % 1e9 + 7 != x % MOD                    # and precedence makes it worse: (x % 1e9) + 7
assert pow(3, 200, MOD) == (3**200) % MOD        # three-argument pow: fast modular power
assert pow(3, -1, MOD) * 3 % MOD == 1            # modular inverse (3.8+), MOD prime here
assert abs(-5) == 5
```

### 3.5 Conversions

```python
assert int("42") == 42 and int("-42") == -42 and int("+7") == 7
assert int("  42\n") == 42                       # surrounding whitespace is allowed
assert int("007") == 7
for s in ("4 2", "4.2", "", "0x1F"):
    try:
        int(s); assert False
    except ValueError:
        pass
assert int("1F", 16) == 31 and int("0x1F", 16) == 31 and int("101", 2) == 5
assert float("3.5") == 3.5 and str(3.0) == "3.0" and str(7) == "7"
assert int(True) == 1 and float(2) == 2.0
assert isinstance(True, int) and True + True == 2   # bool is a subclass of int
assert sum([True, False, True]) == 2             # so sum() counts the True values

# Digits of a number, two ways.
n = 9045
assert [int(c) for c in str(n)] == [9, 0, 4, 5]
digits = []
m = n
while m:
    m, d = divmod(m, 10)
    digits.append(d)
assert digits[::-1] == [9, 0, 4, 5]
assert sum(map(int, str(n))) == 18

# Very long digit strings: since 3.11, int(str) refuses more than 4300 digits by default.
import sys
try:
    int("1" * 5000)
except ValueError:
    pass
sys.set_int_max_str_digits(0)                    # 0 removes the limit
assert int("1" * 5000) % 10 == 1
```

**Traps (section 3)**
- `/` in an index: `mid = (lo + hi) / 2` is a float, and `a[mid]` raises `TypeError: list indices must be integers or slices, not float`. Use `//`.
- `1e9` is a float. `10**9` is an int.
- `round()` rounds half to even, and `int()` truncates toward zero; neither is "round half up".
- Python's `//` and `%` floor; other languages truncate. Ported formulas break on negative numbers.

---

## 4. Booleans, truthiness, `and`, `or`, `None`

> **Before you read.** What do `0 or 5`, `3 and 0` and `[] or "empty"` evaluate to?

**Falsy values:** `False`, `None`, `0`, `0.0`, `""`, `[]`, `()`, `{}`, `set()`, `range(0)`, an empty `deque` or `Counter`. Everything else is truthy, including `"0"`, `[0]` and `-1`.

`and` and `or` return one of their operands, not necessarily `True` or `False`, and they stop evaluating as soon as the answer is known (short-circuit). That is why `if stack and stack[-1] > x:` is safe on an empty stack.

```python
assert (0 or 5) == 5 and (3 or 5) == 3
assert (3 and 0) == 0 and (3 and 5) == 5
assert ([] or "empty") == "empty"
assert not [] and not {} and not "" and not 0 and not None
assert bool("0") is True and bool([0]) is True and bool(-1) is True

stack = []
assert not (stack and stack[-1] > 3)             # stack[-1] is never evaluated, so no IndexError

# None means "no value". Test it with "is", not "==" and not truthiness when 0 is a legal value.
def first_even(xs):
    for x in xs:
        if x % 2 == 0:
            return x
    return None

v = first_even([1, 0, 3])
assert v == 0
assert (not v) is True                           # truthiness says "nothing found": wrong
assert (v is None) is False                      # identity says "found 0": right

assert all([]) is True and any([]) is False      # vacuous truth
assert any(x > 2 for x in [1, 3]) and all(x > 0 for x in [1, 3])

try:
    None < 1
except TypeError:
    pass                                         # None does not compare with numbers
```

`not`, `and`, `or` are words. `!`, `&&`, `||` do not exist in Python. `&`, `|`, `^`, `~` exist but are bitwise operators (section 19); on booleans `&` and `|` work but do not short-circuit, and `~True == -2`.

---

## 5. Control flow

> **Before you read.** What does `range(5, 0, -1)` produce? What runs when a `for` loop finishes without `break` and has an `else`?

### 5.1 `if`, `elif`, `else` and the conditional expression

```python
def sign(x):
    if x > 0:
        return 1
    elif x < 0:
        return -1
    else:
        return 0

assert [sign(-3), sign(0), sign(9)] == [-1, 0, 1]
x = 7
parity = "even" if x % 2 == 0 else "odd"         # conditional expression: A if cond else B
assert parity == "odd"
```

### 5.2 `range`

`range(stop)`, `range(start, stop)`, `range(start, stop, step)`. The stop is never included. A `range` is a lazy object: it does not build a list, `len` and `in` on it are O(1) for integers [Certain], and you index it like a list.

```python
assert list(range(4)) == [0, 1, 2, 3]
assert list(range(2, 6)) == [2, 3, 4, 5]
assert list(range(0, 10, 3)) == [0, 3, 6, 9]
assert list(range(5, 0, -1)) == [5, 4, 3, 2, 1]  # counting down: stop is exclusive too
n = 4
assert list(range(n - 1, -1, -1)) == [3, 2, 1, 0]  # every index, backwards
assert list(reversed(range(n))) == [3, 2, 1, 0]  # the same, easier to read
assert list(range(3, 3)) == [] and list(range(5, 2)) == []
r = range(0, 10**12, 2)
assert len(r) == 5 * 10**11 and (10**11 in r) and r[3] == 6

# Pairs i < j: the inner range starts after i.
pairs = [(i, j) for i in range(3) for j in range(i + 1, 3)]
assert pairs == [(0, 1), (0, 2), (1, 2)]
```

### 5.3 `for` over anything iterable, with `enumerate` and `zip`

```python
nums = [10, 20, 30]
seen = []
for x in nums:                                   # values
    seen.append(x)
for i in range(len(nums)):                       # indices
    seen.append(i)
for i, x in enumerate(nums):                     # both: (index, value)
    seen.append((i, x))
assert seen == [10, 20, 30, 0, 1, 2, (0, 10), (1, 20), (2, 30)]
assert list(enumerate("ab", start=1)) == [(1, "a"), (2, "b")]

a, b = [1, 2, 3], "xyz"
assert list(zip(a, b)) == [(1, "x"), (2, "y"), (3, "z")]
assert list(zip([1, 2, 3], [9])) == [(1, 9)]     # zip stops at the shortest input, silently
try:
    list(zip([1, 2, 3], [9], strict=True))       # 3.10+: refuse unequal lengths
except ValueError:
    pass
for i, (p, q) in enumerate(zip(a, b)):           # unpack nested tuples in the loop header
    assert a[i] == p and b[i] == q
assert list(zip(*[(1, "x"), (2, "y")])) == [(1, 2), ("x", "y")]   # zip(*pairs) "unzips"

for ch in "hi":                                  # strings iterate by character
    assert ch in "hi"
d = {"a": 1, "b": 2}
assert [k for k in d] == ["a", "b"]              # dicts iterate by key, in insertion order
assert list(reversed([1, 2, 3])) == [3, 2, 1]    # reversed() works on lists, strings, ranges, dicts
```

### 5.4 `while`, `break`, `continue`, and `else` on loops

```python
i, total = 0, 0
while i < 5:
    i += 1
    if i == 2:
        continue                                 # skip the rest of this iteration
    if i == 4:
        break                                    # leave the loop
    total += i
assert total == 1 + 3

# A loop's else runs only if the loop ended WITHOUT break.
def has_divisor(n):
    for d in range(2, n):
        if n % d == 0:
            break
    else:
        return False                             # no break happened: no divisor
    return True
assert has_divisor(9) is True and has_divisor(7) is False

# Python has no do-while. The idiom:
x = 0
while True:
    x += 3
    if x > 10:
        break
assert x == 12

# break leaves only the innermost loop. To leave two, use a flag, a function return,
# or for-else:
found = None
for r in range(3):
    for c in range(3):
        if r * c == 2:
            found = (r, c)
            break
    else:
        continue                                 # inner loop finished normally: keep going
    break                                        # inner loop broke: break the outer one too
assert found == (1, 2)
```

### 5.5 Changing the loop variable does not change the loop

```python
out = []
for i in range(5):
    out.append(i)
    i += 10                                      # rebinding i has no effect on the next iteration
assert out == [0, 1, 2, 3, 4]
# If you need to jump forward (skip several elements), use a while loop with your own index.
s, i, runs = "aaabcc", 0, []
while i < len(s):
    j = i
    while j < len(s) and s[j] == s[i]:
        j += 1
    runs.append((s[i], j - i))
    i = j                                        # jump to the next run
assert runs == [("a", 3), ("b", 1), ("c", 2)]
```

### 5.6 `match` (3.10+)

Structural pattern matching exists but is rarely worth it in DSA; an `if` chain is clearer. You will see it in other people's solutions, so recognise it:

```python
def apply(op, a, b):
    match op:
        case "+":
            return a + b
        case "-":
            return a - b
        case _:
            raise ValueError(op)

assert apply("+", 2, 3) == 5 and apply("-", 2, 3) == -1
```

---

## 6. Functions, scope, closures, `nonlocal`, recursion limits

> **Before you read.** Inside a nested function, `count += 1` where `count` belongs to the outer function: what happens?

### 6.1 Defining and calling

```python
def area(w, h=1):                                # h has a default
    return w * h

assert area(3) == 3 and area(3, 4) == 12 and area(h=2, w=5) == 10   # keyword arguments in any order

def stats(xs):
    return min(xs), max(xs)                      # "returning two values" returns one tuple
lo, hi = stats([4, 1, 9])
assert (lo, hi) == (1, 9)

def total(*args, **kwargs):                      # any number of positional / keyword arguments
    return sum(args) + sum(kwargs.values())
assert total(1, 2, x=3) == 6
nums = [1, 2, 3]
assert total(*nums) == 6                         # * unpacks a list into positional arguments
assert area(**{"w": 2, "h": 5}) == 10            # ** unpacks a dict into keyword arguments

def nothing():
    pass
assert nothing() is None                         # no return statement returns None

square = lambda x: x * x                         # lambda: one expression, no statements
assert square(5) == 25
```

### 6.2 Scope: local, enclosing, global, built-in (LEGB)

Assignment anywhere inside a function makes that name local to the whole function. Reading an outer name is fine; rebinding it is not, unless you declare it.

```python
def outer_bad():
    count = 0
    def inc():
        count += 1                               # assignment makes count local to inc
    try:
        inc()
    except UnboundLocalError as e:               # a subclass of NameError
        return "cannot access local variable" in str(e)
assert outer_bad() is True

def outer_good():
    count = 0
    def inc():
        nonlocal count                           # rebind the enclosing function's name
        count += 1
    inc(); inc()
    return count
assert outer_good() == 2

def outer_mutate():
    best = [0]                                   # mutating an object needs no declaration
    seen = set()
    def visit(x):
        best[0] = max(best[0], x)                # item assignment, not rebinding the name
        seen.add(x)                              # method call, not rebinding
    for x in (3, 7, 5):
        visit(x)
    return best[0], len(seen)
assert outer_mutate() == (7, 3)

class Solution:                                  # the third option inside LeetCode's class
    def run(self):
        self.best = 0
        def visit(x):
            self.best = max(self.best, x)        # attribute assignment, not rebinding
        visit(4); visit(2)
        return self.best
assert Solution().run() == 4

counter = 0
def bump():
    global counter                               # module-level name; avoid in solutions
    counter += 1
bump()
assert counter == 1
```

Rule for DFS helpers: read outer variables freely; for an outer number you update, use `nonlocal`, or a one-element list, or `self.attr`.

### 6.3 The mutable default argument

[Certain] A default value is created once, when `def` runs, and reused by every call.

```python
def append_bad(x, acc=[]):
    acc.append(x)
    return acc
assert append_bad(1) == [1]
assert append_bad(2) == [1, 2]                   # the same list again

def append_good(x, acc=None):
    if acc is None:
        acc = []
    acc.append(x)
    return acc
assert append_good(1) == [1] and append_good(2) == [2]
```

### 6.4 Closures capture variables, not values

```python
fs = [lambda: i for i in range(3)]
assert [f() for f in fs] == [2, 2, 2]            # each lambda reads i when called; i ended at 2
fs = [lambda i=i: i for i in range(3)]           # a default argument freezes the current value
assert [f() for f in fs] == [0, 1, 2]
```

### 6.5 Recursion depth

[Certain] The default recursion limit is 1000 frames, so plain recursion on a 10^5-node linked list or path-shaped tree raises `RecursionError`. `sys.setrecursionlimit` raises the limit. Measured on Python 3.14.6 here with an 8 MB stack: after raising the limit, plain recursion 10^5 deep works, but recursion through `@functools.cache` or `@lru_cache` fails at about 11,800 deep with "Stack overflow", because each cached call also uses the C stack. [Likely] LeetCode behaves the same way in kind; its exact depth depends on its stack size [Unclear].

```python
import sys, functools
assert sys.getrecursionlimit() == 1000

def depth(n):
    return 0 if n == 0 else 1 + depth(n - 1)
try:
    depth(5000)
except RecursionError:
    pass                                         # 5000 > 1000

sys.setrecursionlimit(10**6)
assert depth(10**5) == 10**5                     # plain recursion: fine now

@functools.cache
def depth_cached(n):
    return 0 if n == 0 else 1 + depth_cached(n - 1)
try:
    depth_cached(10**5)
    raised = False
except RecursionError:
    raised = True
assert raised                                    # cached recursion runs out of C stack first

memo = {}
def depth_memo(n):                               # a dict memo keeps plain-recursion depth
    if n in memo:
        return memo[n]
    r = 0 if n == 0 else 1 + depth_memo(n - 1)
    memo[n] = r
    return r
assert depth_memo(10**5) == 10**5
```

So for memoised recursion deeper than a few thousand levels, use a dict memo or the bottom-up table (Day 29 teaches when each is right), and for DFS on 10^5 nodes, use an explicit stack (Days 15 and 22).

**Traps (section 6)**
- `UnboundLocalError` from `x += 1` on an outer `x` in a nested function. Fix: `nonlocal x`.
- Mutable default arguments.
- Lambdas in a loop all seeing the last value.
- Recursion deeper than 1000 without raising the limit; deep recursion through `@cache`.

---

## 7. References, mutability, hashability and copies

> **Before you read.** `grid = [[0] * 3] * 3`, then `grid[0][0] = 1`. What is `grid`? And in backtracking, why does `res.append(path)` give a list of empty lists at the end?

This section causes more wrong answers than any algorithm. Read it twice.

### 7.1 Names point at objects

Every value is an object; a name (or a list slot, or a dict value) holds a reference to it. `b = a` makes a second reference to the same object. Whether that matters depends on whether the object can change.

| Type | Mutable? | Hashable (usable as a dict key or set member)? |
|---|---|---|
| `int`, `float`, `bool`, `None` | no | yes |
| `str` | no | yes |
| `tuple` | no | yes, if everything inside is hashable |
| `frozenset` | no | yes |
| `range` | no | yes |
| `list` | yes | **no** |
| `dict`, `defaultdict`, `Counter`, `OrderedDict` | yes | **no** |
| `set` | yes | **no** |
| `deque` | yes | **no** |
| your own class | yes | yes by default (by identity), **no** if you define `__eq__` without `__hash__` (section 21) |

```python
a = [1, 2]
b = a                                            # same object, two names
b.append(3)
assert a == [1, 2, 3] and a is b

x = 5
y = x
y += 1                                           # ints are immutable: += makes a new object and rebinds y
assert x == 5 and y == 6

s = "ab"
t = s
t += "c"                                         # same for strings
assert s == "ab" and t == "abc"

try:
    {[1, 2]: "x"}
except TypeError as e:
    assert "unhashable type: 'list'" in str(e)
assert {(1, 2): "x"}[(1, 2)] == "x"              # a tuple key works
try:
    hash((1, [2]))                               # but not a tuple that holds a list
except TypeError:
    pass
```

### 7.2 `==` compares values, `is` compares identity

```python
a = [1, 2]
b = [1, 2]
assert a == b and a is not b
c = None
assert c is None                                 # the one place to use "is": None (and True/False singletons)
# Never use "is" for numbers or strings; whether equal ints are the same object is an
# implementation detail. 1000 + 1 is 1001 may be True or False depending on how it was computed.
```

### 7.3 Building lists of lists: the aliasing trap

```python
bad = [[0] * 3] * 3                              # three references to ONE inner list
bad[0][0] = 1
assert bad == [[1, 0, 0], [1, 0, 0], [1, 0, 0]]
assert bad[0] is bad[1]

good = [[0] * 3 for _ in range(3)]               # a new inner list on each iteration
good[0][0] = 1
assert good == [[1, 0, 0], [0, 0, 0], [0, 0, 0]]

row = [0] * 3                                    # [0] * 3 itself is fine: ints are immutable
row[0] = 9
assert row == [9, 0, 0]

adj_bad = [[]] * 3                               # same trap for adjacency lists
adj_bad[0].append(1)
assert adj_bad == [[1], [1], [1]]
adj = [[] for _ in range(3)]
adj[0].append(1)
assert adj == [[1], [], []]

d_bad = dict.fromkeys("ab", [])                  # and for dict.fromkeys with a mutable value
d_bad["a"].append(1)
assert d_bad == {"a": [1], "b": [1]}
```

### 7.4 Copies: shallow and deep

A **shallow copy** makes a new outer container whose slots point at the same inner objects. A **deep copy** copies all the way down.

```python
import copy

a = [1, 2, 3]
for c in (a[:], list(a), a.copy(), copy.copy(a)):   # four spellings of a shallow copy of a list
    c.append(4)
    assert a == [1, 2, 3]

grid = [[1, 2], [3, 4]]
shallow = grid.copy()
shallow[0][0] = 99                               # inner lists are shared
assert grid[0][0] == 99
grid = [[1, 2], [3, 4]]
rows_copied = [row[:] for row in grid]           # copy each row: enough for a grid of numbers
rows_copied[0][0] = 99
assert grid[0][0] == 1
deep = copy.deepcopy(grid)                       # copies everything, slower
deep[1][1] = 0
assert grid[1][1] == 4

d = {"k": [1]}
d2 = dict(d)                                     # dict(d) and d.copy() are shallow too
d2["k"].append(2)
assert d["k"] == [1, 2]
s2 = set([1, 2]).copy()
assert s2 == {1, 2}
```

### 7.5 The backtracking snapshot

When you record a list that you keep changing, record a copy, or you record a reference that later shows its final state.

```python
def subsets_bad(nums):
    res, path = [], []
    def go(i):
        if i == len(nums):
            res.append(path)                     # the same list object every time
            return
        path.append(nums[i]); go(i + 1); path.pop()
        go(i + 1)
    go(0)
    return res

def subsets_good(nums):
    res, path = [], []
    def go(i):
        if i == len(nums):
            res.append(path[:])                  # a snapshot of the current contents
            return
        path.append(nums[i]); go(i + 1); path.pop()
        go(i + 1)
    go(0)
    return res

assert subsets_bad([1, 2]) == [[], [], [], []]   # every entry is the one path list, which ended empty
assert subsets_good([1, 2]) == [[1, 2], [1], [2], []]
```

### 7.6 Passing to functions

The function receives a reference. Mutating the object is visible to the caller; rebinding the parameter name is not.

```python
def mutate(xs):
    xs.append(9)                                 # caller sees this
def rebind(xs):
    xs = [0]                                     # caller does not see this
a = [1]
mutate(a); rebind(a)
assert a == [1, 9]
```

### 7.7 `+=` versus `+` on lists

```python
a = [1]
alias = a
a += [2]                                         # in place: extends the same object
assert alias == [1, 2]
a = a + [3]                                      # builds a new list; alias is left behind
assert alias == [1, 2] and a == [1, 2, 3]
```

### 7.8 Changing a container while you loop over it

```python
nums = [2, 2, 3, 4]
for x in nums:
    if x == 2:
        nums.remove(x)                           # shifts the list under the loop: the second 2 is skipped
assert nums == [2, 3, 4]

nums = [2, 2, 3, 4]
nums = [x for x in nums if x != 2]               # build a new list instead
assert nums == [3, 4]

d = {"a": 1, "b": 0}
try:
    for k in d:
        if d[k] == 0:
            del d[k]
except RuntimeError as e:
    assert "dictionary changed size during iteration" in str(e)
d = {"a": 1, "b": 0}
for k in list(d):                                # iterate over a copy of the keys
    if d[k] == 0:
        del d[k]
assert d == {"a": 1}
```

Changing a value for an existing key (`d[k] += 1`) during iteration is fine; adding or deleting keys is not. Appending to a list you are iterating is allowed but the loop then visits the new items too, which is almost never what you want.

---

## 8. `list`

> **Before you read.** What do `a[-1]`, `a[1:]`, `a[::-1]` and `a[5:]` give for `a = [1, 2, 3]`? Which of them can raise an error?

A Python `list` is a dynamic array of references: O(1) indexing, O(1) amortised append and pop at the end, O(n) insertion or deletion anywhere else, because everything after the position shifts.

### 8.1 Creating lists

```python
empty = []
also_empty = list()
zeros = [0] * 5
assert zeros == [0, 0, 0, 0, 0]
assert list(range(5)) == [0, 1, 2, 3, 4]
assert list("abc") == ["a", "b", "c"]            # any iterable
assert list({"x": 1, "y": 2}) == ["x", "y"]      # a dict gives its keys
assert [x * x for x in range(4)] == [0, 1, 4, 9]
assert [x for x in range(10) if x % 3 == 0] == [0, 3, 6, 9]
assert [None] * 3 == [None, None, None]
assert [float("inf")] * 2 == [float("inf"), float("inf")]
n, m = 2, 3
grid = [[0] * m for _ in range(n)]               # n rows, m columns (section 7.3)
assert grid == [[0, 0, 0], [0, 0, 0]]
assert len(grid) == n and len(grid[0]) == m
nums = list(map(int, "3 1 2".split()))
assert nums == [3, 1, 2]
```

### 8.2 Indexing and slicing

Indices run `0 .. len - 1`; negative indices count from the end (`-1` is the last). A slice `a[start:stop:step]` copies the elements from `start` up to but not including `stop`. Slices never raise for out-of-range bounds; single indices do.

```python
a = [10, 20, 30, 40, 50]
assert a[0] == 10 and a[-1] == 50 and a[-2] == 40
assert a[1:3] == [20, 30]
assert a[:2] == [10, 20] and a[3:] == [40, 50]
assert a[:] == a and a[:] is not a              # a full copy
assert a[::2] == [10, 30, 50]
assert a[::-1] == [50, 40, 30, 20, 10]          # reversed copy
assert a[-2:] == [40, 50]                       # last two
assert a[:-1] == [10, 20, 30, 40]               # all but the last
assert a[4:1:-1] == [50, 40, 30]                # backwards slice: start > stop
assert a[10:] == [] and a[2:2] == []            # out of range or empty: no error
try:
    a[10]
except IndexError as e:
    assert str(e) == "list index out of range"

b = [1, 2, 3, 4, 5]
b[1:3] = [9]                                    # slice assignment can change the length
assert b == [1, 9, 4, 5]
b[1:1] = [7, 7]                                 # insert without removing
assert b == [1, 7, 7, 9, 4, 5]
b[::2] = [0, 0, 0]                              # extended slice: lengths must match
assert b == [0, 7, 0, 9, 0, 5]
del b[0]
del b[-2:]
assert b == [7, 0, 9]
c = [1, 2, 3, 4]
c[1:3] = c[1:3][::-1]                           # reverse a sub-range in place (via two copies)
assert c == [1, 3, 2, 4]
```

[Certain] A slice costs O(k) time and memory for k elements. `helper(nums[1:])` inside recursion copies the rest of the list at every level and turns O(n) into O(n²); pass indices instead.

### 8.3 Every method you will use

```python
a = [3, 1, 2]
a.append(4)                                     # add one item at the end
assert a == [3, 1, 2, 4]
a.extend([5, 6])                                # add every item of an iterable
assert a == [3, 1, 2, 4, 5, 6]
a.extend("xy")                                  # careful: a string is an iterable of characters
assert a[-2:] == ["x", "y"]
del a[-2:]
a.append([7, 8])                                # append adds the list as ONE item
assert a[-1] == [7, 8] and len(a) == 7
a.pop()

a.insert(0, 0)                                  # insert before index 0: O(n)
assert a == [0, 3, 1, 2, 4, 5, 6]
a.insert(100, 9)                                # an index past the end appends
assert a[-1] == 9

assert a.pop() == 9                             # remove and return the last: O(1)
assert a.pop(0) == 0                            # remove and return index 0: O(n)
assert a == [3, 1, 2, 4, 5, 6]
a.remove(4)                                     # remove the FIRST occurrence of a value: O(n)
assert a == [3, 1, 2, 5, 6]
try:
    a.remove(42)
except ValueError:
    pass                                        # missing value
assert a.index(2) == 2                          # index of the first occurrence: O(n)
try:
    a.index(42)
except ValueError:
    pass
assert [1, 2, 1].index(1, 1) == 2               # search from position 1
assert [1, 2, 1, 1].count(1) == 3               # O(n)
assert (5 in a) and (42 not in a)               # membership: O(n), a linear scan

b = [3, 1, 2]
b.reverse()                                     # in place, returns None
assert b == [2, 1, 3]
b.sort()                                        # in place, returns None (section 9)
assert b == [1, 2, 3]
b2 = b.copy()
b.clear()
assert b == [] and b2 == [1, 2, 3]

try:
    [].pop()
except IndexError as e:
    assert str(e) == "pop from empty list"

assert len([1, 2]) == 2 and sum([1, 2, 3]) == 6
assert min([4, 2, 8]) == 2 and max([4, 2, 8]) == 8
assert max([], default=0) == 0                  # max([]) alone raises ValueError
assert max(["bb", "a", "ccc"], key=len) == "ccc"
assert min([(2, "b"), (1, "z"), (1, "a")]) == (1, "a")   # tuples compare element by element
assert max(3, 7, 5) == 7                        # also takes separate arguments
assert [1, 2] + [3] == [1, 2, 3] and [0, 1] * 2 == [0, 1, 0, 1]
assert [1, 2, 3] < [1, 3] and [1, 2] < [1, 2, 0]   # lists compare lexicographically
assert sorted([3, 1, 2]) == [1, 2, 3]           # a new sorted list; the original is unchanged
```

`a.sort()` and `a.reverse()` return `None`. Writing `a = a.sort()` sets `a` to `None`. The same holds for `append`, `extend`, `insert`, `remove`, `clear` on lists and `add`, `update` on sets.

### 8.4 A list as a stack

The end of a list is the top of a stack: `append` pushes, `pop()` pops, `[-1]` peeks, all O(1). Check emptiness before you pop or peek.

```python
stack = []
for ch in "([])":
    if ch in "([":
        stack.append(ch)
    else:
        top = stack.pop()
        assert (top, ch) in {("(", ")"), ("[", "]")}
assert not stack                                 # empty list is falsy
stack = [1, 2, 3]
assert stack[-1] == 3                            # peek
while stack and stack[-1] > 1:                   # pop while a condition holds; "stack and" guards the peek
    stack.pop()
assert stack == [1]
```

Never use a list as a queue: `pop(0)` is O(n). Use `collections.deque` (section 14.1).

### 8.5 2D lists (grids and matrices)

```python
grid = [[1, 2, 3],
        [4, 5, 6]]
R, C = len(grid), len(grid[0])                   # rows, columns
assert (R, C) == (2, 3)
assert grid[1][2] == 6                           # row first, then column
assert [row[1] for row in grid] == [2, 5]        # a column
assert [x for row in grid for x in row] == [1, 2, 3, 4, 5, 6]   # flatten: outer loop first
assert [list(col) for col in zip(*grid)] == [[1, 4], [2, 5], [3, 6]]   # transpose
assert sum(map(sum, grid)) == 21
assert [list(r) for r in zip(*grid[::-1])] == [[4, 1], [5, 2], [6, 3]]  # rotate 90 degrees clockwise

for r in range(R):
    for c in range(C):
        grid[r][c] *= 10
assert grid[0] == [10, 20, 30]

rows = ["#.", ".#"]                              # grids often arrive as strings, which are immutable
board = [list(s) for s in rows]                  # convert to lists of characters to edit
board[0][1] = "#"
assert ["".join(r) for r in board] == ["##", ".#"]

flat_index = 5                                   # row-major index to (row, col) and back
r, c = divmod(flat_index, C)
assert (r, c) == (1, 2) and r * C + c == 5
```

Section 22.2 covers grid neighbours, bounds checks and visited marks.

### 8.6 Cost of list operations

| Operation | Cost | Note |
|---|---|---|
| `a[i]`, `a[i] = x`, `len(a)` | O(1) | |
| `a.append(x)`, `a.pop()` | O(1) amortised | |
| `a.pop(0)`, `a.insert(0, x)` | O(n) | everything shifts |
| `a.pop(i)`, `a.insert(i, x)`, `del a[i]` | O(n - i) | |
| `x in a`, `a.index(x)`, `a.count(x)`, `a.remove(x)` | O(n) | linear scan |
| `a[i:j]` | O(j - i) | copies |
| `a + b` | O(len(a) + len(b)) | new list |
| `a.extend(b)`, `a += b` | O(len(b)) amortised | |
| `a.sort()`, `sorted(a)` | O(n log n) | Timsort, stable; O(n) on already-sorted input [Certain] |
| `a.reverse()`, `a[::-1]` | O(n) | |
| `min(a)`, `max(a)`, `sum(a)` | O(n) | inside a loop this is O(n²) |
| `[0] * n` | O(n) | |
| `a == b` | O(n) | |

[Certain] Each of these costs is from the CPython design (the Python wiki's TimeComplexity page lists the same). An O(n) call inside an O(n) loop is O(n²): the most common hidden cost in a solution that "looks linear".

---

## 9. Sorting

> **Before you read.** How do you sort words by frequency descending, then alphabetically ascending, in one call? Why can't you just write `reverse=True`?

### 9.1 `sort` versus `sorted`

```python
a = [3, 1, 2]
b = sorted(a)                                    # new list, any iterable, original unchanged
assert b == [1, 2, 3] and a == [3, 1, 2]
a.sort()                                         # in place, lists only, returns None
assert a == [1, 2, 3]
assert sorted("cab") == ["a", "b", "c"]          # sorted() of a string gives a LIST of characters
assert "".join(sorted("cab")) == "abc"
assert sorted({"b": 1, "a": 2}) == ["a", "b"]    # a dict sorts its keys
assert sorted([3, 1, 2], reverse=True) == [3, 2, 1]
assert sorted([[1, 3], [0, 9], [1, 2]]) == [[0, 9], [1, 2], [1, 3]]   # lists and tuples: first item, then next
```

### 9.2 Keys

`key=f` sorts by `f(item)`; the items themselves come out. A tuple key sorts by its first part, then breaks ties with the next.

```python
words = ["banana", "Apple", "cherry", "kiwi"]
assert sorted(words, key=len) == ["kiwi", "Apple", "banana", "cherry"]
assert sorted(words) == ["Apple", "banana", "cherry", "kiwi"]            # uppercase sorts before lowercase
assert sorted(words, key=str.lower) == ["Apple", "banana", "cherry", "kiwi"]

intervals = [[5, 6], [1, 4], [2, 3]]
intervals.sort(key=lambda iv: iv[0])             # by start
assert intervals == [[1, 4], [2, 3], [5, 6]]
intervals.sort(key=lambda iv: iv[1])             # by end
assert intervals == [[2, 3], [1, 4], [5, 6]]

people = [("ann", 30), ("bob", 25), ("cat", 30)]
assert sorted(people, key=lambda p: p[1]) == [("bob", 25), ("ann", 30), ("cat", 30)]

# Mixed directions: negate the numeric part you want descending.
cnt = {"b": 2, "a": 2, "c": 5}
assert sorted(cnt, key=lambda w: (-cnt[w], w)) == ["c", "a", "b"]       # frequency desc, word asc
assert sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0])) == [("c", 5), ("a", 2), ("b", 2)]

from operator import itemgetter
assert sorted(people, key=itemgetter(1, 0)) == [("bob", 25), ("ann", 30), ("cat", 30)]

idx = sorted(range(3), key=lambda i: [30, 10, 20][i])   # argsort: indices in order of their values
assert idx == [1, 2, 0]
```

### 9.3 Stability and `reverse=True`

[Certain] Python's sort is stable: items with equal keys keep their original order. `reverse=True` keeps that stability (ties stay in original order). Sorting and then reversing the result does not: it flips the ties too.

```python
data = [("b", 2), ("a", 1), ("c", 2), ("d", 1)]
assert sorted(data, key=lambda t: t[1], reverse=True) == [("b", 2), ("c", 2), ("a", 1), ("d", 1)]
assert sorted(data, key=lambda t: t[1])[::-1] == [("c", 2), ("b", 2), ("d", 1), ("a", 1)]

# Stability lets you sort by several keys in passes, least important first:
data = [("b", 2), ("a", 2), ("c", 1)]
data.sort(key=lambda t: t[0])                    # secondary key: name ascending
data.sort(key=lambda t: t[1], reverse=True)      # primary key: number descending
assert data == [("a", 2), ("b", 2), ("c", 1)]
# That two-pass trick is how you sort descending by a STRING (which you cannot negate)
# and ascending by something else.
```

### 9.4 Custom comparators with `cmp_to_key`

When the order is defined by comparing two items rather than by a key of one item (Largest Number, 179), write a comparator returning negative, zero or positive, and wrap it.

```python
from functools import cmp_to_key

def cmp(a, b):                                   # a before b if a + b is the larger string
    if a + b > b + a:
        return -1
    if a + b < b + a:
        return 1
    return 0

nums = [3, 30, 34, 5, 9]
s = "".join(sorted(map(str, nums), key=cmp_to_key(cmp)))
assert s == "9534330"
```

**Traps (section 9)**
- `a = a.sort()` makes `a` None.
- `sorted(s)` of a string is a list, not a string.
- Sorting a list that contains `None` and numbers raises `TypeError`.
- Sorting inside a loop is O(n² log n). Sort once, or keep a heap or sorted container.
- Negating a key works for numbers only. For strings, use two stable passes or `cmp_to_key`.

---

## 10. `tuple`

> **Before you read.** Is `(5)` a tuple? Can a tuple that contains a list be a dict key?

A tuple is an immutable sequence. Use it for fixed-size records (a coordinate, an edge, a heap entry, a DP state) and whenever you need something hashable.

```python
p = (3, 4)
q = 3, 4                                         # the parentheses are optional; the comma makes the tuple
assert p == q
one = (5,)                                       # a one-element tuple needs the trailing comma
assert type(one) is tuple and type((5)) is int
empty = ()
assert len(empty) == 0
assert tuple([1, 2]) == (1, 2) and tuple("ab") == ("a", "b")

x, y = p                                         # unpacking
assert p[0] == 3 and p[-1] == 4 and p[::-1] == (4, 3)
assert (1, 2) + (3,) == (1, 2, 3)
assert (1, 2, 2).count(2) == 2 and (1, 2).index(2) == 1
try:
    p[0] = 9
except TypeError:
    pass                                         # immutable

assert (1, 2) < (1, 3) and (1, 2) < (2, 0) and (1,) < (1, 0)   # lexicographic comparison

visited = {(0, 0), (1, 2)}                       # coordinates in a set
assert (1, 2) in visited
memo = {(3, "a"): 7}                             # a multi-part DP state as a dict key
assert memo[(3, "a")] == 7 and memo[3, "a"] == 7 # the parentheses can be dropped when indexing

state = [1, 0, 2]
key = tuple(state)                               # freeze a list to use it as a key
assert {key: True}[(1, 0, 2)]

edges = [(0, 1, 5), (1, 2, 3)]                   # (u, v, weight)
for u, v, w in edges:
    assert w > 0
```

`namedtuple` (section 14.5) gives tuples field names. A tuple holding a mutable object is itself not hashable (section 7.1).

---

## 11. `str`

> **Before you read.** Why is building a string with `s += c` in a loop a problem? What is `"a  b".split(" ")`?

Strings are immutable sequences of characters (there is no separate `char` type: a character is a string of length 1). Every "change" builds a new string.

### 11.1 Creating, indexing, slicing

```python
s = "hello"
t = 'it\'s'                                      # single or double quotes; backslash escapes
assert t == "it's"
raw = r"\d+"                                     # raw string: backslashes kept (regular expressions)
assert len(raw) == 3
multi = """two
lines"""
assert "\n" in multi
assert s[0] == "h" and s[-1] == "o" and s[1:3] == "el" and s[::-1] == "olleh"
assert s[10:] == ""                              # slices never raise
try:
    s[0] = "H"
except TypeError:
    pass                                         # immutable
s2 = "H" + s[1:]                                 # make a new string instead
assert s2 == "Hello"
assert len(s) == 5 and "ell" in s and "z" not in s
assert "ab" * 3 == "ababab" and "a" + "b" == "ab"
assert "racecar" == "racecar"[::-1]              # palindrome check: s == s[::-1]
assert s != s[::-1]
assert "apple" < "banana" and "Zebra" < "apple"  # compares by character code: uppercase first
assert "app" < "apple"                           # a prefix sorts first
```

### 11.2 Building strings efficiently

[Likely] `s += c` in a loop is O(n²) in the worst case, because each step may copy the whole string. CPython sometimes extends in place when nothing else references the string, so it is often fast in practice, but you cannot rely on it. The guaranteed O(n) way is to collect pieces in a list and join once.

```python
parts = []
for i in range(5):
    parts.append(str(i))
s = "".join(parts)                               # join takes an iterable of STRINGS
assert s == "01234"
assert ",".join(["a", "b", "c"]) == "a,b,c"
assert " ".join(map(str, [1, 2, 3])) == "1 2 3"  # numbers must be converted first
try:
    "".join([1, 2])
except TypeError:
    pass
chars = list("abc")                              # edit as a list, join at the end
chars[1] = "X"
assert "".join(chars) == "aXc"
assert "".join(reversed("abc")) == "cba"
```

### 11.3 Methods you will use

```python
s = "  Hello, World  "
assert s.strip() == "Hello, World"               # both ends; lstrip / rstrip for one end
assert "xxhixx".strip("x") == "hi"               # strip a set of characters
assert s.lower().strip() == "hello, world" and "abc".upper() == "ABC"

assert "a b  c".split() == ["a", "b", "c"]       # no argument: split on runs of whitespace, drop empties
assert "a b  c".split(" ") == ["a", "b", "", "c"]   # with " ": every single space splits, empties kept
assert " a".split(" ") == ["", "a"]
assert "a,b,,c".split(",") == ["a", "b", "", "c"]
assert "k=v=w".split("=", 1) == ["k", "v=w"]     # at most one split
assert "a\nb\n".splitlines() == ["a", "b"]
assert "".split() == [] and "".split(",") == [""]

assert "banana".find("an") == 1 and "banana".find("z") == -1      # -1 when missing
assert "banana".rfind("an") == 3
try:
    "banana".index("z")                          # index raises instead
except ValueError:
    pass
assert "banana".count("a") == 3
assert "aaaa".count("aa") == 2                   # non-overlapping matches only
assert "banana".replace("a", "o") == "bonono"
assert "banana".replace("a", "o", 1) == "bonana" # at most one replacement
assert "banana".startswith("ban") and "banana".endswith("na")
assert "banana".startswith(("x", "b"))           # a tuple of options

assert "abc".isalpha() and "123".isdigit() and "a1".isalnum() and " \t".isspace()
assert not "-5".isdigit()                        # the sign is not a digit: parse "-5" with int()
assert "A".isupper() and "a".islower()
assert "ab".zfill(4) == "00ab" and "7".rjust(3, "0") == "007" and "ab".ljust(4, ".") == "ab.."
assert "hello world".title() == "Hello World" and "aBc".swapcase() == "AbC"
```

### 11.4 Characters and their codes

```python
assert ord("a") == 97 and ord("A") == 65 and ord("0") == 48
assert chr(97) == "a" and chr(ord("a") + 2) == "c"
assert ord("d") - ord("a") == 3                  # letter to 0..25

counts = [0] * 26                                # fixed-size count array for lowercase letters
for ch in "banana":
    counts[ord(ch) - ord("a")] += 1
assert counts[0] == 3 and counts[1] == 1 and counts[13] == 2
groups = {tuple(counts): ["banana"]}             # a tuple of counts is a hashable anagram key (O(k))
assert len(next(iter(groups))) == 26             # a list of counts could not be a key

import string
assert string.ascii_lowercase == "abcdefghijklmnopqrstuvwxyz"
assert string.ascii_uppercase[0] == "A" and string.digits == "0123456789"
assert len(string.ascii_letters) == 52

assert "".join(sorted("listen")) == "".join(sorted("silent"))   # another anagram key (O(k log k))

c = "7"
assert int(c) == 7 and ord(c) - ord("0") == 7    # digit character to its value
assert str(7) == "7" and chr(ord("0") + 7) == "7"
```

### 11.5 Formatting

```python
x, n, name = 3.14159, 42, "ann"
assert f"{name} has {n}" == "ann has 42"
assert f"{x:.2f}" == "3.14"                      # 2 decimal places
assert f"{n:5d}" == "   42" and f"{n:<5d}|" == "42   |" and f"{n:05d}" == "00042"
assert f"{n:b}" == "101010" and f"{n:08b}" == "00101010"   # binary, zero-padded to 8
assert f"{255:x}" == "ff" and f"{255:X}" == "FF" and f"{8:o}" == "10"
assert f"{1234567:,}" == "1,234,567"
assert f"{n=}" == "n=42"                         # 3.8+: name and value, for debugging
assert f"{name!r}" == "'ann'"                    # repr: shows the quotes
assert format(5, "b") == "101" and format(5, "04b") == "0101"
assert "{} and {}".format(1, 2) == "1 and 2"
assert str(1.0) == "1.0" and str(None) == "None" and str([1, 2]) == "[1, 2]"
```

### 11.6 Strings and numbers

```python
assert str(-123)[::-1] == "321-"                 # reverse digits: handle the sign yourself
n = -123
r = int(str(abs(n))[::-1]) * (1 if n >= 0 else -1)
assert r == -321
assert int("0012") == 12 and str(int("0012")) == "12"   # leading zeros vanish
assert bin(10) == "0b1010" and bin(10)[2:] == "1010" and int("1010", 2) == 10
a, b = "11", "1"                                 # Add Binary (67): Python can just convert
assert bin(int(a, 2) + int(b, 2))[2:] == "100"
```

### 11.7 Cost of string operations

| Operation | Cost |
|---|---|
| `s[i]`, `len(s)` | O(1) |
| `s[i:j]` | O(j - i), a copy |
| `s + t` | O(len(s) + len(t)), a new string |
| `"".join(parts)` | O(total length) |
| `s == t` | O(min length) in the worst case |
| `t in s`, `s.find(t)`, `s.count(t)`, `s.replace(...)` | [Likely] close to O(len(s)) on typical inputs; worst cases exist, so for string-matching problems (Day 37) do not lean on `in` to make your solution linear |
| `s.split()`, `s.strip()`, `s.lower()` | O(len(s)) |
| `hash(s)` | O(len(s)) the first time, then cached [Certain for CPython] |
| `sorted(s)` | O(k log k) |

**Traps (section 11)**
- `s.split(" ")` keeps empty strings between double spaces; `s.split()` does not.
- `"-5".isdigit()` is False.
- `s.count("aa")` does not count overlaps.
- `sorted(s)` returns a list.
- `"".join` needs strings: map numbers through `str` first.
- Strings are compared by character code, so `"Z" < "a"` and `"10" < "9"`.

```python
assert "10" < "9"                                # string comparison, not numeric
assert sorted(["10", "9", "100"]) == ["10", "100", "9"]
assert sorted(["10", "9", "100"], key=int) == ["9", "10", "100"]
```

---

## 12. `dict`

> **Before you read.** What is the difference between `d[k]`, `d.get(k)` and `d.setdefault(k, [])` when `k` is missing? Which one changes `d`?

A dict maps hashable keys to values. Average O(1) insert, lookup and delete. [Certain] Since Python 3.7, a dict remembers insertion order, so iteration order is the order keys were first added.

### 12.1 Creating

```python
d = {}
d = dict()
d = {"a": 1, "b": 2}
assert dict(a=1, b=2) == d                        # keyword form (keys must be valid names)
assert dict([("a", 1), ("b", 2)]) == d            # from pairs
assert dict(zip("ab", [1, 2])) == d               # from two parallel sequences
assert {c: i for i, c in enumerate("ab")} == {"a": 0, "b": 1}   # comprehension
assert dict.fromkeys("ab", 0) == {"a": 0, "b": 0} # same value for every key (only for immutable values: section 7.3)
pos = {x: i for i, x in enumerate([5, 7, 5])}
assert pos == {5: 2, 7: 1}                        # a later duplicate overwrites: last index wins
first = {}
for i, x in enumerate([5, 7, 5]):
    first.setdefault(x, i)                        # keep the first index instead
assert first == {5: 0, 7: 1}
```

### 12.2 Reading, writing, deleting

```python
d = {"a": 1}
d["b"] = 2                                        # insert or overwrite
assert d["a"] == 1
try:
    d["zz"]
except KeyError as e:
    assert e.args[0] == "zz"                      # missing key raises KeyError
assert d.get("zz") is None and d.get("zz", 0) == 0   # get never raises and never inserts
assert "zz" not in d

assert d.setdefault("c", []) == [] and "c" in d   # setdefault INSERTS the default if missing
d.setdefault("c", []).append(5)                   # and returns the stored value, so you can mutate it
assert d["c"] == [5]

assert ("a" in d) and (1 not in d)                # "in" tests KEYS, O(1)
assert 1 in d.values()                            # values are a linear scan, O(n)

assert d.pop("a") == 1 and "a" not in d           # remove and return
assert d.pop("zz", None) is None                  # with a default, no KeyError
del d["b"]                                        # remove (KeyError if missing)
assert d == {"c": [5]}

d = {"x": 1, "y": 2}
assert d.popitem() == ("y", 2)                    # removes the LAST inserted pair (LIFO)

d = {"a": 1}
d.update({"b": 2, "a": 9})                        # merge in place, later wins
assert d == {"a": 9, "b": 2}
assert ({"a": 1} | {"a": 2, "c": 3}) == {"a": 2, "c": 3}   # 3.9+: merged copy
d.clear()
assert d == {} and len(d) == 0

cnt = {}
for ch in "abca":
    cnt[ch] = cnt.get(ch, 0) + 1                  # the plain-dict counting idiom
assert cnt == {"a": 2, "b": 1, "c": 1}
```

### 12.3 Iterating

```python
d = {"b": 2, "a": 1, "c": 3}
assert list(d) == ["b", "a", "c"]                 # keys, in insertion order
assert list(d.keys()) == ["b", "a", "c"]
assert list(d.values()) == [2, 1, 3]
assert list(d.items()) == [("b", 2), ("a", 1), ("c", 3)]
for k, v in d.items():                            # the usual loop
    assert d[k] == v

assert max(d, key=d.get) == "c"                   # key with the largest value
assert min(d.items(), key=lambda kv: kv[1]) == ("a", 1)
assert sorted(d) == ["a", "b", "c"]               # keys sorted
assert sorted(d.items(), key=lambda kv: kv[1], reverse=True)[0] == ("c", 3)
inv = {v: k for k, v in d.items()}                # invert (values must be unique and hashable)
assert inv[2] == "b"

keys = d.keys()                                   # views are live
d["e"] = 5
assert "e" in keys
assert ({"a": 1, "b": 2}.keys() & {"b": 0, "c": 0}.keys()) == {"b"}   # key views support set operations
assert {"a": 1, "b": 2} == {"b": 2, "a": 1}       # equality ignores order
```

### 12.4 Keys: what is allowed, and a surprise

Keys must be hashable (section 7.1): numbers, strings, tuples of hashables, frozensets. Keys that are equal are the same key, and `1 == 1.0 == True`.

```python
d = {1: "int"}
d[1.0] = "float"
d[True] = "bool"
assert d == {1: "bool"}                           # one key: 1, 1.0 and True are equal
grid_dist = {(0, 0): 0, (0, 1): 1}
assert grid_dist[0, 1] == 1
words_by_sig = {}
for w in ["eat", "tea", "tan"]:
    words_by_sig.setdefault("".join(sorted(w)), []).append(w)   # group by a computed key
assert words_by_sig == {"aet": ["eat", "tea"], "ant": ["tan"]}
```

### 12.5 Cost

| Operation | Average | Worst |
|---|---|---|
| `d[k]`, `d[k] = v`, `k in d`, `del d[k]`, `d.get`, `d.pop(k)` | O(1) | O(n) |
| `len(d)` | O(1) | |
| iterate keys, values or items | O(n) | |
| `v in d.values()` | O(n) | |
| `d.copy()`, `dict(d)` | O(n) | |

[Certain] The worst case comes from hash collisions. [Likely] For integer keys CPython's hash is close to the value itself, so specially built inputs can force collisions; this matters on adversarial judges (some competitive-programming sites) and essentially never on LeetCode or in interviews.

---

## 13. `set` and `frozenset`

> **Before you read.** What type is `{}`? What does `s.remove(x)` do when `x` is absent, and how is `discard` different?

A set holds unique hashable items with average O(1) add, remove and membership. It has no order you can rely on and no indexing.

```python
s = set()                                         # {} is an empty DICT, not a set
assert type({}) is dict and type(set()) is set
s = {1, 2, 3}
assert set([1, 1, 2]) == {1, 2}                   # duplicates vanish
assert set("hello") == {"h", "e", "l", "o"}
assert {x % 3 for x in range(10)} == {0, 1, 2}    # comprehension

s.add(4); s.add(4)                                # adding a present item does nothing
assert s == {1, 2, 3, 4}
s.remove(4)
try:
    s.remove(42)                                  # remove raises KeyError if absent
except KeyError:
    pass
s.discard(42)                                     # discard does not
s.update([5, 6])                                  # add many
assert s == {1, 2, 3, 5, 6}
x = s.pop()                                       # removes and returns an ARBITRARY item
assert x not in s and len(s) == 4
assert (2 in s) or (2 == x)                       # membership: O(1) on average

a, b = {1, 2, 3}, {2, 3, 4}
assert a | b == {1, 2, 3, 4}                      # union          (a.union(b))
assert a & b == {2, 3}                            # intersection   (a.intersection(b))
assert a - b == {1}                               # difference     (a.difference(b))
assert a ^ b == {1, 4}                            # symmetric difference
assert {2, 3} <= a and {2, 3} < a and a >= {1}    # subset, proper subset, superset
assert a.isdisjoint({7, 8})
assert a.union([9], "x") == {1, 2, 3, 9, "x"}     # the method forms accept any iterables
c = {1, 2}
c |= {3}; c &= {2, 3}; c -= {3}                   # in-place forms
assert c == {2}
assert set() == set() and len({1, 2}) == 2
```

Because sets have no reliable order, **never return a set's order as an answer**; return `sorted(s)` or a list you built in order. (Small integer sets often print in sorted order by coincidence of hashing, which hides this trap in testing; but `{8, 1}` prints as `{8, 1}` [Certain for CPython 3.14].)

### 13.1 `frozenset`: a hashable set

```python
fs = frozenset([1, 2])
try:
    fs.add(3)
except AttributeError:
    pass                                          # immutable
seen = {frozenset({1, 2}), frozenset({2, 1})}     # a set of sets needs frozensets
assert len(seen) == 1
memo = {frozenset("ab"): 5}                       # an unordered collection as a dict key
assert memo[frozenset("ba")] == 5
```

### 13.2 Visited marks for grids: a set of tuples or a 2D list

```python
R, C = 3, 4
visited = set()
visited.add((1, 2))
assert (1, 2) in visited and (2, 1) not in visited
seen = [[False] * C for _ in range(R)]            # a boolean grid: same O(1), smaller constant
seen[1][2] = True
assert seen[1][2]
code = 1 * C + 2                                  # or one integer per cell
assert divmod(code, C) == (1, 2)
```

[Likely] The 2D list is faster than a set of tuples for dense grids (no hashing, no tuple creation), and the set is simpler when the grid is huge and you visit few cells. Either is accepted.

### 13.3 Cost

| Operation | Average | Worst |
|---|---|---|
| `x in s`, `s.add(x)`, `s.remove(x)`, `s.discard(x)` | O(1) | O(n) |
| `a | b` | O(len(a) + len(b)) | |
| `a & b` | O(min(len(a), len(b))) | |
| `a - b` | O(len(a)) | |
| `a <= b` | O(len(a)) | |
| `set(iterable)` | O(n) | |

---

## 14. `collections`

```python
from collections import deque, defaultdict, Counter, OrderedDict, namedtuple   # the import line to know by heart
```

### 14.1 `deque`: a double-ended queue

> **Before you read.** Why is a `deque` the right queue and a `list` the wrong one? What does `deque([1, 2]).extendleft([3, 4])` give?

O(1) append and pop at **both** ends. Use it for every queue (BFS), for sliding-window maxima (Day 9), and when you need a stack you also pop from the bottom.

```python
from collections import deque

q = deque()                                       # empty
q = deque([1, 2, 3])                              # from an iterable
q.append(4)                                       # add right
q.appendleft(0)                                   # add left
assert list(q) == [0, 1, 2, 3, 4]
assert q.popleft() == 0                           # remove left: the queue operation
assert q.pop() == 4                               # remove right: the stack operation
assert q[0] == 1 and q[-1] == 3                   # peek both ends: O(1)
assert len(q) == 3 and 2 in q                     # "in" is O(n)
q.extend([4, 5])
q.extendleft([9, 8])                              # adds 9, then 8 to its left: order is reversed
assert list(q) == [8, 9, 1, 2, 3, 4, 5]
q.rotate(1)                                       # right by one: last element to the front
assert list(q) == [5, 8, 9, 1, 2, 3, 4]
q.rotate(-2)                                      # left by two
assert list(q) == [9, 1, 2, 3, 4, 5, 8]
q.remove(3)                                       # first occurrence, O(n)
assert q.index(4) == 3
q.clear()
assert not q                                      # empty deque is falsy
try:
    q.popleft()
except IndexError as e:
    assert str(e) == "pop from an empty deque"

last3 = deque(maxlen=3)                           # bounded: pushing on a full deque drops from the other end
for x in range(5):
    last3.append(x)
assert list(last3) == [2, 3, 4]

# The queue loop shapes you will type on graph days (the syntax only):
q = deque([0])
order = []
while q:
    u = q.popleft()
    order.append(u)
    for v in (u + 1,) if u < 3 else ():
        q.append(v)
assert order == [0, 1, 2, 3]

q = deque(["a", "b"])                             # level by level: freeze the level size first
levels = []
depth = 0
while q:
    level = []
    for _ in range(len(q)):                       # len(q) is read once, before the loop runs
        level.append(q.popleft())
    levels.append(level)
    depth += 1
    if depth < 2:
        q.extend(x * 2 for x in level)
assert levels == [["a", "b"], ["aa", "bb"]]
```

[Certain, from the documentation] Indexing a deque is O(1) at both ends and O(n) in the middle, and a deque does not support slicing. If you need `a[i]` for arbitrary `i`, use a list.

### 14.2 `defaultdict`: a dict that creates missing values

> **Before you read.** With `d = defaultdict(list)`, does `if d["x"]:` change `d`?

`defaultdict(factory)` calls `factory()` to create the value the first time a missing key is read with `d[k]`. `factory` is a callable: `int` (gives 0), `list` (gives []), `set`, `float`, or any lambda.

```python
from collections import defaultdict

adj = defaultdict(list)
for u, v in [(1, 2), (1, 3), (2, 3)]:
    adj[u].append(v)                              # no "if u not in adj" needed
assert adj == {1: [2, 3], 2: [3]}

cnt = defaultdict(int)
for ch in "abca":
    cnt[ch] += 1
assert cnt == {"a": 2, "b": 1, "c": 1}

groups = defaultdict(set)
groups["x"].add(1)
assert groups["x"] == {1}

best = defaultdict(lambda: float("inf"))          # any default value via a lambda
best["a"] = min(best["a"], 5)
assert best["a"] == 5

nested = defaultdict(lambda: defaultdict(int))    # two levels
nested["u"]["v"] += 3
assert nested["u"]["v"] == 3

# THE TRAP: reading a missing key with [] inserts it.
d = defaultdict(list)
if d["ghost"]:
    pass
assert "ghost" in d and len(d) == 1               # the read created an empty list
assert "other" not in d and d.get("other") is None   # "in" and get() never insert
assert len(d) == 1

def make_trie():                                  # a trie as nested defaultdicts (one line, Day 26)
    return defaultdict(make_trie)
trie = make_trie()
node = trie
for ch in "ab":
    node = node[ch]
node["$"] = True                                  # end-of-word marker
assert "a" in trie and "b" in trie["a"] and trie["a"]["b"]["$"] is True

assert dict(cnt) == {"a": 2, "b": 1, "c": 1}      # convert to a plain dict when returning
```

The trap matters when you iterate over a defaultdict, check `len`, or loop over all keys after reading neighbours of nodes that have none: every read added a key.

### 14.3 `Counter`: a dict of counts

> **Before you read.** For `c = Counter("banana")`, what is `c["z"]`, and is `"z"` in `c` afterwards? What does `c.most_common(1)` return?

```python
from collections import Counter

c = Counter("banana")
assert c == {"b": 1, "a": 3, "n": 2}
assert Counter([1, 1, 2]) == {1: 2, 2: 1}
assert Counter(a=2, b=1) == Counter("aab")
assert c["z"] == 0 and "z" not in c               # missing key reads as 0 and is NOT inserted
c["z"] += 1                                       # writing does insert
assert c["z"] == 1
del c["z"]                                        # remove a key completely

assert c.most_common(1) == [("a", 3)]             # list of (item, count), largest first
assert c.most_common(2) == [("a", 3), ("n", 2)]
assert Counter("abab").most_common() == [("a", 2), ("b", 2)]   # ties: order first seen
assert sorted(c.elements()) == list("aaabnn")     # each item repeated by its count
assert c.total() == 6                             # 3.10+: sum of counts (sum(c.values()) before that)

c.update("aa")                                    # ADD counts (dict.update would replace)
assert c["a"] == 5
c.subtract("aaaaaa")                              # subtract, keeping zero and negative counts
assert c["a"] == -1
assert +c == {"b": 1, "n": 2}                     # unary +: drop counts <= 0

x, y = Counter("aab"), Counter("abc")
assert x + y == {"a": 3, "b": 2, "c": 1}
assert x - y == {"a": 1}                          # binary minus drops counts <= 0
assert x & y == {"a": 1, "b": 1}                  # min of each count
assert x | y == {"a": 2, "b": 1, "c": 1}          # max of each count
assert Counter("ab") <= Counter("aabb")           # 3.10+: multiset inclusion (Ransom Note, 383)
assert Counter("listen") == Counter("silent")     # anagram test, O(n)
assert Counter({"a": 0}) == Counter()             # 3.10+: zero counts compare equal to missing

# Sliding-window bookkeeping: a count that falls to zero still occupies a key.
w = Counter("aab")
w["b"] -= 1
assert len(w) == 2 and w["b"] == 0                # "b" is still a key with count 0
if w["b"] == 0:
    del w["b"]
assert len(w) == 1                                # now len(w) is the number of distinct items
```

`Counter` is a dict subclass, so everything in section 12 works on it. When you compare `len(counter)` to "number of distinct items", delete zero counts first; this is the most common Counter bug in window problems.

### 14.4 `OrderedDict`: order you can move

A plain dict keeps insertion order but cannot move a key or pop from the front. `OrderedDict` can, both in O(1).

```python
from collections import OrderedDict

od = OrderedDict()
od["a"] = 1; od["b"] = 2; od["c"] = 3
od.move_to_end("a")                               # to the back (most recent)
assert list(od) == ["b", "c", "a"]
od.move_to_end("a", last=False)                   # to the front
assert list(od) == ["a", "b", "c"]
assert od.popitem(last=False) == ("a", 1)         # pop from the front (oldest)
assert od.popitem() == ("c", 3)                   # pop from the back
assert next(iter(od)) == "b"                      # peek at the front key
assert OrderedDict(a=1, b=2) != OrderedDict(b=2, a=1)   # OrderedDict equality checks order
assert OrderedDict(a=1, b=2) == {"b": 2, "a": 1}  # against a plain dict it does not
```

LRU Cache (146) can be written in a few lines with these two calls. In interviews you are usually asked to build it from a dict and a doubly linked list instead (Day 26), so know both [Likely].

### 14.5 `namedtuple`

```python
from collections import namedtuple

Point = namedtuple("Point", ["x", "y"])           # or "x y"
p = Point(1, 2)
assert p.x == 1 and p[1] == 2 and p == (1, 2)     # still a tuple: indexable, hashable, comparable
assert p._replace(y=5) == Point(1, 5)             # "changing" a field makes a new one
```

---

## 15. `heapq`: priority queues

> **Before you read.** `heapq` gives a min-heap. How do you get the largest element repeatedly? What goes wrong with `heappush(h, (dist, node))` when two distances are equal and `node` is a `ListNode`?

`heapq` is a set of functions that keep a plain list in heap order: `h[0]` is always the smallest item. O(log n) push and pop, O(1) peek, O(n) to heapify a whole list.

### 15.1 The calls

```python
import heapq

h = []
for x in [5, 1, 4, 2]:
    heapq.heappush(h, x)                          # O(log n)
assert h[0] == 1                                  # peek at the minimum: O(1)
assert heapq.heappop(h) == 1                      # remove and return the minimum: O(log n)
assert heapq.heappop(h) == 2
assert len(h) == 2 and h                          # a non-empty list is truthy

a = [5, 3, 8, 1]
heapq.heapify(a)                                  # in place, O(n), returns None
assert a[0] == 1

h = [1, 5, 2, 6]
heapq.heapify(h)
assert h == [1, 5, 2, 6]                          # a valid heap is NOT sorted: h[1] is not the second smallest
assert sorted(h)[1] == 2

h = [1, 5]
assert heapq.heappushpop(h, 0) == 0 and h == [1, 5]   # push first, then pop: returns min(x, old min)
h = [1, 5]
assert heapq.heapreplace(h, 0) == 1 and h == [0, 5]   # pop first, then push: returns the old min

nums = [5, 1, 9, 3, 7]
assert heapq.nlargest(2, nums) == [9, 7]          # O(n log k)
assert heapq.nsmallest(2, nums) == [1, 3]
words = {"a": 3, "b": 1, "c": 2}
assert heapq.nlargest(2, words, key=words.get) == ["a", "c"]
assert list(heapq.merge([1, 4, 7], [2, 3, 9])) == [1, 2, 3, 4, 7, 9]   # lazily merge sorted inputs

try:
    heapq.heappop([])
except IndexError:
    pass
```

### 15.2 Max-heaps

The portable way is to push negated priorities and negate again when you pop. For tuples, negate only the priority part.

```python
import heapq

h = []
for x in [5, 1, 4]:
    heapq.heappush(h, -x)
assert -h[0] == 5                                 # peek at the maximum
assert -heapq.heappop(h) == 5

cnt = {"x": 3, "y": 1, "z": 3}
h = [(-c, w) for w, c in cnt.items()]             # largest count first, ties by word ascending
heapq.heapify(h)
assert heapq.heappop(h) == (-3, "x")

stones = [2, 7, 4]
h = [-s for s in stones]
heapq.heapify(h)                                  # heapify a negated copy
assert -h[0] == 7
```

```python
# needs: 3.14
import heapq

# Python 3.14 added max-heap functions (LeetCode runs 3.14). Older Pythons do not have them,
# so keep negation as your default and use these only when you know the version.
h = [3, 1, 4]
heapq.heapify_max(h)
assert h[0] == 4
heapq.heappush_max(h, 9)
assert heapq.heappop_max(h) == 9 and h[0] == 4
assert heapq.heappushpop_max(h, 10) == 10 and heapq.heapreplace_max(h, 0) == 4
```

### 15.3 What can go in a heap, and tie-breaking

Items are compared with `<`. Tuples compare element by element, so `(priority, item)` orders by priority and, on a tie, by `item`. If `item` does not support `<` (a `ListNode`, a `TreeNode`, a dict), a tie raises `TypeError`. Put a unique counter between the priority and the object.

```python
import heapq, itertools

class ListNode:
    def __init__(self, val):
        self.val = val

h = []
try:
    heapq.heappush(h, (1, ListNode(1)))
    heapq.heappush(h, (1, ListNode(2)))           # equal priorities: Python compares the nodes
except TypeError as e:
    assert "'<' not supported between instances of 'ListNode' and 'ListNode'" in str(e)

h = []
tick = itertools.count()                          # 0, 1, 2, ...
for v in (3, 1, 1):
    node = ListNode(v)
    heapq.heappush(h, (node.val, next(tick), node))   # the counter breaks every tie
vals = [heapq.heappop(h)[2].val for _ in range(3)]
assert vals == [1, 1, 3]

h = []                                            # an index works as the tie-breaker too
for i, v in enumerate([3, 1, 1]):
    heapq.heappush(h, (v, i))
assert heapq.heappop(h) == (1, 1)

h = [[2, "b"], [1, "a"]]                          # lists work as items too (compared the same way)
heapq.heapify(h)
assert h[0] == [1, "a"]
```

### 15.4 What a heap cannot do

- No search: `x in h` is O(n).
- No delete of an arbitrary item and no "decrease key". Changing an item's priority in place breaks the heap order. Days 18 and 25 teach what to do instead.
- No sorted iteration: `for x in h` visits heap order, not sorted order. Pop repeatedly, or `sorted(h)`.
- If you mutate an item that is inside the heap (for example a list `[priority, x]`), call `heapify` again or the heap is silently wrong.

A class with `__lt__` can go straight into a heap (section 21.3).

---

## 16. `bisect`: binary search on a sorted list

> **Before you read.** For `a = [1, 2, 2, 2, 5]`, what are `bisect_left(a, 2)` and `bisect_right(a, 2)`? What do they return for `x = 3`?

The list must already be sorted (ascending). Both functions return an insertion index in O(log n):

- `bisect_left(a, x)`: the first index `i` with `a[i] >= x`. Also the number of elements `< x`.
- `bisect_right(a, x)` (alias `bisect`): the first index `i` with `a[i] > x`. Also the number of elements `<= x`.

```python
import bisect

a = [1, 2, 2, 2, 5]
assert bisect.bisect_left(a, 2) == 1 and bisect.bisect_right(a, 2) == 4
assert bisect.bisect(a, 2) == 4                   # bisect is bisect_right
assert bisect.bisect_left(a, 3) == 4 and bisect.bisect_right(a, 3) == 4   # absent: both give the insertion point
assert bisect.bisect_left(a, 0) == 0 and bisect.bisect_left(a, 9) == 5    # can be len(a)

assert bisect.bisect_right(a, 2) - bisect.bisect_left(a, 2) == 3          # how many 2s
lo, hi = 2, 4
assert bisect.bisect_right(a, hi) - bisect.bisect_left(a, lo) == 3        # how many in [2, 4]

i = bisect.bisect_left(a, 2)
assert i < len(a) and a[i] == 2                   # "is x present?" needs both checks

x = 3
j = bisect.bisect_left(a, x)                      # smallest element >= x: a[j] if j < len(a)
assert a[j] == 5
k = bisect.bisect_right(a, x) - 1                 # largest element <= x: a[k] if k >= 0
assert a[k] == 2
assert bisect.bisect_left(a, 1) - 1 == -1         # nothing smaller than 1: index -1 means "none", not "last"

b = [1, 3, 5]
bisect.insort(b, 4)                               # insert keeping order: O(log n) search + O(n) shift
assert b == [1, 3, 4, 5]
bisect.insort_left(b, 3)
assert b == [1, 3, 3, 4, 5]

assert bisect.bisect_left(a, 2, 2) == 2           # lo and hi limit the search to a[lo:hi]
assert bisect.bisect_left(a, 5, 0, 3) == 3

pairs = [(1, "x"), (3, "y"), (5, "z")]            # sorted by first element
assert bisect.bisect_left(pairs, (3,)) == 1       # (3,) sorts before (3, anything)
assert bisect.bisect_left(pairs, 3, key=lambda p: p[0]) == 1   # 3.10+: key is applied to the ELEMENTS only
bisect.insort(pairs, (4, "w"), key=lambda p: p[0])            # insort applies key to the new item too
assert pairs == [(1, "x"), (3, "y"), (4, "w"), (5, "z")]
```

Memory aid: write `[1, 2, 2, 2, 5]` in the margin; left lands on the first 2, right lands after the last 2.

`bisect` searches a list. When the thing you search is not a list (binary search on the answer, Day 11), you write the loop yourself. [Certain] `bisect` also works on a `range`, because a range supports `len` and indexing: `bisect_left(range(10**9), x, key=f)` searches a monotone predicate without a list (3.10+).

```python
import bisect
# Smallest k in [0, 100) with k * k >= 50, without building a list:
k = bisect.bisect_left(range(100), True, key=lambda k: k * k >= 50)
assert k == 8
```

---

## 17. `sortedcontainers`: a sorted list with fast insert and delete

> **Before you read.** You need: insert a number, delete a number, and ask for the smallest and largest, each in O(log n). `heapq` cannot delete; `bisect.insort` is O(n). What can?

`sortedcontainers` is not in the standard library, but LeetCode provides it (its environment page names it for "Map/TreeMap" needs). It is the Python answer to Java's `TreeMap`/`TreeSet` and C++'s `std::set`/`std::multiset`.

```python
from sortedcontainers import SortedList, SortedDict, SortedSet

sl = SortedList([5, 1, 3, 3])                     # keeps duplicates, always sorted
assert list(sl) == [1, 3, 3, 5]
sl.add(4)                                         # about O(log n)
sl.remove(3)                                      # removes ONE copy; ValueError if absent
sl.discard(42)                                    # no error if absent
assert list(sl) == [1, 3, 4, 5]
assert sl[0] == 1 and sl[-1] == 5                 # min and max by index: O(log n)
assert sl[1] == 3                                 # k-th smallest by index
assert sl.bisect_left(4) == 2 and sl.bisect_right(4) == 3
assert sl.index(4) == 2 and sl.count(3) == 1 and 4 in sl
assert list(sl.irange(2, 4)) == [3, 4]            # values in [2, 4], both ends included
assert sl.pop() == 5 and sl.pop(0) == 1           # pop by index (default: last)
assert list(sl) == [3, 4]
sl.update([0, 9])
assert list(sl) == [0, 3, 4, 9] and sl[1:3] == [3, 4]
try:
    sl[0] = 7                                     # no assignment by index: the order is the structure
except NotImplementedError:
    pass
try:
    sl.append(1)                                  # no append either: use add
except NotImplementedError:
    pass
del sl[0]                                         # delete by index works
assert list(sl) == [3, 4, 9]

desc = SortedList([1, 5, 3], key=lambda x: -x)    # with a key it becomes a SortedKeyList
assert list(desc) == [5, 3, 1]

ss = SortedSet([3, 1, 3])                         # unique values, sorted, indexable
assert list(ss) == [1, 3] and ss[0] == 1

sd = SortedDict({"b": 2, "a": 1, "c": 3})          # a dict whose keys stay sorted
assert list(sd) == ["a", "b", "c"]
assert sd.peekitem(0) == ("a", 1) and sd.peekitem() == ("c", 3)   # smallest and largest key
assert sd.keys()[1] == "b"                        # the keys view is indexable
assert sd.bisect_left("b") == 1
assert list(sd.irange("a", "b")) == ["a", "b"]
assert sd.popitem(0) == ("a", 1)                  # pop the smallest key
assert dict(sd) == {"b": 2, "c": 3}
```

**When to use it.** On LeetCode, freely: problems on Days 38, 41 and 45 (calendars, range modules, stock price fluctuation) become simple with it. In a live interview, say that you would use a balanced tree or `SortedList` and ask whether the library is allowed; some interviewers want the heap-with-lazy-deletion or the explicit tree instead [Likely]. On another online-assessment platform it may not be installed [Unclear]; test `import sortedcontainers` before relying on it.

[Likely, from its documentation] `add`, `remove`, `pop` and indexing are about O(log n) in practice; the library uses a list of sorted sublists, not a tree, so the true bound is a little worse than a balanced tree's but faster in Python.

---

## 18. `itertools`, `functools`, `math`, `operator`, `random`, `string`

```python
import itertools, functools, math, operator, random, string   # the rest of the import line
from itertools import accumulate, combinations, permutations, product, groupby, chain, pairwise
from functools import cache, lru_cache, cmp_to_key, reduce
```

### 18.1 `itertools`

All of these return lazy iterators; wrap them in `list(...)` to see or reuse the values.

```python
from itertools import (accumulate, combinations, combinations_with_replacement, permutations,
                       product, groupby, chain, pairwise, islice, count, zip_longest, repeat)
import operator

a = [3, 1, 4, 1]
assert list(accumulate(a)) == [3, 4, 8, 9]                       # running sums
assert list(accumulate(a, initial=0)) == [0, 3, 4, 8, 9]          # 3.8+: leading 0, length n + 1 (prefix sums)
assert list(accumulate(a, max)) == [3, 3, 4, 4]                   # running maximum
assert list(accumulate(a, operator.mul)) == [3, 3, 12, 12]        # running product

assert list(combinations("abc", 2)) == [("a", "b"), ("a", "c"), ("b", "c")]   # order inside does not matter
assert list(permutations("abc", 2))[:3] == [("a", "b"), ("a", "c"), ("b", "a")]  # order matters
assert len(list(permutations("abc"))) == 6
assert len(list(permutations("aab"))) == 6                         # duplicates are NOT merged
assert len(set(permutations("aab"))) == 3
assert list(combinations_with_replacement("ab", 2)) == [("a", "a"), ("a", "b"), ("b", "b")]
assert list(product([0, 1], repeat=2)) == [(0, 0), (0, 1), (1, 0), (1, 1)]   # nested loops in one
assert list(product("ab", [1, 2])) == [("a", 1), ("a", 2), ("b", 1), ("b", 2)]

runs = [(k, len(list(g))) for k, g in groupby("aaabccdd")]        # groups CONSECUTIVE equal items
assert runs == [("a", 3), ("b", 1), ("c", 2), ("d", 2)]
assert [k for k, _ in groupby("abab")] == ["a", "b", "a", "b"]    # not grouped globally: sort first if you need that
assert [k for k, _ in groupby(sorted("abab"))] == ["a", "b"]
words = ["ant", "bee", "ape"]
assert [(k, list(g)) for k, g in groupby(sorted(words), key=lambda w: w[0])] == [("a", ["ant", "ape"]), ("b", ["bee"])]
g_items = groupby("aab")
k1, g1 = next(g_items)
k2, g2 = next(g_items)                                             # advancing the outer iterator...
assert list(g1) == []                                              # ...empties the previous group

assert list(chain([1, 2], (3,), "ab")) == [1, 2, 3, "a", "b"]
assert list(chain.from_iterable([[1, 2], [3]])) == [1, 2, 3]       # flatten one level, O(total)
assert list(pairwise([1, 4, 9])) == [(1, 4), (4, 9)]               # 3.10+: adjacent pairs
assert list(islice(count(5), 3)) == [5, 6, 7]                      # count() is infinite; islice takes some
assert list(zip_longest("ab", "xyz", fillvalue="-")) == [("a", "x"), ("b", "y"), ("-", "z")]
assert list(repeat(0, 3)) == [0, 0, 0]

it = combinations([1, 2, 3], 2)
assert len(list(it)) == 3 and list(it) == []                       # iterators are used up after one pass
```

Flattening with `sum(list_of_lists, [])` is O(n²) because each `+` copies; use `chain.from_iterable` or a comprehension.

### 18.2 `functools`

```python
from functools import cache, lru_cache, cmp_to_key, reduce
import operator

@cache                                           # 3.9+; the same as @lru_cache(maxsize=None)
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)
assert fib(80) == 23416728348467685
assert fib.cache_info().hits > 0
fib.cache_clear()                                # empty the memo

@lru_cache(maxsize=None)                         # the spelling that works before 3.9
def grid_paths(r, c):
    if r == 0 or c == 0:
        return 1
    return grid_paths(r - 1, c) + grid_paths(r, c - 1)
assert grid_paths(10, 10) == 184756

@cache
def bad(xs):
    return len(xs)
try:
    bad([1, 2])                                  # arguments are dict keys: they must be hashable
except TypeError as e:
    assert "unhashable type: 'list'" in str(e)
assert bad((1, 2)) == 2                          # pass a tuple (or a frozenset, or indices)

class Solution:
    def count(self, n: int) -> int:
        @cache                                   # defined inside the method: a fresh memo per call
        def dp(i):
            return 1 if i <= 1 else dp(i - 1) + dp(i - 2)
        return dp(n)
assert Solution().count(10) == 89

assert reduce(operator.xor, [4, 1, 2, 1, 2]) == 4                  # fold a list with a binary function
assert reduce(lambda acc, x: acc * 10 + x, [1, 2, 3], 0) == 123
import math
assert reduce(math.gcd, [12, 18, 24]) == 6
```

A memo decorated at class level (on the method itself) is keyed by `self` as well and lives as long as the class, so it is shared across calls and across test cases [Certain about the mechanism; whether LeetCode reuses one process across test cases is Unclear]. Define the memoised function inside the method, as above, so each call starts clean. For very deep recursion, see section 6.5.

### 18.3 `math`

```python
import math

assert math.gcd(12, 18) == 6 and math.gcd(0, 5) == 5
assert math.gcd(12, 18, 24) == 6 and math.lcm(4, 6) == 12        # 3.9+: several arguments, and lcm
assert math.isqrt(17) == 4                                        # floor of the square root, exact
assert math.comb(5, 2) == 10 and math.perm(5, 2) == 20 and math.factorial(5) == 120
assert math.prod([2, 3, 4]) == 24                                 # 3.8+
assert math.ceil(2.1) == 3 and math.floor(-2.1) == -3 and math.trunc(-2.7) == -2
assert math.log2(1024) == 10.0 and math.log10(1000) == 3.0
assert (1000).bit_length() == 10                                  # floor(log2(n)) + 1 for n > 0, exact
assert math.hypot(3, 4) == 5.0 and math.dist((0, 0), (3, 4)) == 5.0
assert math.isclose(math.pi, 3.141592653589793)
assert math.inf > 10**300
# For "K closest points" compare squared distances (integers) instead of math.dist (floats).
assert sorted([(1, 3), (-2, 2)], key=lambda p: p[0] ** 2 + p[1] ** 2) == [(-2, 2), (1, 3)]
```

### 18.4 `operator`

```python
import operator
from operator import itemgetter, attrgetter

assert operator.add(2, 3) == 5 and operator.mul(2, 3) == 6 and operator.xor(6, 3) == 5
ops = {"+": operator.add, "-": operator.sub, "*": operator.mul}   # a table of functions (calculators, RPN)
assert ops["-"](7, 2) == 5
rows = [(1, "b"), (0, "a")]
assert sorted(rows, key=itemgetter(0)) == [(0, "a"), (1, "b")]
assert itemgetter(1, 0)((7, 8)) == (8, 7)
class P:
    def __init__(self, age):
        self.age = age
assert [p.age for p in sorted([P(3), P(1)], key=attrgetter("age"))] == [1, 3]
```

### 18.5 `random`

```python
import random

random.seed(0)                                    # reproducible runs while testing
a = [10, 20, 30]
assert random.choice(a) in a                      # O(1) on a list
x = random.randint(1, 6)                          # BOTH ends included
assert 1 <= x <= 6
y = random.randrange(6)                           # 0..5, like range
assert 0 <= y < 6
random.shuffle(a)                                 # in place, returns None
assert sorted(a) == [10, 20, 30]
assert len(random.sample(range(100), 3)) == 3     # k distinct items
assert 0.0 <= random.random() < 1.0
try:
    random.choice({1, 2, 3})                      # a set cannot be indexed, so no O(1) random choice
except TypeError:
    pass
```

That last fact is why Insert Delete GetRandom O(1) (380) keeps a list for the items and a dict from item to index.

### 18.6 `string`

```python
import string
assert string.ascii_lowercase[:3] == "abc" and string.ascii_uppercase[-1] == "Z"
assert string.digits == "0123456789" and "x" in string.ascii_letters
assert string.punctuation.startswith("!")
```

---

## 19. Integers as bits

> **Before you read.** What are `~5`, `-8 >> 1`, `bin(-5)` and `5 & -5`? Does `x & 1 == 0` mean `(x & 1) == 0` in Python?

### 19.1 Operators and conversions

| Operator | Meaning | Example |
|---|---|---|
| `a & b` | AND | `12 & 10 == 8` |
| `a \| b` | OR | `12 \| 10 == 14` |
| `a ^ b` | XOR | `12 ^ 10 == 6` |
| `~a` | NOT, which for Python ints is `-a - 1` | `~5 == -6` |
| `a << k` | shift left, multiply by `2**k` | `3 << 2 == 12` |
| `a >> k` | shift right, floor-divide by `2**k` | `-8 >> 1 == -4` |

```python
assert 12 & 10 == 8 and 12 | 10 == 14 and 12 ^ 10 == 6
assert ~5 == -6 and ~-1 == 0 and ~0 == -1
assert 3 << 2 == 12 and 13 >> 1 == 6 and -8 >> 1 == -4 and -7 >> 1 == -4   # >> floors, like //
assert bin(10) == "0b1010" and bin(10)[2:] == "1010"
assert bin(-5) == "-0b101"                       # a sign and a magnitude, NOT two's complement
assert format(10, "b") == "1010" and format(10, "08b") == "00001010" and f"{10:032b}".count("1") == 2
assert int("1010", 2) == 10 and int("0b1010", 2) == 10 and int("-101", 2) == -5
assert hex(255) == "0xff" and oct(8) == "0o10" and 0b1010 == 10 and 0xFF == 255 and 0o10 == 8

assert (11).bit_length() == 4 and (0).bit_length() == 0           # number of bits needed
assert (11).bit_count() == 3                                       # 3.10+: number of 1 bits (popcount)
assert bin(11).count("1") == 3                                     # the portable popcount
assert (-11).bit_count() == 3                                      # counts bits of the magnitude

a = 5
assert a ^ a == 0 and a ^ 0 == a and (a ^ 7) ^ 7 == a              # XOR cancels itself
```

### 19.2 Single-bit idioms

```python
x = 0b10110                                       # 22
k = 2
assert (x >> k) & 1 == 1                          # test bit k
assert x | (1 << 0) == 0b10111                    # set bit 0
assert x & ~(1 << 1) == 0b10100                   # clear bit 1
assert x ^ (1 << 4) == 0b00110                    # toggle bit 4
assert x & (x - 1) == 0b10100                     # clear the lowest set bit
assert x & -x == 0b00010                          # isolate the lowest set bit
assert 1 << (x.bit_length() - 1) == 0b10000       # isolate the highest set bit
n = 16
assert n > 0 and n & (n - 1) == 0                 # power of two test
n = 4
assert (1 << n) - 1 == 0b1111                     # a mask of n ones
assert [i for i in range(5) if 0b10110 >> i & 1] == [1, 2, 4]   # positions of set bits
```

### 19.3 Precedence: Python is not C here

In Python, comparisons bind *more loosely* than `&`, `|`, `^`, so `x & 1 == 0` already means `(x & 1) == 0`. (In C, Java and JavaScript it does not.) Arithmetic binds *more tightly* than shifts, which catches people coming the other way.

```python
assert (4 & 1 == 0) is True                       # (4 & 1) == 0
assert 1 << 3 - 1 == 4                            # 1 << (3 - 1), not (1 << 3) - 1
assert (1 << 3) - 1 == 7
assert 2 + 3 << 1 == 10                           # (2 + 3) << 1
assert 6 >> 1 & 1 == 1                            # (6 >> 1) & 1: shifts bind tighter than &
assert -2 ** 2 == -4                              # and ** binds tighter than unary minus
```

When in doubt, add parentheses; nobody marks you down for them.

### 19.4 Masks as sets (bitmask states)

```python
n = 3
all_masks = list(range(1 << n))                   # every subset of {0, 1, 2}
assert len(all_masks) == 8
mask = 0b101
assert [i for i in range(n) if mask & (1 << i)] == [0, 2]   # members
mask |= 1 << 1                                     # add 1
assert mask == (1 << n) - 1                        # "everyone included"
assert bin(mask).count("1") == 3

subs = []                                          # every non-empty submask of a mask
m = 0b1011
sub = m
while sub:
    subs.append(sub)
    sub = (sub - 1) & m
assert sorted(subs) == [0b0001, 0b0010, 0b0011, 0b1000, 0b1001, 0b1010, 0b1011]
```

### 19.5 32-bit emulation

Python ints never overflow and `~` and `>>` act on an infinitely long two's complement. Problems that assume 32-bit integers (Sum of Two Integers 371, Reverse Bits 190, Number of 1 Bits on negative input) need explicit masking.

```python
MASK = 0xFFFFFFFF                                 # 32 ones
def to_unsigned32(x):
    return x & MASK
def to_signed32(u):
    return u - (1 << 32) if u >= (1 << 31) else u

assert to_unsigned32(-1) == 4294967295 and to_signed32(4294967295) == -1
assert to_signed32(to_unsigned32(-123)) == -123
assert bin(-5 & MASK)[2:] == "1" * 29 + "011"     # the 32-bit pattern of -5
n = 0b1011
assert int(format(n, "032b")[::-1], 2) == 0b11010000000000000000000000000000   # reverse 32 bits
```

---

## 20. Comprehensions, generators, iterators, `map`, `filter`, `any`, `all`

> **Before you read.** In `[x for row in grid for x in row]`, which loop is the outer one? What does `sum(g)` return the second time for the same generator `g`?

### 20.1 Comprehensions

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

### 20.2 Generators: lazy, one pass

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

### 20.3 Iterators and the iterator protocol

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

### 20.4 `map`, `filter`, `any`, `all`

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

## 21. Classes: nodes, design problems, ordering and hashing

> **Before you read.** You define `__eq__` on a class so that two points with equal coordinates are equal. Can you still put the points in a set?

### 21.1 The minimum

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

### 21.2 Node classes you will instantiate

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

### 21.3 Ordering objects: `__lt__` and `dataclass`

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

### 21.4 Equality and hashing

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

### 21.5 Small extras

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

---

## 22. Representations: how to instantiate what each day uses

This section is only about building the structure in Python. What you do with it is the day's lesson.

### 22.1 Graphs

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

### 22.2 Grids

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

### 22.3 Trees given as edges, and trees with parents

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

### 22.4 Linked lists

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

### 22.5 Tries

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
# The class version (TrieNode with children and end) is in section 21.2.
```

### 22.6 Union-find arrays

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

### 22.7 Dynamic-programming tables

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

### 22.8 Prefix-sum and difference arrays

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

### 22.9 Intervals and events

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

### 22.10 Arrays for range-query structures (Day 41)

```python
n = 8
fenwick = [0] * (n + 1)                           # a Fenwick tree is 1-indexed: index 0 unused
seg = [0] * (4 * n)                               # a recursive segment tree: 4n is always enough
seg_iter = [0] * (2 * n)                          # an iterative (bottom-up) segment tree: 2n
assert len(fenwick) == 9 and len(seg) == 32 and len(seg_iter) == 16
```

### 22.11 Stacks of indices and answer arrays

```python
nums = [2, 1, 5]
stack = []                                        # monotonic stacks usually hold INDICES, so you can read both
for i, x in enumerate(nums):                      # the position (for distances) and the value (nums[i])
    stack.append(i)
assert [nums[i] for i in stack] == nums
ans = [-1] * len(nums)                            # "no next greater element" default
ans0 = [0] * len(nums)                            # "zero days to wait" default (Daily Temperatures)
```

---

## 23. Comparing the data structures

### 23.1 Two tables: operations, then properties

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

### 23.2 Which one to reach for

| You need | Use | Not | Why |
|---|---|---|---|
| a queue (first in, first out) | `deque`: `append`, `popleft` | `list.pop(0)` | O(1) versus O(n); measured below |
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
| visited cells on a grid | 2D `bool` list (dense) or `set` of `(r, c)` (sparse) | | measured below |
| a fixed-length window of the last k items | `deque(maxlen=k)` | slicing a list each step | |

### 23.3 Missing keys, side by side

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

### 23.4 Speed in CPython, measured

Measured on Python 3.14.6 in this workspace (one run each, so treat the ratios, not the exact times, as the point) [Certain for this machine; Likely of the same order on LeetCode]:

| Work | Time |
|---|---|
| a plain `for` loop doing `s += i`, 10^7 iterations | about 0.4 s |
| emptying a 10^5-item list with `pop(0)` | about 0.7 s |
| emptying a 10^5-item `deque` with `popleft()` | about 0.007 s (about 100 times faster) |
| marking 10^6 grid cells in a `set` of `(r, c)` tuples | about 0.46 s |
| marking the same 10^6 cells in a 2D `bool` list | about 0.03 s |

So the budget rule from Day 2 holds: about 10^7 simple Python steps take a fraction of a second to a few seconds, and an O(n²) solution at n = 10^5 (10^10 steps) cannot finish. Practical rules, all [Likely] in effect size:

- Constant factors matter in Python more than in C++. Prefer built-ins (`sum`, `max`, `sorted`, `str.join`, `Counter`) over hand-written loops doing the same thing; they run in C.
- A list index is cheaper than hashing a tuple; a 2D list beats a `set` of tuples on dense grids.
- Recursion costs more per call than a loop; deep recursion also risks `RecursionError` (section 6.5).
- Avoid building new lists or strings inside hot loops (slices, `+`, `sorted`).
- Do not micro-optimise before the complexity is right. A correct O(n log n) solution in plain Python passes; an O(n²) one with tricks does not.

---

## 24. Input and output for online assessments; error messages

### 24.1 Function-style versus full-program assessments

LeetCode and most company assessments give a function to complete (as in section 1). Some platforms (HackerRank-style "read from STDIN") want a full program that reads the input and prints the answer [Unclear which format a given company uses: read the first screen carefully]. The reading patterns:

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

### 24.2 Error messages and what they usually mean

These are the exact messages on Python 3.14. When step 7 of the loop fails with one of them, the right-hand column is the first place to look.

| Message | Usual cause in a DSA solution |
|---|---|
| `IndexError: list index out of range` | an off-by-one bound, an empty input, or a neighbour index you did not bounds-check |
| `IndexError: pop from empty list` | popping or peeking a stack without `if stack` |
| `IndexError: pop from an empty deque` | the same for a queue |
| `IndexError: index out of range` | `heappop` on an empty heap |
| `KeyError: 'x'` | `d[k]` on a plain dict for a key never inserted: use `get`, `in`, or a `defaultdict` |
| `TypeError: cannot use 'list' as a dict key (unhashable type: 'list')` | a list as a key or set member, or an `@cache` argument: convert to a tuple |
| `TypeError: '<' not supported between instances of 'ListNode' and 'ListNode'` | heap entries tied on priority: add a counter (section 15.3) |
| `TypeError: list indices must be integers or slices, not float` | `/` where you meant `//` |
| `TypeError: 'NoneType' object is not subscriptable` | `a = a.sort()` or a function that forgot to return |
| `AttributeError: 'NoneType' object has no attribute 'val'` | following `.next` or `.left` past the end: check the node before using it |
| `TypeError: 'int' object is not iterable` | `for x in n` instead of `range(n)`, or `sum(5)` |
| `TypeError: 'int' object is not callable` | you named a variable `max`, `min`, `sum`, `len` or `list` |
| `TypeError: can only concatenate str (not "int") to str` | `"a" + 1`: use `str(1)` or an f-string |
| `TypeError: 'str' object does not support item assignment` | editing a string: convert to a list |
| `UnboundLocalError: cannot access local variable 'x' where it is not associated with a value` | `x += 1` on an outer variable in a nested function: `nonlocal x` |
| `RecursionError: maximum recursion depth exceeded` | deep recursion: raise the limit, or iterate (section 6.5); also an infinite recursion with no base case |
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
| Wrong Answer with no error | aliasing (section 7), a missing `return`, set order used as output order, `round()`, floor versus truncating division, or a shared default argument |

---

## 25. Closed-book drill (the Python fluency check)

Close this sheet. In a blank file, write each item from memory, run it, and only then check the section in brackets. Write down the ones you missed in your day note.

1. A 3 x 4 grid of zeros that does not alias rows, and the two-line proof that it does not alias. (7.3)
2. A copy of a grid of numbers in one line, without `copy`. (7.4)
3. Record every state of a changing `path` list correctly in a results list. (7.5)
4. The values of `-7 // 2`, `-7 % 2`, `int(-7 / 2)`, `round(2.5)`. Then truncating division that is exact for huge numbers. (3.2, 3.3)
5. Ceiling of `a / b` for positive integers without floats. (3.2)
6. `MOD = ...` correctly, and `pow` for a modular power and a modular inverse. (3.4)
7. A nested function that increments a counter owned by the outer function, two different ways. (6.2)
8. Raise the recursion limit, and say what still fails at depth 10^5. (6.5)
9. Every index of a list, backwards, two ways. (5.2)
10. Leave two nested loops at once. (5.4)
11. A stack: push, pop, peek, and an emptiness check that guards the peek. (8.4)
12. A queue: push, pop from the front, peek both ends; and why not a list. (14.1)
13. A level-by-level queue loop shape. (14.1)
14. Count characters three ways: plain dict with `get`, `defaultdict(int)`, `Counter`; and `[0] * 26`. (12.2, 14.2, 14.3, 11.4)
15. The difference between `c["z"]` on a `Counter` and `d["z"]` on a `defaultdict(int)`. (23.3)
16. Delete a zero count so `len(counter)` is the number of distinct items. (14.3)
17. Group words by their sorted letters. (12.4)
18. Sort a dict's keys by value descending, then key ascending. (9.2)
19. Sort strings descending by the string itself and ascending by a number, using two stable passes. (9.3)
20. A custom comparator sort with `cmp_to_key`. (9.4)
21. A max-heap of `(count, word)` with the portable trick; then the 3.14 functions. (15.2)
22. Heap entries holding `ListNode`s, with ties that do not crash. (15.3)
23. `heappushpop` versus `heapreplace`: which returns what. (15.1)
24. `bisect_left` and `bisect_right` on `[1, 2, 2, 2, 5]` for 2 and for 3; the count of values in `[lo, hi]`; the largest value `<= x`. (16)
25. A `SortedList`: add, remove one copy, min, max, k-th smallest, values in a range. (17)
26. `OrderedDict`: move a key to the end, pop the oldest. (14.4)
27. Build an undirected adjacency list for nodes `0..n-1`, a weighted one, and in-degrees for a directed one. (22.1)
28. Grid neighbours with the bounds check before the index. (22.2)
29. A DP table for two strings with the extra row and column; a minimisation table started at infinity. (22.7)
30. Prefix sums with a leading zero, two ways. (22.8, 18.1)
31. Run-length groups of a string with `groupby`. (18.1)
32. Test, set, clear and toggle bit k; clear the lowest set bit; isolate it; popcount two ways. (19.2)
33. Convert -5 to its 32-bit unsigned pattern and back. (19.5)
34. `"a  b".split()` versus `"a  b".split(" ")`; and building a string from pieces. (11.3, 11.2)
35. A class usable in a heap via `__lt__`; and why defining only `__eq__` makes it unusable in a set. (21.3, 21.4)
36. Read `n` and then `n` integers from standard input, and print a list space-separated. (24.1)

If more than six of these needed the sheet, do the drill again tomorrow before the warm-up. The spaced re-derivation queue revisits problems, not syntax, so rerun the missed items yourself before Test 1.
