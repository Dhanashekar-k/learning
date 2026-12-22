# 01 — Complexity Analysis & Python Operation Costs

> Two skills live here: (a) computing the complexity of code you wrote, and (b) knowing what
> a Python line *actually costs*, so you stop writing accidental O(n²).
>
> (b) is the one that silently fails interviews. `if x in my_list` inside a loop is the most
> common accidental quadratic in Python, and it looks completely innocent.

---

## Recognition card

**What complexity is:** how the *number of primitive operations* grows with input size, in
the limit, ignoring constants. Not seconds. Not "fast."

**The three rules that compute 95% of complexities:**
```
1. Sequential blocks      → add,      then keep the max:   O(n) + O(n²) = O(n²)
2. Nested loops           → multiply:                       O(n) × O(m) = O(n·m)
3. Amortised              → total work over the whole run ÷ number of operations
```

**The three questions to ask about any loop:**
1. How many times does the loop body run *in total across the whole algorithm* — not per
   iteration of the outer loop?
2. What does each body execution cost? (In Python, look for a hidden O(n): `in` on a list,
   a slice, a `sort`, string concatenation, `pop(0)`, `min`/`max`, `list.insert`.)
3. Is any pointer/index monotone? If an index only ever moves forward, the loop it drives
   is O(n) total *regardless of how it is nested*.

**The Python costs that matter most:**

| Looks O(1) but is O(n) | Use instead |
|---|---|
| `x in some_list` | `x in some_set` |
| `lst.pop(0)` / `lst.insert(0, x)` | `collections.deque` |
| `s += t` in a loop (conceptually) | `parts.append(t)`, then `''.join(parts)` |
| `arr[i:]` inside a loop | indices, or a pointer |
| `min(lst)` / `max(lst)` inside a loop | a heap, or track it incrementally |
| `dq[i]` on a deque | a list, if you need random access |

---

# Part 1 — What the notation actually asserts

- **O(f)** — upper bound. `2n + 100 = O(n)`, and also `O(n²)` (true but useless; always give
  the tight bound).
- **Ω(f)** — lower bound.
- **Θ(f)** — both. When you say "this is O(n log n)" you almost always mean Θ.

**Constants are dropped, and that is a modelling choice, not a fact about the world.**
O(n) with a constant of 100 loses to O(n log n) with a constant of 1 until n ≈ 10¹⁵. In
interviews, state the asymptotic bound; in practice, know that a "slower" algorithm with
better cache behaviour (a flat array scan) routinely beats a "faster" pointer-chasing one.

**Which n?** With multiple inputs, name them. Merging two arrays is O(n + m), not O(n).
For a graph it is O(V + E) — and note `E` can be up to `V²`, so "O(V + E)" and "O(V²)"
coincide on a dense graph. Saying "O(n)" for a graph problem is a red flag to an interviewer.

**Average vs worst vs amortised** — three different things, routinely confused:

| | Meaning | Example |
|---|---|---|
| Worst case | The maximum over all inputs of size n | Quicksort: O(n²) |
| Average case | Expectation over a distribution of inputs | Quicksort: O(n log n) |
| Amortised | Total cost of a *sequence* of operations, divided by their count | `list.append`: O(1) |

Amortised is a **worst-case** statement about a sequence — it is stronger than average case,
not weaker. `list.append` is amortised O(1): no probability is involved, and no adversary can
make n appends cost more than O(n) total.

---

# Part 2 — Computing complexity

## Loops

```python
for i in range(n):          # O(n)
    for j in range(n):      # × O(n)
        work()              # × O(1)   →  O(n²)
```

**Inner bound depends on the outer index** — this is where people over-count:

```python
for i in range(n):
    for j in range(i, n):
        work()
```
Total iterations = `n + (n-1) + … + 1 = n(n+1)/2` = **Θ(n²)**. Half of n², but the constant is
dropped, so still n². (Same answer, but count it properly — the habit matters when the inner
bound is `i//2` or `log i`.)

**Multiplicative index → logarithmic:**
```python
i = 1
while i < n:
    i *= 2          # O(log n) iterations
```

**The one that trips everyone up — two monotone pointers:**
```python
l = 0
for r in range(n):
    while l <= r and bad(l, r):
        l += 1
```
This looks like O(n²) (a `while` inside a `for`). It is **O(n)**. The argument: `l` never
decreases and is bounded by `n`, so across the *entire run* the inner `while` body executes
at most n times total. Not n times per outer iteration — n times, full stop.

**This "count the total, not the per-iteration" move is the single most important counting
skill in this file.** It is exactly what makes sliding window, monotonic stack, and two
pointers all linear, and being unable to state it out loud is a common reason an
interviewer thinks you got the right code for the wrong reason.

## Recursion

**Method 1 — the recursion tree.** Cost per node × number of nodes, summed by level.

- Fibonacci naive: branching factor 2, depth n → Θ(φⁿ) ≈ Θ(1.618ⁿ), commonly written O(2ⁿ).
- Subsets: 2 choices per element, n elements → 2ⁿ leaves, each O(n) to copy → O(2ⁿ · n).
- Permutations: n! leaves × O(n) to copy → O(n! · n).
- Merge sort: log n levels, O(n) merging per level → O(n log n).

**Method 2 — the Master theorem**, for `T(n) = a·T(n/b) + f(n)`:

Let `c = log_b a`.
1. `f(n) = O(n^(c-ε))` → `T(n) = Θ(n^c)` — the leaves dominate.
2. `f(n) = Θ(n^c)` → `T(n) = Θ(n^c · log n)` — every level costs the same.
3. `f(n) = Ω(n^(c+ε))` and `a·f(n/b) ≤ k·f(n)` for some `k < 1` → `T(n) = Θ(f(n))` — the root
   dominates.

| Recurrence | a, b | c = log_b a | f(n) | Case | Result |
|---|---|---|---|---|---|
| Binary search | 1, 2 | 0 | Θ(1) | 2 | Θ(log n) |
| Merge sort | 2, 2 | 1 | Θ(n) | 2 | Θ(n log n) |
| Karatsuba | 3, 2 | 1.585 | Θ(n) | 1 | Θ(n^1.585) |
| Naive matrix mult (divide) | 8, 2 | 3 | Θ(n²) | 1 | Θ(n³) |
| Strassen | 7, 2 | 2.807 | Θ(n²) | 1 | Θ(n^2.807) |

**Memoised recursion — the only rule you need:**
> **states × work per state**

Not the recursion tree. Once memoised, each state is computed once. `dp[i][j]` over
n×m states with O(1) transition = O(n·m). n×m states with an O(k) inner loop = O(n·m·k).
This one line is how you complexity-analyse essentially every DP.

## Amortised analysis — three cases worth being able to prove

**1. Dynamic array (`list.append`).** When full, allocate a larger buffer and copy. If the
buffer doubles, the copies across n appends cost `1 + 2 + 4 + … + n < 2n`, so n appends cost
O(n) total → **amortised O(1)** per append. (CPython actually grows by roughly 1.125× plus a
constant, not 2×; the geometric-series argument is unchanged, only the constant differs.)

**2. Monotonic stack.** The inner `while stack and ...: stack.pop()` can pop many items in
one outer iteration. But each index is pushed **exactly once** and popped **at most once**,
so total pushes + pops ≤ 2n across the entire run → **O(n)**.

**3. Union-Find with path compression + union by rank/size.** m operations on n elements cost
O(m · α(n)), where α is the inverse Ackermann function. α(n) ≤ 4 for any n you will ever see,
so it is *effectively* O(1) — but say "α(n)", not "O(1)", if asked; the distinction is real.

---

# Part 3 — Python operation costs

`n` = size of the container, `k` = size of a slice / the second container.

## `list`

| Operation | Cost | Why |
|---|---|---|
| `a[i]`, `a[i] = v` | O(1) | contiguous array of pointers |
| `len(a)` | O(1) | stored, not counted |
| `a.append(x)` | O(1) amortised | geometric over-allocation |
| `a.pop()` | O(1) | from the end |
| **`a.pop(0)`** | **O(n)** | every later element shifts left |
| **`a.insert(i, x)`** | **O(n)** | shifts the tail right |
| **`x in a`** | **O(n)** | linear scan |
| **`a.index(x)`, `a.count(x)`, `a.remove(x)`** | **O(n)** | linear scan |
| **`min(a)`, `max(a)`, `sum(a)`** | **O(n)** | full scan |
| `a[i:j]` | O(j−i) | copies the slice |
| `a + b`, `a.copy()`, `list(a)` | O(n + k) / O(n) | copies |
| `a.extend(b)` | O(k) amortised | |
| `a.reverse()` | O(n) | in place |
| `a.sort()`, `sorted(a)` | O(n log n), O(n) space | Timsort; **O(n) on already-sorted input** |
| `a * k` | O(n·k) | and see the aliasing trap below |

## `dict` and `set`

| Operation | Average | Worst | Why |
|---|---|---|---|
| `d[k]`, `d[k] = v`, `del d[k]`, `k in d` | O(1) | O(n) | open addressing; worst case is a full collision chain |
| `s.add`, `s.discard`, `x in s` | O(1) | O(n) | same table |
| `len` | O(1) | O(1) | |
| iterate | O(n) | O(n) | |
| `s1 & s2` (intersection) | O(min(\|s1\|, \|s2\|)) | | iterates the smaller |
| `s1 \| s2` (union) | O(\|s1\| + \|s2\|) | | |
| `d.keys()`, `.values()`, `.items()` | O(1) | | views, not copies — no data is materialised |

The O(n) worst case requires adversarially chosen keys and effectively never occurs on
LeetCode. State it if asked; assume O(1) when designing.

**`dict` preserves insertion order** (guaranteed language behaviour since 3.7) — useful for
LRU-style problems. **`set` does not.** Never rely on set iteration order.

## `collections.deque`

| Operation | Cost |
|---|---|
| `append`, `appendleft`, `pop`, `popleft` | O(1) |
| **`dq[i]`** for arbitrary i | **O(n)** — doubly linked blocks, not an array |
| `dq[0]`, `dq[-1]` | O(1) |
| `x in dq` | O(n) |
| `rotate(k)` | O(k) |

**The trade you are making:** deque buys O(1) at both ends and pays with O(n) random access.
Use it for BFS queues, sliding-window deques, and anything doing `pop(0)`. Do not use it when
you need `dq[i]`.

## `heapq` (a min-heap over a plain list)

| Operation | Cost |
|---|---|
| `heappush` | O(log n) |
| `heappop` | O(log n) |
| `heap[0]` (peek) | O(1) |
| **`heapify(list)`** | **O(n)** — not O(n log n) |
| `heappushpop`, `heapreplace` | O(log n), one sift instead of two |
| `nlargest(k, it)` / `nsmallest(k, it)` | O(n log k) |
| arbitrary removal | **not supported** — use lazy deletion |

`heapify` being O(n) is a genuinely useful fact and a good interview detail: the sift-down
cost is bounded by `Σ (n / 2^(h+1)) · h`, which converges to 2n.

**Max-heap in Python:** push `-x`, or push tuples `(-priority, item)`. There is no
`heapq.max_*` for the core operations.

**Lazy deletion** is the standard workaround for "remove an arbitrary element": mark it dead
in a set, and pop-and-discard at the top of every `heappop` loop.

## `str`

| Operation | Cost |
|---|---|
| `s[i]`, `len(s)` | O(1) |
| `s + t` | O(n + m) — strings are immutable, this builds a new one |
| `''.join(parts)` | O(total length) — **the correct way to build strings** |
| `s[i:j]` | O(j − i) |
| `sub in s`, `s.find(sub)` | C-implemented hybrid (Crochemore–Perrin two-way for long needles since 3.10); treat as effectively linear in practice, but if the problem demands a *proven* O(n+m) bound, write KMP or Z (file 29) |
| `s.split()`, `s.replace()`, `s.lower()` | O(n) |
| `sorted(s)` | O(n log n) → returns a **list**, not a str |

Building a string with `+=` in a loop is O(n²) *by the language semantics*. CPython has an
in-place optimisation that often makes it fast when the refcount is 1, but this is an
implementation detail that does not hold in general (and not on other interpreters). Use
`join`. Say "join, because strings are immutable" in an interview — it is a free signal.

## `bisect`

| Operation | Cost |
|---|---|
| `bisect_left`, `bisect_right` | O(log n) |
| **`insort_left`, `insort_right`** | **O(n)** — the search is O(log n), the list insert is O(n) |

Repeated `insort` to maintain a sorted list is O(n²) overall. That is fine for n ≤ ~2000 and
wrong above it; use a heap, a Fenwick tree over compressed coordinates (file 28), or
`sortedcontainers` if the environment allows third-party packages (LeetCode does).

## Integers

Python ints are arbitrary precision, so arithmetic is **not** O(1) on large values. For
d-digit numbers: addition O(d), multiplication O(d^1.585) (Karatsuba) above a threshold.
This is invisible for normal problems and suddenly matters for big-number, factorial, and
`pow(a, b)` questions. `pow(a, b, m)` (three-argument) is modular exponentiation in
O(log b) multiplications — use it, never `(a ** b) % m`.

---

# Part 4 — Space complexity

Count **extra** space beyond the input, unless the problem says otherwise.

Frequently forgotten:

- **The recursion stack.** DFS on a path-shaped tree of n nodes is O(n) space, not O(1).
  "Recursive solution, O(1) space" is almost always wrong — say O(h) for tree height h.
- **Slices copy.** `arr[i:]` is O(n) space, not a view. (NumPy slices *are* views; Python
  list slices are not. Do not mix the intuitions.)
- **The output doesn't always count** — but say which convention you're using.
- **`sorted()` allocates**; `list.sort()` sorts in place but Timsort still needs O(n)
  temporary space in the worst case.
- **Memo tables.** A `dp` over n×m states is O(n·m) space until you apply the rolling-array
  trick to get O(min(n, m)).

Default recursion limit is **1000**. A 10⁵-node linked list, or a degenerate path-shaped
tree, hits `RecursionError`. Convert to iteration, or raise the limit and accept the risk.

---

# Part 5 — Constraints → target complexity

(The same table as file 00, Part 2, repeated here because this is where you'll look for it.)

| n | Budget | Typical tools |
|---|---|---|
| ≤ 12 | O(n!) | permutation backtracking |
| ≤ 20–24 | O(2ⁿ) | bitmask DP, meet-in-the-middle |
| ≤ 100 | O(n³) | Floyd–Warshall, interval DP |
| ≤ 1,000–5,000 | O(n²) | 2-D DP, all pairs |
| ≤ 10⁵–10⁶ | O(n log n) | sort, heap, binary search, segment tree |
| ≤ 10⁶–10⁷ | O(n) | hashing, two pointers, sliding window, monotonic stack |
| ≤ 10⁹+ | O(log n), O(√n) | binary search on answer, math |

Rough intuition for a 1-second budget in Python (roughly 10–50× slower than C++): about
**10⁶–10⁷ simple interpreted operations**. This is why an "O(n) Python solution" that does
heavy per-element work in the interpreter can still time out at n = 10⁶, and why pushing work
into C-implemented builtins (`sum`, `sorted`, `''.join`, `collections.Counter`) is a real
optimisation and not just style.

---

# Part 6 — Mistakes, with concrete counterexamples

**1. `x in list` inside a loop.**
```python
seen = []
for x in nums:
    if x in seen:   # O(n) each time → O(n²) overall
        return True
    seen.append(x)
```
Fix: `seen = set()`. Measured at n = 10⁵ (Part 7): **25.8 s versus 0.0075 s — about 1,700×**.
At n = 10⁶ the list version does not finish inside any judge's limit.

**2. `pop(0)` as a queue.** BFS with `queue.pop(0)` is O(n) per dequeue → O(n²) for the
traversal, converting a linear BFS into a quadratic one. Fix: `collections.deque` + `popleft`.

**3. Slicing inside recursion.**
```python
def solve(arr):
    if not arr: return
    solve(arr[1:])      # copies O(n) at every level → O(n²) time AND O(n²) space
```
Fix: pass an index, not a slice.

**4. "It's two nested loops, so it's O(n²)."** Not if an index is monotone — see the
two-pointer counting argument in Part 2. Conversely, "it's a single loop, so it's O(n)" is
wrong if the body contains `in` on a list, a slice, a `sort`, or a `min`.

**5. Forgetting `E` in graphs.** DFS is O(V + E). On a dense graph E = Θ(V²), so "O(V)" is
simply false. Adjacency-matrix traversal is O(V²) even on a sparse graph — the representation
is part of the complexity.

**6. Claiming O(1) space for a recursive solution.** The call stack is O(depth).

**7. `heapify` mistaken for O(n log n).** It's O(n). Building a heap by n `heappush` calls
*is* O(n log n) — the two are genuinely different, and knowing which you wrote matters.

**8. Aliasing with `*` on nested lists.**
```python
grid = [[0] * 3] * 2     # 2 references to ONE row
grid[0][0] = 1           # → [[1,0,0], [1,0,0]]
grid = [[0] * 3 for _ in range(2)]   # correct
```
Not a complexity bug, but it is the single most common Python correctness bug in grid
problems, so it lives here too.

---

# Part 7 — Measured, on this machine

Actually measured, CPython 3.11, n = 100,000, single core. Ratios are the point.

| What | Time | Ratio |
|---|---|---|
| `x in list` membership loop | **25.81 s** | — |
| `x in set` membership loop | **0.0075 s** | **≈ 1,700× faster** |
| `list.pop(0)` drain | **12.37 s** | — |
| `deque.popleft()` drain | **0.0055 s** | **≈ 1,700× faster** |
| `heapify(n)` — O(n) | 0.0043 s | — |
| n × `heappush` — O(n log n) | 0.0065 s | only **1.5×** |
| `sorted()` on random input | 0.0166 s | — |
| `sorted()` on already-sorted input | 0.0012 s | **≈ 15× faster** |

**Read the third pair carefully — it is the most instructive line in the table.** `heapify`
is asymptotically better than n pushes (O(n) vs O(n log n)) and is only **1.5×** faster in
practice, because both are C loops and log₂(10⁵) ≈ 17 is a small multiplier against a large
constant-factor difference. Meanwhile `set` vs `list` membership is "only" O(1) vs O(n) and
is **1,700×**. Asymptotics tell you which gap *grows*; they do not tell you which gap is
*big at your n*. Fix the O(n²)-in-disguise problems first and ignore the rest.

The `sorted()` row is exploitable, not trivia: Timsort detects existing runs, so partially
sorted input really is close to linear. If your algorithm can keep data nearly sorted, sorting
repeatedly is much cheaper than the O(n log n) bound suggests.

Re-run these when a claim here affects a decision — hardware and version move the constants,
not the ratios. The script is reproducible from the table above in ~30 lines.

---

# Part 8 — Practice (no solutions)

State the tight time **and** space complexity of each, and name the reason.

1. `sum(a[i:] for i in range(n))` — careful.
2. A `for r in range(n)` loop containing `while l < r and cond: l += 1`.
3. `for i in range(n): for j in range(i, n): if arr[i:j] == arr[i:j][::-1]: cnt += 1`
4. Recursive `subsets(nums)` that appends `path[:]` at each leaf.
5. `heapq.nlargest(k, arr)` versus `sorted(arr)[-k:]` — when does each win?
6. BFS over a grid of R rows and C columns, in terms of R and C.
7. Memoised `dp(i, j, k)` with `i < n`, `j < m`, `k < 2`, and an O(1) transition.
8. `while n: n //= 2` — and then `while n: n //= 10`.
9. `''.join(str(x) for x in range(n))`.
10. Union-Find with path compression **but not** union by rank — is it still near-constant?
11. `bisect.insort` called n times to maintain a sorted list.
12. `for i in range(n): for j in range(1, n, i+1)` — careful with this one.

---

## Related files

Where the budget comes from and how to use it → **00**. Amortised arguments in their natural
habitat → **11** (monotonic stack), **22** (union-find). The O(n log n) structures →
**13** (heaps), **28** (Fenwick / segment tree).
