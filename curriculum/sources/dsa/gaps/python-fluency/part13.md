# Python fluency, Part 13: the LeetCode frame, contest input and output, testing, errors, C++ to Python, comparison tables, drill

## 13.1 The LeetCode frame

> **Before you read.** In `def twoSum(self, nums: List[int], target: int) -> List[int]:`, what does `List[int]` do at run time? What happens if you return a tuple instead of a list?

### 13.1.1 `class Solution` and `self`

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

### 13.1.2 Type hints are documentation, not checks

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

### 13.1.3 The node classes LeetCode gives you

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

Notice `neighbors if neighbors is not None else []`: writing `neighbors=[]` as the default would share one list between every node (§2.4).

### 13.1.4 Testing locally: build the inputs LeetCode builds for you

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

### 13.1.5 Design problems: the class is the solution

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

**Traps (§13.1)**
- Returning `None` by forgetting `return` on one branch. A function that falls off its end returns `None`, and the judge reports a wrong answer, not an error.
- Mutating the input when the problem says not to, or when the caller reuses it. Copy first if unsure (§3).
- Writing `def __init__(self, neighbors=[])` in your own node classes (shared default).

---

## 13.2 Competitive-programming input and output

> **Before you read.** Which is fastest for reading 10^6 numbers: `input()` per line, `sys.stdin.readline`, or reading everything at once? Why does `print` in a loop cost so much?

### 13.2.1 The file template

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

Why this shape: `main()` makes every variable local (§2.3.2); one bulk read avoids a Python call per line (measured about 108 ns per number against 522 for `input()`); one write avoids a `print` call per line (80 against 201 ns per line on CPython). `int()` accepts the bytes tokens directly (§5.7).

### 13.2.2 Line-oriented input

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

### 13.2.3 Output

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

**Interactive problems** (the judge answers your queries): print each query with `flush=True` (or call `sys.stdout.flush()`), then read the reply. Without flushing, your query sits in a buffer and both sides wait forever, which the judge reports as "Idleness limit exceeded" or a time-out.

### 13.2.4 Online assessments: function-style and full programs

LeetCode and most company assessments give a function to complete (as in §13.1). Some platforms (HackerRank-style "read from STDIN") want a full program that reads the input and prints the answer [Unclear which format a given company uses: read the first screen carefully]. The reading patterns:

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

---

## 13.3 Testing your solution

### 13.3.1 Asserts and edge cases

Write the samples as asserts first, then the edge cases the constraints allow: smallest input (n = 0 or 1), all elements equal, already sorted and reverse sorted, negative numbers and zeros, the maximum values (overflow is not a Python problem, but time is), duplicates.

### 13.3.2 Stress testing: a brute force against your solution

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

### 13.3.3 Generating maximum-size input to check the time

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

## 13.4 Error messages and judge verdicts

These are the exact messages on Python 3.14. When step 7 of the loop fails with one of them, the right-hand column is the first place to look.

| Message | Usual cause in a DSA solution |
|---|---|
| `IndexError: list index out of range` | an off-by-one bound, an empty input, or a neighbour index you did not bounds-check |
| `IndexError: pop from empty list` | popping or peeking a stack without `if stack` |
| `IndexError: pop from an empty deque` | the same for a queue |
| `IndexError: index out of range` | `heappop` on an empty heap |
| `KeyError: 'x'` | `d[k]` on a plain dict for a key never inserted: use `get`, `in`, or a `defaultdict` |
| `TypeError: cannot use 'list' as a dict key (unhashable type: 'list')` | a list as a key or set member, or an `@cache` argument: convert to a tuple |
| `TypeError: '<' not supported between instances of 'ListNode' and 'ListNode'` | heap entries tied on priority: add a counter (§7.2) |
| `TypeError: list indices must be integers or slices, not float` | `/` where you meant `//` |
| `TypeError: 'NoneType' object is not subscriptable` | `a = a.sort()` or a function that forgot to return |
| `AttributeError: 'NoneType' object has no attribute 'val'` | following `.next` or `.left` past the end: check the node before using it |
| `TypeError: 'int' object is not iterable` | `for x in n` instead of `range(n)`, or `sum(5)` |
| `TypeError: 'int' object is not callable` | you named a variable `max`, `min`, `sum`, `len` or `list` |
| `TypeError: can only concatenate str (not "int") to str` | `"a" + 1`: use `str(1)` or an f-string |
| `TypeError: 'str' object does not support item assignment` | editing a string: convert to a list |
| `UnboundLocalError: cannot access local variable 'x' where it is not associated with a value` | `x += 1` on an outer variable in a nested function: `nonlocal x` |
| `RecursionError: maximum recursion depth exceeded` | deep recursion: raise the limit, or iterate (§2.5); also an infinite recursion with no base case |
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
| Wrong Answer with no error | aliasing (§3), a missing `return`, set order used as output order, `round()`, floor versus truncating division, or a shared default argument |

**Contest-specific verdicts.** "Runtime error" with no message on a contest judge is most often a `RecursionError` or a crash from deep recursion (§2.5), an `IndexError`, or a `MemoryError` (§3.6). "Idleness limit exceeded" on an interactive problem means you forgot to flush (§13.2.3).

---

## 13.5 Reading C++ and Java solutions: the Python equivalents

Most editorials are written in C++. The structures are mapped in §11.31; these are the functions, constants and habits.

| C++ / Java | Python | Watch out for |
|---|---|---|
| `a / b` on ints | `a // b` only when both are non-negative; otherwise truncation (§1.6) | Python floors |
| `a % b` with negative `a` | `a % b` is never negative for `b > 0` | C++ can give a negative remainder |
| `INT_MAX`, `LLONG_MAX`, `1e18` | `float("inf")`, `math.inf`, or `10**18` / `1 << 62` as an int | `1e18` is a float in both languages |
| `long long`, overflow, `__int128` | plain `int` (unbounded) | mask when the problem relies on 32-bit wrap-around (§9.5) |
| `sort(v.begin(), v.end())`, `Arrays.sort` | `v.sort()` | |
| `sort(..., greater<>())` | `v.sort(reverse=True)` | |
| `sort` with a comparator lambda | `key=` (or `cmp_to_key`) | a C++ comparator returns a bool; Python's `cmp` returns negative/zero/positive (§4.10.5) |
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
| `ios::sync_with_stdio(false)`, `cin >>` | `sys.stdin.buffer.read().split()` (§13.2) | |
| `cout << x << '\n'` in a loop | collect strings, one `sys.stdout.write` | |
| `for (int i = n - 1; i >= 0; --i)` | `for i in range(n - 1, -1, -1)` | |
| `for (auto& [k, v] : mp)` | `for k, v in mp.items()` | |
| recursion 10^6 deep | explicit stack, trampoline, or thread (§2.5.3) | C++ has a big stack; Python does not |

---

## 13.6 Comparing the data structures

### 13.6.1 Two tables: operations, then properties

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

### 13.6.2 Which one to reach for

| You need | Use | Not | Why |
|---|---|---|---|
| a queue (first in, first out) | `deque`: `append`, `popleft` | `list.pop(0)` | O(1) versus O(n); measured in Part 12 |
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
| visited cells on a grid | 2D `bool` list (dense) or `set` of `(r, c)` (sparse) | | measured in Part 12 |
| a fixed-length window of the last k items | `deque(maxlen=k)` | slicing a list each step | |

### 13.6.3 Missing keys, side by side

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

## 13.7 Closed-book drill (the Python fluency check)

Close the course. In a blank file, write each item from memory, run it, then check the section in brackets. Note what you missed in your day note, and redo those items tomorrow before the warm-up: the spaced re-derivation queue revisits problems, not syntax.

**Language and memory**
1. A 3 × 4 grid of zeros that does not alias rows, and the two-line proof that it does not. (§3.5.1)
2. Record every state of a changing `path` list correctly. (§3.5.3)
3. The swap `a[i], a[a[i] - 1] = ...` that goes wrong, and the version that works. (§1.4.1)
4. `-7 // 2`, `-7 % 2`, `int(-7 / 2)`, `round(2.5)`; exact truncating division and ceiling division. (§1.6)
5. Why `float(2**53 + 1) == 2**53`, and what to use instead of `math.sqrt` for integers. (§1.7)
6. `MOD` correctly; modular power; modular inverse two ways. (§9.8)
7. How Python groups `not a == b`, `a & b == c`, `5 in [5] == True`, `1 << n - 1`. (§1.10, §9.3)
8. A nested function that updates an outer counter, two ways; explain `UnboundLocalError`. (§2.3)
9. Three ways to survive recursion 10^6 deep, and which of them work on PyPy. (§2.5.3)
10. Write the generator trampoline from memory. (§2.5.3)
11. Why a list cannot be a dict key; what happens when a key is mutated inside a set. (§3.3.2)
12. The integer-key XOR defence against anti-hash tests, and why it keeps keys below 2^61 - 1. (§3.3.4)
13. Roughly how many MB: 10^6 distinct ints in a list, a 1000 × 1000 grid of zeros, 10^6 tuples. (§3.6)

**Sequences and strings**
14. Why `append` is O(1) amortised and `pop(0)` O(n); how long 10^5 `pop(0)` calls took. (§4.1)
15. `a[4:-1:-1]` versus `a[4::-1]`, and the safe way to reverse `a[i..j]`. (§4.2.3)
16. Mark every k-th slot of a `bytearray` in one statement. (§4.9)
17. Sort words by frequency descending, then word ascending; sort descending by string and ascending by number with two stable passes; a `cmp_to_key` sort. (§4.10)
18. Encode pairs into one int to sort them, and decode; why it matters on PyPy. (§4.10.7)
19. `"a  b".split()` versus `"a  b".split(" ")`; `strip` versus `removeprefix`; why `"-5".isdigit()` is False. (§5.3)
20. Build a long string without `+=`, and why `+=` is fatal on PyPy. (§5.2)
21. Extract every integer from a messy line with one regex. (§5.8)
22. What `b"12"[0]` is, and how to turn `b"12 -3"` into `[12, -3]`. (§5.7)

**Containers**
23. Count characters four ways: `dict.get`, `defaultdict(int)`, `Counter`, `[0] * 26`. (§6, §5.4)
24. `c["z"]` on a `Counter` versus `d["z"]` on a `defaultdict(int)`: which inserts? (§13.6.3)
25. Delete zero counts so `len(counter)` is the number of distinct items. (§6.6)
26. A dict subclass with `__missing__`. (§6.1.6)
27. A queue loop shape and a level-by-level loop shape. (§6.4)
28. `OrderedDict`: move a key to the end, pop the oldest. (§6.7)
29. Parent and children indices in a heap list; why `heapify` is O(n). (§7.1)
30. A max-heap of `(count, word)`; heap entries holding `ListNode`s with safe ties. (§7.2)
31. `heappushpop` versus `heapreplace`. (§7.2.1)
32. `bisect_left`/`bisect_right` on `[1, 2, 2, 2, 5]` for 2 and 3; count in `[lo, hi]`; the largest value `<= x`; binary search over a `range` with `key=`. (§7.3)
33. `SortedList`: add, remove one copy, min, max, k-th, values in a range; the interface of the paste-in class. (§7.4, §7.5)

**Library, bits, iteration, classes**
34. `accumulate` with `initial=0`; `groupby` run lengths; `pairwise`; why `permutations("aab")` repeats. (§8.1)
35. A memoised function defined inside a method; why not on the method itself. (§8.2)
36. Reduced slope pairs versus `Fraction`. (§8.4)
37. Test, set, clear and toggle bit k; clear and isolate the lowest set bit; iterate the set bits; popcount two ways. (§9.2)
38. `-6 & 0xFF`; convert -5 to its 32-bit pattern and back. (§9.1.1, §9.5)
39. Shift a bitset by w and OR it in; mask it to a limit. (§9.7)
40. `iter(callable, sentinel)`; a generator with `send`. (§10.2.1, §10.3)
41. A frozen dataclass as a dict key; a class usable in a heap via `__lt__`; why defining only `__eq__` makes it unusable in a set. (§10.7, §10.8)

**Data structures (representations; the folds are for after their days)**
42. A doubly linked list with sentinels: the two dummy nodes and why they remove special cases. (§11.4.2)
43. Linked-list relinking with `nxt`/`prv` arrays. (§11.4.3)
44. Undirected, weighted and 1-based adjacency lists; in-degrees; the edge direction of `[a, b]` in Course Schedule. (§11.20)
45. CSR adjacency from an edge list. (§11.20.1)
46. Grid neighbours with the bounds check first; encoded cells; a padded border. (§11.21)
47. The three trie representations. (§11.17)
48. Union-find arrays; the order of targets in the compression line. (§11.18)
49. Array sizes for a Fenwick tree, a recursive and an iterative segment tree. (§11.19)
50. A DP table for two strings; the three memo forms and their measured costs. (§11.27)
51. Coordinate compression in two lines. (§11.29)

**Contest habits**
52. The contest file template: bulk read, `main()`, one write. (§13.2.1)
53. Line-oriented reading with a fast `readline`, and the newline trap. (§13.2.2)
54. What to do in an interactive problem after printing a query. (§13.2.3)
55. A stress test: brute force, solution, random small inputs, stop at the first difference. (§13.3.2)
56. Translate from C++: `lower_bound`, `priority_queue<int>`, `__builtin_popcount`, `-7 / 2`, `vector<vector<int>> g(n)`. (§13.5)

If more than ten of these needed the course, run the drill again tomorrow; the whole drill takes about an hour once the syntax is in your fingers.
