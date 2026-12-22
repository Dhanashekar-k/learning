"""VERIFY: linked lists / design doc."""
import random
from collections import OrderedDict, defaultdict
OK=[]
def chk(n,g,w):
    ok=g==w; OK.append((n,ok))
    if not ok: print(f"  FAIL {n}: got {g!r} want {w!r}")

class ListNode:
    def __init__(self, val=0, next=None): self.val=val; self.next=next
def build(a):
    h=None
    for v in reversed(a): h=ListNode(v,h)
    return h
def unroll(h, cap=10000):
    out=[]
    while h and cap: out.append(h.val); h=h.next; cap-=1
    return out

# ---------- 206 Reverse Linked List ----------
def reverseList(head):
    prev = None
    while head:
        nxt = head.next        # save BEFORE overwriting
        head.next = prev
        prev = head
        head = nxt
    return prev
chk("206.a", unroll(reverseList(build([1,2,3,4,5]))), [5,4,3,2,1])
chk("206.b", unroll(reverseList(build([1,2]))), [2,1])
chk("206.c", unroll(reverseList(None)), [])
def reverseList_rec(head):
    if not head or not head.next: return head
    new_head = reverseList_rec(head.next)
    head.next.next = head          # the node after me points back at me
    head.next = None
    return new_head
chk("206.rec", unroll(reverseList_rec(build([1,2,3,4,5]))), [5,4,3,2,1])

# ---------- 92 Reverse Linked List II ----------
def reverseBetween(head, left, right):
    dummy = ListNode(0, head)
    prev = dummy
    for _ in range(left - 1): prev = prev.next     # node before the sublist
    cur = prev.next
    for _ in range(right - left):                 # head-insertion, right-left times
        nxt = cur.next
        cur.next = nxt.next
        nxt.next = prev.next
        prev.next = nxt
    return dummy.next
chk("92.a", unroll(reverseBetween(build([1,2,3,4,5]),2,4)), [1,4,3,2,5])
chk("92.b", unroll(reverseBetween(build([5]),1,1)), [5])
chk("92.c", unroll(reverseBetween(build([1,2,3]),1,3)), [3,2,1])
bad=0
for _ in range(2000):
    n=random.randint(1,7); a=list(range(n))
    l=random.randint(1,n); r=random.randint(l,n)
    want=a[:l-1]+a[l-1:r][::-1]+a[r:]
    if unroll(reverseBetween(build(a),l,r))!=want: bad+=1
chk("92.random", bad, 0)

# ---------- 25 Reverse Nodes in k-Group ----------
def reverseKGroup(head, k):
    # count first: only reverse a FULL group
    node = head; count = 0
    while node and count < k: node = node.next; count += 1
    if count < k: return head            # fewer than k left: leave as-is
    prev = reverseKGroup(node, k)        # reversed tail
    cur = head
    for _ in range(k):
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt
    return prev
chk("25.a", unroll(reverseKGroup(build([1,2,3,4,5]),2)), [2,1,4,3,5])
chk("25.b", unroll(reverseKGroup(build([1,2,3,4,5]),3)), [3,2,1,4,5])
chk("25.c", unroll(reverseKGroup(build([1]),1)), [1])
bad=0
for _ in range(2000):
    n=random.randint(1,9); k=random.randint(1,n); a=list(range(n))
    want=[]
    for i in range(0,n,k):
        blk=a[i:i+k]
        want += blk[::-1] if len(blk)==k else blk
    if unroll(reverseKGroup(build(a),k))!=want: bad+=1
chk("25.random", bad, 0)
def reverseKGroup_iter(head, k):
    dummy = ListNode(0, head); grp_prev = dummy
    while True:
        kth = grp_prev
        for _ in range(k):
            kth = kth.next
            if not kth: return dummy.next
        grp_next = kth.next
        prev, cur = grp_next, grp_prev.next
        while cur is not grp_next:
            nxt = cur.next; cur.next = prev; prev = cur; cur = nxt
        tmp = grp_prev.next          # old head becomes the group's tail
        grp_prev.next = kth
        grp_prev = tmp
bad=0
for _ in range(2000):
    n=random.randint(1,9); k=random.randint(1,n); a=list(range(n))
    want=[]
    for i in range(0,n,k):
        blk=a[i:i+k]; want += blk[::-1] if len(blk)==k else blk
    if unroll(reverseKGroup_iter(build(a),k))!=want: bad+=1
chk("25.iterative-random", bad, 0)

# ---------- 21 Merge Two Sorted Lists ----------
def mergeTwoLists(l1, l2):
    dummy = tail = ListNode()
    while l1 and l2:
        if l1.val <= l2.val: tail.next = l1; l1 = l1.next
        else: tail.next = l2; l2 = l2.next
        tail = tail.next
    tail.next = l1 or l2              # attach whatever remains
    return dummy.next
chk("21.a", unroll(mergeTwoLists(build([1,2,4]),build([1,3,4]))), [1,1,2,3,4,4])
chk("21.b", unroll(mergeTwoLists(None,None)), [])
chk("21.c", unroll(mergeTwoLists(None,build([0]))), [0])

# ---------- 2 Add Two Numbers ----------
def addTwoNumbers(l1, l2):
    dummy = tail = ListNode(); carry = 0
    while l1 or l2 or carry:                    # carry keeps the loop alive
        s = carry
        if l1: s += l1.val; l1 = l1.next
        if l2: s += l2.val; l2 = l2.next
        carry, d = divmod(s, 10)
        tail.next = ListNode(d); tail = tail.next
    return dummy.next
chk("2.a", unroll(addTwoNumbers(build([2,4,3]),build([5,6,4]))), [7,0,8])
chk("2.b", unroll(addTwoNumbers(build([0]),build([0]))), [0])
chk("2.c", unroll(addTwoNumbers(build([9,9,9,9,9,9,9]),build([9,9,9,9]))), [8,9,9,9,0,0,0,1])
bad=0
def gen_num(maxlen=6):
    """LC 2 forbids leading zeros: the LAST list element (most significant) != 0
       unless the whole number is the single digit 0."""
    n = random.randint(1, maxlen)
    if n == 1: return [random.randint(0, 9)]
    return [random.randint(0, 9) for _ in range(n - 1)] + [random.randint(1, 9)]
for _ in range(3000):
    a = gen_num(); b = gen_num()
    va=int("".join(map(str,reversed(a)))); vb=int("".join(map(str,reversed(b))))
    want=[int(c) for c in str(va+vb)][::-1]
    if unroll(addTwoNumbers(build(a),build(b)))!=want: bad+=1
chk("2.random", bad, 0)

# ---------- 141 / 142 Linked List Cycle ----------
def hasCycle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next; fast = fast.next.next
        if slow is fast: return True
    return False
def detectCycle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next; fast = fast.next.next
        if slow is fast:
            p = head
            while p is not slow: p = p.next; slow = slow.next
            return p
    return None
def make_cycle(a, pos):
    h=build(a)
    if not h: return None
    nodes=[]; n=h
    while n: nodes.append(n); n=n.next
    if pos>=0: nodes[-1].next=nodes[pos]
    return h
chk("141.a", hasCycle(make_cycle([3,2,0,-4],1)), True)
chk("141.b", hasCycle(make_cycle([1,2],-1)), False)
chk("141.c", hasCycle(make_cycle([1],0)), True)
chk("142.a", detectCycle(make_cycle([3,2,0,-4],1)).val, 2)
chk("142.b", detectCycle(make_cycle([1,2],-1)), None)
bad=0
for _ in range(3000):
    n=random.randint(1,8); a=list(range(n)); pos=random.choice(list(range(n))+[-1])
    h=make_cycle(a,pos)
    got=detectCycle(h)
    if (got.val if got else None)!=(a[pos] if pos>=0 else None): bad+=1
chk("142.random", bad, 0)

# ---------- 876 Middle of the Linked List ----------
def middleNode(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next; fast = fast.next.next
    return slow                      # SECOND middle when the length is even
chk("876.a", unroll(middleNode(build([1,2,3,4,5]))), [3,4,5])
chk("876.b", unroll(middleNode(build([1,2,3,4,5,6]))), [4,5,6])

# ---------- 234 Palindrome Linked List ----------
def isPalindrome(head):
    slow = fast = head                       # 1. find the middle
    while fast and fast.next:
        slow = slow.next; fast = fast.next.next
    prev = None                              # 2. reverse the second half
    while slow:
        nxt = slow.next; slow.next = prev; prev = slow; slow = nxt
    left, right = head, prev                 # 3. compare
    while right:
        if left.val != right.val: return False
        left = left.next; right = right.next
    return True
chk("234.a", isPalindrome(build([1,2,2,1])), True)
chk("234.b", isPalindrome(build([1,2])), False)
chk("234.c", isPalindrome(build([1])), True)
chk("234.d", isPalindrome(build([1,2,3,2,1])), True)
bad=0
for _ in range(3000):
    a=[random.randint(0,2) for _ in range(random.randint(1,9))]
    if isPalindrome(build(a))!=(a==a[::-1]): bad+=1
chk("234.random", bad, 0)

# ---------- 19 Remove Nth Node From End ----------
def removeNthFromEnd(head, n):
    dummy = ListNode(0, head)
    fast = slow = dummy
    for _ in range(n): fast = fast.next        # gap of n
    while fast.next:
        fast = fast.next; slow = slow.next
    slow.next = slow.next.next
    return dummy.next
chk("19.a", unroll(removeNthFromEnd(build([1,2,3,4,5]),2)), [1,2,3,5])
chk("19.b", unroll(removeNthFromEnd(build([1]),1)), [])
chk("19.c", unroll(removeNthFromEnd(build([1,2]),2)), [2])
bad=0
for _ in range(3000):
    m=random.randint(1,8); a=list(range(m)); n=random.randint(1,m)
    want=a[:m-n]+a[m-n+1:]
    if unroll(removeNthFromEnd(build(a),n))!=want: bad+=1
chk("19.random", bad, 0)

# ---------- 143 Reorder List ----------
def reorderList(head):
    if not head or not head.next: return
    slow, fast = head, head.next              # first middle
    while fast and fast.next:
        slow = slow.next; fast = fast.next.next
    second = slow.next; slow.next = None      # SPLIT
    prev = None
    while second:
        nxt = second.next; second.next = prev; prev = second; second = nxt
    first, second = head, prev
    while second:                             # weave
        f, s = first.next, second.next
        first.next = second; second.next = f
        first, second = f, s
def reorder_list_of(a):
    h=build(a); reorderList(h); return unroll(h)
chk("143.a", reorder_list_of([1,2,3,4]), [1,4,2,3])
chk("143.b", reorder_list_of([1,2,3,4,5]), [1,5,2,4,3])
chk("143.c", reorder_list_of([1]), [1])
bad=0
for _ in range(3000):
    n=random.randint(1,10); a=list(range(n))
    want=[]; i,j=0,n-1
    while i<=j:
        want.append(a[i])
        if i!=j: want.append(a[j])
        i+=1; j-=1
    if reorder_list_of(a)!=want: bad+=1
chk("143.random", bad, 0)

# ---------- 328 Odd Even Linked List ----------
def oddEvenList(head):
    if not head or not head.next: return head
    odd = head; even = head.next; even_head = even
    while even and even.next:
        odd.next = even.next; odd = odd.next
        even.next = odd.next; even = even.next
    odd.next = even_head
    return head
chk("328.a", unroll(oddEvenList(build([1,2,3,4,5]))), [1,3,5,2,4])
chk("328.b", unroll(oddEvenList(build([2,1,3,5,6,4,7]))), [2,3,6,7,1,5,4])

# ---------- 61 Rotate List ----------
def rotateRight(head, k):
    if not head or not head.next or k == 0: return head
    n = 1; tail = head
    while tail.next: tail = tail.next; n += 1
    k %= n
    if k == 0: return head
    tail.next = head                     # close the ring
    steps = n - k
    new_tail = head
    for _ in range(steps - 1): new_tail = new_tail.next
    new_head = new_tail.next
    new_tail.next = None                 # open it again
    return new_head
chk("61.a", unroll(rotateRight(build([1,2,3,4,5]),2)), [4,5,1,2,3])
chk("61.b", unroll(rotateRight(build([0,1,2]),4)), [2,0,1])
bad=0
for _ in range(3000):
    n=random.randint(1,8); a=list(range(n)); k=random.randint(0,12)
    kk=k%n; want=a[n-kk:]+a[:n-kk]
    if unroll(rotateRight(build(a),k))!=want: bad+=1
chk("61.random", bad, 0)

# ---------- 160 Intersection of Two Linked Lists ----------
def getIntersectionNode(headA, headB):
    a, b = headA, headB
    while a is not b:                     # both walk A then B: equal total length
        a = a.next if a else headB
        b = b.next if b else headA
    return a
common = build([8,4,5])
A = build([4,1]); n=A
while n.next: n=n.next
n.next = common
B = build([5,6,1]); n=B
while n.next: n=n.next
n.next = common
chk("160.a", getIntersectionNode(A,B).val, 8)
chk("160.b", getIntersectionNode(build([2,6,4]), build([1,5])), None)

# ---------- 148 Sort List ----------
def sortList(head):
    if not head or not head.next: return head
    slow, fast = head, head.next          # first middle -> guarantees a real split
    while fast and fast.next:
        slow = slow.next; fast = fast.next.next
    mid = slow.next; slow.next = None
    return mergeTwoLists(sortList(head), sortList(mid))
chk("148.a", unroll(sortList(build([4,2,1,3]))), [1,2,3,4])
chk("148.b", unroll(sortList(build([-1,5,3,4,0]))), [-1,0,3,4,5])
chk("148.c", unroll(sortList(None)), [])
bad=0
for _ in range(2000):
    a=[random.randint(-9,9) for _ in range(random.randint(0,10))]
    if unroll(sortList(build(a)))!=sorted(a): bad+=1
chk("148.random", bad, 0)

# ---------- 24 Swap Nodes in Pairs ----------
def swapPairs(head):
    dummy = ListNode(0, head); prev = dummy
    while prev.next and prev.next.next:
        a = prev.next; b = a.next
        a.next = b.next; b.next = a; prev.next = b
        prev = a
    return dummy.next
chk("24.a", unroll(swapPairs(build([1,2,3,4]))), [2,1,4,3])
chk("24.b", unroll(swapPairs(build([1,2,3]))), [2,1,3])
chk("24.c", unroll(swapPairs(None)), [])

# ---------- 83 Remove Duplicates from Sorted List ----------
def deleteDuplicates(head):
    cur = head
    while cur and cur.next:
        if cur.next.val == cur.val: cur.next = cur.next.next
        else: cur = cur.next
    return head
chk("83.a", unroll(deleteDuplicates(build([1,1,2]))), [1,2])
chk("83.b", unroll(deleteDuplicates(build([1,1,2,3,3]))), [1,2,3])

# ---------- 138 Copy List with Random Pointer ----------
class RNode:
    def __init__(self, x, next=None, random=None): self.val=x; self.next=next; self.random=random
def copyRandomList(head):
    if not head: return None
    old = head                                   # 1. interleave copies
    while old:
        old.next = RNode(old.val, old.next)
        old = old.next.next
    old = head                                   # 2. wire the randoms
    while old:
        if old.random: old.next.random = old.random.next
        old = old.next.next
    old = head; new_head = head.next             # 3. unweave
    while old:
        nxt = old.next
        old.next = nxt.next
        nxt.next = nxt.next.next if nxt.next else None
        old = old.next
    return new_head
def build_rnd(vals, rnds):
    nodes=[RNode(v) for v in vals]
    for i in range(len(nodes)-1): nodes[i].next=nodes[i+1]
    for i,r in enumerate(rnds):
        nodes[i].random = nodes[r] if r is not None else None
    return nodes[0] if nodes else None
def dump_rnd(h):
    nodes=[]; n=h
    while n: nodes.append(n); n=n.next
    idx={id(x):i for i,x in enumerate(nodes)}
    return [(x.val, idx.get(id(x.random))) for x in nodes]
src=build_rnd([7,13,11,10,1],[None,0,4,2,0])
cp=copyRandomList(src)
chk("138.a", dump_rnd(cp), [(7,None),(13,0),(11,4),(10,2),(1,0)])
chk("138.orig-restored", dump_rnd(src), [(7,None),(13,0),(11,4),(10,2),(1,0)])
chk("138.empty", copyRandomList(None), None)
bad=0
for _ in range(2000):
    n=random.randint(1,7); vals=[random.randint(0,9) for _ in range(n)]
    rnds=[random.choice(list(range(n))+[None]) for _ in range(n)]
    s=build_rnd(vals,rnds); want=dump_rnd(s)
    c=copyRandomList(s)
    if dump_rnd(c)!=want or dump_rnd(s)!=want: bad+=1
    # deep-copy check: no node shared
    a=[]; x=s
    while x: a.append(id(x)); x=x.next
    b=[]; x=c
    while x: b.append(id(x)); x=x.next
    if set(a)&set(b): bad+=1
chk("138.random-deep", bad, 0)

# ---------- 146 LRU Cache ----------
class DLNode:
    __slots__=('k','v','prev','next')
    def __init__(self,k=0,v=0): self.k=k; self.v=v; self.prev=None; self.next=None
class LRUCache:
    def __init__(self, capacity):
        self.cap = capacity; self.m = {}
        self.head = DLNode(); self.tail = DLNode()      # sentinels
        self.head.next = self.tail; self.tail.prev = self.head
    def _remove(self, n):
        n.prev.next = n.next; n.next.prev = n.prev
    def _add_front(self, n):
        n.next = self.head.next; n.prev = self.head
        self.head.next.prev = n; self.head.next = n
    def get(self, key):
        if key not in self.m: return -1
        n = self.m[key]; self._remove(n); self._add_front(n)
        return n.v
    def put(self, key, value):
        if key in self.m:
            n = self.m[key]; n.v = value
            self._remove(n); self._add_front(n); return
        if len(self.m) == self.cap:
            lru = self.tail.prev
            self._remove(lru); del self.m[lru.k]
        n = DLNode(key, value); self.m[key] = n; self._add_front(n)
c=LRUCache(2); c.put(1,1); c.put(2,2)
chk("146.a", c.get(1), 1); c.put(3,3)
chk("146.b", c.get(2), -1); c.put(4,4)
chk("146.c", (c.get(1), c.get(3), c.get(4)), (-1,3,4))
# differential against OrderedDict
class LRURef:
    def __init__(self,cap): self.cap=cap; self.d=OrderedDict()
    def get(self,k):
        if k not in self.d: return -1
        self.d.move_to_end(k); return self.d[k]
    def put(self,k,v):
        if k in self.d: self.d.move_to_end(k)
        self.d[k]=v
        if len(self.d)>self.cap: self.d.popitem(last=False)
bad=0
for _ in range(600):
    cap=random.randint(1,4); a=LRUCache(cap); b=LRURef(cap)
    for _ in range(40):
        if random.random()<0.5:
            k=random.randint(0,5)
            if a.get(k)!=b.get(k): bad+=1; break
        else:
            k=random.randint(0,5); v=random.randint(0,99)
            a.put(k,v); b.put(k,v)
chk("146.random-vs-orderdict", bad, 0)

class LRUCacheSimple:
    """the OrderedDict one-liner version"""
    def __init__(self, capacity): self.cap=capacity; self.d=OrderedDict()
    def get(self, key):
        if key not in self.d: return -1
        self.d.move_to_end(key); return self.d[key]
    def put(self, key, value):
        if key in self.d: self.d.move_to_end(key)
        self.d[key] = value
        if len(self.d) > self.cap: self.d.popitem(last=False)
c=LRUCacheSimple(2); c.put(1,1); c.put(2,2); c.get(1); c.put(3,3)
chk("146.simple", (c.get(2), c.get(1), c.get(3)), (-1,1,3))

# ---------- 460 LFU Cache ----------
class LFUCache:
    def __init__(self, capacity):
        self.cap = capacity
        self.val = {}; self.freq = {}
        self.buckets = defaultdict(OrderedDict)   # freq -> {key: None}, LRU order
        self.minf = 0
    def _bump(self, key):
        f = self.freq[key]
        del self.buckets[f][key]
        if not self.buckets[f]:
            del self.buckets[f]
            if self.minf == f: self.minf += 1
        self.freq[key] = f + 1
        self.buckets[f+1][key] = None
    def get(self, key):
        if key not in self.val: return -1
        self._bump(key); return self.val[key]
    def put(self, key, value):
        if self.cap == 0: return
        if key in self.val:
            self.val[key] = value; self._bump(key); return
        if len(self.val) == self.cap:
            k, _ = self.buckets[self.minf].popitem(last=False)   # LFU, then LRU
            if not self.buckets[self.minf]: del self.buckets[self.minf]
            del self.val[k]; del self.freq[k]
        self.val[key] = value; self.freq[key] = 1
        self.buckets[1][key] = None
        self.minf = 1
c=LFUCache(2); c.put(1,1); c.put(2,2)
chk("460.a", c.get(1), 1); c.put(3,3)
chk("460.b", c.get(2), -1)
chk("460.c", c.get(3), 3); c.put(4,4)
chk("460.d", (c.get(1), c.get(3), c.get(4)), (-1,3,4))
chk("460.zero", LFUCache(0).get(0), -1)

# ---------- 380 Insert Delete GetRandom O(1) ----------
class RandomizedSet:
    def __init__(self): self.a = []; self.pos = {}
    def insert(self, val):
        if val in self.pos: return False
        self.pos[val] = len(self.a); self.a.append(val); return True
    def remove(self, val):
        if val not in self.pos: return False
        i = self.pos[val]; last = self.a[-1]
        self.a[i] = last; self.pos[last] = i      # move the tail into the hole
        self.a.pop(); del self.pos[val]
        return True
    def getRandom(self): return random.choice(self.a)
rs=RandomizedSet()
chk("380.a", rs.insert(1), True)
chk("380.b", rs.remove(2), False)
chk("380.c", rs.insert(2), True)
chk("380.d", rs.getRandom() in (1,2), True)
chk("380.e", rs.remove(1), True)
chk("380.f", rs.insert(2), False)
chk("380.g", rs.getRandom(), 2)
bad=0
for _ in range(500):
    r=RandomizedSet(); ref=set()
    for _ in range(60):
        v=random.randint(0,6)
        if random.random()<0.5:
            if r.insert(v)!=(v not in ref): bad+=1; break
            ref.add(v)
        else:
            if r.remove(v)!=(v in ref): bad+=1; break
            ref.discard(v)
        if sorted(r.a)!=sorted(ref): bad+=1; break
chk("380.random-vs-set", bad, 0)

# ---------- 208 Implement Trie ----------
class Trie:
    def __init__(self): self.root = {}
    def insert(self, word):
        node = self.root
        for c in word: node = node.setdefault(c, {})
        node['$'] = True                       # end-of-word marker
    def _walk(self, s):
        node = self.root
        for c in s:
            if c not in node: return None
            node = node[c]
        return node
    def search(self, word):
        n = self._walk(word); return n is not None and '$' in n
    def startsWith(self, prefix): return self._walk(prefix) is not None
t=Trie(); t.insert("apple")
chk("208.a", t.search("apple"), True)
chk("208.b", t.search("app"), False)
chk("208.c", t.startsWith("app"), True)
t.insert("app")
chk("208.d", t.search("app"), True)

# ---------- 211 Design Add and Search Words ----------
class WordDictionary:
    def __init__(self): self.root = {}
    def addWord(self, word):
        node = self.root
        for c in word: node = node.setdefault(c, {})
        node['$'] = True
    def search(self, word):
        def dfs(node, i):
            if i == len(word): return '$' in node
            c = word[i]
            if c == '.':
                return any(dfs(child, i+1) for k, child in node.items() if k != '$')
            return c in node and dfs(node[c], i+1)
        return dfs(self.root, 0)
wd=WordDictionary()
for w in ["bad","dad","mad"]: wd.addWord(w)
chk("211.a", wd.search("pad"), False)
chk("211.b", wd.search("bad"), True)
chk("211.c", wd.search(".ad"), True)
chk("211.d", wd.search("b.."), True)
chk("211.e", wd.search("b"), False)
chk("211.f", wd.search("...."), False)

# ---------- 1603 Design Parking System ----------
class ParkingSystem:
    def __init__(self, big, medium, small): self.slots = [0, big, medium, small]
    def addCar(self, carType):
        if self.slots[carType] == 0: return False
        self.slots[carType] -= 1; return True
ps=ParkingSystem(1,1,0)
chk("1603.a", [ps.addCar(1), ps.addCar(2), ps.addCar(3), ps.addCar(1)], [True,True,False,False])

# ---------- 355 Design Twitter ----------
import heapq, itertools
class Twitter:
    def __init__(self):
        self.time = itertools.count()
        self.tweets = defaultdict(list)      # user -> [(-time, tweetId)]
        self.follows = defaultdict(set)
    def postTweet(self, userId, tweetId):
        self.tweets[userId].append((-next(self.time), tweetId))
    def getNewsFeed(self, userId):
        users = self.follows[userId] | {userId}
        pool = heapq.merge(*(reversed(self.tweets[u]) for u in users))
        return [tid for _, tid in itertools.islice(pool, 10)]
    def follow(self, followerId, followeeId): self.follows[followerId].add(followeeId)
    def unfollow(self, followerId, followeeId): self.follows[followerId].discard(followeeId)
tw=Twitter(); tw.postTweet(1,5)
chk("355.a", tw.getNewsFeed(1), [5])
tw.follow(1,2); tw.postTweet(2,6)
chk("355.b", tw.getNewsFeed(1), [6,5])
tw.unfollow(1,2)
chk("355.c", tw.getNewsFeed(1), [5])

# ---------- 706 Design HashMap ----------
class MyHashMap:
    def __init__(self, size=1009):
        self.size = size
        self.buckets = [[] for _ in range(size)]      # separate chaining
    def put(self, key, value):
        b = self.buckets[key % self.size]
        for i, (k, _) in enumerate(b):
            if k == key: b[i] = (key, value); return
        b.append((key, value))
    def get(self, key):
        for k, v in self.buckets[key % self.size]:
            if k == key: return v
        return -1
    def remove(self, key):
        b = self.buckets[key % self.size]
        for i, (k, _) in enumerate(b):
            if k == key: b.pop(i); return
hm=MyHashMap(); hm.put(1,1); hm.put(2,2)
chk("706.a", (hm.get(1), hm.get(3)), (1,-1))
hm.put(2,1)
chk("706.b", hm.get(2), 1); hm.remove(2)
chk("706.c", hm.get(2), -1)
bad=0
for _ in range(400):
    m=MyHashMap(17); ref={}
    for _ in range(60):
        k=random.randint(0,50); op=random.random()
        if op<0.4: v=random.randint(0,9); m.put(k,v); ref[k]=v
        elif op<0.7: m.remove(k); ref.pop(k,None)
        else:
            if m.get(k)!=ref.get(k,-1): bad+=1; break
chk("706.random-vs-dict", bad, 0)

print(f"\n  linked lists / design: {sum(g for _,g in OK)}/{len(OK)} checks pass")
assert all(g for _,g in OK), "FAILURES ABOVE"
