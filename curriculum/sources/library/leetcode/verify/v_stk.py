"""VERIFY: stacks / monotonic-stack doc."""
import random
from collections import deque
OK=[]
def chk(n,g,w):
    ok=g==w; OK.append((n,ok))
    if not ok: print(f"  FAIL {n}: got {g!r} want {w!r}")

# ---------- 20 Valid Parentheses ----------
def isValid(s):
    pair = {')':'(', ']':'[', '}':'{'}
    st = []
    for c in s:
        if c in pair:
            if not st or st.pop() != pair[c]: return False
        else:
            st.append(c)
    return not st
for t,w in [("()",True),("()[]{}",True),("(]",False),("([])",True),("([)]",False),
            ("(",False),(")",False),("",True),("]",False)]:
    chk(f"20[{t!r}]", isValid(t), w)

# ---------- 155 Min Stack ----------
class MinStack:
    def __init__(self): self.st = []           # (value, min-so-far)
    def push(self, val):
        m = val if not self.st else min(val, self.st[-1][1])
        self.st.append((val, m))
    def pop(self): self.st.pop()
    def top(self): return self.st[-1][0]
    def getMin(self): return self.st[-1][1]
ms=MinStack(); ms.push(-2); ms.push(0); ms.push(-3)
chk("155.a", ms.getMin(), -3); ms.pop()
chk("155.b", (ms.top(), ms.getMin()), (0,-2))

# ---------- 232 Implement Queue using Stacks ----------
class MyQueue:
    def __init__(self): self.inb=[]; self.out=[]
    def push(self,x): self.inb.append(x)
    def _shift(self):
        if not self.out:
            while self.inb: self.out.append(self.inb.pop())
    def pop(self): self._shift(); return self.out.pop()
    def peek(self): self._shift(); return self.out[-1]
    def empty(self): return not self.inb and not self.out
q=MyQueue(); q.push(1); q.push(2)
chk("232.a", q.peek(), 1); chk("232.b", q.pop(), 1); chk("232.c", q.empty(), False)
q.push(3); chk("232.d", (q.pop(), q.pop(), q.empty()), (2,3,True))

# ---------- 496 Next Greater Element I ----------
def nextGreaterElement(nums1, nums2):
    nxt = {}
    st = []                                   # DECREASING
    for x in nums2:
        while st and st[-1] < x: nxt[st.pop()] = x
        st.append(x)
    return [nxt.get(x, -1) for x in nums1]
chk("496.a", nextGreaterElement([4,1,2],[1,3,4,2]), [-1,3,-1])
chk("496.b", nextGreaterElement([2,4],[1,2,3,4]), [3,-1])

# ---------- 503 Next Greater Element II (circular) ----------
def nextGreaterElements(nums):
    n = len(nums); res = [-1]*n; st = []
    for i in range(2*n):                       # two passes around the circle
        x = nums[i % n]
        while st and nums[st[-1]] < x: res[st.pop()] = x
        if i < n: st.append(i)                 # only push real indices on pass 1
    return res
chk("503.a", nextGreaterElements([1,2,1]), [2,-1,2])
chk("503.b", nextGreaterElements([1,2,3,4,3]), [2,3,4,-1,4])
def bf503(a):
    n=len(a); out=[]
    for i in range(n):
        v=-1
        for j in range(1,n):
            if a[(i+j)%n]>a[i]: v=a[(i+j)%n]; break
        out.append(v)
    return out
bad=0
for _ in range(3000):
    a=[random.randint(0,6) for _ in range(random.randint(1,9))]
    if nextGreaterElements(a)!=bf503(a): bad+=1
chk("503.random-vs-bruteforce", bad, 0)

# ---------- 739 Daily Temperatures ----------
def dailyTemperatures(temperatures):
    n = len(temperatures); res = [0]*n; st = []      # indices, DECREASING temps
    for i, t in enumerate(temperatures):
        while st and temperatures[st[-1]] < t:
            j = st.pop(); res[j] = i - j
        st.append(i)
    return res
chk("739.a", dailyTemperatures([73,74,75,71,69,72,76,73]), [1,1,4,2,1,1,0,0])
chk("739.b", dailyTemperatures([30,40,50,60]), [1,1,1,0])
chk("739.c", dailyTemperatures([30,60,90]), [1,1,0])
bad=0
for _ in range(3000):
    a=[random.randint(30,50) for _ in range(random.randint(1,10))]
    want=[]
    for i in range(len(a)):
        d=0
        for j in range(i+1,len(a)):
            if a[j]>a[i]: d=j-i; break
        want.append(d)
    if dailyTemperatures(a)!=want: bad+=1
chk("739.random-vs-bruteforce", bad, 0)

# ---------- 901 Online Stock Span ----------
class StockSpanner:
    def __init__(self): self.st = []           # (price, span), DECREASING price
    def next(self, price):
        span = 1
        while self.st and self.st[-1][0] <= price:
            span += self.st.pop()[1]           # absorb the popped spans
        self.st.append((price, span))
        return span
ss=StockSpanner()
chk("901.a", [ss.next(p) for p in [100,80,60,70,60,75,85]], [1,1,1,2,1,4,6])

# ---------- 42 Trapping Rain Water (monotonic stack, horizontal layers) ----------
def trap_stack(height):
    st = []          # indices, DECREASING heights
    total = 0
    for i, h in enumerate(height):
        while st and height[st[-1]] < h:
            bottom = st.pop()
            if not st: break                    # no left wall
            left = st[-1]
            width = i - left - 1
            depth = min(height[left], h) - height[bottom]
            total += width * depth
        st.append(i)
    return total
def trap_2p(h):
    l,r=0,len(h)-1; lm=rm=t=0
    while l<r:
        if h[l]<h[r]: lm=max(lm,h[l]); t+=lm-h[l]; l+=1
        else: rm=max(rm,h[r]); t+=rm-h[r]; r-=1
    return t
chk("42s.a", trap_stack([0,1,0,2,1,0,1,3,2,1,2,1]), 6)
chk("42s.b", trap_stack([4,2,0,3,2,5]), 9)
chk("42s.c", trap_stack([]), 0)
bad=0
for _ in range(3000):
    h=[random.randint(0,6) for _ in range(random.randint(0,10))]
    if trap_stack(h)!=trap_2p(h): bad+=1
chk("42s.random-vs-twopointer", bad, 0)

# ---------- 84 Largest Rectangle in Histogram ----------
def largestRectangleArea(heights):
    st = []                       # indices, INCREASING heights
    best = 0
    for i, h in enumerate(heights + [0]):        # sentinel flushes the stack
        while st and heights[st[-1]] >= h:
            ht = heights[st.pop()]
            left = st[-1] if st else -1
            best = max(best, ht * (i - left - 1))
        st.append(i)
    return best
chk("84.a", largestRectangleArea([2,1,5,6,2,3]), 10)
chk("84.b", largestRectangleArea([2,4]), 4)
chk("84.c", largestRectangleArea([1]), 1)
chk("84.d", largestRectangleArea([]), 0)
def bf84(h):
    best=0
    for i in range(len(h)):
        m=h[i]
        for j in range(i,len(h)):
            m=min(m,h[j]); best=max(best,m*(j-i+1))
    return best
bad=0
for _ in range(3000):
    h=[random.randint(0,7) for _ in range(random.randint(0,10))]
    if largestRectangleArea(h)!=bf84(h): bad+=1
chk("84.random-vs-bruteforce", bad, 0)
# the sentinel matters
def lra_nosentinel(heights):
    st=[]; best=0
    for i,h in enumerate(heights):
        while st and heights[st[-1]]>=h:
            ht=heights[st.pop()]; left=st[-1] if st else -1
            best=max(best,ht*(i-left-1))
        st.append(i)
    return best
w=0; ex=None
for _ in range(3000):
    h=[random.randint(0,7) for _ in range(random.randint(1,9))]
    if lra_nosentinel(h)!=bf84(h):
        w+=1
        if ex is None: ex=(h, lra_nosentinel(h), bf84(h))
print(f"  [measured] 84 without the [0] sentinel wrong on {w}/3000; example {ex}")

# ---------- 85 Maximal Rectangle ----------
def maximalRectangle(matrix):
    if not matrix: return 0
    C = len(matrix[0]); heights = [0]*C; best = 0
    for row in matrix:
        for c in range(C):
            heights[c] = heights[c] + 1 if row[c] == '1' else 0     # reset on a 0
        best = max(best, largestRectangleArea(heights))
    return best
chk("85.a", maximalRectangle([["1","0","1","0","0"],["1","0","1","1","1"],
                              ["1","1","1","1","1"],["1","0","0","1","0"]]), 6)
chk("85.b", maximalRectangle([["0"]]), 0)
chk("85.c", maximalRectangle([["1"]]), 1)

# ---------- 907 Sum of Subarray Minimums ----------
MOD = 10**9 + 7
def sumSubarrayMins(arr):
    n = len(arr); st = []; total = 0
    for i in range(n + 1):
        cur = -1 if i == n else arr[i]
        while st and arr[st[-1]] >= cur:          # >= on ONE side only (dedup)
            mid = st.pop()
            left = st[-1] if st else -1
            total += arr[mid] * (mid - left) * (i - mid)
        st.append(i)
    return total % MOD
chk("907.a", sumSubarrayMins([3,1,2,4]), 17)
chk("907.b", sumSubarrayMins([11,81,94,43,3]), 444)
def bf907(a):
    t=0
    for i in range(len(a)):
        m=a[i]
        for j in range(i,len(a)):
            m=min(m,a[j]); t+=m
    return t%MOD
bad=0
for _ in range(3000):
    a=[random.randint(1,6) for _ in range(random.randint(1,9))]
    if sumSubarrayMins(a)!=bf907(a): bad+=1
chk("907.random-vs-bruteforce", bad, 0)
# what happens with >= on BOTH sides (double counting on ties)
def ssm_bothstrict(arr):
    """previous strictly-smaller AND next strictly-smaller -- double counts ties"""
    n=len(arr); left=[-1]*n; right=[n]*n; st=[]
    for i in range(n):
        while st and arr[st[-1]] >= arr[i]: st.pop()
        left[i]=st[-1] if st else -1
        st.append(i)
    st=[]
    for i in range(n-1,-1,-1):
        while st and arr[st[-1]] >= arr[i]: st.pop()
        right[i]=st[-1] if st else n
        st.append(i)
    return sum(arr[i]*(i-left[i])*(right[i]-i) for i in range(n))%MOD
w=0; ex=None
for _ in range(3000):
    a=[random.randint(1,4) for _ in range(random.randint(1,8))]
    if ssm_bothstrict(a)!=bf907(a):
        w+=1
        if ex is None: ex=(a, ssm_bothstrict(a), bf907(a))
print(f"  [measured] 907 strict-on-BOTH-sides wrong on {w}/3000; example {ex}; [1,1]->{ssm_bothstrict([1,1])} (want 3)")

# ---------- 2104 Sum of Subarray Ranges ----------
def subArrayRanges(nums):
    def spans(a, cmpf):
        n=len(a); st=[]; tot=0
        for i in range(n+1):
            while st and (i==n or cmpf(a[st[-1]], a[i])):
                mid=st.pop(); left=st[-1] if st else -1
                tot += a[mid]*(mid-left)*(i-mid)
            st.append(i)
        return tot
    mx = spans(nums, lambda p, c: p <= c)      # sum of maxima
    mn = spans(nums, lambda p, c: p >= c)      # sum of minima
    return mx - mn
chk("2104.a", subArrayRanges([1,2,3]), 4)
chk("2104.b", subArrayRanges([1,3,3]), 4)
chk("2104.c", subArrayRanges([4,-2,-3,4,1]), 59)
def bf2104(a):
    t=0
    for i in range(len(a)):
        lo=hi=a[i]
        for j in range(i,len(a)):
            lo=min(lo,a[j]); hi=max(hi,a[j]); t+=hi-lo
    return t
bad=0
for _ in range(2000):
    a=[random.randint(-4,4) for _ in range(random.randint(1,8))]
    if subArrayRanges(a)!=bf2104(a): bad+=1
chk("2104.random-vs-bruteforce", bad, 0)

# ---------- 402 Remove K Digits ----------
def removeKdigits(num, k):
    st = []
    for c in num:
        while k and st and st[-1] > c:
            st.pop(); k -= 1
        st.append(c)
    if k: st = st[:-k]                       # still budget left: chop the tail
    return "".join(st).lstrip('0') or "0"
chk("402.a", removeKdigits("1432219",3), "1219")
chk("402.b", removeKdigits("10200",1), "200")
chk("402.c", removeKdigits("10",2), "0")
chk("402.d", removeKdigits("112",1), "11")
import itertools
def bf402(num,k):
    n=len(num); best=None
    for keep in itertools.combinations(range(n), n-k):
        s="".join(num[i] for i in keep).lstrip('0') or "0"
        v=int(s)
        if best is None or v<best: best=v
    return str(best)
bad=0
for _ in range(1200):
    n=random.randint(1,7); num="".join(random.choice("0123") for _ in range(n)); k=random.randint(0,n)
    if removeKdigits(num,k)!=bf402(num,k): bad+=1
chk("402.random-vs-bruteforce", bad, 0)

# ---------- 316 / 1081 Remove Duplicate Letters ----------
def removeDuplicateLetters(s):
    last = {c: i for i, c in enumerate(s)}    # last occurrence
    st = []; inst = set()
    for i, c in enumerate(s):
        if c in inst: continue
        while st and st[-1] > c and last[st[-1]] > i:   # can drop: it reappears later
            inst.discard(st.pop())
        st.append(c); inst.add(c)
    return "".join(st)
chk("316.a", removeDuplicateLetters("bcabc"), "abc")
chk("316.b", removeDuplicateLetters("cbacdcbc"), "acdb")
def bf316(s):
    letters=sorted(set(s))
    best=None
    for r in range(1,len(letters)+1): pass
    # brute: all subsequences that use each distinct letter exactly once
    from itertools import permutations
    for perm in permutations(letters):
        t="".join(perm)
        # is t a subsequence of s?
        it=iter(s)
        if all(ch in it for ch in t):
            if best is None or t<best: best=t
    return best
bad=0
for _ in range(800):
    s="".join(random.choice("abcd") for _ in range(random.randint(1,8)))
    if removeDuplicateLetters(s)!=bf316(s): bad+=1
chk("316.random-vs-bruteforce", bad, 0)

# ---------- 735 Asteroid Collision ----------
def asteroidCollision(asteroids):
    st = []
    for a in asteroids:
        while st and a < 0 < st[-1]:          # only R-moving then L-moving collide
            if st[-1] < -a:
                st.pop(); continue            # top explodes, `a` keeps going
            if st[-1] == -a: st.pop()         # equal: both explode
            break                             # `a` explodes
        else:
            st.append(a)                      # survived every collision
    return st
chk("735.a", asteroidCollision([5,10,-5]), [5,10])
chk("735.b", asteroidCollision([8,-8]), [])
chk("735.c", asteroidCollision([10,2,-5]), [10])
chk("735.d", asteroidCollision([-2,-1,1,2]), [-2,-1,1,2])
chk("735.e", asteroidCollision([-2,1,-1,-2]), [-2,-2])
def bf735(a):
    a=list(a)
    changed=True
    while changed:
        changed=False
        for i in range(len(a)-1):
            if a[i]>0 and a[i+1]<0:
                if a[i] < -a[i+1]: a.pop(i)
                elif a[i] > -a[i+1]: a.pop(i+1)
                else: a.pop(i); a.pop(i)
                changed=True; break
    return a
bad=0
for _ in range(3000):
    a=[random.choice([-3,-2,-1,1,2,3]) for _ in range(random.randint(0,8))]
    if asteroidCollision(a)!=bf735(a): bad+=1
chk("735.random-vs-bruteforce", bad, 0)

# ---------- 150 Evaluate Reverse Polish Notation ----------
def evalRPN(tokens):
    st = []
    for t in tokens:
        if t in "+-*/" and len(t) == 1:
            b = st.pop(); a = st.pop()
            if   t == '+': st.append(a + b)
            elif t == '-': st.append(a - b)
            elif t == '*': st.append(a * b)
            else:          st.append(int(a / b))     # truncate TOWARD ZERO
        else:
            st.append(int(t))
    return st[0]
chk("150.a", evalRPN(["2","1","+","3","*"]), 9)
chk("150.b", evalRPN(["4","13","5","/","+"]), 6)
chk("150.c", evalRPN(["10","6","9","3","+","-11","*","/","*","17","+","5","+"]), 22)
chk("150.d", evalRPN(["-7","2","/"]), -3)      # Python // would give -4
print(f"  [measured] -7 // 2 = {-7 // 2}, int(-7/2) = {int(-7/2)}  -- RPN needs truncation toward zero")

# ---------- 394 Decode String ----------
def decodeString(s):
    st = []                     # (previous string, repeat count)
    cur = ""; num = 0
    for c in s:
        if c.isdigit(): num = num * 10 + int(c)      # multi-digit
        elif c == '[':
            st.append((cur, num)); cur = ""; num = 0
        elif c == ']':
            prev, k = st.pop(); cur = prev + cur * k
        else: cur += c
    return cur
chk("394.a", decodeString("3[a]2[bc]"), "aaabcbc")
chk("394.b", decodeString("3[a2[c]]"), "accaccacc")
chk("394.c", decodeString("2[abc]3[cd]ef"), "abcabccdcdcdef")
chk("394.d", decodeString("10[a]"), "a"*10)

# ---------- 71 Simplify Path ----------
def simplifyPath(path):
    st = []
    for part in path.split('/'):
        if part == '' or part == '.': continue
        if part == '..':
            if st: st.pop()
        else: st.append(part)
    return '/' + '/'.join(st)
chk("71.a", simplifyPath("/home/"), "/home")
chk("71.b", simplifyPath("/../"), "/")
chk("71.c", simplifyPath("/home//foo/"), "/home/foo")
chk("71.d", simplifyPath("/a/./b/../../c/"), "/c")
chk("71.e", simplifyPath("/..hidden"), "/..hidden")

# ---------- 224 Basic Calculator (+ - and parens) ----------
def calculate(s):
    st = []; num = 0; sign = 1; res = 0
    for c in s:
        if c.isdigit(): num = num * 10 + int(c)
        elif c in '+-':
            res += sign * num; num = 0
            sign = 1 if c == '+' else -1
        elif c == '(':
            st.append(res); st.append(sign)      # save the OUTER context
            res = 0; sign = 1
        elif c == ')':
            res += sign * num; num = 0
            res = res * st.pop() + st.pop()      # sign, then saved res
            sign = 1
    return res + sign * num
chk("224.a", calculate("1 + 1"), 2)
chk("224.b", calculate(" 2-1 + 2 "), 3)
chk("224.c", calculate("(1+(4+5+2)-3)+(6+8)"), 23)
chk("224.d", calculate("-2+ 1"), -1)
chk("224.e", calculate("2-(5-6)"), 3)
bad=0
def gen(depth=0):
    if depth>2 or random.random()<0.4: return str(random.randint(0,9))
    a=gen(depth+1); b=gen(depth+1); op=random.choice("+-")
    e=f"{a}{op}{b}"
    return f"({e})" if random.random()<0.5 else e
for _ in range(3000):
    e=gen()
    if calculate(e)!=eval(e): bad+=1
chk("224.random-vs-eval", bad, 0)

# ---------- 227 Basic Calculator II (+ - * / no parens) ----------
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
chk("227.a", calculateII("3+2*2"), 7)
chk("227.b", calculateII(" 3/2 "), 1)
chk("227.c", calculateII(" 3+5 / 2 "), 5)
chk("227.d", calculateII("1-1+1"), 1)
chk("227.e", calculateII("0-2147483647"), -2147483647)

# ---------- 32 Longest Valid Parentheses ----------
def longestValidParentheses(s):
    st = [-1]                     # sentinel: the index BEFORE the current valid run
    best = 0
    for i, c in enumerate(s):
        if c == '(': st.append(i)
        else:
            st.pop()
            if not st: st.append(i)          # unmatched ')': new base
            else: best = max(best, i - st[-1])
    return best
chk("32.a", longestValidParentheses("(()"), 2)
chk("32.b", longestValidParentheses(")()())"), 4)
chk("32.c", longestValidParentheses(""), 0)
chk("32.d", longestValidParentheses("()(()"), 2)
def bf32(s):
    best=0
    for i in range(len(s)):
        d=0
        for j in range(i,len(s)):
            d += 1 if s[j]=='(' else -1
            if d<0: break
            if d==0: best=max(best,j-i+1)
    return best
bad=0
for _ in range(4000):
    s="".join(random.choice("()") for _ in range(random.randint(0,12)))
    if longestValidParentheses(s)!=bf32(s): bad+=1
chk("32.random-vs-bruteforce", bad, 0)

# ---------- 921 Minimum Add to Make Parentheses Valid ----------
def minAddToMakeValid(s):
    open_needed = 0; close_needed = 0
    for c in s:
        if c == '(': close_needed += 1
        elif close_needed: close_needed -= 1
        else: open_needed += 1
    return open_needed + close_needed
chk("921.a", minAddToMakeValid("())"), 1)
chk("921.b", minAddToMakeValid("((("), 3)
chk("921.c", minAddToMakeValid("()"), 0)

# ---------- 678 Valid Parenthesis String (greedy range) ----------
def checkValidString(s):
    lo = hi = 0                  # range of possible open counts
    for c in s:
        if c == '(': lo += 1; hi += 1
        elif c == ')': lo -= 1; hi -= 1
        else: lo -= 1; hi += 1   # '*' can be ')', '' or '('
        if hi < 0: return False  # too many ')' even in the best case
        lo = max(lo, 0)          # extra '*' used as '' rather than ')'
    return lo == 0
chk("678.a", checkValidString("()"), True)
chk("678.b", checkValidString("(*)"), True)
chk("678.c", checkValidString("(*))"), True)
chk("678.d", checkValidString(")("), False)
chk("678.e", checkValidString("(((((*)))))"), True)
def bf678(s):
    import itertools
    for repl in itertools.product("()" + " ", repeat=s.count('*')):
        it=iter(repl); t="".join(next(it) if c=='*' else c for c in s).replace(" ","")
        d=0; ok=True
        for c in t:
            d += 1 if c=='(' else -1
            if d<0: ok=False; break
        if ok and d==0: return True
    return False
bad=0
for _ in range(1500):
    s="".join(random.choice("()*") for _ in range(random.randint(0,8)))
    if s.count('*')>7: continue
    if checkValidString(s)!=bf678(s): bad+=1
chk("678.random-vs-bruteforce", bad, 0)

# ---------- 962 Maximum Width Ramp ----------
def maxWidthRamp(nums):
    st = []                       # indices with strictly DECREASING values
    for i, x in enumerate(nums):
        if not st or nums[st[-1]] > x: st.append(i)
    best = 0
    for j in range(len(nums) - 1, -1, -1):
        while st and nums[st[-1]] <= nums[j]:
            best = max(best, j - st.pop())
        if not st: break
    return best
chk("962.a", maxWidthRamp([6,0,8,2,1,5]), 4)
chk("962.b", maxWidthRamp([9,8,1,0,1,9,4,0,4,1]), 7)
bad=0
for _ in range(2000):
    a=[random.randint(0,6) for _ in range(random.randint(1,10))]
    want=max((j-i for i in range(len(a)) for j in range(i,len(a)) if a[i]<=a[j]), default=0)
    if maxWidthRamp(a)!=want: bad+=1
chk("962.random-vs-bruteforce", bad, 0)

# ---------- 636 Exclusive Time of Functions ----------
def exclusiveTime(n, logs):
    res = [0]*n; st = []; prev = 0
    for log in logs:
        fid, typ, ts = log.split(':')
        fid = int(fid); ts = int(ts)
        if typ == 'start':
            if st: res[st[-1]] += ts - prev
            st.append(fid); prev = ts
        else:
            res[st.pop()] += ts - prev + 1        # end timestamps are INCLUSIVE
            prev = ts + 1
    return res
chk("636.a", exclusiveTime(2, ["0:start:0","1:start:2","1:end:5","0:end:6"]), [3,4])
chk("636.b", exclusiveTime(1, ["0:start:0","0:start:2","0:end:5","0:end:6"]), [7])
chk("636.c", exclusiveTime(2, ["0:start:0","0:start:2","0:end:5","1:start:6","1:end:6","0:end:7"]), [7,1])

print(f"\n  stacks: {sum(g for _,g in OK)}/{len(OK)} checks pass")
assert all(g for _,g in OK), "FAILURES ABOVE"
