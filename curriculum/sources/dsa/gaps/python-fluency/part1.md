# Python fluency, Part 1 of 5: the core language

*Names, numbers, operators, control flow, functions, scope, recursion and exceptions, from the basics to how CPython runs your code.*

**How to use the five parts.** Type every code block into a scratch file and run it; each finishes silently when its facts hold. The `assert` lines are the facts, and every block was run on Python 3.14 (LeetCode's version) and 3.13. Claims in prose that no block checks carry a label: [Certain], [Likely], [Unclear] or [Guessing]. Predict the answer to each **Before you read** box before reading on. Section numbers are global: §2.22 means Part 2, section 22.

## 1.1 Names, assignment and unpacking

> **Before you read.** After `a, b = 1, 2` then `a, b = b, a + b`, what are `a` and `b`?

A name is a label stuck on an object. `=` moves the label; it never copies the object (§2.4). The right-hand side is evaluated completely before any name on the left is rebound, which is why the swap and the Fibonacci step work without a temporary.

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

### 1.1.1 The order of multiple assignment: a real trap

`a, b = x, y` evaluates the whole right side first, then assigns the targets **left to right**. When a later target's *index* depends on an earlier target, the earlier assignment has already changed it.

```python
# Swapping a[i] into its "home" a[a[i] - 1] (cyclic placement, as in First Missing Positive, 41):
a = [3, 1, 2]
i = 0
a[i], a[a[i] - 1] = a[a[i] - 1], a[i]            # right side: (a[2], a[0]) = (2, 3)
# then a[0] = 2 first, and only then is a[a[0] - 1] evaluated: a[1] = 3. The wrong slot.
assert a == [2, 3, 2]                            # a 3 vanished and a 2 is duplicated

a = [3, 1, 2]
j = a[i] - 1                                     # fix: compute every index BEFORE the swap
a[i], a[j] = a[j], a[i]
assert a == [2, 1, 3]

# The same rule bites linked-list rewiring written on one line.
class N:
    def __init__(self, v, nxt=None):
        self.v, self.next = v, nxt
prev, cur = None, N(1, N(2))
prev, cur, cur.next = cur, cur.next, prev        # cur.next is assigned AFTER cur was rebound
assert cur.next is None and cur.v == 2           # it rewired node 2, not node 1: a broken reversal
prev, cur = None, N(1, N(2))
cur.next, prev, cur = prev, cur, cur.next        # targets ordered so each uses the old values
assert prev.v == 1 and prev.next is None and cur.v == 2
```

Rule: in a one-line multiple assignment, a target may only depend on names that are assigned *after* it, or on nothing. When in doubt, use temporaries.

### 1.1.2 Augmented assignment is not always "x = x + y"

For immutable objects (`int`, `str`, `tuple`), `x += y` builds a new object and rebinds `x`. For mutable objects that define in-place addition (`list`), `x += y` mutates the object in place, which every other name referring to it sees (§2.4).

```python
t = (1, 2)
t2 = t
t += (3,)                                        # new tuple; t2 still refers to the old one
assert t2 == (1, 2) and t == (1, 2, 3)
a = [1, 2]
a2 = a
a += [3]                                         # same list, extended in place
assert a2 == [1, 2, 3] and a2 is a
```

---

## 1.2 Integers

> **Before you read.** Does `2**200` overflow? How long does it take to add two numbers with a million digits each?

### 1.2.1 Unbounded, and what that costs

```python
assert 2**100 == 1267650600228229401496703205376
assert 10**18 + 1 - 10**18 == 1                  # exact, no rounding

INT_MAX, INT_MIN = 2**31 - 1, -2**31             # Reverse Integer (7) style limits
x = 1534236469
rev = int(str(x)[::-1])
assert rev == 9646324351 and rev > INT_MAX       # Python happily holds it; the problem wants 0
```

**Why.** [Certain] CPython stores an `int` as a sign and an array of 30-bit "digits" (base 2^30). Small values use one digit; `2**100` uses four. Arithmetic on big values loops over the digits: addition is linear in the number of digits; multiplication uses the schoolbook method for small numbers and Karatsuba (about n^1.58) for large ones. So big-integer arithmetic is exact but not free: an operation on a 10^5-digit number costs thousands of times more than on a small one. §3.26 measures it.

```python
import sys
assert sys.int_info.bits_per_digit == 30          # CPython's internal digit size on 64-bit builds
assert (2**30).bit_length() == 31
assert sys.getsizeof(1) == 28 and sys.getsizeof(2**30) == 32 and sys.getsizeof(2**100) == 40   # bytes: grows by 4 per digit
assert sys.maxsize == 2**63 - 1                  # NOT the largest int: it is the largest list index / container size
assert sys.maxsize + 1 > sys.maxsize             # ints keep going
```

### 1.2.2 Conversions between numbers and text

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

---

## 1.3 The division family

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

**Why does Python floor instead of truncating?** So that `a % b` always has the sign of `b`, which makes `% n` a correct "wrap into 0..n-1" operation even for negative numbers. C, C++ and Java truncate toward zero, so `-7 / 2` is `-3` there and `-7 % 2` is `-1`. When you translate a C++ editorial, check every `/` and `%` on values that can be negative.

---

## 1.4 Floats

> **Before you read.** Is `float(2**53 + 1) == 2**53`? Is `10**16 + 1 == float(10**16)`?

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

### 1.4.1 Why floats behave this way

[Certain] A Python `float` is an IEEE-754 double: 1 sign bit, 11 exponent bits, 52 stored mantissa bits (53 with the implicit leading 1). Consequences:

- Every integer up to 2^53 (about 9 × 10^15) is exactly representable; beyond that, floats skip integers.
- Decimal fractions such as 0.1 are not exactly representable in binary, so sums drift.
- Comparisons between an `int` and a `float` are exact in Python (it compares the true values), but converting an int to float first rounds it.

```python
import math
from fractions import Fraction

assert float(2**53) == 2**53 and float(2**53 + 1) == 2**53      # 2**53 + 1 rounds to 2**53
assert (10**16 + 1 == float(10**16)) is False   # int-float comparison is exact: these differ by 1
assert float(10**16 + 1) == float(10**16)       # but after converting both to float they are equal
s = 0.0
for _ in range(10):
    s += 0.1                                    # plain repeated addition drifts
assert s != 1.0 and abs(s - 1.0) < 1e-15
assert math.fsum([0.1] * 10) == 1.0             # fsum tracks the lost low-order bits
assert sum([0.1] * 10) == 1.0                   # 3.12+: sum() of floats is compensated too; a += loop is not
nan = float("nan")
assert nan != nan and math.isnan(nan)           # NaN is unequal to everything, itself included
assert math.isnan(float("inf") - float("inf"))
assert sorted([3.0, nan, 1.0]) != sorted([1.0, nan, 3.0])  # a NaN in the data makes sorting meaningless
assert Fraction(1, 3) + Fraction(1, 6) == Fraction(1, 2)   # exact rational arithmetic (§3.17)
assert (0.1).as_integer_ratio() == (3602879701896397, 36028797018963968)   # what 0.1 really is
```

**CP rules for floats.** Keep integer problems integer (compare `a * d < b * c` instead of `a / b < c / d`; use `math.isqrt`, not `math.sqrt`). When the answer must be a float, compare with a tolerance (`abs(x - y) < 1e-9`, or `math.isclose`). For geometry, prefer integer cross products, and use `Fraction` when exactness matters more than speed.

---

## 1.5 Infinity, exponents and the modulus constant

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

---

## 1.6 Booleans, truthiness and `None`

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

`not`, `and`, `or` are words. `!`, `&&`, `||` do not exist in Python. `&`, `|`, `^`, `~` exist but are bitwise operators (§3.21); on booleans `&` and `|` work but do not short-circuit, and `~True == -2`.

**Why `if x:` works on containers.** Python decides truthiness by calling the object's `__bool__` method if it has one, otherwise `__len__` (zero length is false), otherwise the object is true. That is why your own class can be falsy when empty (§4.9), and why `if node:` is true for any `TreeNode` object, even one whose value is 0.

```python
class Box:
    def __init__(self, items):
        self.items = items
    def __len__(self):
        return len(self.items)
assert not Box([]) and Box([0])

class TreeNode:
    def __init__(self, val):
        self.val = val
assert bool(TreeNode(0)) is True                 # an object without __bool__/__len__ is always true
assert (None == None) and (None is None)          # "== None" works, but "is None" is the idiom (and cannot be fooled by __eq__)
```

---

## 1.7 Every operator, and precedence

> **Before you read.** How does Python group `not a == b`, `a & b == c`, `-x % m`, `x or y and z`, `a if c else b + 1`?

From tightest binding (evaluated first) to loosest:

| Level | Operators | Notes |
|---|---|---|
| 1 | `(...)` `[...]` `{...}`, calls `f(x)`, indexing `a[i]`, slicing, attribute `x.y` | |
| 2 | `**` | right-associative; binds tighter than a unary minus on its **left**: `-2**2 == -4`, but `2**-1 == 0.5` |
| 3 | unary `+x`, `-x`, `~x` | |
| 4 | `*`, `/`, `//`, `%`, `@` | left to right |
| 5 | `+`, `-` | |
| 6 | `<<`, `>>` | |
| 7 | `&` | |
| 8 | `^` | |
| 9 | `\|` | |
| 10 | comparisons: `<`, `<=`, `>`, `>=`, `==`, `!=`, `in`, `not in`, `is`, `is not` | all one level, and they **chain**: `a < b < c` |
| 11 | `not x` | |
| 12 | `and` | |
| 13 | `or` | |
| 14 | `x if cond else y` | |
| 15 | `lambda` | |
| 16 | `:=` | |

```python
a, b, c, x, m = 1, 2, 2, 7, 5
assert (not a == b) == (not (a == b))            # not binds looser than ==
assert (a & b == c) == ((a & b) == c)            # & binds tighter than == (unlike C and Java)
assert -x % m == (-x) % m == 3                   # unary minus first, then %
assert (True or False and False) == (True or (False and False))   # and binds tighter than or
assert (1 if False else 2 + 1) == 3              # the else branch is "2 + 1"
assert 2 + 3 * 4 ** 2 == 50                      # ** then * then +
assert 1 << 2 + 1 == 8                           # + before <<
assert (5 in [5] == True) is False               # a chained comparison: (5 in [5]) and ([5] == True)
assert (1 < 2 < 3) and not (1 < 3 < 2)
assert 10 - 4 - 3 == 3 and 2 ** 3 ** 2 == 512    # - is left-associative, ** right-associative
assert (x := 3) + x == 6                         # walrus assigns inside an expression (3.8+)
```

`5 in [5] == True` is the classic chained-comparison surprise: Python reads it as `5 in [5] and [5] == True`. Add parentheses whenever comparison operators meet `in`, `is` or `not`.

**Operators on containers.** `+` concatenates sequences, `*` repeats them, `in` tests membership (keys for dicts), `==` compares contents, `<` compares sequences lexicographically, `|`, `&`, `-`, `^` work on sets (and `|` merges dicts, 3.9+).

---

## 1.8 Control flow

### 1.8.1 `if`, `elif`, `else` and the conditional expression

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

### 1.8.2 `range`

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

**Why `range` is cheap.** A `range` object stores only start, stop and step. Its length and its membership test for integers are computed arithmetically, and iterating it produces each integer on demand. `list(range(n))` is what actually allocates n slots.

### 1.8.3 `for` over anything iterable, with `enumerate` and `zip`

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

**What `for` really does.** `for x in obj:` calls `iter(obj)` once to get an iterator, then calls `next()` on it until it raises `StopIteration` (§4.3). Anything that supports that protocol can be looped over: lists, strings, dicts, sets, files, generators, `range`, `zip`, `enumerate`, `map`.

### 1.8.4 `while`, `break`, `continue`, and `else` on loops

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

### 1.8.5 Changing the loop variable does not change the loop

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

### 1.8.6 `match` (3.10+)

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

### 1.8.7 Which loop is faster

Measured on CPython 3.14 (§5.5): `for i in range(n)` with nothing in the body costs about 9.5 ns per step; the equivalent `while i < n: i += 1` about 20 ns, because the `while` version runs a comparison and an addition in Python bytecode while `range` does that work in C. Prefer `for` over `range`, or over the items themselves.

**Traps (names, numbers, operators, loops)**
- One-line multiple assignment whose later target depends on an earlier one (§1.1.1).
- `/` where `//` was meant, `1e9 + 7` as the modulus, `round()` and `int()` semantics (§1.3, §1.5).
- `is` on numbers; truthiness when 0 is a legal value (§1.16.1, §1.6).
- Chained comparisons mixed with `in` or `is` (§1.7).
- Python floors where C++ truncates (§1.3).

---

## 1.9 Defining and calling functions

> **Before you read.** What is the difference between a parameter after `*` and one before `/`? What does `f(*nums)` do?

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

### 1.9.1 Every kind of parameter

```python
def f(a, b=2, /, c=3, *args, d, e=5, **kwargs):
    # a, b: positional-only (before /, 3.8+)
    # c: positional or keyword
    # *args: extra positional arguments, as a tuple
    # d, e: keyword-only (after * or *args)
    # **kwargs: extra keyword arguments, as a dict
    return a, b, c, args, d, e, kwargs

assert f(1, d=4) == (1, 2, 3, (), 4, 5, {})
assert f(1, 9, 8, 7, 6, d=4, z=0) == (1, 9, 8, (7, 6), 4, 5, {"z": 0})
try:
    f(a=1, d=4)                                  # a is positional-only
except TypeError:
    pass
try:
    f(1, 2, 3)                                   # d is required and keyword-only
except TypeError as e:
    assert "missing 1 required keyword-only argument: 'd'" in str(e)

def clamp(x, *, lo, hi):                         # a bare * makes everything after it keyword-only
    return max(lo, min(hi, x))
assert clamp(15, lo=0, hi=10) == 10

point = (3, 4)
opts = {"lo": 0, "hi": 3}
assert clamp(*point[:1], **opts) == 3            # unpack a sequence and a dict at the call
```

You will rarely write `/` or `**kwargs` in a solution; you will read them in library signatures (`sorted(iterable, /, *, key=None, reverse=False)` means `key` and `reverse` must be passed by name).

### 1.9.2 What a call costs

Measured on CPython 3.14 (§5.5): calling a trivial Python function costs about 28 ns, the same for a `lambda`, against about 9.5 ns for an empty loop step. A helper called 10^7 times therefore costs about 0.3 s of pure call overhead. Rule for CPython hot loops: inline tiny helpers, or replace the loop with a built-in that runs in C.

---

## 1.10 Functions are objects: closures, decorators, lambdas

> **Before you read.** What exactly does `@cache` do to the function under it?

A function is an ordinary object: you can store it in a variable, a list or a dict, pass it as an argument (`key=len`), and return it from another function.

```python
ops = {"+": lambda a, b: a + b, "*": lambda a, b: a * b}
assert ops["*"](3, 4) == 12
assert sorted(["bb", "a"], key=len) == ["a", "bb"]   # passing the built-in len as a function
def make_adder(k):
    def add(x):
        return x + k                             # add "closes over" k
    return add
add5 = make_adder(5)
assert add5(1) == 6 and make_adder(10)(1) == 11
```

### 1.10.1 Closures capture variables, not values

```python
fs = [lambda: i for i in range(3)]
assert [f() for f in fs] == [2, 2, 2]            # each lambda reads i when called; i ended at 2
fs = [lambda i=i: i for i in range(3)]           # a default argument freezes the current value
assert [f() for f in fs] == [0, 1, 2]
```

### 1.10.2 Decorators, and how `@cache` works

`@decorator` above a `def` is shorthand for `f = decorator(f)`: the decorator receives your function and returns a replacement. Writing a tiny memoising decorator shows what `functools.cache` does (the real one is written in C and handles keyword arguments).

```python
def memoize(f):
    memo = {}
    def wrapper(*args):                          # args is a tuple, so it can be a dict key
        if args not in memo:
            memo[args] = f(*args)
        return memo[args]
    wrapper.memo = memo                          # functions can carry attributes
    return wrapper

calls = 0
@memoize                                         # means: paths = memoize(paths)
def paths(r, c):
    global calls
    calls += 1
    if r == 0 or c == 0:
        return 1
    return paths(r - 1, c) + paths(r, c - 1)     # the recursive calls go through the wrapper
assert paths(16, 16) == 601080390
assert calls == 17 * 17 - 1                      # each state computed once (r = c = 0 never reached)
assert len(paths.memo) == calls
```

Two consequences you need for DP: the arguments must be hashable (lists are not: §3.4), and the memo lives as long as the decorated function does (§3.15 shows where to define it).

### 1.10.3 `lambda`

A `lambda` is a function with one expression and no statements: no assignments (other than `:=`), no loops, no `return`. Use it for short `key=` functions and small tables of operations; use `def` for anything you would want to name or test.

---

## 1.11 Scope: local, enclosing, global, built-in (LEGB)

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

### 1.11.1 Why `UnboundLocalError` happens

[Certain] Python decides at compile time, not at run time, which names are local to a function: any name assigned anywhere in the function body (by `=`, `+=`, a `for` target, an `import`, a `def`) is local for the whole body. So in `count += 1`, `count` is a local variable that has no value yet, and reading it fails, even if a global or enclosing `count` exists. `nonlocal` and `global` change that compile-time decision.

```python
x = "global"
def show():
    return x                                     # never assigned here: reads the global
def shadow():
    y = x                                        # ERROR at run time: x is local below
    x = "local"
    return y
assert show() == "global"
try:
    shadow()
except UnboundLocalError:
    pass
squares = [n * n for n in range(3)]
assert "n" not in globals()                      # comprehension variables have their own scope
```

### 1.11.2 Why local variables are faster

Locals are stored in a fixed array slot and read by index; globals and built-ins are looked up by name in dictionaries. Measured on CPython 3.14: `s += i` on a local costs about 29 ns per step, on a global about 39 ns. This is one reason fast scripts put their work inside a function (such as `def main():`) instead of at module level (§5.3.4).

---

## 1.12 The mutable default argument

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

---

## 1.13 Recursion

> **Before you read.** What is the deepest plain recursion CPython allows by default? After `sys.setrecursionlimit(10**6)`, does a 10^6-deep recursion work? And with `@cache` on the function?

### 1.13.1 What a recursive call costs

Every call creates a frame (local variables, the instruction pointer, a link to the caller). Measured on CPython 3.14: about 75 ns per recursive call in a simple recursion. A DFS over 10^6 nodes written recursively therefore spends about 0.1 s in call overhead alone on CPython, which is fine; the danger is depth, not speed.

### 1.13.2 The recursion limit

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

**Traps (scope and recursion)**
- `UnboundLocalError` from `x += 1` on an outer `x` in a nested function. Fix: `nonlocal x`.
- Mutable default arguments.
- Lambdas in a loop all seeing the last value.
- Recursion deeper than 1000 without raising the limit; deep recursion through `@cache`.

### 1.13.3 Recursion deeper than the limit

Measured on CPython 3.14 in this workspace (8 MB stack):

| What you do | Deepest recursion that worked |
|---|---|
| nothing (default limit) | about 1,000 |
| `sys.setrecursionlimit(10**6)`, plain recursion | 10^6 (0.14 s) |
| the same, but the function is decorated with `@cache` | about 12,000; deeper fails with "Stack overflow" |
| the same, memoised with a dict instead of `@cache` | 10^5 and beyond, like plain recursion |

LeetCode inputs are often up to 10^4 or 10^5 nodes, and a tree can be a single path, so the recursion depth can equal n. What to do, in order of preference in an interview:

1. **Raise the limit** at the top of the solution for plain recursion (`sys.setrecursionlimit(10**6)`). Say out loud that you are doing it and why.
2. **Memoise with a dict or a list** instead of `@cache` when the depth can pass about 10^4 (§4.33), or fill the table bottom-up (Day 29).
3. **Rewrite as a loop with an explicit stack** when asked "what if the tree is very deep?" or when the recursion is the risky part of the design. The graph and tree days (Days 15 and 22) teach the conversion; in Python the stack is a plain list (§2.7).

```python
import sys
sys.setrecursionlimit(10**6)

def depth(n):                                    # plain recursion: fine at 10^5 once the limit is raised
    return 0 if n == 0 else 1 + depth(n - 1)
assert depth(10**5) == 10**5

def depth_loop(n):                               # the same answer with no recursion at all
    steps = 0
    while n:
        n -= 1
        steps += 1
    return steps
assert depth_loop(10**6) == 10**6
```

## 1.14 Exceptions

> **Before you read.** In `try / except / else / finally`, when does `else` run? Is it cheaper to check `if k in d` or to catch `KeyError`?

```python
def parse(s):
    try:
        v = int(s)                               # code that may fail
    except ValueError:                           # runs only if that exception happened
        return "bad"
    except (TypeError, OverflowError) as e:      # several types at once; e is the exception object
        return type(e).__name__
    else:                                        # runs only if NO exception happened
        return v * 2
    finally:                                     # always runs, even after return
        log.append(s)

log = []
assert parse("21") == 42 and parse("x") == "bad" and parse(None) == "TypeError"
assert log == ["21", "x", None]

class Done(Exception):                           # your own exception: subclass Exception
    pass
def first_pair(grid, target):
    try:
        for r, row in enumerate(grid):
            for c, x in enumerate(row):
                if x == target:
                    raise Done((r, c))           # leave both loops at once
    except Done as d:
        return d.args[0]
    return None
assert first_pair([[1, 2], [3, 4]], 3) == (1, 0)

try:
    raise ValueError("bad input")
except ValueError as e:
    assert str(e) == "bad input"

try:
    assert 1 == 2, "message shown on failure"
except AssertionError as e:
    assert str(e) == "message shown on failure"
```

[Certain] `assert` statements are removed when Python runs with `-O`; never put code with side effects inside one, and never use them for input validation in real programs. For tests and self-checks in solutions they are the right tool.

**Cost: "ask forgiveness" versus "look before you leap".** Measured on CPython 3.14 counting 10^6 new keys: `try: d[k] += 1 / except KeyError: d[k] = 1` cost about 178 ns per key (every key raised), against 78 ns for `if k in d: ... else: ...`. Raising and catching is expensive; a `try` block that does not raise is nearly free. So use `try` when the exception is rare, and an `if` (or `dict.get`, or a `defaultdict`) when misses are common.

---

## 1.15 Modules and imports

```python
import math                                      # module object; use math.gcd
import collections as col                        # alias
from heapq import heappush, heappop              # bring names in directly
from math import gcd, isqrt, inf

assert math.gcd(12, 8) == gcd(12, 8) == 4
assert col.Counter("aab")["a"] == 2
h = []
heappush(h, 3); heappush(h, 1)
assert heappop(h) == 1 and isqrt(10) == 3 and inf > 0

if __name__ == "__main__":                       # true when the file is run, false when it is imported
    pass
```

`from module import name` saves one attribute lookup per use; inside a hot loop, binding the function to a local name (`hp = heapq.heappush`) does the same [Likely: a few nanoseconds per call; measure with §5.5's method before bothering]. Avoid `from module import *` in your own files: it hides where names come from and can shadow built-ins.

**Traps (functions, scope, recursion)**
- `UnboundLocalError` from assigning to an outer name; fix with `nonlocal` (§1.11).
- Mutable default arguments (§1.12).
- Lambdas in a loop sharing the last value (§1.10.1).
- Deep recursion: the limit is 1000, and recursion through `@cache` dies near 12,000 levels even after raising it; rewrite very deep recursion as a loop (§1.13.3).
- Catching exceptions in a hot loop where misses are common (§1.14).

---

## 1.16 Under the hood

### 1.16.1 Everything is an object

> **Before you read.** Is `5` an object? What does `a = 1000; b = 1000` create: one object or two?

Every value in Python is an *object* with three things: an identity (`id(x)`, in CPython its memory address), a type (`type(x)`), and a value. Variables do not contain values; they refer to objects (Part 2 builds everything on this).

```python
x = 5
assert type(x) is int and isinstance(x, int)
assert isinstance(True, int)                     # bool is a subclass of int
assert type(len).__name__ == "builtin_function_or_method"
def f(): pass
assert type(f).__name__ == "function"            # functions are objects too: you can pass them around
assert isinstance([], list) and isinstance((), tuple) and isinstance({}, dict)
assert issubclass(bool, int) and not issubclass(int, bool)

# CPython keeps one shared object for each small integer from -5 to 256 (an implementation detail).
a, b = int("256"), int("256")                    # built at run time, so the compiler cannot merge them
assert a is b                                    # the cached small-int object
c, d = int("257"), int("257")
assert c == d and c is not d                     # equal values, two different objects
```

The small-integer cache is why `is` sometimes "works" on numbers in testing and then fails on larger values. Compare values with `==`, always; `is` is for `None` (§1.6).

**Reference counting.** CPython frees an object as soon as nothing refers to it any more (each object counts its references). That is why `del big_list` or rebinding a name returns memory immediately, which matters when a solution sits near a memory limit (§2.23).

### 1.16.2 How CPython runs your code

> **Before you read.** A C++ loop doing one addition per step runs about 10^9 steps a second. Roughly how many does a Python loop run, and why the difference?

**The pipeline.** CPython (the standard interpreter, and the one LeetCode and almost every interview environment use) runs your file in two stages. First it compiles the source to *bytecode*: small instructions such as "load local variable 0", "load constant 1", "add", "store local variable 0". Then an interpreter loop written in C executes those instructions one at a time. Each instruction does a C function call's worth of work: check the types of the operands, find the operation for those types, allocate a result object if needed, update reference counts.

```python
import dis

def add_one(x):
    return x + 1

ops = [ins.opname for ins in dis.get_instructions(add_one)]
assert "BINARY_OP" in ops or "BINARY_ADD" in ops      # the "+" is one bytecode instruction
assert ops[-1].startswith("RETURN")                   # and so is the return
# dis.dis(add_one) prints the full listing; try it.
```

**Why it is slow.** In C, `x + 1` on an integer is one machine instruction. In CPython, `x` is a pointer to an object; the interpreter must check that the object is an `int`, call the integer-add routine, and produce a result object. That is why one simple step costs tens of nanoseconds. Measured in this workspace (§5.5): an empty `for i in range(n)` step costs about 9.5 ns, and `s += i` inside it about 29 ns. So CPython does roughly 3 × 10^7 simple steps per second, 30 to 100 times fewer than C++.

**The consequence for how you write.** Push repeated work into built-ins, which run their loops in C: `sum(a)` measured 5.5 ns per element against 21 ns for a hand-written indexed loop; `sorted`, `"".join`, `Counter(iterable)`, slicing and comprehensions are similar. §5.5 turns this into rules, but the first rule never changes: get the complexity right, because no constant factor rescues O(n²) at n = 10^5.

