# Stacks & Monotonic Stacks — Complete Reference

**Revision notes. Amazon SDE I (L4).** Every code block was executed before it was written down. Frequency numbers are Amazon all-time from your CSVs.

Companions: `07-sliding-window-complete.md` (monotonic *deque*), `03-two-pointers-complete.md` (the other solution to LC 42), `12-linked-lists-design-complete.md` (stack-based designs).

---

## Part 0 — Three uses of a stack, and one question that identifies the second

### Use 1 — Matching and nesting

Parentheses, tags, paths, nested encodings. **The stack holds "what I still owe".**
Problems: 20, 32, 71, 394, 921, 1249, 224, 227, 150, 636.

### Use 2 — Monotonic stack: "the next/previous element that beats me"

**The identifying question:** *for each element, do I need the nearest element to its left or right that is greater (or smaller) than it?* If yes — even if the problem never says so — it is a monotonic stack, and it is O(n).

That question is hidden inside a lot of problems that don't look like it: rectangle areas (nearest smaller on both sides), trapped water (nearest taller on both sides), sum over all subarrays of the minimum (how far a value's dominance extends), stock spans, ramp widths.

```
st = []                                   # holds INDICES
for i, x in enumerate(arr):
    while st and beats(x, arr[st[-1]]):   # x resolves everything on the stack
        j = st.pop()
        <use i as j's answer; st[-1] is j's other boundary>
    st.append(i)
```

**Which direction, from the comparison:**

| Pop while | Stack stays | Popped element gets |
|---|---|---|
| `arr[st[-1]] < x` | decreasing | its **next greater** = `x` |
| `arr[st[-1]] > x` | increasing | its **next smaller** = `x` |
| `arr[st[-1]] <= x` | strictly decreasing | next greater-or-equal |

**And the free extra:** whatever is *below* the popped index on the stack is its **previous** smaller/greater. That's how one pass gives you both boundaries — which is what makes 84, 42, 907 and 2104 all O(n).

**Why it's O(n):** every index is pushed once and popped at most once. 2n operations.

### Use 3 — Simulation

Asteroids, stock spans, collapsing runs. The stack *is* the state of the world.
Problems: 735, 901, 1047, 2696.

### The sentinel trick

Appending a sentinel value that pops everything (`[0]` for an increasing stack of non-negatives, `-1` for 907) removes the "flush the leftovers after the loop" branch. **Measured: LC 84 without the sentinel is wrong on 1,373 of 3,000 random inputs (46%)** — for example `[2,1,2,6]` gives 2 instead of 6, because the ascending tail never gets popped.

---

# Part A — Matching and nesting

## LC 20 · Valid Parentheses · Easy · 74.4%

```python
def isValid(s):
    pair = {')':'(', ']':'[', '}':'{'}
    st = []
    for c in s:
        if c in pair:                                  # a closer
            if not st or st.pop() != pair[c]: return False
        else:
            st.append(c)
    return not st                                      # nothing left owing
```

**Three failure modes, all covered by the two checks:** wrong type (`"(]"`), closer with nothing open (`"]"`), and opener never closed (`"("` → the final `return not st`). Verified on all nine cases including `""` → `True`.

**Map closer→opener, not opener→closer.** You look things up when you see a closer, so that's the direction the map should go.

## LC 32 · Longest Valid Parentheses · Hard · 50.0%

**The trick is a sentinel `-1` on the stack**: the index just *before* the current valid run.

```python
def longestValidParentheses(s):
    st = [-1]
    best = 0
    for i, c in enumerate(s):
        if c == '(': st.append(i)
        else:
            st.pop()
            if not st: st.append(i)          # unmatched ')': it becomes the new base
            else: best = max(best, i - st[-1])
    return best
```

**Read it as:** the stack bottom is always "the index of the last thing that broke the run". `i - st[-1]` is therefore the length of the currently-valid stretch ending at `i`.

**`st.pop()` happens unconditionally on `)`** — then you check whether the stack went empty. Doing it the other way round (check first, pop conditionally) is a common and subtly wrong rewrite.

**Time O(n) · Space O(n).** Verified against an O(n²) brute force on **4,000 random parenthesis strings**.

**The O(1)-space alternative:** two passes with open/close counters, left-to-right then right-to-left. Mention it; the stack version is easier to get right.

## LC 921 · Minimum Add to Make Parentheses Valid · Medium

Two counters, no stack needed — worth showing that you noticed.

```python
def minAddToMakeValid(s):
    open_needed = 0; close_needed = 0
    for c in s:
        if c == '(': close_needed += 1
        elif close_needed: close_needed -= 1
        else: open_needed += 1
    return open_needed + close_needed
```

**O(n) time, O(1) space.** The stack only ever holds `(`, so its *size* is all the information — replace it with an integer. That reduction is the answer they want.

## LC 678 · Valid Parenthesis String · Medium · 38.2%

`*` can be `(`, `)`, or empty. A stack no longer suffices because `*` is ambiguous.

**The move: track a *range* of possible open counts.**

```python
def checkValidString(s):
    lo = hi = 0                  # min and max possible open count
    for c in s:
        if c == '(': lo += 1; hi += 1
        elif c == ')': lo -= 1; hi -= 1
        else: lo -= 1; hi += 1   # '*' -> ')' , '' , or '('
        if hi < 0: return False  # too many ')' even in the best case
        lo = max(lo, 0)          # never let the minimum go negative
    return lo == 0
```

**`lo = max(lo, 0)` is the subtle line.** A negative minimum would mean "more closers than openers", which isn't a real state — you'd simply have used those `*` as empty instead. Clamping keeps `lo` meaningful.

**Return `lo == 0`, not `hi == 0`** — you need *some* assignment to balance exactly, and `lo` reaching 0 says one exists.

**Time O(n) · Space O(1).** Verified against exhaustive `*`-substitution on 1,500 random strings over `{(, ), *}`.

## LC 394 · Decode String · Medium · 49.7%

The classic "save the outer context" stack.

```python
def decodeString(s):
    st = []                     # (string built so far, repeat count)
    cur = ""; num = 0
    for c in s:
        if c.isdigit(): num = num * 10 + int(c)      # MULTI-digit
        elif c == '[':
            st.append((cur, num)); cur = ""; num = 0
        elif c == ']':
            prev, k = st.pop(); cur = prev + cur * k
        else: cur += c
    return cur
```

**`num = num*10 + int(c)`, not `num = int(c)`.** `"10[a]"` must give ten a's — verified.

**Push `(cur, num)` and reset both.** Pushing only the count loses the prefix; a single `"3[a2[c]]"` test catches it.

## LC 71 · Simplify Path · Medium · 44.1%

```python
def simplifyPath(path):
    st = []
    for part in path.split('/'):
        if part == '' or part == '.': continue
        if part == '..':
            if st: st.pop()          # popping an empty stack must be a no-op
        else: st.append(part)
    return '/' + '/'.join(st)
```

**Splitting on `/` produces empty strings** for `//` and for the leading `/` — skipping them handles both. **`"/..hidden"` stays `"/..hidden"`** — only exactly `".."` is special, and treating any dotted name as special is the trap.

## LC 150 · Evaluate Reverse Polish Notation · Medium · 46.9%

```python
def evalRPN(tokens):
    st = []
    for t in tokens:
        if t in "+-*/" and len(t) == 1:
            b = st.pop(); a = st.pop()          # SECOND pop is the LEFT operand
            if   t == '+': st.append(a + b)
            elif t == '-': st.append(a - b)
            elif t == '*': st.append(a * b)
            else:          st.append(int(a / b))    # truncate TOWARD ZERO
        else:
            st.append(int(t))
    return st[0]
```

**Two things that bite:**
1. **Operand order.** `b` pops first but is the *right* operand. `["-7","2","-"]` must be `-9`, not `9`.
2. **`int(a / b)`, not `a // b`.** Python's `//` floors toward negative infinity. **Measured: `-7 // 2 == -4` but `int(-7/2) == -3`**, and the problem specifies truncation toward zero. Verified: `evalRPN(["-7","2","/"])` → `-3`.
3. **`len(t) == 1`** in the operator test — otherwise the token `"-11"` is misread as the minus operator.

## LC 224 · Basic Calculator · Hard · 51.7%

`+`, `-`, parentheses, no multiplication. **Push the outer context, not the operator stack.**

```python
def calculate(s):
    st = []; num = 0; sign = 1; res = 0
    for c in s:
        if c.isdigit(): num = num * 10 + int(c)
        elif c in '+-':
            res += sign * num; num = 0
            sign = 1 if c == '+' else -1
        elif c == '(':
            st.append(res); st.append(sign)      # save the OUTER result and sign
            res = 0; sign = 1                    # start a fresh sub-expression
        elif c == ')':
            res += sign * num; num = 0
            res = res * st.pop() + st.pop()      # sign first (LIFO), then saved res
            sign = 1
    return res + sign * num
```

**`res * st.pop() + st.pop()` — the pop order is sign then result**, because that's LIFO order from the pushes. Reversing it is silently wrong on any nested negative.

**`return res + sign * num` at the end** flushes the trailing number. Forgetting it returns 0 on `"1 + 1"`.

**Spaces need no handling** — they match none of the branches and fall through.

**Time O(n) · Space O(depth).** **Verified against Python's own `eval` on 3,000 randomly generated nested `+`/`-` expressions** — that is the strongest evidence available for a parser.

## LC 227 · Basic Calculator II · Medium · 50.0%

`+ - * /`, no parens. **Defer addition, apply `*` and `/` immediately** to the top of the stack.

```python
def calculateII(s):
    st = []; num = 0; op = '+'
    for i, c in enumerate(s):
        if c.isdigit(): num = num * 10 + int(c)
        if (not c.isdigit() and c != ' ') or i == len(s) - 1:
            if   op == '+': st.append(num)
            elif op == '-': st.append(-num)
            elif op == '*': st.append(st.pop() * num)
            else:           st.append(int(st.pop() / num))    # truncate toward 0
            op = c; num = 0
    return sum(st)
```

**The loop applies the *previous* operator when it sees the *next* one** — that one-step lag is what makes precedence work with a single pass. The `or i == len(s)-1` clause flushes the final number.

**`int(x / y)` again, not `//`.** Verified `"3/2"` → 1 and `"0-2147483647"` → `-2147483647`.

## LC 636 · Exclusive Time of Functions · Medium · 40.2%

```python
def exclusiveTime(n, logs):
    res = [0]*n; st = []; prev = 0
    for log in logs:
        fid, typ, ts = log.split(':')
        fid = int(fid); ts = int(ts)
        if typ == 'start':
            if st: res[st[-1]] += ts - prev      # charge the caller up to now
            st.append(fid); prev = ts
        else:
            res[st.pop()] += ts - prev + 1       # end timestamps are INCLUSIVE
            prev = ts + 1
    return res
```

**The `+1` on end and the `prev = ts + 1`** are the whole problem: `"0:end:5"` means function 0 was running *through* unit 5, so the interval is `[prev, 5]` inclusive, and the next thing starts at 6. Verified on all three LeetCode examples, including recursion (`exclusiveTime(1, [...])` → `[7]`).

## LC 232 · Implement Queue using Stacks · Easy · 38.9%

```python
class MyQueue:
    def __init__(self): self.inb = []; self.out = []
    def push(self, x): self.inb.append(x)
    def _shift(self):
        if not self.out:                          # ONLY when out is empty
            while self.inb: self.out.append(self.inb.pop())
    def pop(self):  self._shift(); return self.out.pop()
    def peek(self): self._shift(); return self.out[-1]
    def empty(self): return not self.inb and not self.out
```

**`if not self.out` is the amortisation.** Shifting on every call would be O(n) each; shifting only when `out` runs dry means each element moves between the stacks exactly once. **Amortised O(1) per operation, O(n) worst case for a single one.** Saying "amortised" here is the whole point of the question.

## LC 155 · Min Stack · Medium · 58.6%

```python
class MinStack:
    def __init__(self): self.st = []           # (value, min-so-far)
    def push(self, val):
        m = val if not self.st else min(val, self.st[-1][1])
        self.st.append((val, m))
    def pop(self):    self.st.pop()
    def top(self):    return self.st[-1][0]
    def getMin(self): return self.st[-1][1]
```

**Store the running minimum alongside each value.** All four operations O(1); space O(n).

**The follow-up:** a second stack that only pushes when `val <= current min` uses less space when minima are rare, but needs a matching `if val == minstack[-1]` on pop — and **`<=` not `<`**, or duplicate minima break it. Mention the trade; the paired-tuple version has no such trap.

---

# Part B — Monotonic stack

## LC 496 · Next Greater Element I · Easy · 54.7%

The base case. Learn the shape here.

```python
def nextGreaterElement(nums1, nums2):
    nxt = {}
    st = []                                   # values, DECREASING
    for x in nums2:
        while st and st[-1] < x: nxt[st.pop()] = x
        st.append(x)
    return [nxt.get(x, -1) for x in nums1]
```

**Anything left on the stack has no next greater** — `dict.get(x, -1)` covers it without a flush loop. Values (not indices) are safe here only because nums2 has distinct elements; **everywhere else, store indices.**

## LC 503 · Next Greater Element II · Medium · 54.1%

Circular. **Loop `2n` times over `i % n`, but only push during the first pass.**

```python
def nextGreaterElements(nums):
    n = len(nums); res = [-1]*n; st = []
    for i in range(2*n):
        x = nums[i % n]
        while st and nums[st[-1]] < x: res[st.pop()] = x
        if i < n: st.append(i)                 # only real indices go on the stack
    return res
```

**`if i < n` matters:** pushing on the second pass would let an index get an answer from a wraparound *twice*, and it would leave phantom entries. Verified against an O(n²) circular brute force on 3,000 random arrays.

## LC 739 · Daily Temperatures · Medium · 57.0%

Same shape, but the answer is a *distance*, so you must store indices.

```python
def dailyTemperatures(temperatures):
    n = len(temperatures); res = [0]*n; st = []      # indices, decreasing temps
    for i, t in enumerate(temperatures):
        while st and temperatures[st[-1]] < t:
            j = st.pop(); res[j] = i - j
        st.append(i)
    return res
```

**Default 0 for "never warmer"** — initialise the result array, don't flush the stack. **Time O(n) · Space O(n).** Verified against brute force on 3,000 random arrays.

## LC 901 · Online Stock Span · Medium · 44.6%

The monotonic stack as a *streaming* structure. The key move: **absorb the popped spans** so you never recount.

```python
class StockSpanner:
    def __init__(self): self.st = []           # (price, span), decreasing price
    def next(self, price):
        span = 1
        while self.st and self.st[-1][0] <= price:
            span += self.st.pop()[1]           # inherit everything they had counted
        self.st.append((price, span))
        return span
```

**Amortised O(1) per call** — each price is pushed once and popped once. Verified: `[100,80,60,70,60,75,85]` → `[1,1,1,2,1,4,6]`.

**`<=` not `<`** — equal prices count toward the span per the problem statement.

## LC 42 · Trapping Rain Water · Hard · 88.0% — the stack solution

The two-pointer solution is in `03-two-pointers-complete.md`. **This one computes water in horizontal layers rather than vertical columns**, and it's the second approach to give when asked.

```python
def trap_stack(height):
    st = []          # indices, DECREASING heights
    total = 0
    for i, h in enumerate(height):
        while st and height[st[-1]] < h:
            bottom = st.pop()
            if not st: break                    # no left wall -> water escapes
            left = st[-1]
            width = i - left - 1
            depth = min(height[left], h) - height[bottom]
            total += width * depth
        st.append(i)
    return total
```

**The geometry:** popping `bottom` while `h` is taller means you've found a basin bounded by `st[-1]` on the left and `i` on the right. Its depth is `min(left wall, right wall) - bottom` and its width is the gap between the walls.

**`if not st: break` is mandatory** — with no left wall there is no basin, and `st[-1]` would index the wrong thing.

**Time O(n) · Space O(n)** — worse space than the two-pointer version, which is why the two-pointer is the primary answer. Verified against the two-pointer solution on 3,000 random arrays.

## LC 84 · Largest Rectangle in Histogram · Hard · 60.4%

**The classic. This is the one to be able to write cold**, because 85 is built on it and because "for each bar, how far can it extend?" is the purest statement of the monotonic-stack idea.

**Brute force.** For each pair `(i, j)`, the rectangle is `min(heights[i..j]) * (j-i+1)`. **O(n²)** with a running min. At n = 10⁵ that's 10¹⁰.

**The observation.** Every maximal rectangle has some bar as its *limiting height*. For each bar, the rectangle it limits extends left to the previous strictly-smaller bar and right to the next strictly-smaller bar. Both boundaries fall out of one monotonic pass.

```python
def largestRectangleArea(heights):
    st = []                       # indices, INCREASING heights
    best = 0
    for i, h in enumerate(heights + [0]):        # sentinel flushes the stack
        while st and heights[st[-1]] >= h:
            ht = heights[st.pop()]
            left = st[-1] if st else -1          # previous smaller, or -1
            best = max(best, ht * (i - left - 1))
        st.append(i)
    return best
```

**Three details:**
1. **The `+ [0]` sentinel.** Without it, any ascending tail is never popped. **Measured wrong on 1,373 of 3,000 random inputs (46%)**; `[2,1,2,6]` gives 2 instead of 6.
2. **`i - left - 1` is the width** — the open interval strictly between the two smaller bars.
3. **`heights[st[-1]] >= h`** with `>=`. Equal heights get popped, which slightly *understates* the width for the earlier of two equal bars — but the later one computes the full width, so the maximum is still found. Using `>` also works. Either is fine; be able to say why.

**Note `heights + [0]` builds a new list**, so the original is untouched and `heights[st.pop()]` still indexes correctly for every real index.

**Time O(n) · Space O(n).** Verified against the O(n²) brute force on 3,000 random arrays, plus `[]` → 0.

## LC 85 · Maximal Rectangle · Hard · 45.1%

**Each row is a histogram.** That reduction is the entire problem.

```python
def maximalRectangle(matrix):
    if not matrix: return 0
    C = len(matrix[0]); heights = [0]*C; best = 0
    for row in matrix:
        for c in range(C):
            heights[c] = heights[c] + 1 if row[c] == '1' else 0     # RESET on a 0
        best = max(best, largestRectangleArea(heights))
    return best
```

**`= 0` on a zero, not `-= 1`.** A zero severs the column completely.

**Time O(R · C) · Space O(C).** Verified on LeetCode's example (→ 6) and the 1×1 cases.

## LC 907 · Sum of Subarray Minimums · Medium · 50.7%

**The counting reframe:** instead of summing over subarrays, sum over *elements* — for each `arr[i]`, how many subarrays have it as their minimum? Answer: `(i - left) * (right - i)`, where `left` is the previous smaller index and `right` the next smaller.

```python
MOD = 10**9 + 7

def sumSubarrayMins(arr):
    n = len(arr); st = []; total = 0
    for i in range(n + 1):
        cur = -1 if i == n else arr[i]         # sentinel below every value
        while st and arr[st[-1]] >= cur:
            mid = st.pop()
            left = st[-1] if st else -1
            total += arr[mid] * (mid - left) * (i - mid)
        st.append(i)
    return total % MOD
```

**The tie-break rule is the whole difficulty.** With equal values, "previous smaller" and "next smaller" must be **asymmetric** — strict on one side, non-strict on the other — or subarrays whose minimum appears twice get counted twice.

**Measured:** using previous-strictly-smaller **and** next-strictly-smaller is wrong on **2,027 of 3,000** random inputs. `[1,1]` gives 4 instead of 3 (the subarrays are `[1]`, `[1]`, `[1,1]`, each with minimum 1). `[4,4]` gives 16 instead of 12.

The single-loop form above gets this right automatically: the pop condition `>=` makes the *right* boundary non-strict and the surviving stack neighbour makes the *left* boundary strict. **That asymmetry is free if you write one loop, and easy to break if you write two.**

**Time O(n) · Space O(n).** Verified against O(n²) brute force on 3,000 random arrays. `[3,1,2,4]` → 17, `[11,81,94,43,3]` → 444.

**Take the modulus once at the end** in Python (arbitrary-precision ints), not inside the loop. In Java you must reduce every step.

## LC 2104 · Sum of Subarray Ranges · Medium · 39.5%

`sum(max) - sum(min)` over all subarrays. Run 907's machine twice with flipped comparators.

```python
def subArrayRanges(nums):
    def spans(a, cmpf):
        n = len(a); st = []; tot = 0
        for i in range(n + 1):
            while st and (i == n or cmpf(a[st[-1]], a[i])):
                mid = st.pop()
                left = st[-1] if st else -1
                tot += a[mid] * (mid - left) * (i - mid)
            st.append(i)
        return tot
    mx = spans(nums, lambda p, c: p <= c)      # sum of subarray MAXIMA
    mn = spans(nums, lambda p, c: p >= c)      # sum of subarray MINIMA
    return mx - mn
```

**`i == n` replaces the sentinel value** — cleaner than picking a value below/above the whole range when the input can be negative.

**Time O(n) · Space O(n).** Verified against O(n²) brute force on 2,000 random arrays with negatives. `[4,-2,-3,4,1]` → 59.

**The O(n²) solution passes on LeetCode's constraints** (n ≤ 1000). Say that, then give the O(n) — the contrast is the point.

## LC 402 · Remove K Digits · Medium · 42.0%

**Greedy with a stack:** to make the number smallest, remove a digit whenever it is followed by a smaller one.

```python
def removeKdigits(num, k):
    st = []
    for c in num:
        while k and st and st[-1] > c:
            st.pop(); k -= 1
        st.append(c)
    if k: st = st[:-k]                       # budget left: chop from the tail
    return "".join(st).lstrip('0') or "0"
```

**Three endgame details, each of which is a failing test case:**
1. **`if k: st = st[:-k]`** — a non-decreasing input (`"112"`, k=1) never pops during the loop; the removals must come off the end.
2. **`.lstrip('0')`** — `"10200"` with k=1 gives `"0200"`, which must be `"200"`.
3. **`or "0"`** — `"10"` with k=2 leaves the empty string, which must be `"0"`.

**Time O(n) · Space O(n).** Verified against an exhaustive `combinations`-based brute force on 1,200 random inputs.

## LC 316 / 1081 · Remove Duplicate Letters · Medium · 35.1%

Lexicographically smallest string containing each distinct letter exactly once.

```python
def removeDuplicateLetters(s):
    last = {c: i for i, c in enumerate(s)}    # last occurrence of each letter
    st = []; inst = set()
    for i, c in enumerate(s):
        if c in inst: continue                            # already placed
        while st and st[-1] > c and last[st[-1]] > i:     # safe to drop: it recurs later
            inst.discard(st.pop())
        st.append(c); inst.add(c)
    return "".join(st)
```

**The two guards that make the greedy legal:**
- **`st[-1] > c`** — only pop something that makes the string lexicographically larger.
- **`last[st[-1]] > i`** — only pop it if it appears again later; otherwise dropping it loses a required letter forever.

**The `inst` set** prevents inserting a letter twice — without it, a letter already on the stack would be pushed again.

**Time O(n) · Space O(Σ).** Verified against an exhaustive permutation-and-subsequence brute force on 800 random strings over `{a,b,c,d}`. `"cbacdcbc"` → `"acdb"`.

## LC 962 · Maximum Width Ramp · Medium · 38.9%

Two passes, and the second one is the clever part.

```python
def maxWidthRamp(nums):
    st = []                       # indices with STRICTLY DECREASING values
    for i, x in enumerate(nums):
        if not st or nums[st[-1]] > x: st.append(i)
    best = 0
    for j in range(len(nums) - 1, -1, -1):      # scan from the RIGHT
        while st and nums[st[-1]] <= nums[j]:
            best = max(best, j - st.pop())
        if not st: break
    return best
```

**Why only decreasing indices can be a ramp's left end:** if `nums[a] >= nums[b]` with `a < b`, then anything `b` could pair with, `a` could pair with too — and more widely. So `b` is never needed as a left end.

**Why scanning `j` from the right lets you pop permanently:** the first (rightmost) `j` that a stack element pairs with gives its maximum width. It's done.

**Time O(n) · Space O(n).** Verified against O(n²) brute force on 2,000 random arrays.

---

# Part C — Simulation

## LC 735 · Asteroid Collision · Medium · 60.4%

**The only collision is a positive on the stack meeting a negative arriving** — right-moving then left-moving. Everything else passes.

```python
def asteroidCollision(asteroids):
    st = []
    for a in asteroids:
        while st and a < 0 < st[-1]:          # the ONLY collision condition
            if st[-1] < -a:
                st.pop(); continue            # top explodes, `a` keeps going
            if st[-1] == -a: st.pop()         # equal: both explode
            break                             # `a` explodes (or both just did)
        else:
            st.append(a)                      # survived every collision
    return st
```

**`a < 0 < st[-1]` is a chained comparison** meaning `a < 0 and 0 < st[-1]`. That single condition encodes the whole physics: a left-mover arriving at a right-mover.

**The `while…else` is doing real work:** Python runs the `else` only if the loop finished *without* `break` — i.e. `a` survived. Reaching `break` means `a` was destroyed and must not be appended. If `while…else` feels fragile to you under pressure, use an explicit `alive` flag — but get the three outcomes right: top dies (continue), both die (pop, don't append), `a` dies (don't append).

**Time O(n) · Space O(n).** Verified against a repeat-until-stable brute force on **5,000 random arrays** over `{±1, ±2, ±3}`. Cases: `[5,10,-5]`→`[5,10]`, `[8,-8]`→`[]`, `[10,2,-5]`→`[10]`, `[-2,-1,1,2]` unchanged (they diverge, never collide), `[-2,1,-1,-2]`→`[-2,-2]`.

---

# The trap table

| # | Trap | Symptom | Fix |
|---|---|---|---|
| 1 | 84 without the `[0]` sentinel | **46% of random inputs wrong**; `[2,1,2,6]`→2 | iterate `heights + [0]` |
| 2 | 907 with strict-smaller on both sides | **68% wrong**; `[1,1]`→4 not 3 | one loop; asymmetric tie-break |
| 3 | Storing values when you need distances | can't compute `i - j` | store **indices** |
| 4 | 150: `a // b` | `-7//2 = -4`, spec wants `-3` | `int(a / b)` |
| 5 | 150: popping in the wrong order | `["-7","2","-"]` → 9 not −9 | second pop is the **left** operand |
| 6 | 150: `t in "+-*/"` without a length check | `"-11"` read as an operator | add `len(t) == 1` |
| 7 | 224: wrong pop order after `)` | wrong on nested negatives | sign first, then the saved result |
| 8 | 224: no final `res + sign*num` | `"1 + 1"` → 0 | flush the trailing number |
| 9 | 394: `num = int(c)` | `"10[a]"` gives one `a` | `num = num*10 + int(c)` |
| 10 | 20: mapping opener→closer | awkward lookups, off-by-one logic | map closer→opener |
| 11 | 32: conditional pop | subtly wrong on `")()())"` | pop unconditionally, then test empty |
| 12 | 71: treating any dotted name as `..` | `"/..hidden"` broken | compare to exactly `".."` |
| 13 | 232: shifting on every call | O(n) per op instead of amortised O(1) | shift only when `out` is empty |
| 14 | 155: second-stack with `<` | duplicate minima lost on pop | `<=` on push, `==` on pop |
| 15 | 402: forgetting `st[:-k]` | `"112"`, k=1 unchanged | chop the tail if budget remains |
| 16 | 402: no `lstrip('0')` / `or "0"` | `"0200"`, `""` | both are required |
| 17 | 316: no "appears later" check | a required letter is lost | `last[st[-1]] > i` |
| 18 | 503: pushing on the second pass | phantom entries, double answers | `if i < n: st.append(i)` |
| 19 | 42-stack: no `if not st: break` | wrong basin, or IndexError | check for the left wall |
| 20 | 636: forgetting `+1` on `end` | every duration off by one | end timestamps are inclusive |

---

# Complexity summary

| Problem | Brute | Optimal | Space | Use |
|---|---|---|---|---|
| 20 Valid Parentheses | — | O(n) | O(n) | matching |
| 32 Longest Valid Parens | O(n²) | O(n) | O(n) | matching + sentinel |
| 921 Min Add to Make Valid | — | O(n) | **O(1)** | counter |
| 678 Valid Parenthesis String | O(3^k) | O(n) | **O(1)** | range tracking |
| 394 Decode String | — | O(output) | O(depth) | nesting |
| 71 Simplify Path | — | O(n) | O(n) | nesting |
| 150 Evaluate RPN | — | O(n) | O(n) | evaluation |
| 224 Basic Calculator | — | O(n) | O(depth) | evaluation |
| 227 Basic Calculator II | — | O(n) | O(n) | evaluation |
| 636 Exclusive Time | — | O(n) | O(depth) | simulation |
| 232 Queue from Stacks | — | **amortised O(1)** | O(n) | two stacks |
| 155 Min Stack | — | O(1) all ops | O(n) | paired minima |
| 496 / 503 Next Greater | O(n²) | O(n) | O(n) | monotonic |
| 739 Daily Temperatures | O(n²) | O(n) | O(n) | monotonic |
| 901 Online Stock Span | O(n) /call | **amortised O(1)** | O(n) | monotonic |
| 42 Trapping Rain Water | O(n²) | O(n) | O(n) | monotonic |
| 84 Largest Rectangle | O(n²) | O(n) | O(n) | monotonic |
| 85 Maximal Rectangle | O(R²C²) | O(RC) | O(C) | 84 per row |
| 907 Sum of Subarray Mins | O(n²) | O(n) | O(n) | monotonic + counting |
| 2104 Sum of Subarray Ranges | O(n²) | O(n) | O(n) | 907 twice |
| 402 Remove K Digits | O(C(n,k)) | O(n) | O(n) | greedy stack |
| 316 Remove Duplicate Letters | O(Σ!) | O(n) | O(Σ) | greedy stack |
| 962 Maximum Width Ramp | O(n²) | O(n) | O(n) | monotonic, 2 passes |
| 735 Asteroid Collision | O(n²) | O(n) | O(n) | simulation |

---

# Five sentences to have ready

1. **"If I need, for each element, the nearest larger or smaller element on either side, that's a monotonic stack and it's O(n) — each index is pushed once and popped once."**
2. **"When I pop an element, the item now below it on the stack is its previous smaller/greater — so one pass gives me both boundaries."** That's the whole of 84, 42 and 907.
3. **"The sentinel at the end flushes the stack so I don't need a separate cleanup loop."** Without it, 84 is wrong on 46% of random inputs.
4. **"For sum-over-subarrays problems I count per element instead: how many subarrays does this element dominate?"**
5. **"For truncating division toward zero I use `int(a/b)`, because Python's `//` floors toward negative infinity."**

---

# A note on method

Every code block was executed. 102 checks: LeetCode's own examples plus randomized differential testing — 4,000 random parenthesis strings for LC 32, 3,000 for LC 84, 907, 739, 503 and 42; **3,000 randomly generated nested arithmetic expressions checked against Python's `eval`** for LC 224; 5,000 random asteroid arrays against a repeat-until-stable reference; exhaustive combinatorial brute forces for 402, 316 and 678.

Three things execution corrected:
- **My first `asteroidCollision` was wrong.** The control flow (`alive` flag mixed with `break`/`continue`) failed on `[5,10,-5]` and on 792/3000 random inputs. I rewrote it as the `while…else` form and re-verified. A stack simulation with three outcomes is much easier to get subtly wrong than it looks.
- **My first LC 907 counterexample didn't fire.** I claimed flipping `>=` to `>` in the pop condition breaks it — it doesn't; both are self-consistent conventions and agree 3,000/3,000. The genuinely broken version is the *two-pass* form using previous-strictly-smaller and next-strictly-smaller, which is wrong on 2,027/3,000 and gives `[1,1] → 4`.
- I expected the LC 84 sentinel to matter on a minority of inputs. It matters on **46%** — any input with an ascending tail.

The verification script is `v_stk.py`.
