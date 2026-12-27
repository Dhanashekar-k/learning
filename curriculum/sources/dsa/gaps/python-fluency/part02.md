# Python fluency, Part 2: functions, scope, recursion, exceptions, modules

## 2.1 Defining and calling functions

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

### 2.1.1 Every kind of parameter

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

### 2.1.2 What a call costs

Measured on CPython 3.14 (Part 12): calling a trivial Python function costs about 28 ns, the same for a `lambda`, against about 9.5 ns for an empty loop step. A helper called 10^7 times therefore costs about 0.3 s of pure call overhead. On PyPy the JIT inlines small functions and the call costs about 0.6 ns. Rule for CPython hot loops: inline tiny helpers, or replace the loop with a built-in that runs in C.

---

## 2.2 Functions are objects: closures, decorators, lambdas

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

### 2.2.1 Closures capture variables, not values

```python
fs = [lambda: i for i in range(3)]
assert [f() for f in fs] == [2, 2, 2]            # each lambda reads i when called; i ended at 2
fs = [lambda i=i: i for i in range(3)]           # a default argument freezes the current value
assert [f() for f in fs] == [0, 1, 2]
```

### 2.2.2 Decorators, and how `@cache` works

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

Two consequences you need for DP: the arguments must be hashable (lists are not: §3.3), and the memo lives as long as the decorated function does (§8.2 shows where to define it).

### 2.2.3 `lambda`

A `lambda` is a function with one expression and no statements: no assignments (other than `:=`), no loops, no `return`. Use it for short `key=` functions and small tables of operations; use `def` for anything you would want to name or test.

---

## 2.3 Scope: local, enclosing, global, built-in (LEGB)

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

### 2.3.1 Why `UnboundLocalError` happens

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

### 2.3.2 Why local variables are faster

Locals are stored in a fixed array slot and read by index; globals and built-ins are looked up by name in dictionaries. Measured on CPython 3.14: `s += i` on a local costs about 29 ns per step, on a global about 39 ns. This is the reason competitive programmers put the whole solution inside `def main():` and call it at the end (§13.2).

---

## 2.4 The mutable default argument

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

## 2.5 Recursion

> **Before you read.** What is the deepest plain recursion CPython allows by default? After `sys.setrecursionlimit(10**6)`, does a 10^6-deep recursion work? And with `@cache` on the function?

### 2.5.1 What a recursive call costs

Every call creates a frame (local variables, the instruction pointer, a link to the caller). Measured on CPython 3.14: about 75 ns per recursive call in a simple recursion, about 8.6 ns on PyPy. A DFS over 10^6 nodes written recursively therefore spends about 0.1 s in call overhead alone on CPython, which is fine; the danger is depth, not speed.

### 2.5.2 The recursion limit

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

**Traps (§2)**
- `UnboundLocalError` from `x += 1` on an outer `x` in a nested function. Fix: `nonlocal x`.
- Mutable default arguments.
- Lambdas in a loop all seeing the last value.
- Recursion deeper than 1000 without raising the limit; deep recursion through `@cache`.

### 2.5.3 Deeper still: four options, measured

All measured in this workspace (CPython 3.14.6, PyPy 3.11; Linux, 8 MB main-thread stack):

| Technique | CPython 3.14 | PyPy 3.11 |
|---|---|---|
| plain recursion after `sys.setrecursionlimit(10**7)` | 10^6 deep works (0.14 s) | crashes (segmentation fault) somewhere between 10^4 and 5 × 10^4 deep |
| the same, with `@cache` | fails near 1.2 × 10^4 deep ("Stack overflow") | not tested further: plain already crashes |
| run inside a thread with a big stack (`threading.stack_size(256 MB)`) | plain 10^6 works; `@cache` 2 × 10^5 works (about 7.6 × 10^5 with 512 MB) | plain 10^5 works; 10^6 crashes |
| generator trampoline (below) | 10^6 deep works (1.1 s) | 10^6 deep works (0.54 s) |
| explicit stack (rewrite as a loop) | always works | always works |

[Likely] Judges differ in stack size and operating system (Codeforces runs Windows, where thread stack limits behave differently [Unclear]); the safe choices on any judge are an explicit stack or the trampoline.

**The thread trick.** A new thread can be given a much larger stack than the main thread. Put the solution in `main()`, raise the recursion limit, set the stack size, and run `main` in a thread:

```python
import sys, threading

def main():
    sys.setrecursionlimit(10**6)
    def depth(n):
        return 0 if n == 0 else 1 + depth(n - 1)
    result.append(depth(200000))

result = []
threading.stack_size(256 * 1024 * 1024)          # 256 MB for threads created after this line
t = threading.Thread(target=main)
t.start()
t.join()
assert result == [200000]
```

**The generator trampoline.** Write the recursive function as a *generator*: each recursive call becomes `r = yield child_generator`, and the result is returned with `return`. A small driver keeps the pending calls on an ordinary list instead of the interpreter's stack, so depth is limited only by memory. (This is the idea behind the "bootstrap" decorator common in Python competitive-programming libraries.)

```python
def run(gen):
    """Drive a recursive generator: a child call is "r = yield child(...)", a result is "return value"."""
    stack, value = [gen], None
    while stack:
        try:
            child = stack[-1].send(value)        # resume the top call with the last child's result
            stack.append(child)                  # it asked for a child call: start it
            value = None
        except StopIteration as stop:            # the top call returned
            stack.pop()
            value = stop.value
    return value

def depth(n):
    if n == 0:
        return 0
    r = yield depth(n - 1)                       # "call" depth(n - 1)
    return r + 1

assert run(depth(10**5)) == 10**5

memo = {}
def count_paths(r, c):                           # memoisation works the same way, with a dict
    if r == 0 or c == 0:
        return 1
    if (r, c) in memo:
        return memo[(r, c)]
    a = yield count_paths(r - 1, c)
    b = yield count_paths(r, c - 1)
    memo[(r, c)] = a + b
    return a + b
assert run(count_paths(16, 16)) == 601080390
```

Cost: about 1 µs per call on CPython (measured 1.1 s for 10^6 calls), roughly 15 times a plain call. Use it when depth, not speed, is the problem.

**The explicit stack.** Converting a recursion into a loop with your own stack is the technique the graph and tree days teach (Days 15, 22); the Python part is just a list used with `append` and `pop` (§4.4).

---

## 2.6 Exceptions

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

## 2.7 Modules and imports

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

`from module import name` saves one attribute lookup per use; inside a hot loop, binding the function to a local name (`hp = heapq.heappush`) does the same [Likely: a few nanoseconds per call; measure with Part 12's method before bothering]. Avoid `from module import *` in your own files: it hides where names come from and can shadow built-ins.

**Traps (Part 2)**
- `UnboundLocalError` from assigning to an outer name; fix with `nonlocal` (§2.3).
- Mutable default arguments (§2.4).
- Lambdas in a loop sharing the last value (§2.2.1).
- Deep recursion: the limit is 1000; `@cache` recursion dies near 12,000 even after raising it; PyPy's main thread dies earlier still. Use a thread, the trampoline or an explicit stack (§2.5.3).
- Catching exceptions in a hot loop where misses are common (§2.6).
