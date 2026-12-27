# Python fluency, Part 12: speed, measured

> **Before you read.** Rank these from cheapest to most expensive on CPython: a list index, a dict lookup, a function call, adding a tuple to a set, a heap push-and-pop. Then guess which of them PyPy speeds up the most.

## 12.1 The numbers

Every figure below was measured in this workspace on CPython 3.14.6 (what LeetCode runs) and PyPy 3.11 (the kind of interpreter Codeforces offers as PyPy 3-64), 10^6 repetitions each, best of three, on a two-core cloud machine. Treat them as ratios: a judge machine is faster or slower by a constant factor [Certain that absolute times differ; Likely that the ratios hold roughly].

| Operation (per item or per step) | CPython 3.14 | PyPy 3.11 |
|---|---|---|
| empty `for i in range(n)` step | 9.5 ns | 0.6 ns |
| `s += i` on a local variable | 29 ns | 1.2 ns |
| `s += i` on a global variable | 39 ns | 0.9 ns |
| `while i < n: i += 1` step | 20 ns | 0.5 ns |
| `a.append(i)` | 37 ns | 11 ns |
| list comprehension, per item | 32 ns | 2.1 ns |
| `[0] * n`, per item | 1.0 ns | 0.8 ns |
| `s += a[i]` (indexed loop) | 21 ns | 2.5 ns |
| `for x in a: s += x` | 13 ns | 2.1 ns |
| `sum(a)`, per item | 5.5 ns | 2.3 ns |
| 2D read `g[i][j]` | 26 ns | 3.1 ns |
| 2D read with the row hoisted, `row[j]` | 20 ns | 2.3 ns |
| flat read `g[base + j]` | 30 ns | 2.2 ns |
| dict insert then lookup (int keys), per key | 93 ns | 67 ns |
| `d[k] = d.get(k, 0) + 1` | 82 ns | 69 ns |
| set add then membership (int), per key | 88 ns | 40 ns |
| set add of a `(r, c)` tuple | 323 ns | 173 ns |
| set add of an encoded int `r * C + c` | 70 ns | 38 ns |
| write `True` into a 2D bool list | 16 ns | 3.1 ns |
| call a trivial function (`def` or `lambda`) | 28 ns | 0.6 ns |
| `min(s, i)` | 37 ns | 0.6 ns |
| `s if s < i else i` | 21 ns | 0.6 ns |
| `i ** 2` | 39 ns | 0.9 ns |
| `i * i` | 29 ns | 0.9 ns |
| `x = x * c % MOD` | 53 ns | 3.6 ns |
| build a 2-tuple | 23 ns | 0.6 ns |
| build a 2-element list | 35 ns | 0.6 ns |
| heap push plus pop, per item | 1,526 ns | 460 ns |
| deque append plus popleft, per item | 78 ns | 15 ns |
| `bisect_left` on a 10^6 list | 211 ns | 157 ns |
| one recursive call | 76 ns | 8.6 ns |
| memo with `@cache`, per store + lookup | 180 ns | 108 ns |
| memo with a dict | 121 ns | 71 ns |
| memo with a list | 77 ns | 3.5 ns |
| `s += "a"` building a 10^6-char string | 41 ns | **61,500 ns** |
| `"".join(parts)`, per piece | 25 ns | 24 ns |
| counting with `try/except KeyError` (every key new) | 178 ns | 59 ns |
| counting with `if k in d` | 78 ns | 58 ns |
| `list.pop(0)` emptying a 10^5 list | 122,500 ns (13 s total) | 121,600 ns |
| sort 10^6 ints, per item | 281 ns | 145 ns |
| sort 10^6 pairs (tuples), per item | 1,123 ns | 2,495 ns |
| sort pairs with `key=lambda p: p[1]` | 688 ns | 1,576 ns |
| sort pairs with `key=itemgetter(1)` | 619 ns | 1,433 ns |
| sort pairs encoded as ints | 568 ns | 145 ns |
| read one int per line with `input()` | 522 ns | 545 ns |
| read one int per line with `sys.stdin.readline` | 132 ns | 72 ns |
| read everything with `sys.stdin.read().split()` | 108 ns | 75 ns |
| `print(x)` per line | 201 ns | 28 ns |
| one `sys.stdout.write("\n".join(...))` | 80 ns | 26 ns |
| 1000 shift-or steps on a 10^5-bit int | 4.2 ms total | 7.0 ms total |
| `str()` of a 100,000-digit int | 457 ms | 23 ms |

The input and output rows were measured with in-memory files (`io.StringIO`); on real pipes the gap between `input()` and the bulk methods is usually larger [Likely].

## 12.2 Budgets

- **CPython**: about 3 × 10^7 of the simplest steps per second, and about 10^7 "typical" steps (an index, an addition, a comparison) per second. Hash-table operations cost about 10^7 per second; heap operations about 10^6. So for n = 10^5 an O(n log n) solution with a few operations per step takes well under a second; for n = 10^6 you need O(n) with light steps or work pushed into built-ins.
- **PyPy**: plain loops over integers and lists run at 10^8 to 10^9 steps per second, close to C. Dicts, sets, heaps and sorting of tuples speed up only 1.5 to 3 times, or not at all.

[Likely] LeetCode's time limits are set per problem from reference solutions and are generous to Python for the intended complexity; contest judges are not.

## 12.3 Rules for CPython (LeetCode, most assessments)

1. **Get the complexity right first.** No constant-factor trick rescues O(n²) at n = 10^5.
2. **Push loops into C.** `sum`, `min`, `max`, `sorted`, `"".join`, `str.count`, `Counter(iterable)`, `set(iterable)`, slicing and comprehensions all run their loops in C. A comprehension beats an `append` loop; `sum(a)` beats a manual loop four times over.
3. **Work on local variables inside a function** (29 against 39 ns per update). Contest files wrap everything in `def main():` (§13.2).
4. **Hoist repeated lookups out of inner loops**: `row = grid[i]`, `nbrs = adj[u]`.
5. **Prefer cheap containers**: list over dict for dense integer keys, encoded ints over tuples in sets and queues, a 2D bool list over a set of cells.
6. **Avoid tiny helper calls in hot loops** (28 ns each); `a if a < b else b` beats `min(a, b)`; `x * x` beats `x ** 2`.
7. **Memo with a list when states are small integers**; `@cache` costs more than twice as much per state.
8. **Read input in bulk and write output once** (§13.2).
9. **Use exceptions only for rare events** (§2.6).

## 12.4 Rules for PyPy (Codeforces and similar)

1. Plain loops are fast: write the straightforward loop instead of contorting code into built-ins.
2. **Never build strings with `+=`** (61.5 µs per step at 10^6: a minute). Collect pieces and `"".join`.
3. **Do not sort tuples in hot paths**: encode pairs into one integer (17 times faster) (§4.10.7).
4. **Keep integers below 2^63**: bigger values switch to slow big integers (§1.5.1).
5. **Prefer flat integer lists** to lists of small objects or tuples (§11.4.3, §11.20.1).
6. **Recursion is the weak spot**: the main thread crashes in the tens of thousands of levels; use a thread, the trampoline or an explicit stack (§2.5.3).
7. If a PyPy submission times out, try the same code on CPython once: dict-heavy or `sort`-heavy code can be faster there.

## 12.5 Measuring your own code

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

From a terminal, `python -m cProfile -s cumtime solution.py < input.txt` lists where the time goes, function by function, and `python -m timeit -s "setup" "statement"` times a one-liner. Time with input of the maximum size the constraints allow (§13.3.3 shows how to generate it).
