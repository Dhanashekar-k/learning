# Python fluency, Part 1: how Python runs, objects, numbers, operators, control flow

*New (Dec 27, 2026), replacing the shorter sheet of Dec 26 at your request: everything, in detail, to competitive-programming level. The course is 13 parts. They sit on Day 1 between the solving-loop lesson and the cold problems. It covers the Python language, every built-in and library container, every data structure the plan uses (how to represent and build each in Python), a measured speed model for CPython and PyPy, and the input, output and testing habits of competitive programming. It teaches no problem-solving technique: each technique is derived on its own day. Where a data structure is itself the subject of a later day (union-find, Fenwick tree, segment tree, trie, LRU cache), its full implementation is folded under a "spoiler" toggle in Part 11, so that day's derivation still works.*

## 1.1 How to use this course

**The thirteen parts.**

| Part | What it covers |
|---|---|
| 1 | How Python runs your code, objects, names, numbers, booleans, every operator and its precedence, control flow |
| 2 | Functions, arguments, closures, decorators, scope, recursion (limits, deep-recursion techniques), exceptions, modules |
| 3 | The memory model: references, mutability, how hashing works inside `dict` and `set`, anti-hash attacks, copies, aliasing traps, memory limits |
| 4 | Sequences: `list` internals, slicing, every method, stacks, 2D and 3D arrays, `tuple`, `range`, `array`, `bytearray`, sorting in depth |
| 5 | Strings, characters, Unicode, `bytes`, regular expressions, formatting |
| 6 | Hash containers and `collections`: `dict`, `set`, `frozenset`, `deque`, `defaultdict`, `Counter`, `OrderedDict`, `namedtuple` |
| 7 | Ordered structures: heaps (`heapq`), binary search (`bisect`), sorted containers, and a `SortedList` to paste where the library is missing |
| 8 | The standard-library toolbox: `itertools`, `functools`, `math`, `fractions`, `decimal`, `operator`, `random`, `string`, `sys`, `os`, `io`, `time` |
| 9 | Bits, big integers, bitsets made of integers, modular arithmetic |
| 10 | Comprehensions, generators, iterators, and classes (every special method you will use) |
| 11 | Every data structure in Python: what it is, how to represent it, how to build it, what each operation costs |
| 12 | Speed: a measured cost model for CPython 3.14 and PyPy 3.11, and the rules that follow from it |
| 13 | The LeetCode frame, competitive-programming input and output, testing and stress testing, error messages, C++ to Python equivalents, comparison tables, the closed-book drill |

**How to work through it.**
- **Type every code block** into a scratch file and run it. Every block is self-contained and finishes silently when its facts hold.
- **The `assert` lines are the facts.** Every block was run on CPython 3.14.6 (the version LeetCode runs: its environment page says Python 3.14, with most standard libraries pre-imported and `sortedcontainers` available) and on CPython 3.13. A fact inside an `assert` is [Certain] for those versions. Figures about PyPy come from separate measurements in this workspace on PyPy 3.11, the kind of interpreter Codeforces offers as "PyPy 3-64" (Part 12 has them all). Prose claims that no block checks carry a label: [Certain], [Likely], [Unclear] or [Guessing].
- **Before you read** boxes ask you to predict first. Predict, then read. A wrong prediction marks a gap; write it down.
- **"Why" paragraphs** explain the mechanism behind a rule. The rules are easy to forget; the mechanism lets you rebuild them.
- Features newer than Python 3.8 are marked with the version that added them (*3.10+*). LeetCode has all of them. Another judge may run an older version [Unclear: it varies by site]; each marked feature also gets its portable spelling.
- Section numbers are global: §4.10 means Part 4, section 10.

---

## 1.2 What happens when Python runs your code

> **Before you read.** A C++ loop doing one addition per step runs about 10^9 steps a second. Roughly how many does a CPython loop run, and why the difference?

**The pipeline.** CPython (the standard interpreter, and the one LeetCode uses) runs your file in two stages. First it compiles the source to *bytecode*: a list of small instructions such as "load local variable 0", "load constant 1", "add", "store local variable 0". Then an interpreter loop written in C executes those instructions one at a time. Each instruction is a C function call's worth of work: look at the types of the operands, find the right operation for those types, allocate a result object if needed, update reference counts.

```python
import dis

def add_one(x):
    return x + 1

ops = [ins.opname for ins in dis.get_instructions(add_one)]
assert "BINARY_OP" in ops or "BINARY_ADD" in ops      # the "+" is one bytecode instruction
assert ops[-1].startswith("RETURN")                   # and so is the return
# dis.dis(add_one) prints the full listing; try it.
```

**Why it is slow.** In C, `x + 1` on an `int` compiles to one machine instruction. In CPython, `x` is a pointer to an object; the interpreter must check that the object is an `int`, call the integer-add routine, and create (or reuse) a result object. That is why one simple step costs tens of nanoseconds. Measured in this workspace (Part 12 has the full table): an empty `for i in range(n)` costs about 9.5 ns per step, and `s += i` inside it about 29 ns. So CPython does roughly 3 × 10^7 simple steps per second, about 30 to 100 times fewer than C++.

**PyPy.** PyPy is a different implementation of the same language with a just-in-time (JIT) compiler: after a loop has run a few thousand times, PyPy compiles it to machine code specialised for the types it saw. The same `s += i` loop measured about 1.2 ns per step on PyPy 3.11, close to C speed. But PyPy is not faster at everything: it is slower than CPython at sorting tuples, at some dictionary-heavy code, and it turns repeated string `+=` into a quadratic disaster (Part 12 shows the numbers).

**Where each runs.**

| Where | Interpreter | Consequence |
|---|---|---|
| LeetCode | CPython 3.14 | Built-in functions (written in C) are your speed; Python-level loops are slow |
| Codeforces | "Python 3" (CPython) and "PyPy 3-64" | Most Python competitors submit with PyPy 3-64 for loop-heavy code [Likely]; some code runs faster on CPython, so try both when one times out |
| AtCoder | CPython and PyPy, with extra libraries (`numpy`, `sortedcontainers` among them, from its 2023 language update) [Likely; check the current language list] | |
| Company online assessments | usually CPython [Unclear; check the platform's language menu] | |

**The consequence for how you write.** Under CPython, push work into built-ins: `sum(a)` measured 5.5 ns per element against 21 ns for a hand-written indexed loop. Under PyPy, plain loops are fast and the traps are elsewhere. Part 12 turns this into rules.

---

## 1.3 Everything is an object

> **Before you read.** Is `5` an object? What does `a = 1000; b = 1000` create: one object or two?

Every value in Python is an *object* with three things: an identity (`id(x)`, in CPython its memory address), a type (`type(x)`), and a value. Variables do not contain values; they refer to objects (Part 3 builds everything on this).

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

The small-integer cache is why `is` sometimes "works" on numbers in testing and then fails on larger values. Compare values with `==`, always; `is` is for `None` (§1.9).

**Reference counting.** CPython frees an object as soon as nothing refers to it any more (each object counts its references). That is why `del big_list` or rebinding a name returns memory immediately, which matters when a solution sits near a memory limit (§3.6).

---

## 1.4 Names, assignment and unpacking

> **Before you read.** After `a, b = 1, 2` then `a, b = b, a + b`, what are `a` and `b`?

A name is a label stuck on an object. `=` moves the label; it never copies the object (§3). The right-hand side is evaluated completely before any name on the left is rebound, which is why the swap and the Fibonacci step work without a temporary.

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

### 1.4.1 The order of multiple assignment: a real trap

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

### 1.4.2 Augmented assignment is not always "x = x + y"

For immutable objects (`int`, `str`, `tuple`), `x += y` builds a new object and rebinds `x`. For mutable objects that define in-place addition (`list`), `x += y` mutates the object in place, which every other name referring to it sees (§3.5).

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

## 1.5 Integers

> **Before you read.** Does `2**200` overflow? How long does it take to add two numbers with a million digits each?

### 1.5.1 Unbounded, and what that costs

```python
assert 2**100 == 1267650600228229401496703205376
assert 10**18 + 1 - 10**18 == 1                  # exact, no rounding

INT_MAX, INT_MIN = 2**31 - 1, -2**31             # Reverse Integer (7) style limits
x = 1534236469
rev = int(str(x)[::-1])
assert rev == 9646324351 and rev > INT_MAX       # Python happily holds it; the problem wants 0
```

**Why.** [Certain] CPython stores an `int` as a sign and an array of 30-bit "digits" (base 2^30). Small values use one digit; `2**100` uses four. Arithmetic on big values loops over the digits: addition is linear in the number of digits; multiplication uses the schoolbook method for small numbers and Karatsuba (about n^1.58) for large ones. So big-integer arithmetic is exact but not free: an operation on a 10^5-digit number costs thousands of times more than on a small one. Part 9 measures it.

```python
import sys
assert sys.int_info.bits_per_digit == 30          # CPython's internal digit size on 64-bit builds
assert (2**30).bit_length() == 31
assert sys.getsizeof(1) == 28 and sys.getsizeof(2**30) == 32 and sys.getsizeof(2**100) == 40   # bytes: grows by 4 per digit
assert sys.maxsize == 2**63 - 1                  # NOT the largest int: it is the largest list index / container size
assert sys.maxsize + 1 > sys.maxsize             # ints keep going
```

PyPy keeps integers that fit in 64 bits as machine words and switches to a slow big-integer type beyond that [Certain for PyPy's design]. Code that stays below 2^63 (for example, `(a * b) % MOD` with `a, b < 10**9 + 7`, whose product is below 2^60) runs at full speed there.

### 1.5.2 Conversions between numbers and text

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

## 1.6 The division family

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

## 1.7 Floats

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

### 1.7.1 Why floats behave this way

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
assert Fraction(1, 3) + Fraction(1, 6) == Fraction(1, 2)   # exact rational arithmetic (§8.4)
assert (0.1).as_integer_ratio() == (3602879701896397, 36028797018963968)   # what 0.1 really is
```

**CP rules for floats.** Keep integer problems integer (compare `a * d < b * c` instead of `a / b < c / d`; use `math.isqrt`, not `math.sqrt`). When the answer must be a float, compare with a tolerance (`abs(x - y) < 1e-9`, or `math.isclose`). For geometry, prefer integer cross products, and use `Fraction` when exactness matters more than speed.

---

## 1.8 Infinity, exponents and the modulus constant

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

## 1.9 Booleans, truthiness and `None`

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

`not`, `and`, `or` are words. `!`, `&&`, `||` do not exist in Python. `&`, `|`, `^`, `~` exist but are bitwise operators (§9); on booleans `&` and `|` work but do not short-circuit, and `~True == -2`.

**Why `if x:` works on containers.** Python decides truthiness by calling the object's `__bool__` method if it has one, otherwise `__len__` (zero length is false), otherwise the object is true. That is why your own class can be falsy when empty (§10.9), and why `if node:` is true for any `TreeNode` object, even one whose value is 0.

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

## 1.10 Every operator, and precedence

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

## 1.11 Control flow

### 1.11.1 `if`, `elif`, `else` and the conditional expression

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

### 1.11.2 `range`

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

### 1.11.3 `for` over anything iterable, with `enumerate` and `zip`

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

**What `for` really does.** `for x in obj:` calls `iter(obj)` once to get an iterator, then calls `next()` on it until it raises `StopIteration` (§10.3). Anything that supports that protocol can be looped over: lists, strings, dicts, sets, files, generators, `range`, `zip`, `enumerate`, `map`.

### 1.11.4 `while`, `break`, `continue`, and `else` on loops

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

### 1.11.5 Changing the loop variable does not change the loop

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

### 1.11.6 `match` (3.10+)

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

### 1.11.7 Which loop is faster

Measured on CPython 3.14 (Part 12): `for i in range(n)` with nothing in the body costs about 9.5 ns per step; the equivalent `while i < n: i += 1` about 20 ns, because the `while` version runs a comparison and an addition in Python bytecode while `range` does that work in C. Prefer `for` over `range` (or over the items themselves) in CPython. On PyPy both are under 1 ns per step.

**Traps (Part 1)**
- One-line multiple assignment whose later target depends on an earlier one (§1.4.1).
- `/` where `//` was meant, `1e9 + 7` as the modulus, `round()` and `int()` semantics (§1.6, §1.8).
- `is` on numbers; truthiness when 0 is a legal value (§1.3, §1.9).
- Chained comparisons mixed with `in` or `is` (§1.10).
- Python floors where C++ truncates (§1.6).
