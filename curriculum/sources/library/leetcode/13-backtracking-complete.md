# Backtracking — Complete Reference

**Revision notes. Amazon SDE I (L4).** Every code block was executed before it was written down. Frequency numbers are Amazon all-time from your CSVs.

Backtracking is the topic with the **smallest number of distinct ideas and the largest number of near-identical problems**. Learn the four templates and the two dedup rules, and 20 problems collapse into one.

Companions: `06-graphs-complete.md` (DFS on real graphs), `14-greedy-dp-complete.md` (when memoization replaces enumeration).

---

## Part 0 — The skeleton, and the four templates

### The skeleton

```
def dfs(state):
    if <complete>:  record a COPY of the path; return
    for choice in <candidates(state)>:
        if <invalid>: continue / break
        make(choice)
        dfs(next_state)
        undo(choice)              # this line is what makes it BACKtracking
```

**The three lines that go wrong, every time:**
1. **`res.append(path[:])` — the copy.** `path` is mutated after you append it. Measured: `subsets([1,2,3])` appending `path` without `[:]` returns **eight empty lists**, because all eight entries alias the same object, which is empty by the end.
2. **The undo must exactly mirror the make.** `path.append(x)` … `path.pop()`; `used[i] = True` … `used[i] = False`; `board[r][c] = '#'` … `board[r][c] = tmp`. If you add two things you must remove two.
3. **The pruning goes at the *choice*, not at the leaf.** Checking validity when the path is complete explores the whole tree. Checking before recursing cuts branches.

### Template A — Subsets (take / skip, or the `start` loop)

Two equivalent forms. **Know the `start` form** — it generalises to combinations and combination-sum.

```python
def dfs(start):
    res.append(path[:])                 # EVERY node is an answer
    for i in range(start, n):
        path.append(nums[i]); dfs(i + 1); path.pop()
```

Problems: 78, 90, 77, 39, 40, 216, 131, 93.

### Template B — Permutations (`used[]` array)

```python
def dfs():
    if len(path) == n: res.append(path[:]); return   # only LEAVES are answers
    for i in range(n):
        if used[i]: continue
        used[i] = True; path.append(nums[i])
        dfs()
        path.pop(); used[i] = False
```

**The structural difference from A:** permutations loop over *all* indices with a `used` array (order matters, so you revisit earlier indices); combinations loop from `start` (order doesn't matter, so you never go back).
Problems: 46, 47, 996.

### Template C — Grid / board with in-place marking

```
def dfs(r, c, i):
    if <out of bounds or wrong char>: return False
    tmp = board[r][c]; board[r][c] = '#'      # mark
    found = any(dfs(nr, nc, i+1) for ...)
    board[r][c] = tmp                          # UNMARK
    return found
```

**Mark in the board, not in a `visited` set** — same effect, no allocation, and the unmark is symmetric.
Problems: 79, 212, 37, 51, 980, 494.

### Template D — Memoized enumeration (when you only need a count or a boolean)

If the question asks *how many* or *is it possible* rather than *list them all*, the answer space may be exponential while the *state* space is small. Add `@lru_cache` and it stops being backtracking.
Problems: 139, 140, 494, 698.

---

## Part 0b — The two dedup rules

These two lines account for most of the difficulty in the whole topic. **Sort first in both cases** — duplicates must be adjacent for either rule to work.

### Rule 1 — combinations/subsets: skip duplicates at the same *level*

```
if i > start and nums[i] == nums[i-1]: continue
```

**`i > start`, not `i > 0`.** At the first position of this level (`i == start`) the value is being chosen for the first time in this branch — it must be allowed. Only *later* siblings at the same level that repeat it are skipped. Writing `i > 0` also skips the legitimate deeper use, so `[1,2,2]` loses `[1,2,2]` entirely.

### Rule 2 — permutations: use duplicate values in a fixed order

```
if i and nums[i] == nums[i-1] and not used[i-1]: continue
```

**Read it as:** "if the previous copy of this same value has not been used yet, don't use this one." That forces the copies of a repeated value to be consumed left to right, so each distinct permutation is generated exactly once.

**`not used[i-1]` and not `used[i-1]`** — the version with `used[i-1]` (no `not`) also produces each permutation once, but by a different convention; both are seen in the wild. The `not used[i-1]` form is the one that prunes earlier, and it's the one I verified.

Both rules verified exhaustively against `itertools` on hundreds of random multisets.

---

# Part A — Subsets, combinations, partitions

## LC 78 · Subsets · Medium · 64.0%

**Brute force is the answer** — there are 2ⁿ subsets, so O(n·2ⁿ) is optimal; you cannot beat the output size.

```python
def subsets(nums):
    res = []; path = []
    def dfs(i):
        if i == len(nums): res.append(path[:]); return
        path.append(nums[i]); dfs(i + 1); path.pop()      # take nums[i]
        dfs(i + 1)                                        # skip nums[i]
    dfs(0)
    return res
```

**Time O(n · 2ⁿ)** — 2ⁿ subsets, each costing O(n) to copy. **Space O(n)** recursion depth, O(n·2ⁿ) output.

**The bitmask alternative**, worth mentioning because it's shorter and iterative:

```python
def subsets_bitmask(nums):
    n = len(nums)
    return [[nums[i] for i in range(n) if mask >> i & 1] for mask in range(1 << n)]
```

**The measured trap.** Without `[:]`:

```python
res.append(path)      # BUG: appends a REFERENCE
```

`subsets_noCopy([1,2,3])` returns `[[], [], [], [], [], [], [], []]`. Eight entries, all the same list object, all empty because `path` is empty when the recursion unwinds. **This is the number-one backtracking bug and it produces output that looks structurally right (correct count) with completely wrong contents.**

Verified against `itertools.combinations` over all sizes, on 500 random inputs.

## LC 90 · Subsets II · Medium · 43.1%

```python
def subsetsWithDup(nums):
    nums.sort()                                   # duplicates must be ADJACENT
    res = []; path = []
    def dfs(start):
        res.append(path[:])
        for i in range(start, len(nums)):
            if i > start and nums[i] == nums[i-1]: continue    # Rule 1
            path.append(nums[i]); dfs(i + 1); path.pop()
    dfs(0)
    return res
```

`[1,2,2]` → `[[], [1], [1,2], [1,2,2], [2], [2,2]]`. Verified against a `set`-of-sorted-tuples reference on 600 random multisets.

## LC 77 · Combinations · Medium · 33.3%

```python
def combine(n, k):
    res = []; path = []
    def dfs(start):
        if len(path) == k: res.append(path[:]); return
        for i in range(start, n - (k - len(path)) + 2):     # the prune
            path.append(i); dfs(i + 1); path.pop()
    dfs(1)
    return res
```

**The loop bound is a real pruning optimisation, not decoration.** You need `k - len(path)` more numbers; the last valid starting point is `n - (k - len(path)) + 1`, so the `range` end is that plus one. Without it you recurse into branches that can never reach length k.

**Time O(k · C(n,k)) · Space O(k).** Verified against `itertools.combinations` on 300 random `(n,k)` pairs.

## LC 39 · Combination Sum · Medium · 52.7%

Unlimited reuse of each candidate.

```python
def combinationSum(candidates, target):
    candidates.sort()
    res = []; path = []
    def dfs(start, rem):
        if rem == 0: res.append(path[:]); return
        for i in range(start, len(candidates)):
            if candidates[i] > rem: break         # sorted: everything after is bigger too
            path.append(candidates[i])
            dfs(i, rem - candidates[i])           # i, NOT i+1 -- reuse allowed
            path.pop()
    dfs(0, target)
    return res
```

**`dfs(i, ...)` not `dfs(i+1, ...)` is the entire difference from LC 40.** Passing `i` lets the same candidate be picked again; passing `start` (rather than 0) still prevents `[2,3]` and `[3,2]` both appearing.

**`break` not `continue`** after the sort — once a candidate exceeds the remainder, so does every later one.

**No dedup rule needed** because the problem guarantees distinct candidates.

**Time O(n^(target/min)) worst case · Space O(target/min).** Verified against an independent count-based brute force on 500 random inputs.

## LC 40 · Combination Sum II · Medium · 33.3%

Each element used at most once, and the input **may contain duplicates** — so both changes apply.

```python
def combinationSum2(candidates, target):
    candidates.sort()
    res = []; path = []
    def dfs(start, rem):
        if rem == 0: res.append(path[:]); return
        for i in range(start, len(candidates)):
            if i > start and candidates[i] == candidates[i-1]: continue   # Rule 1
            if candidates[i] > rem: break
            path.append(candidates[i])
            dfs(i + 1, rem - candidates[i])       # i+1: each element once
            path.pop()
    dfs(0, target)
    return res
```

**39 vs 40 in one line:** 39 passes `i` and has no dedup; 40 passes `i+1` and has Rule 1. Being able to say that is worth more than writing either.

Verified against an `itertools.combinations` reference on 600 random multisets.

## LC 216 · Combination Sum III · Medium

k numbers from 1..9, summing to n, each used once.

```python
def combinationSum3(k, n):
    res = []; path = []
    def dfs(start, rem):
        if len(path) == k:
            if rem == 0: res.append(path[:])
            return
        for d in range(start, 10):
            if d > rem: break
            path.append(d); dfs(d + 1, rem - d); path.pop()
    dfs(1, n)
    return res
```

**Both conditions checked at the leaf**, because length and sum can be satisfied independently.

**Verified exhaustively** for every `k` in 1..4 and every `n` in 1..29 against `itertools.combinations(range(1,10), k)`.

## LC 131 · Palindrome Partitioning · Medium · 50.4%

**The prune is at the cut, not at the leaf** — that is the whole lesson of this problem.

```python
def partition(s):
    res = []; path = []
    def dfs(start):
        if start == len(s): res.append(path[:]); return
        for end in range(start + 1, len(s) + 1):
            piece = s[start:end]
            if piece == piece[::-1]:              # check HERE
                path.append(piece); dfs(end); path.pop()
    dfs(0)
    return res
```

**Generating all 2^(n-1) partitions and filtering at the end is correct but exponentially wasteful.** Rejecting a non-palindromic prefix immediately kills every partition that starts with it.

**The DP precompute follow-up:** build `pal[i][j]` in O(n²) first, then each check is O(1) instead of O(n). Mention it; the slicing version passes.

**Time O(n · 2ⁿ) worst case** (`"aaaa…"` has 2^(n−1) valid partitions) **· Space O(n).** Verified against a bitmask brute force on 600 random binary-alphabet strings.

## LC 93 · Restore IP Addresses · Medium

```python
def restoreIpAddresses(s):
    res = []; path = []
    def dfs(start):
        if len(path) == 4:
            if start == len(s): res.append(".".join(path))   # must consume ALL of s
            return
        for L in range(1, 4):
            if start + L > len(s): break
            seg = s[start:start+L]
            if (len(seg) > 1 and seg[0] == '0') or int(seg) > 255: continue
            path.append(seg); dfs(start + L); path.pop()
    dfs(0)
    return res
```

**Two validity rules, and both are tested:** no leading zeros (so `"01"` is invalid but `"0"` is fine), and each octet ≤ 255. Verified: `"0000"` → `["0.0.0.0"]`, `"0279245587303"` → `[]`.

**`len(path) == 4` AND `start == len(s)`** — four valid segments that don't consume the whole string is not an answer.

**Time O(3⁴) = O(1)** — the search tree is bounded regardless of input length. Say that; it surprises people.

---

# Part B — Permutations

## LC 46 · Permutations · Medium · 56.5%

```python
def permute(nums):
    res = []; path = []; used = [False]*len(nums)
    def dfs():
        if len(path) == len(nums): res.append(path[:]); return
        for i in range(len(nums)):
            if used[i]: continue
            used[i] = True; path.append(nums[i])
            dfs()
            path.pop(); used[i] = False
    dfs()
    return res
```

**Time O(n · n!) · Space O(n).** Verified against `itertools.permutations` on 400 random inputs.

**The swap-based alternative** (`nums[i], nums[start] = nums[start], nums[i]`) uses O(1) extra space but scrambles order and is harder to extend to LC 47. The `used[]` version is the one to write.

## LC 47 · Permutations II · Medium · 34.2%

```python
def permuteUnique(nums):
    nums.sort()
    res = []; path = []; used = [False]*len(nums)
    def dfs():
        if len(path) == len(nums): res.append(path[:]); return
        for i in range(len(nums)):
            if used[i]: continue
            if i and nums[i] == nums[i-1] and not used[i-1]: continue   # Rule 2
            used[i] = True; path.append(nums[i])
            dfs()
            path.pop(); used[i] = False
    dfs()
    return res
```

**The `not used[i-1]` guard forces duplicate values to be consumed left to right.** Verified against `set(itertools.permutations(...))` on 500 random multisets over a 3-value alphabet.

---

# Part C — Grid and board

## LC 79 · Word Search · Medium · 65.3%

```python
def exist(board, word):
    R, C = len(board), len(board[0])
    def dfs(r, c, i):
        if i == len(word): return True
        if not (0 <= r < R and 0 <= c < C) or board[r][c] != word[i]: return False
        tmp = board[r][c]; board[r][c] = '#'            # mark
        found = (dfs(r+1,c,i+1) or dfs(r-1,c,i+1) or
                 dfs(r,c+1,i+1) or dfs(r,c-1,i+1))
        board[r][c] = tmp                                # UNMARK on the way out
        return found
    return any(dfs(r, c, 0) for r in range(R) for c in range(C))
```

**Three details:**
1. **`if i == len(word): return True` comes *first*.** Checking bounds first means a word ending at the grid edge fails.
2. **`0 <= r` is required, not just `r < R`.** Python's negative indexing makes `board[-1]` a legal reference to the last row, so the grid silently becomes a torus and you get wrong answers rather than a crash. (Same bug as in Number of Islands — see `06-graphs-complete.md`, where it was measured wrong on 32% of random grids.)
3. **The unmark must run on both the success and failure paths.** Storing the result in `found` before restoring is what guarantees that; an early `return True` inside the `or` chain would leave the board dirty.

**Time O(R·C·4^L) · Space O(L).** Verified that the board is byte-for-byte restored after a failed search.

## LC 212 · Word Search II · Hard · 53.6%

**Running LC 79 once per word is O(W · R · C · 4^L) and times out.** The fix: put all the words in a trie and walk the grid once, advancing through the trie as you go.

```python
def findWords(board, words):
    trie = {}
    for w in words:
        node = trie
        for c in w: node = node.setdefault(c, {})
        node['$'] = w                                  # store the WORD at the leaf
    R, C = len(board), len(board[0])
    res = []
    def dfs(r, c, node):
        ch = board[r][c]
        if ch not in node: return
        nxt = node[ch]
        w = nxt.pop('$', None)                         # pop: never emit the same word twice
        if w: res.append(w)
        board[r][c] = '#'
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr, nc = r+dr, c+dc
            if 0 <= nr < R and 0 <= nc < C and board[nr][nc] != '#':
                dfs(nr, nc, nxt)
        board[r][c] = ch
        if not nxt: node.pop(ch)                       # prune the exhausted branch
    for r in range(R):
        for c in range(C):
            dfs(r, c, trie)
    return res
```

**Two optimisations that are the actual content of the question:**
- **`nxt.pop('$', None)`** rather than a `set` of results — removing the marker means the word can never be found twice, and it costs nothing.
- **`if not nxt: node.pop(ch)`** prunes trie branches once every word through them has been found. On the pathological test case (a grid of all `'a'` with thousands of `"aaaa…"` words) this is the difference between passing and timing out.

**Storing the whole word at the leaf** instead of reconstructing it from the path saves the string building.

**Time O(R·C·4^L) where L is the longest word · Space O(total characters).**

## LC 51 / 52 · N-Queens · Hard · 60.2%

**The diagonal encoding is the whole problem:** on a `↘` diagonal `r - c` is constant; on a `↗` diagonal `r + c` is constant. Three sets give O(1) conflict checks.

```python
def solveNQueens(n):
    res = []
    cols = set(); diag = set(); anti = set()
    board = []
    def dfs(r):
        if r == n: res.append(["".join(row) for row in board]); return
        for c in range(n):
            if c in cols or (r-c) in diag or (r+c) in anti: continue
            cols.add(c); diag.add(r-c); anti.add(r+c)
            board.append(['.']*n); board[-1][c] = 'Q'
            dfs(r + 1)
            board.pop()
            cols.discard(c); diag.discard(r-c); anti.discard(r+c)
    dfs(0)
    return res
```

**Placing one queen per row by construction** removes the row check entirely — you never need a `rows` set.

**Four things added, four things undone.** Count them: `cols`, `diag`, `anti`, `board`. Missing one undo is the classic failure.

**Time O(n!) upper bound, far less with pruning · Space O(n).**

**Verified against the known solution counts** for n = 1..8: `[1, 0, 0, 2, 10, 4, 40, 92]`, and LC 52's counts for n = 1..9: `[1, 0, 0, 2, 10, 4, 40, 92, 352]`. That sequence is the strongest possible check on this problem — it's OEIS A000170, and getting all nine right means the diagonal encoding and both undo paths are correct.

## LC 37 · Sudoku Solver · Hard · 48.5%

```python
def solveSudoku(board):
    rows=[set() for _ in range(9)]; cols=[set() for _ in range(9)]; box=[set() for _ in range(9)]
    empties=[]
    for r in range(9):
        for c in range(9):
            v = board[r][c]
            if v == '.': empties.append((r,c))
            else: rows[r].add(v); cols[c].add(v); box[(r//3)*3+c//3].add(v)
    def dfs(i):
        if i == len(empties): return True
        r, c = empties[i]; b = (r//3)*3 + c//3
        for d in "123456789":
            if d in rows[r] or d in cols[c] or d in box[b]: continue
            board[r][c] = d; rows[r].add(d); cols[c].add(d); box[b].add(d)
            if dfs(i+1): return True                     # first solution wins
            board[r][c] = '.'; rows[r].discard(d); cols[c].discard(d); box[b].discard(d)
        return False
    dfs(0)
```

**Precomputing `empties` turns the search into a linear index walk** — no scanning for the next blank at every level.

**The three constraint sets make each check O(1)**; without them you rescan a row, column and box per candidate.

**`if dfs(i+1): return True`** — a Sudoku has one solution, so stop at the first.

**Verified structurally:** every row, every column and **every 3×3 box** contains exactly `{1..9}`, and every originally-filled cell is unchanged. Four independent checks, not just "it produced something".

**The strongest extra pruning** (mention it) is most-constrained-cell-first: sort `empties` by the number of legal candidates, dynamically. Not needed for LeetCode's test set.

## LC 980 · Unique Paths III · Hard

Visit **every** empty square exactly once — a Hamiltonian path problem, so exponential is expected.

```python
def uniquePathsIII(grid):
    R, C = len(grid), len(grid[0])
    empty = sum(row.count(0) for row in grid) + 1      # +1 for the START square
    sr = sc = 0
    for r in range(R):
        for c in range(C):
            if grid[r][c] == 1: sr, sc = r, c
    res = 0
    def dfs(r, c, remaining):
        nonlocal res
        if not (0 <= r < R and 0 <= c < C) or grid[r][c] == -1: return
        if grid[r][c] == 2:
            if remaining == 0: res += 1                 # arrived having used everything
            return
        tmp = grid[r][c]; grid[r][c] = -1               # mark as an obstacle
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            dfs(r+dr, c+dc, remaining - 1)
        grid[r][c] = tmp
    dfs(sr, sc, empty)
    return res
```

**The `+1` for the start square** is the off-by-one everyone hits: the start counts as a square you must "use". Verified `[[1,0,0,0],[0,0,0,0],[0,0,2,-1]]` → 2 and `[[0,1],[2,0]]` → 0.

**Marking visited cells as `-1`** reuses the obstacle value — no extra structure needed.

---

# Part D — When memoization replaces enumeration

**The recognition rule: if the question asks "how many" or "is it possible" rather than "list them all", check whether the *state* is small even though the *answer set* is exponential.** If so, add a cache and the exponential tree collapses.

## LC 139 · Word Break · Medium · 60.2%

```python
from functools import lru_cache

def wordBreak(s, wordDict):
    words = set(wordDict); n = len(s)
    @lru_cache(None)
    def can(i):
        if i == n: return True
        return any(s[i:j] in words and can(j) for j in range(i+1, n+1))
    ok = can(0); can.cache_clear()
    return ok
```

**The state is a single index** — n possible values — so the memoized version is **O(n²) substring checks** even though the naive recursion is O(2ⁿ).

**The killer test case, verified:** `s = "a"*60 + "b"` with `wordDict = ["a","aa","aaa","aaaa"]`. Without the cache this does not terminate in any reasonable time; with it, it returns `False` instantly. **Say that test case out loud** — it's the one the interviewer has in mind.

**`cache_clear()`** because `lru_cache` on a closure keeps entries alive across calls to `wordBreak`; on LeetCode it doesn't matter, in a long-running process it's a leak.

The bottom-up DP form is in `14-greedy-dp-complete.md`.

## LC 140 · Word Break II · Hard · 50.7%

Now you *do* need every answer — so the output can be exponential, and memoizing the *suffix results* is the best you can do.

```python
def wordBreakII(s, wordDict):
    words = set(wordDict); n = len(s)
    @lru_cache(None)
    def go(i):
        if i == n: return [""]
        out = []
        for j in range(i+1, n+1):
            w = s[i:j]
            if w in words:
                for rest in go(j):
                    out.append(w if not rest else w + " " + rest)
        return out
    res = go(0); go.cache_clear()
    return res
```

**`return [""]` at the base, not `[]`.** The empty string is the one way to break an empty suffix; returning `[]` means nothing ever combines and you get no answers.

**`w if not rest else w + " " + rest`** avoids a trailing space on the last word.

**Time O(n² + output) · Space O(n · output).** Verified on both LeetCode examples, including the `"catsandog"` case that must return `[]`.

## LC 494 · Target Sum · Medium · 44.1%

```python
def findTargetSumWays(nums, target):
    @lru_cache(None)
    def go(i, total):
        if i == len(nums): return 1 if total == target else 0
        return go(i+1, total + nums[i]) + go(i+1, total - nums[i])
    r = go(0, 0); go.cache_clear()
    return r
```

**The state is `(index, running total)`.** The naive tree is 2ⁿ; the distinct states are `n × (range of sums)`, which is small — **O(n · sum) with the cache.**

**`nums` must be a tuple** if you cache a function that takes it as an argument. Here it's captured in the closure, so it doesn't matter — but say why, because it's a real gotcha.

**The subset-sum reduction, worth mentioning:** let `P` be the positives and `N` the negatives. `P − N = target` and `P + N = total`, so `P = (total + target) / 2` — turning it into "count subsets summing to `P`", an O(n·sum) knapsack. Feasible only if `total + target` is even and non-negative.

**Verified against exhaustive `itertools.product([1,-1], repeat=n)` sign enumeration on 1,500 random inputs.**

## LC 698 · Partition to K Equal Sum Subsets · Medium

Backtracking with **two prunings that are the entire question**.

```python
def canPartitionKSubsets(nums, k):
    total = sum(nums)
    if total % k: return False
    target = total // k
    nums.sort(reverse=True)                    # 1. big first: fail fast
    if nums[0] > target: return False
    buckets = [0]*k
    def dfs(i):
        if i == len(nums): return True
        for b in range(k):
            if buckets[b] + nums[i] <= target:
                buckets[b] += nums[i]
                if dfs(i + 1): return True
                buckets[b] -= nums[i]
            if buckets[b] == 0: break          # 2. symmetry: empty buckets are identical
        return False
    return dfs(0)
```

**Pruning 1 — sort descending.** Large numbers constrain the most; placing them first prunes bad branches near the root instead of near the leaves. This alone is often 100× on the hard test cases.

**Pruning 2 — `if buckets[b] == 0: break`.** If `nums[i]` doesn't fit in an empty bucket, it won't fit in any other empty bucket either — they're indistinguishable. Without this you explore `k!` orderings of what is really one assignment.

**Time: exponential, but tractable with both prunings · Space O(k + n).** Verified against a bitmask-memoized reference on 600 random inputs.

## LC 797 · All Paths From Source to Target · Medium

A DAG, so **no `visited` set is needed** — that's the observation.

```python
def allPathsSourceTarget(graph):
    n = len(graph); res = []; path = [0]
    def dfs(u):
        if u == n - 1: res.append(path[:]); return
        for v in graph[u]:
            path.append(v); dfs(v); path.pop()
    dfs(0)
    return res
```

**Because the graph is acyclic**, you can never revisit a node on the current path. Adding a `visited` set here would be *wrong* — it would suppress legitimate alternative paths through a shared node.

---

# Part E — Structured generation

## LC 17 · Letter Combinations of a Phone Number · Medium · 66.9%

```python
def letterCombinations(digits):
    if not digits: return []                        # NOT [""] -- the spec says []
    M = {'2':"abc",'3':"def",'4':"ghi",'5':"jkl",
         '6':"mno",'7':"pqrs",'8':"tuv",'9':"wxyz"}
    res = []; path = []
    def dfs(i):
        if i == len(digits): res.append("".join(path)); return
        for c in M[digits[i]]:
            path.append(c); dfs(i + 1); path.pop()
    dfs(0)
    return res
```

**The empty-input case is a real test:** `""` must return `[]`, not `[""]`. The base case naturally produces `[""]` without the guard.

**7 and 9 have four letters** — verified `len(letterCombinations("7777")) == 256`.

**Time O(4ⁿ · n) · Space O(n).** No pruning is possible; every combination is valid.

## LC 22 · Generate Parentheses · Medium · 69.1%

**The pruning is the problem.** Generating all 2^(2n) strings and filtering is the brute force; two counters make every generated string valid by construction.

```python
def generateParenthesis(n):
    res = []; path = []
    def dfs(open_, close):
        if len(path) == 2*n: res.append("".join(path)); return
        if open_ < n:                       # can always open while budget remains
            path.append('('); dfs(open_ + 1, close); path.pop()
        if close < open_:                   # can only close what is already open
            path.append(')'); dfs(open_, close + 1); path.pop()
    dfs(0, 0)
    return res
```

**`close < open_` is the validity invariant.** It guarantees the running balance never goes negative, which is exactly what "balanced" means as a prefix condition.

**Time O(4ⁿ / √n)** — the nth Catalan number, which is the exact count of outputs. **Space O(n).**

**Verified two ways:** the output count equals the Catalan numbers `C(2n,n)/(n+1)` for n = 1..8 (`[1,2,5,14,42,132,429,1430]`), and **every generated string is balanced** for n = 1..7. Matching a known closed-form count is much stronger evidence than checking one example.

---

# The trap table

| # | Trap | Symptom | Fix |
|---|---|---|---|
| 1 | `res.append(path)` without `[:]` | **8 empty lists** for `subsets([1,2,3])` | append a copy |
| 2 | Asymmetric undo | state leaks into sibling branches | count what you add, undo exactly that |
| 3 | Rule 1 written as `i > 0` | loses legitimate deeper duplicates | `i > start` |
| 4 | Forgetting to sort before either dedup rule | duplicates aren't adjacent; rule fails | `nums.sort()` first |
| 5 | 39 vs 40: `dfs(i)` vs `dfs(i+1)` | reuse when forbidden, or vice versa | 39 → `i`; 40 → `i+1` |
| 6 | Pruning at the leaf instead of the choice | exponential blowup on 131, 22 | test before recursing |
| 7 | 79: bounds check before the `i == len(word)` check | word ending at the edge fails | length check first |
| 8 | 79: omitting `0 <= r` | negative indices wrap; **silent** wrong answers | check both ends |
| 9 | 79: returning early inside the `or` chain | board left dirty | store in `found`, then unmark |
| 10 | 51: forgetting one of the four undos | wrong solution counts | count adds and removes |
| 11 | 51: using `r+c` for both diagonals | queens conflict wrongly | `r-c` and `r+c` |
| 12 | 17: returning `[""]` on empty input | spec wants `[]` | guard `if not digits` |
| 13 | 22: no `close < open_` guard | invalid strings generated | enforce the balance invariant |
| 14 | 140: base case `[]` instead of `[""]` | zero results always | empty suffix has one breaking |
| 15 | 139 without memoization | `"a"*60+"b"` never terminates | `@lru_cache` |
| 16 | 698 without descending sort | times out on hard cases | sort reverse, prune early |
| 17 | 698 without the empty-bucket break | explores `k!` equivalent orders | `if buckets[b]==0: break` |
| 18 | 980: forgetting the `+1` for the start square | off-by-one, wrong count | `empty = zeros + 1` |
| 19 | 212 without trie pruning | TLE on the all-`'a'` grid | `pop('$')` and prune empty nodes |
| 20 | 797 with a `visited` set | suppresses valid alternative paths | it's a DAG; no set needed |

---

# Complexity summary

| Problem | Time | Space | Template |
|---|---|---|---|
| 78 Subsets | O(n·2ⁿ) | O(n) | A |
| 90 Subsets II | O(n·2ⁿ) | O(n) | A + Rule 1 |
| 77 Combinations | O(k·C(n,k)) | O(k) | A + prune |
| 39 Combination Sum | O(n^(t/min)) | O(t/min) | A, reuse |
| 40 Combination Sum II | O(2ⁿ) | O(n) | A + Rule 1 |
| 216 Combination Sum III | O(C(9,k)) | O(k) | A |
| 131 Palindrome Partitioning | O(n·2ⁿ) | O(n) | A + early prune |
| 93 Restore IP Addresses | **O(1)** (≤3⁴) | O(1) | A |
| 46 Permutations | O(n·n!) | O(n) | B |
| 47 Permutations II | O(n·n!) | O(n) | B + Rule 2 |
| 79 Word Search | O(R·C·4^L) | O(L) | C |
| 212 Word Search II | O(R·C·4^L) | O(chars) | C + trie |
| 51 / 52 N-Queens | O(n!) bound | O(n) | C |
| 37 Sudoku Solver | exponential | O(1) | C |
| 980 Unique Paths III | O(4^(RC)) | O(RC) | C |
| 17 Letter Combinations | O(4ⁿ·n) | O(n) | A |
| 22 Generate Parentheses | O(4ⁿ/√n) | O(n) | A + invariant |
| 139 Word Break | **O(n²)** memo | O(n) | D |
| 140 Word Break II | O(n² + out) | O(n·out) | D |
| 494 Target Sum | **O(n·sum)** memo | O(n·sum) | D |
| 698 K Equal Sum Subsets | exponential, pruned | O(k+n) | D |
| 797 All Paths (DAG) | O(2ⁿ·n) | O(n) | A, no visited |

---

# Five sentences to have ready

1. **"Append `path[:]`, not `path` — otherwise every entry in the result aliases the same list."** Measured: `subsets([1,2,3])` returns eight empty lists.
2. **"Prune at the choice, not at the leaf — rejecting a bad prefix kills the whole subtree beneath it."**
3. **"For duplicates in combinations I sort and skip with `i > start`; for permutations I sort and require the previous equal element to already be used."**
4. **"If the question asks how many rather than list them all, the state space may be small even when the answer space is exponential — that's when memoization turns 2ⁿ into n²."**
5. **"For N-Queens, `r - c` is constant on one diagonal and `r + c` on the other, so three sets give O(1) conflict checks and I never need a rows set."**

---

# A note on method

Every code block was executed. 71 checks, and for this topic the references were unusually strong:

- **`itertools` as ground truth** for 78, 90, 46, 47, 77, 40 — 300–600 random inputs each, comparing the full result set, not just the count.
- **Known closed-form counts**: N-Queens solution counts for n = 1..8 (`[1,0,0,2,10,4,40,92]`) and LC 52 for n = 1..9 including 352, which is OEIS A000170; Generate Parentheses against the Catalan numbers for n = 1..8; Letter Combinations against `4^4`.
- **Structural verification** for Sudoku: all nine rows, all nine columns, **all nine boxes** equal `{1..9}`, and every pre-filled cell unchanged.
- **Board restoration** checked explicitly after a failing Word Search — the unmark path is where the bug lives, and a passing search never exercises it.

The one measurement that surprised me: I expected the missing-`[:]` bug to produce *partially* wrong output. It produces `[[], [], [], [], [], [], [], []]` — the right *number* of results, every one of them empty. A test that only checks `len(result)` passes.

The verification script is `v_bt.py`.
