# Coverage lesson: the binary trie for maximum XOR

*New (Dec 2026). Covers Striver A2Z step 17 (maximum XOR of two numbers; maximum XOR with an element from an array) and connects today's bit lesson to the trie from Day 26. Attempt the "Before you read" box first.*

## 1. The idea

> **Before you read.** You want `max(x ^ y)` over pairs from a list of 31-bit numbers. XOR is largest when the highest bits differ. Given x, if you could ask "is there a y whose bit 30 differs from x's?", then the same for bit 29 among those, and so on, how many questions would you need per x?

Store every number as a 31-bit string, most significant bit first, in a trie with two children per node (0 and 1). For a query x, walk from the top bit down and at each level take the child **opposite** to x's bit if it exists, otherwise the same bit. Each opposite step sets that bit of the result.

**Why greedy is right:** bit k is worth more than all lower bits together (2^k > 2^k - 1). So any choice that sets bit k beats every choice that does not, whatever happens below; taking the opposite child whenever it exists is optimal level by level.

```python
B = 31                                    # values below 2^31

class XorTrie:
    def __init__(self):
        self.kids = [[0, 0]]              # node 0 is the root; 0 also means "no child"
    def insert(self, x):
        node = 0
        for k in range(B - 1, -1, -1):
            b = (x >> k) & 1
            if not self.kids[node][b]:
                self.kids.append([0, 0])
                self.kids[node][b] = len(self.kids) - 1
            node = self.kids[node][b]
    def best(self, x):                    # max x ^ y over inserted y; the trie must be non-empty
        node, res = 0, 0
        for k in range(B - 1, -1, -1):
            b = (x >> k) & 1
            if self.kids[node][1 - b]:
                res |= 1 << k
                node = self.kids[node][1 - b]
            else:
                node = self.kids[node][b]
        return res

def max_xor_pair(nums):                   # LeetCode 421
    t = XorTrie()
    t.insert(nums[0])
    best = 0
    for x in nums[1:]:
        best = max(best, t.best(x))
        t.insert(x)
    return best
```

O(n * B) time and up to n * B nodes. Storing children in flat lists (as above) instead of dictionaries matters in Python: it is several times faster and smaller.

## 2. Queries with a limit (LeetCode 1707)

Each query (x, m) asks for `max(x ^ y)` over array values y <= m, or -1. Answer the queries **offline**: sort the array, sort the queries by m, and before answering a query insert every value <= m. Then the trie holds exactly the allowed values. O((n + q) * B + sorting).

This "sort the queries, grow the structure" move is general: whenever a query restricts which elements count by a threshold, sort both and sweep.

## 3. When not to use a trie

For the pair problem there is also a hash-set method: build the answer bit by bit from the top, keep the set of prefixes of every number, and check whether `candidate ^ p` is in the set for some prefix p. Same O(n * B), less memory. Mention it if asked for alternatives.

## Traps

- Walking from the least significant bit: the greedy argument needs the most significant bit first.
- Querying before inserting anything: decide whether a single element pairs with itself (it gives 0) and insert accordingly.
- Using fewer bits than the values need (for values up to 10^9, 30 bits are enough; 2^30 > 10^9).

## Practice

Today's Striver A2Z bank (maximum XOR of two numbers, maximum XOR with an element from an array). Then, from a blank editor, re-derive the greedy argument in two sentences before coding each.
