"""VERIFY: backtracking doc."""
import random, itertools
from functools import lru_cache
OK=[]
def chk(n,g,w):
    ok=g==w; OK.append((n,ok))
    if not ok: print(f"  FAIL {n}: got {g!r} want {w!r}")
def norm(x): return sorted(map(tuple,x))

# ---------- 78 Subsets ----------
def subsets(nums):
    res = []; path = []
    def dfs(i):
        if i == len(nums): res.append(path[:]); return    # COPY
        path.append(nums[i]); dfs(i + 1); path.pop()      # take
        dfs(i + 1)                                        # skip
    dfs(0)
    return res
chk("78.a", norm(subsets([1,2,3])), norm([[],[1],[2],[1,2],[3],[1,3],[2,3],[1,2,3]]))
chk("78.b", norm(subsets([0])), norm([[],[0]]))
bad=0
for _ in range(500):
    a=list(range(random.randint(0,6)))
    got=norm(subsets(a))
    want=norm([list(c) for r in range(len(a)+1) for c in itertools.combinations(a,r)])
    if got!=want: bad+=1
chk("78.random-vs-itertools", bad, 0)
# the aliasing trap
def subsets_noCopy(nums):
    res=[]; path=[]
    def dfs(i):
        if i==len(nums): res.append(path); return    # BUG: no copy
        path.append(nums[i]); dfs(i+1); path.pop()
        dfs(i+1)
    dfs(0); return res
print(f"  [measured] appending `path` without [:] on [1,2,3] -> {subsets_noCopy([1,2,3])}")

# ---------- 90 Subsets II ----------
def subsetsWithDup(nums):
    nums.sort()                                   # duplicates must be ADJACENT
    res = []; path = []
    def dfs(start):
        res.append(path[:])
        for i in range(start, len(nums)):
            if i > start and nums[i] == nums[i-1]: continue   # skip at THIS level
            path.append(nums[i]); dfs(i + 1); path.pop()
    dfs(0)
    return res
chk("90.a", norm(subsetsWithDup([1,2,2])), norm([[],[1],[1,2],[1,2,2],[2],[2,2]]))
chk("90.b", norm(subsetsWithDup([0])), norm([[],[0]]))
bad=0
for _ in range(600):
    a=[random.randint(0,3) for _ in range(random.randint(0,6))]
    got=norm(subsetsWithDup(a[:]))
    want=sorted(set(tuple(sorted(c)) for r in range(len(a)+1) for c in itertools.combinations(a,r)))
    if got!=want: bad+=1
chk("90.random-vs-itertools", bad, 0)

# ---------- 46 Permutations ----------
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
chk("46.a", norm(permute([1,2,3])), norm([list(p) for p in itertools.permutations([1,2,3])]))
chk("46.b", norm(permute([1])), [(1,)])
bad=0
for _ in range(400):
    a=list(range(random.randint(0,6)))
    if norm(permute(a))!=norm([list(p) for p in itertools.permutations(a)]): bad+=1
chk("46.random-vs-itertools", bad, 0)

# ---------- 47 Permutations II ----------
def permuteUnique(nums):
    nums.sort()
    res = []; path = []; used = [False]*len(nums)
    def dfs():
        if len(path) == len(nums): res.append(path[:]); return
        for i in range(len(nums)):
            if used[i]: continue
            # only use the FIRST unused copy of a duplicate value
            if i and nums[i] == nums[i-1] and not used[i-1]: continue
            used[i] = True; path.append(nums[i])
            dfs()
            path.pop(); used[i] = False
    dfs()
    return res
chk("47.a", norm(permuteUnique([1,1,2])), norm([[1,1,2],[1,2,1],[2,1,1]]))
bad=0
for _ in range(500):
    a=[random.randint(0,2) for _ in range(random.randint(0,6))]
    got=norm(permuteUnique(a[:]))
    want=sorted(set(itertools.permutations(a)))
    if got!=want: bad+=1
chk("47.random-vs-itertools", bad, 0)

# ---------- 77 Combinations ----------
def combine(n, k):
    res = []; path = []
    def dfs(start):
        if len(path) == k: res.append(path[:]); return
        # prune: not enough numbers left to reach length k
        for i in range(start, n - (k - len(path)) + 2):
            path.append(i); dfs(i + 1); path.pop()
    dfs(1)
    return res
chk("77.a", norm(combine(4,2)), norm([list(c) for c in itertools.combinations(range(1,5),2)]))
chk("77.b", norm(combine(1,1)), [(1,)])
bad=0
for _ in range(300):
    n=random.randint(1,7); k=random.randint(1,n)
    if norm(combine(n,k))!=norm([list(c) for c in itertools.combinations(range(1,n+1),k)]): bad+=1
chk("77.random-vs-itertools", bad, 0)

# ---------- 39 Combination Sum (reuse allowed) ----------
def combinationSum(candidates, target):
    candidates.sort()
    res = []; path = []
    def dfs(start, rem):
        if rem == 0: res.append(path[:]); return
        for i in range(start, len(candidates)):
            if candidates[i] > rem: break         # sorted -> everything after is bigger
            path.append(candidates[i])
            dfs(i, rem - candidates[i])           # i, NOT i+1: reuse allowed
            path.pop()
    dfs(0, target)
    return res
chk("39.a", norm(combinationSum([2,3,6,7],7)), norm([[2,2,3],[7]]))
chk("39.b", norm(combinationSum([2,3,5],8)), norm([[2,2,2,2],[2,3,3],[3,5]]))
chk("39.c", combinationSum([2],1), [])
def bf39(c,t):
    out=set()
    def go(i,rem,path):
        if rem==0: out.add(tuple(sorted(path))); return
        if i==len(c) or rem<0: return
        for cnt in range(rem//c[i]+1):
            go(i+1, rem-cnt*c[i], path+[c[i]]*cnt)
    go(0,t,[])
    return sorted(out)
bad=0
for _ in range(500):
    c=sorted(set(random.randint(2,7) for _ in range(random.randint(1,4)))); t=random.randint(1,14)
    if norm(combinationSum(c[:],t))!=bf39(c,t): bad+=1
chk("39.random-vs-bruteforce", bad, 0)

# ---------- 40 Combination Sum II (each used once, duplicates in input) ----------
def combinationSum2(candidates, target):
    candidates.sort()
    res = []; path = []
    def dfs(start, rem):
        if rem == 0: res.append(path[:]); return
        for i in range(start, len(candidates)):
            if i > start and candidates[i] == candidates[i-1]: continue
            if candidates[i] > rem: break
            path.append(candidates[i])
            dfs(i + 1, rem - candidates[i])       # i+1: each element once
            path.pop()
    dfs(0, target)
    return res
chk("40.a", norm(combinationSum2([10,1,2,7,6,1,5],8)), norm([[1,1,6],[1,2,5],[1,7],[2,6]]))
chk("40.b", norm(combinationSum2([2,5,2,1,2],5)), norm([[1,2,2],[5]]))
bad=0
for _ in range(600):
    c=[random.randint(1,6) for _ in range(random.randint(1,7))]; t=random.randint(1,12)
    got=norm(combinationSum2(c[:],t))
    want=sorted(set(tuple(sorted(s)) for r in range(len(c)+1)
                    for s in itertools.combinations(c,r) if sum(s)==t))
    if got!=want: bad+=1
chk("40.random-vs-itertools", bad, 0)

# ---------- 216 Combination Sum III ----------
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
chk("216.a", norm(combinationSum3(3,7)), norm([[1,2,4]]))
chk("216.b", norm(combinationSum3(3,9)), norm([[1,2,6],[1,3,5],[2,3,4]]))
chk("216.c", combinationSum3(4,1), [])
bad=0
for k in range(1,5):
    for n in range(1,30):
        want=sorted(c for c in itertools.combinations(range(1,10),k) if sum(c)==n)
        if norm(combinationSum3(k,n))!=want: bad+=1
chk("216.exhaustive", bad, 0)

# ---------- 17 Letter Combinations of a Phone Number ----------
def letterCombinations(digits):
    if not digits: return []
    M = {'2':"abc",'3':"def",'4':"ghi",'5':"jkl",
         '6':"mno",'7':"pqrs",'8':"tuv",'9':"wxyz"}
    res = []; path = []
    def dfs(i):
        if i == len(digits): res.append("".join(path)); return
        for c in M[digits[i]]:
            path.append(c); dfs(i + 1); path.pop()
    dfs(0)
    return res
chk("17.a", sorted(letterCombinations("23")),
    sorted(["ad","ae","af","bd","be","bf","cd","ce","cf"]))
chk("17.b", letterCombinations(""), [])
chk("17.c", sorted(letterCombinations("2")), ["a","b","c"])
chk("17.count", len(letterCombinations("7777")), 4**4)

# ---------- 22 Generate Parentheses ----------
def generateParenthesis(n):
    res = []; path = []
    def dfs(open_, close):
        if len(path) == 2*n: res.append("".join(path)); return
        if open_ < n:                       # can always open while budget remains
            path.append('('); dfs(open_ + 1, close); path.pop()
        if close < open_:                   # can only close what is open
            path.append(')'); dfs(open_, close + 1); path.pop()
    dfs(0, 0)
    return res
chk("22.a", sorted(generateParenthesis(3)),
    sorted(["((()))","(()())","(())()","()(())","()()()"]))
chk("22.b", generateParenthesis(1), ["()"])
def catalan(n):
    from math import comb
    return comb(2*n, n) // (n + 1)
chk("22.catalan", [len(generateParenthesis(n)) for n in range(1,9)],
    [catalan(n) for n in range(1,9)])
def valid(s):
    d=0
    for c in s:
        d += 1 if c=='(' else -1
        if d<0: return False
    return d==0
chk("22.all-valid", all(valid(s) for n in range(1,8) for s in generateParenthesis(n)), True)

# ---------- 79 Word Search ----------
def exist(board, word):
    R, C = len(board), len(board[0])
    def dfs(r, c, i):
        if i == len(word): return True
        if not (0 <= r < R and 0 <= c < C) or board[r][c] != word[i]: return False
        tmp = board[r][c]; board[r][c] = '#'            # mark, don't use a set
        found = (dfs(r+1,c,i+1) or dfs(r-1,c,i+1) or
                 dfs(r,c+1,i+1) or dfs(r,c-1,i+1))
        board[r][c] = tmp                                # UNMARK on the way out
        return found
    return any(dfs(r, c, 0) for r in range(R) for c in range(C))
B=[["A","B","C","E"],["S","F","C","S"],["A","D","E","E"]]
chk("79.a", exist([r[:] for r in B],"ABCCED"), True)
chk("79.b", exist([r[:] for r in B],"SEE"), True)
chk("79.c", exist([r[:] for r in B],"ABCB"), False)
chk("79.d", exist([["a"]],"a"), True)
chk("79.restores", (lambda b: (exist(b,"ABCB"), b)) ([r[:] for r in B])[1], B)

# ---------- 131 Palindrome Partitioning ----------
def partition(s):
    res = []; path = []
    def dfs(start):
        if start == len(s): res.append(path[:]); return
        for end in range(start + 1, len(s) + 1):
            piece = s[start:end]
            if piece == piece[::-1]:                  # prune HERE, not at the leaf
                path.append(piece); dfs(end); path.pop()
    dfs(0)
    return res
chk("131.a", norm(partition("aab")), norm([["a","a","b"],["aa","b"]]))
chk("131.b", partition("a"), [["a"]])
def bf131(s):
    out=[]
    n=len(s)
    for mask in range(1<<(n-1)) if n else [0]:
        parts=[]; cur=s[0] if n else ""
        for i in range(1,n):
            if mask>>(i-1) & 1: parts.append(cur); cur=s[i]
            else: cur+=s[i]
        if n: parts.append(cur)
        if all(p==p[::-1] for p in parts): out.append(parts)
    return norm(out)
bad=0
for _ in range(600):
    s="".join(random.choice("ab") for _ in range(random.randint(1,9)))
    if norm(partition(s))!=bf131(s): bad+=1
chk("131.random-vs-bruteforce", bad, 0)

# ---------- 51 N-Queens ----------
def solveNQueens(n):
    res = []
    cols = set(); diag = set(); anti = set()      # r-c and r+c are constant on a diagonal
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
chk("51.n4", sorted(solveNQueens(4)),
    sorted([[".Q..","...Q","Q...","..Q."],["..Q.","Q...","...Q",".Q.."]]))
chk("51.counts", [len(solveNQueens(n)) for n in range(1,9)], [1,0,0,2,10,4,40,92])
def totalNQueens(n):
    cols=set(); diag=set(); anti=set(); cnt=0
    def dfs(r):
        nonlocal cnt
        if r==n: cnt+=1; return
        for c in range(n):
            if c in cols or (r-c) in diag or (r+c) in anti: continue
            cols.add(c); diag.add(r-c); anti.add(r+c)
            dfs(r+1)
            cols.discard(c); diag.discard(r-c); anti.discard(r+c)
    dfs(0); return cnt
chk("52.counts", [totalNQueens(n) for n in range(1,10)], [1,0,0,2,10,4,40,92,352])

# ---------- 93 Restore IP Addresses ----------
def restoreIpAddresses(s):
    res = []; path = []
    def dfs(start):
        if len(path) == 4:
            if start == len(s): res.append(".".join(path))
            return
        for L in range(1, 4):
            if start + L > len(s): break
            seg = s[start:start+L]
            if (len(seg) > 1 and seg[0] == '0') or int(seg) > 255: continue
            path.append(seg); dfs(start + L); path.pop()
    dfs(0)
    return res
chk("93.a", sorted(restoreIpAddresses("25525511135")),
    sorted(["255.255.11.135","255.255.111.35"]))
chk("93.b", restoreIpAddresses("0000"), ["0.0.0.0"])
chk("93.c", sorted(restoreIpAddresses("101023")),
    sorted(["1.0.10.23","1.0.102.3","10.1.0.23","10.10.2.3","101.0.2.3"]))
chk("93.d", restoreIpAddresses("0279245587303"), [])

# ---------- 37 Sudoku Solver ----------
def solveSudoku(board):
    rows=[set() for _ in range(9)]; cols=[set() for _ in range(9)]; box=[set() for _ in range(9)]
    empties=[]
    for r in range(9):
        for c in range(9):
            v=board[r][c]
            if v=='.': empties.append((r,c))
            else: rows[r].add(v); cols[c].add(v); box[(r//3)*3+c//3].add(v)
    def dfs(i):
        if i==len(empties): return True
        r,c=empties[i]; b=(r//3)*3+c//3
        for d in "123456789":
            if d in rows[r] or d in cols[c] or d in box[b]: continue
            board[r][c]=d; rows[r].add(d); cols[c].add(d); box[b].add(d)
            if dfs(i+1): return True
            board[r][c]='.'; rows[r].discard(d); cols[c].discard(d); box[b].discard(d)
        return False
    dfs(0)
P=[["5","3",".",".","7",".",".",".","."],["6",".",".","1","9","5",".",".","."],
   [".","9","8",".",".",".",".","6","."],["8",".",".",".","6",".",".",".","3"],
   ["4",".",".","8",".","3",".",".","1"],["7",".",".",".","2",".",".",".","6"],
   [".","6",".",".",".",".","2","8","."],[".",".",".","4","1","9",".",".","5"],
   [".",".",".",".","8",".",".","7","9"]]
S=[r[:] for r in P]; solveSudoku(S)
chk("37.solved", all(set(row)==set("123456789") for row in S), True)
chk("37.cols", all(set(S[r][c] for r in range(9))==set("123456789") for c in range(9)), True)
chk("37.boxes", all(set(S[3*(b//3)+i][3*(b%3)+j] for i in range(3) for j in range(3))
                    ==set("123456789") for b in range(9)), True)
chk("37.consistent", all(P[r][c]=='.' or P[r][c]==S[r][c] for r in range(9) for c in range(9)), True)

# ---------- 139 Word Break (memo, not pure backtracking) ----------
def wordBreak(s, wordDict):
    words = set(wordDict); n = len(s)
    @lru_cache(None)
    def can(i):
        if i == n: return True
        return any(s[i:j] in words and can(j) for j in range(i+1, n+1))
    ok = can(0); can.cache_clear()
    return ok
chk("139.a", wordBreak("leetcode",["leet","code"]), True)
chk("139.b", wordBreak("applepenapple",["apple","pen"]), True)
chk("139.c", wordBreak("catsandog",["cats","dog","sand","and","cat"]), False)
chk("139.d", wordBreak("a"*60+"b", ["a","aa","aaa","aaaa"]), False)   # the TLE killer

# ---------- 140 Word Break II ----------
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
chk("140.a", sorted(wordBreakII("catsanddog",["cat","cats","and","sand","dog"])),
    sorted(["cats and dog","cat sand dog"]))
chk("140.b", wordBreakII("catsandog",["cats","dog","sand","and","cat"]), [])

# ---------- 212 Word Search II (trie + backtracking) ----------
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
        w = nxt.pop('$', None)                         # pop: never emit twice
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
BB=[["o","a","a","n"],["e","t","a","e"],["i","h","k","r"],["i","f","l","v"]]
chk("212.a", sorted(findWords([r[:] for r in BB],["oath","pea","eat","rain"])),
    ["eat","oath"])
chk("212.b", findWords([["a","b"],["c","d"]],["abcb"]), [])

# ---------- 494 Target Sum ----------
def findTargetSumWays(nums, target):
    @lru_cache(None)
    def go(i, total):
        if i == len(nums): return 1 if total == target else 0
        return go(i+1, total + nums[i]) + go(i+1, total - nums[i])
    r = go(0, 0); go.cache_clear()
    return r
chk("494.a", findTargetSumWays(tuple([1,1,1,1,1]),3), 5)
chk("494.b", findTargetSumWays(tuple([1]),1), 1)
bad=0
for _ in range(1500):
    a=[random.randint(0,4) for _ in range(random.randint(1,8))]; t=random.randint(-6,6)
    want=sum(1 for signs in itertools.product([1,-1],repeat=len(a))
             if sum(s*v for s,v in zip(signs,a))==t)
    if findTargetSumWays(tuple(a),t)!=want: bad+=1
chk("494.random-vs-bruteforce", bad, 0)

# ---------- 698 Partition to K Equal Sum Subsets ----------
def canPartitionKSubsets(nums, k):
    total = sum(nums)
    if total % k: return False
    target = total // k
    nums.sort(reverse=True)                    # big first: fail fast
    if nums[0] > target: return False
    buckets = [0]*k
    def dfs(i):
        if i == len(nums): return True
        for b in range(k):
            if buckets[b] + nums[i] <= target:
                buckets[b] += nums[i]
                if dfs(i + 1): return True
                buckets[b] -= nums[i]
            if buckets[b] == 0: break          # symmetry: all empty buckets are the same
        return False
    return dfs(0)
chk("698.a", canPartitionKSubsets([4,3,2,3,5,2,1],4), True)
chk("698.b", canPartitionKSubsets([1,2,3,4],3), False)
bad=0
def bf698(a,k):
    tot=sum(a)
    if tot%k: return False
    t=tot//k
    n=len(a)
    from functools import lru_cache
    @lru_cache(None)
    def go(mask, cur, done):
        if done==k: return True
        if cur==t: return go(mask,0,done+1)
        for i in range(n):
            if not (mask>>i&1) and cur+a[i]<=t:
                if go(mask|1<<i, cur+a[i], done): return True
        return False
    return go(0,0,0)
for _ in range(600):
    a=[random.randint(1,6) for _ in range(random.randint(1,8))]; k=random.randint(1,4)
    if canPartitionKSubsets(a[:],k)!=bf698(tuple(a),k): bad+=1
chk("698.random-vs-bruteforce", bad, 0)

# ---------- 797 All Paths From Source to Target ----------
def allPathsSourceTarget(graph):
    n = len(graph); res = []; path = [0]
    def dfs(u):
        if u == n - 1: res.append(path[:]); return
        for v in graph[u]:
            path.append(v); dfs(v); path.pop()
    dfs(0)
    return res
chk("797.a", norm(allPathsSourceTarget([[1,2],[3],[3],[]])), norm([[0,1,3],[0,2,3]]))
chk("797.b", norm(allPathsSourceTarget([[4,3,1],[3,2,4],[3],[4],[]])),
    norm([[0,4],[0,3,4],[0,1,3,4],[0,1,2,3,4],[0,1,4]]))

# ---------- 980 Unique Paths III ----------
def uniquePathsIII(grid):
    R, C = len(grid), len(grid[0])
    empty = sum(row.count(0) for row in grid) + 1      # +1 for the start square
    sr = sc = 0
    for r in range(R):
        for c in range(C):
            if grid[r][c] == 1: sr, sc = r, c
    res = 0
    def dfs(r, c, remaining):
        nonlocal res
        if not (0 <= r < R and 0 <= c < C) or grid[r][c] == -1: return
        if grid[r][c] == 2:
            if remaining == 0: res += 1
            return
        tmp = grid[r][c]; grid[r][c] = -1
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            dfs(r+dr, c+dc, remaining - 1)
        grid[r][c] = tmp
    dfs(sr, sc, empty)
    return res
chk("980.a", uniquePathsIII([[1,0,0,0],[0,0,0,0],[0,0,2,-1]]), 2)
chk("980.b", uniquePathsIII([[1,0,0,0],[0,0,0,0],[0,0,0,2]]), 4)
chk("980.c", uniquePathsIII([[0,1],[2,0]]), 0)

print(f"\n  backtracking: {sum(g for _,g in OK)}/{len(OK)} checks pass")
assert all(g for _,g in OK), "FAILURES ABOVE"
