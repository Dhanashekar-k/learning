# 19 — Tries (Prefix Trees)

> A trie is not "a tree of characters". It is **the shape of a set of strings once you make
> the shared prefixes explicit**. Every distinct prefix in the set becomes exactly one node;
> the edge labels along a root-to-node path spell that prefix. Nothing else is stored.
>
> The consequence that everything else in this file follows from: **the path is the key.**
> A node holds no string. `search("apple")` never compares `"apple"` to anything — it walks
> five edges. That is why the cost is `len(word)` and why the number of stored words does not
> appear in the time bound at all.
>
> The two things people get wrong: they state trie complexity in terms of `n` (there is no
> `n`), and they never learn the **binary trie** — the same structure over `{0,1}` with fixed
> depth, which is the whole answer to a family of XOR problems that look impossible otherwise.

---

## Recognition card

**Structure in one line:** a rooted tree whose edges are labelled with characters; the set of
root-to-node paths is exactly the set of distinct prefixes of the stored keys, and a boolean
(or payload) on a node says "a key ends here".

**The invariant:**
> For every string `s`, there is **at most one** node reachable by spelling `s` from the root,
> and that node exists **iff** `s` is a prefix of at least one stored key. That node
> represents *the whole set of keys with prefix `s`* — and nothing else.

**Signals in the problem statement**
- "prefix", "starts with", "autocomplete", "search suggestions", "shortest root"
- a **dictionary of words** plus **many queries** against it
- "words that can be built one character at a time"
- match words against a **grid / stream / another string**, many words at once
- **lexicographically smallest / k-th** among words sharing a prefix
- **maximum / minimum / count of XOR over pairs** → *binary* trie (fixed-width bit strings)

**Anti-signals** — look like tries, aren't
| Phrase | What it actually is |
|---|---|
| "does this exact word exist" (only) | hash set — same O(L), 7× faster in CPython, 7× less memory |
| "longest common prefix of *all* strings" (LC 14) | vertical scan / `zip(*strs)` — O(1) space, 3 lines |
| "find a pattern **inside** a text"; "longest common **substring**" | KMP / Z / rolling hash / suffix automaton — this file is prefixes, not substrings |
| "match *many* patterns inside one text, streaming" | Aho–Corasick = trie **plus failure links** — the links are the algorithm |
| "words **ending** with X" | trie of *reversed* words — the reversal is the whole trick |
| "group anagrams" | sorted-key hash map |

**Cost table** — `L` = key length, `Σ` = alphabet size, `N` = number of trie nodes.
Note what is missing: **`n`, the number of keys.**

| Operation | Cost | Reason |
|---|---|---|
| `insert(w)` | Θ(L) | one child lookup + ≤1 allocation per character; never a search among stored keys |
| `search(w)` | Θ(L) | the characters *determine* the path — there is nothing to compare against |
| `startsWith(p)` | Θ(\|p\|) | stop at the node; its existence already answers the question |
| all keys with prefix `p` | Θ(\|p\| + output size) | walk to the node, then DFS the subtree; every visited node contributes output |
| k smallest with prefix `p` | Θ(\|p\|) with cached tops | the answer is precomputed at build time (Pattern 6) |
| `delete(w)` | Θ(L) | walk down, unlink empty nodes on the way back up |
| space | Θ(N) nodes, N ≤ 1 + Σ\|wᵢ\| | one node per **distinct prefix**; equality iff no two keys share a prefix |
| wildcard `.` search, k dots | O(min(N, Σᵏ·L)) | each dot forks over ≤Σ children; the DFS never revisits a node |
| binary trie, max-XOR | Θ(B) per query, B = bit width | fixed depth: exactly one node per bit level |

**Template skeleton**
```
node = root                      # invariant: node ⟺ the prefix spelled so far
for ch in key:                   # each character is one edge, one step
    node = node.children[ch]     # (insert: create the child if absent)
    ...                          # (payload: update aggregates on the way down)
node.is_word = True              # only the LAST node is marked — the path is the key
                                 #
                                 # query = the same walk; a missing child means
                                 #   "no key has this prefix" → stop immediately
                                 # subtree question = walk to the node, DFS below it
```

---

## Trick index

The inventory of *moves*. Scan this page when stuck; each line is meant to fire on its cue.

1. **State the cost as Θ(L), never in `n`** — reach for it the moment you are about to say "a
   trie makes lookup O(1) instead of O(n)". Hashing a string reads all L characters too; the
   trie's win is prefix queries and order, not exact lookup.
2. **Use a hash set instead of a trie** — reach for it when the *only* question is "does this
   exact key exist". Same Θ(L), measured 7× faster and 7× smaller.
3. **Sort once and `bisect`** — reach for it when the dictionary is static and the question is
   prefix-existence or top-k: a prefix is a contiguous range in sorted order (measured 0.0013 s
   against the trie's 0.0008 s, at zero extra memory).
4. **Build the trie over *reversed* words** — reach for it on "ends with", "longest common
   suffix", or matching a stream that only ever grows on the right.
5. **Keep `children` as a `dict`, not a `[None] * 26` array** — reach for it by default in
   Python, and always when the alphabet is not fixed lowercase (digits, unicode, path segments,
   whole words). The array charges 264 B whether you use 1 slot or 26, and 96% of nodes have
   at most two children.
6. **Bare nested dicts with a sentinel key** (`node = node.setdefault(ch, {})`, then
   `node[END] = True`) — reach for it under contest time pressure: the shortest trie to type,
   and usually the smallest of the three representations in CPython.
7. **Put `__slots__ = ('children', 'is_word')` on the node class** — reach for it whenever the
   dictionary is large; a plain class adds ~296 B of instance `__dict__` per node, which is
   13 MB of pure waste on a 13k-word corpus.
8. **Refuse `defaultdict` for `children`** — reach for this rule every time you write a *query*
   walk: `node[ch]` autovivifies, so a failed lookup silently creates a phantom branch, mutates
   the structure, and makes later queries lie.
9. **Factor the walk into `_walk(s) -> node | None`** — reach for it as soon as two operations
   differ only in what they inspect on arrival: `startsWith` is "did you arrive at all",
   `search` is "is the arrival point flagged".
10. **Mark the terminal flag on the last node only** — reach for it whenever you are tempted to
    test `len(node.children) == 0` for "is this a word". A key that is a proper prefix of
    another key ends at an *internal* node, so the leaf test is a wrong answer, not a shortcut.
11. **Keep `words` and `below` counters on every node** — reach for it when duplicates are
    allowed, when `countWordsStartingWith(p)` must be Θ(|p|) instead of a subtree DFS, or when
    you need an exact `erase`.
12. **Unlink on the way back up, and `break` at the first node with `below > 0`** — reach for
    it when implementing `delete`; that break *is* the correctness argument, since a live
    descendant means every ancestor is live (delete `card`, keep `car`).
13. **Normalise keys at the API boundary, never inside the walk** — reach for it on case- or
    accent-insensitive matching; per-character normalisation breaks lockstep the moment it
    changes length (`'ß' → 'ss'`).
14. **Make the DFS state `(node, i)`** — reach for it the moment the query stops being a key
    and becomes a *pattern*: a fixed character is a forced move into one child, a wildcard is a
    loop over every child.
15. **Test `i == len(pattern)` in the base case and return `node.is_word` there** — reach for
    it whenever a pattern match must have the same length as the key; it is what makes
    `search("ba")` and `search("bad.")` both False with no special case.
16. **`any(...)` over the children, with short-circuit** — reach for it when the question is
    existential. **Drop the short-circuit and sum instead** — reach for that the moment the
    question becomes "how many match", which is the most commonly botched twist on it.
17. **Bucket the dictionary into one trie per word length** — reach for it when `.` cannot
    change length and you want an O(1) rejection; guard with `if len(w) not in self.roots`
    *before* indexing, or a `defaultdict` leaks a root per distinct query length.
18. **Carry an edit budget through the wildcard DFS** (match costs 0, substitute/insert/delete
    costs 1, prune at < 0) — reach for it on fuzzy dictionary search; the trie makes it
    feasible because one failed character kills a whole subtree at once.
19. **Require `used_edit is True` at the base case** — reach for it when the problem says
    **exactly** one difference rather than at most one (LC 676); that single clause is the
    difference between the right answer and the standard wrong one.
20. **Stop and memoise over `(node, index)`** — reach for it when the wildcard is `*`
    (zero-or-more) rather than `.`; `*` decouples the pattern index from the trie depth, so
    lockstep is gone and plain DFS is no longer sound.
21. **Step into a child only if that child is itself a word** — reach for it when the property
    is *prefix-closed* ("can be built one character at a time", "every prefix is also a word").
    The constraint goes into the traversal, so nothing invalid is generated and nothing needs
    filtering.
22. **Check prefix-closure before pushing a constraint into the traversal** — reach for it as
    the legality test: `catsdog` valid while `catsdo` is not (LC 472, LC 139) means the valid
    set is *not* connected through the root, and a restricted DFS silently under-reports.
23. **Apply the objective at every visited node, not via traversal order**
    (`len(path) > len(best) or (len(path) == len(best) and path < best)`) — reach for it
    whenever there is a tie-break. Relying on "DFS in sorted order visits the smallest first"
    needs sorted children *and* reversed pushes, and `>=` silently keeps the later equal-length
    word.
24. **Return at the first terminal on the walk** — reach for it on "the shortest dictionary key
    that is a prefix of this query" (LC 648); terminals appear along a path in increasing
    length order, so no `min` and no candidate list is needed.
25. **Keep walking and remember the last terminal** — reach for it on "longest matching
    prefix": IP routing tables, phone-plan billing, longest registered code. Same walk,
    opposite exit rule, two lines' difference.
26. **Count the terminals along the walk** — reach for it on "how many dictionary keys are
    prefixes of `q`". Θ(|q|), and impossible for a hash set without slicing and hashing every
    prefix.
27. **Slice the query (`tok[:i+1]`) instead of rebuilding the string from edge labels** —
    reach for it whenever the answer *is* the walked prefix; it is already materialised, and
    `append`/`join` only adds an off-by-one to get wrong.
28. **`for ... else`** — reach for it when "the loop finished without taking either exit" is a
    real third case (walked the whole query, never hit a terminal); `else` runs precisely when
    no `break` fired, and a manual flag not reset per token is a real bug.
29. **Hang a payload on every node and read it after the walk** — reach for it on "sum / count
    / max over all keys sharing this prefix": the node *is* the set of keys with that prefix,
    so a subtree aggregate is by definition the answer.
30. **Push a *delta* down the key's path, not the value** — reach for it when updates overwrite
    rather than accumulate: `δ = new − old`, applied to the `|k| + 1` nodes the insert walk
    already visits. Adding `val` instead is the single most common LC 677 failure.
31. **Keep the authoritative `key → value` dict on the side** — reach for it the moment you
    write a delta; the trie stores only aggregates and cannot recover a single key's value, so
    `old` has to live somewhere else.
32. **Apply the update to the root outside the loop** — reach for it whenever `sum("")` or the
    grand total has to be right; the loop body updates *after* stepping, so the root is
    otherwise never touched — and LC never queries `""`, so the bug ships undetected.
33. **Refuse the delta trick for `max` under decrease** — reach for this stop-sign when the
    aggregate has no inverse: lowering a key can move the maximum into a *sibling* subtree the
    path walk never visits. Sum and count are group operations; max is not.
34. **Insert in sorted order and append while `len(node.top) < k`** — reach for it on "top 3
    suggestions after each keystroke" over a static dictionary. The first k keys to pass
    through a node are by construction the k smallest under it, so there is no heap, no
    per-node sort and no comparison at all.
35. **Sort by the objective, not by the alphabet** — reach for it when top-k is by score or
    frequency: sort by `(-score, word)` first and the same `< k` rule becomes valid again,
    because "inserted in objective order" was the real precondition all along.
36. **Carry the node forward across keystrokes and let `None` propagate** — reach for it when
    the queries are the nested prefixes of one string. Restarting from the root is
    O(|q|²) steps, and resetting on failure resurrects dead prefixes (`["havana"]` against
    `"tatiana"` must be seven empty lists).
37. **Index keys as `suffix + '#' + word`** — reach for it when one query constrains both a
    prefix and a suffix (LC 745); a single walk then enforces both.
38. **Pair the DFS state with a trie node** — reach for it when you are enumerating paths in
    one space (grid, board, graph) *and* matching them against many target sequences. The path
    and the trie node must spell the same string, and a missing child kills the whole branch in
    one dict lookup.
39. **Pass the *parent* dict into the DFS, not the node** — reach for it when you intend to
    prune, because unlinking an edge needs a handle on the parent. It is why the template looks
    one level "off" compared with a plain grid DFS.
40. **Store the word itself at the terminal instead of a boolean** — reach for it when a match
    must be *reported*: `out.append(word)` costs one reference and removes the `path` list you
    would otherwise thread through the recursion with matching `append`/`pop`.
41. **`node.pop('$')` on arrival** — reach for it to make "report each word at most once"
    structural rather than a post-hoc `set()`; the same board spells the same word by many
    paths (`[["a","b"],["b","a"]]` with `["ab"]` reports it four times otherwise).
42. **Record the match and keep going — never `return`** — reach for it whenever one target can
    be a prefix of another (`["oa","oan"]`); returning on a hit hides every word that extends
    the one you just found.
43. **Delete the edge from the parent when a node is left empty** — reach for it after the
    recursion and after the pop: nothing reachable through an empty node can ever match again.
    Measured 2,442,397 → 4,636 DFS calls on an adversarial 12×12 board.
44. **Iterate grid neighbours, not the trie's children** — reach for it as the safety rule the
    moment pruning deletes from `node`; iterating the dict you delete from raises `KeyError` or
    `RuntimeError: dictionary changed size during iteration`.
45. **Let the trie's depth cap the recursion** — reach for it instead of an explicit
    `len(word)` check: the deepest word is the deepest node, so the bound is enforced by the
    structure and there is no length test to get wrong.
46. **Read the integers as fixed-width bit strings over `{0,1}`, with `[None, None]` two-slot
    nodes** — reach for it on "maximum / minimum / count of XOR over pairs". Every number
    becomes a full-depth root-to-leaf path, so "does the sibling branch exist" is well formed
    at every level; and at B = 32, n = 2·10⁵ the two-slot list beats a dict per node.
47. **Descend greedily into the *opposite* child, MSB first** — reach for it to maximise XOR:
    bit `i` is worth `2^i` and everything below it combined is worth `2^i − 1`, so winning bit
    `i` is never worth trading. That inequality is the entire proof — say it out loud.
48. **Set `B = max(nums).bit_length() or 1`, over *every* value that will be shifted** — reach
    for it before writing either loop. Bits above B are 0 in every number and free to drop, but
    a query value wider than the build-time B silently loses its top bit (LC 1707).
49. **Refuse the defensive `None` check on the forced branch** — reach for this rule when you
    cannot justify a guard from the invariant: on a correctly built trie `node[b]` is non-empty,
    and the check turns a loud `TypeError` into a silent wrong answer (124 instead of 28).
50. **Query first, then insert** — reach for it when self-pairing must be excluded (min-XOR,
    signed max-XOR, strict `i < j`); it makes the exclusion structural instead of a special
    case, and halves the work since each pair is considered once rather than twice.
51. **Store a count in every binary-trie node** — reach for it on "how many pairs with XOR <
    limit": a qualifying subtree is added *whole* at one level instead of descended. Then "XOR
    in `[low, high]`" is `count(< high+1) − count(< low)`.
52. **Sort the queries by their bound and insert as the bound grows** — reach for it on "max
    `x ^ y` over `y ≤ m`" (LC 1707): an offline sweep inserts each number exactly once across
    all queries.
53. **Invert the preference only at the sign bit** — reach for it when the values are signed
    two's complement and the maximum must be signed: prefer the *same* bit there so the
    result's sign bit is 0, then maximise normally below it.
54. **Replace the trie with a set of bit-prefixes** — reach for it when you need max-XOR once
    and nothing more: `{x >> i}` plus `cand ^ p in prefixes` is the same Θ(n·B) with no
    structure to build. It does not generalise to per-query problems (LC 1707, 1938) — that is
    when you go back to the trie.

---

# Part 0 — The structure, before any pattern

## 0.1 The picture

Store `{"cat", "car", "card", "dog"}`. Write the distinct prefixes down: `""`, `c`, `ca`,
`cat`, `car`, `card`, `d`, `do`, `dog` — nine of them. That list *is* the trie:

```
        (root)
        /    \
      c       d
      |       |
      a       o
     / \      |
   t*   r*    g*
        |
        d*
```

Nine nodes, one per distinct prefix. `*` marks "a key ends here". Total characters stored in
the keys: 3+3+4+3 = 13. Nodes: 9. The 4 saved nodes are exactly the prefix sharing — `ca` is
written once instead of three times.

Two things to notice, because both are load-bearing:

1. **No node contains a string.** The node marked `card` does not hold `"card"`. It holds a
   boolean. If you want the string back you concatenate the edge labels on the way down.
2. **`cat` and `car` are siblings, not because anything sorted them, but because they share
   the prefix `ca`.** The tree *is* the equivalence-by-prefix relation.

That second point is why prefix queries are free. "How many keys start with `ca`?" is not a
search — it is "walk two edges, look at what hangs below."

## 0.2 The invariant, stated precisely

> **I.** For each string `s`, at most one node is reachable by spelling `s` from the root.
> **II.** That node exists **iff** `s` is a prefix of some stored key.
> **III.** The subtree rooted at that node contains exactly the keys with prefix `s`
>          (each represented by its terminal marker).

**I** holds because children are keyed by character — a node has at most one child per
character, so the walk is deterministic. **II** is maintained by `insert`, which creates
exactly the nodes for the prefixes of the word it inserts and no others. **III** follows from
I and II by induction on the length of the remaining suffix.

Every operation below is "restore or exploit I–III". When you are unsure whether a line of
trie code is right, ask: *does this preserve I–III?* That is the only question.

## 0.3 Three representations, and the real trade

### (a) Node object with a dict of children — the default

```python
class TrieNode:
    __slots__ = ('children', 'is_word')

    def __init__(self):
        self.children = {}      # char -> TrieNode
        self.is_word = False    # does a key END here?
```

Alphabet-agnostic (unicode, digits, words-as-tokens, file path segments — all free), memory
proportional to *actual* branching, one dict lookup per character.

### (b) Fixed array of Σ children

```python
class ArrayTrie:
    class _Node:
        __slots__ = ('children', 'is_word')

        def __init__(self):
            self.children = [None] * 26
            self.is_word = False

    def __init__(self):
        self.root = ArrayTrie._Node()

    @staticmethod
    def _idx(ch):
        return ord(ch) - 97                 # 'a' -> 0 ... 'z' -> 25

    def insert(self, word):
        node = self.root
        for ch in word:
            i = ArrayTrie._idx(ch)
            if node.children[i] is None:
                node.children[i] = ArrayTrie._Node()
            node = node.children[i]
        node.is_word = True

    def _walk(self, s):
        node = self.root
        for ch in s:
            node = node.children[ArrayTrie._idx(ch)]
            if node is None:
                return None
        return node

    def search(self, word):
        node = self._walk(word)
        return node is not None and node.is_word

    def startsWith(self, prefix):
        return self._walk(prefix) is not None
```

Index arithmetic instead of hashing — in C or Java this is a genuine constant-factor win and
the standard choice. **In Python it is not**, and the measurement in 0.6 shows why: a
26-pointer list costs 264 bytes whether you use 1 slot or 26, versus 64–184 bytes for a small
dict. It also hard-codes the alphabet, so the moment the problem says "words may contain `'`
or digits" you rewrite the class.

Use it when: Σ is small and known, you are in a compiled language, or the interviewer asks
for the array version explicitly (some do — it is the textbook form).

### (c) Bare nested dicts — no class at all

```python
END = True          # sentinel key: not a 1-char string, so it can never collide

def d_insert(root, word):
    node = root
    for ch in word:
        node = node.setdefault(ch, {})
    node[END] = True

def d_search(root, word):
    node = root
    for ch in word:
        node = node.get(ch)
        if node is None:
            return False
    return END in node

def d_startswith(root, prefix):
    node = root
    for ch in prefix:
        node = node.get(ch)
        if node is None:
            return False
    return True
```

Shortest to type under time pressure, and the version to reach for in a contest. The sentinel
must be something that **cannot be a character** — `True` works because all real keys are
1-character strings; `'$'` or `'#'` works only if you can prove those characters never occur
(on LeetCode's lowercase-letter constraints they can't, which is why `'#'` is idiomatic there).

The trade against (a): you lose `__slots__` and attribute access, but you also lose one object
header per node. Nested dicts are usually the **smallest** of the three in CPython.

> **Never** use `defaultdict` for `children`. `node.children[ch]` on a *lookup* silently
> creates the node — see the counterexample in Pattern 1, mistake 4.

## 0.4 Complexity is in L and Σ. There is no n.

This is the framing that gets stated wrong more than any other fact about tries.

**`search(word)` is Θ(L), where L = len(word).** It does not depend on how many words are
stored. Insert a million more words and the same lookup executes the same number of
instructions. The reason is structural: the characters of the query *dictate* the path. There
is no search, no comparison against stored data, no branching decision that depends on the
contents of the set.

Contrast the alternatives on the same operation:

| Structure | Exact lookup | Why |
|---|---|---|
| Trie | Θ(L) | L child lookups |
| Hash set | Θ(L) | **hashing the string reads all L characters** |
| Balanced BST of strings | O(L·log n) | log n comparisons, each up to L characters |
| Sorted array + binary search | O(L·log n) | same |

**So "a trie is O(L) and a hash set is O(1)" is wrong twice.** A hash set is O(L) for a cold
key too — you cannot hash a string without reading it. (CPython caches `str.__hash__` inside
the string object, so *repeating* a lookup on the **same string object** is O(1) after the
first; a freshly built string pays O(L) again.)

The trie's asymptotic advantage over a hash set on exact lookup is **zero**. Anyone who tells
you otherwise has not thought about hashing. What the trie buys is in 0.5.

Where `n` *does* legitimately appear:
- **memory** — node count grows with the key set (0.6);
- **enumeration** — "all keys with prefix p" is Θ(|p| + output size), and the output can be n;
- **wildcard search** — the fan-out is bounded by the trie's node count, hence by total input.

## 0.5 What a trie actually buys — measured

Corpus: 13,016 distinct lowercase identifiers harvested from the CPython standard library
(105,470 characters total), CPython 3.11.

**1. Prefix queries.** "Is there any key starting with `p`?"

| Method | 2,000 prefix queries |
|---|---|
| scan the `set`/list with `startswith` | 0.9460 s |
| **trie walk** | **0.0008 s** |
| sorted list + `bisect_left` | 0.0013 s |

The trie is **≈1,260× faster than the scan**, because the scan is Θ(n·L) per query and the
trie is Θ(\|p\|) — the set cannot answer a prefix question at all without looking at every
element. Note the third row: a **sorted array plus `bisect` is within 60% of the trie** and
needs no extra memory, because a prefix defines a contiguous range in sorted order. That is
the trie's real competitor for read-only dictionaries, and it is why Pattern 6 has a
five-line alternative.

**2. Lexicographic order for free.** A DFS that visits children in sorted character order
emits the keys in sorted order, and can stop early:

```python
def sorted_words(words):
    root = TrieNode()
    for w in words:
        node = root
        for ch in w:
            node = node.children.setdefault(ch, TrieNode())
        node.is_word = True

    out = []
    def dfs(node, path):
        if node.is_word:
            out.append(''.join(path))
        for ch in sorted(node.children):
            path.append(ch)
            dfs(node.children[ch], path)
            path.pop()
    dfs(root, [])
    return out

assert sorted_words(["banana", "band", "apple", "app", "bandana", "ape"]) == \
       ["ape", "app", "apple", "banana", "band", "bandana"]
```

A hash set has no order at all. This is what makes "k lexicographically smallest with prefix
p" an O(\|p\| + k) walk instead of a sort.

**3. Shared-prefix memory** — real, but smaller than you think, and swamped by node overhead
in Python. See 0.6.

**What it costs.** Exact membership, 200,000 lookups of freshly-constructed strings:

| Method | Time |
|---|---|
| `q in set` | 0.021 s |
| trie walk | 0.156 s |

**The trie is ~7× slower** for the operation a hash set was built for. Same asymptotics, worse
constant: one dict lookup *per character* plus pointer chasing across L separately-allocated
objects, versus one hash and one probe on a contiguous table. Cache behaviour is the hidden
term — a trie walk is L dependent loads to unpredictable addresses; nothing prefetches.

## 0.6 Memory — node counting and the measured bill

**Node count.** The trie has exactly `1 + |{ non-empty prefixes of the keys }|` nodes. Two
bounds worth carrying:

- **Upper:** `N ≤ 1 + Σ|wᵢ|`, with equality iff no two keys share even a first character.
- **Lower:** `N ≥ 1 + max|wᵢ|`.

```python
def trie_stats(words):
    """(#nodes, total chars). #nodes - 1 == number of distinct non-empty prefixes."""
    root, nodes = {}, 1
    for w in words:
        node = root
        for ch in w:
            if ch not in node:
                node[ch] = {}
                nodes += 1
            node = node[ch]
    return nodes, sum(len(w) for w in words)

assert trie_stats(["a"]) == (2, 1)
assert trie_stats(["ab", "ac"]) == (4, 4)        # root, a, ab, ac
assert trie_stats(["abc", "abc"]) == (4, 6)      # duplicates cost nothing
assert trie_stats(["cat", "car", "card", "dog"]) == (9, 13)   # the Part 0.1 picture
```

Measured on the two extremes:

| Key set | keys | chars | nodes | nodes/char |
|---|---|---|---|---|
| 13,016 stdlib identifiers | 13,016 | 105,470 | 45,916 | **0.435** |
| 20,000 random 12-letter strings | 20,000 | 240,000 | 192,153 | **0.801** |

English-like words share heavily: prefix sharing removes **56%** of the nodes. Random keys
share only the first two or three characters (26² = 676 < 20,000, so depth-2 is saturated and
nothing below it collides), so 80% of the characters still get their own node. **If your keys
look random — UUIDs, hashes, session tokens — a trie gives you almost no sharing and pure
overhead.**

**The bill in bytes**, same 13,016-word corpus, measured with `sys.getsizeof` over the whole
structure:

| Representation | Total | Per node |
|---|---|---|
| raw characters | 103 KB | — |
| `set` of the 13,016 strings | 1,238 KB | — |
| **trie, `__slots__` node + dict children** | **9,293 KB** | 207 B |
| **trie, `__slots__` node + 26-array children** | **13,990 KB** | 312 B |

**The dict trie is 7.5× the memory of a plain `set`; the array trie is 11.3×.** Prefix sharing
saved 56% of the *nodes*, and each node still costs 207 bytes to represent one character.
The building blocks:

| Object | `sys.getsizeof` |
|---|---|
| `object` with `__slots__ = ('children','is_word')` | 48 B |
| same class **without** `__slots__` (its `__dict__` alone) | +296 B |
| empty `dict` | 64 B |
| `dict` with 1–5 keys | 184 B |
| `dict` with 26 keys | 832 B |
| `[None] * 26` | 264 B |

Two conclusions. First, **`__slots__` is not optional** — a plain class adds ~296 B of
instance `__dict__` per node, which on this corpus is 13 MB of pure waste. Second, the
26-array loses in Python because it charges 264 B regardless of use, and the branching factor
is tiny:

| Children per node | Share of nodes |
|---|---|
| 0 (leaf) | 22% |
| 1 | 69% |
| ≤ 2 | **96%** |

Average branching over internal nodes: **1.28**. Ninety-six percent of nodes have at most two
children, which is exactly the observation that motivates **radix / compressed tries** (splice
out chains of single-child nodes and label the edge with the whole substring) and **DAWGs**
(merge identical suffix subtrees). Neither is interview material; the statistic is, because it
explains why the array representation wastes 20× the pointers it uses.

## 0.7 When NOT to use a trie

1. **Only exact lookups.** Hash set. Always. Same complexity, 7× faster, 7× smaller.
2. **Keys with no shared prefixes** (UUIDs, hashes, random IDs). Node count ≈ total
   characters, so you pay full overhead for zero sharing.
3. **A static dictionary + prefix queries, in Python.** Sort it once and `bisect`. Measured
   above: 0.0013 s vs the trie's 0.0008 s, zero extra memory, four lines of code. Reach for a
   trie when the dictionary **changes** (a sorted array costs O(n) per insert) or when you
   need per-node payloads.
4. **Substring / suffix questions.** A prefix trie answers *prefix* questions. "Contains",
   "longest repeated substring", "longest common substring" need suffix arrays / automata.
5. **Suffix questions** ("ends with"): build the trie over **reversed** words. Still a trie —
   but forgetting to reverse is a silent wrong answer, not a slow one.
6. **Multi-pattern matching in a stream** where you cannot restart at each position: that is
   Aho–Corasick. A plain trie forces an O(text × maxlen) restart-at-every-index scan.
7. **Memory-tight with a huge dictionary.** Use a sorted array, a DAWG, or a double-array
   trie. A pointer trie is the most memory-hungry option on this list.

**The honest one-line rule:** build a trie when the question is about **prefixes that are
shared between keys**, or when you need a **payload attached to every prefix**. If neither
is true, something simpler wins.

---

# Pattern 1 — The plain prefix trie

## 1. Intuition — no code

You have a set of words and you want to answer two different questions about a string `s`:
"is `s` a key?" and "is `s` a prefix of some key?" A hash set can answer the first and is
structurally incapable of the second — hashing destroys prefix relationships by design
(that is literally what a good hash function is for).

So store the words in a way that keeps prefixes physically adjacent: walk the characters one
at a time and let each distinct prefix be a place. Then both questions become the same walk,
and they differ only in what you look at when you arrive: *did you arrive at all* (prefix), or
*is this arrival point marked* (key).

That "differ only in what you look at when you arrive" is the whole of LC 208.

## 2. Recognition

The pattern is legal when:
- keys are **sequences** over a comparable, hashable alphabet (characters, digits, path
  segments, words — not floats);
- at least one query is about a **prefix** of a key rather than a whole key;
- keys are **inserted and queried repeatedly** (build once, query many).

**Looks applicable and is not: LC 14, Longest Common Prefix.** "Prefix" is in the title, and
you *can* build a trie and walk down while every node has exactly one child and no terminal.
But there is only ever **one** query, and it is about *all* the strings at once — so you pay
Θ(total characters) time and memory to build a structure you then walk once. The direct
answer is `for chars in zip(*strs)` with an early break: Θ(total characters) time but **O(1)
extra space** and three lines. A trie here is a correct answer that signals you reach for
machinery before thinking.

The discriminator: **a trie pays for itself across many queries.** One query, no trie.

## 3. Template, derived from the invariant

Invariant I says the node for prefix `s` is unique and reached by spelling `s`. So *every*
operation starts identically: `node = root`, then one step per character. The operations
differ only in (i) what to do when a child is missing, and (ii) what to inspect at the end.

- **Insert.** Invariant II requires that after inserting `w`, a node exists for every prefix
  of `w`. A missing child therefore must be **created** — that is the only way to restore II.
  After the walk, the node for the *whole* `w` must record that a key ends there; marking any
  earlier node would claim a shorter key exists, violating II in the other direction. Hence
  the mark goes on the last node **only**.

- **Query.** Nothing may be created — creating would assert a prefix exists when it doesn't.
  So a missing child means "no key has this prefix" and we stop immediately with a negative
  answer. Both queries share this walk, so factor it into `_walk(s) -> node | None`.

- **`startsWith(p)`** is exactly "does the node for `p` exist" — invariant II *is* the
  specification, so the code is `return self._walk(p) is not None`.

- **`search(w)`** needs more: existence of the node only says `w` is a prefix. Invariant II
  says nothing about whether `w` is itself a key — that is what the boolean is for. Hence
  `node is not None and node.is_word`.

The boolean is not decoration. Without it, `search` and `startsWith` are indistinguishable,
because the structure genuinely does not know where keys end. The path is the key; the flag
is the only thing that says which paths are *complete* keys.

```python
class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word:
            nxt = node.children.get(ch)
            if nxt is None:                 # restore invariant II: this prefix must exist
                nxt = TrieNode()
                node.children[ch] = nxt
            node = nxt
        node.is_word = True                 # only the LAST node

    def _walk(self, s: str):
        """The node for prefix s, or None if no key has prefix s. Creates nothing."""
        node = self.root
        for ch in s:
            node = node.children.get(ch)
            if node is None:
                return None
        return node

    def search(self, word: str) -> bool:
        node = self._walk(word)
        return node is not None and node.is_word

    def startsWith(self, prefix: str) -> bool:
        return self._walk(prefix) is not None
```

## 4. Worked example — LC 208, Implement Trie (Prefix Tree)

**a. Problem.** Implement `Trie` with `insert(word)`, `search(word)` → is `word` in the trie,
`startsWith(prefix)` → does any inserted word start with `prefix`.
*Constraints:* `1 ≤ word.length, prefix.length ≤ 2000`; lowercase English letters only; at
most 3·10⁴ calls in total.

Read the constraints: **3·10⁴ calls, words up to 2000 characters** ⇒ up to 6·10⁷ character
steps in the worst case. That budget rules out anything per-call that touches all stored
words (a scan would be 3·10⁴ × 3·10⁴ × 2000). Θ(L) per call is not just elegant, it is forced.

**Thought process — what actually goes through your head, in order:**

1. *This is a design problem, not a "return a number" problem* — three methods and no output to
   compute. So the content is in the **difference between `search` and `startsWith`**: they sit
   next to each other in the API for a reason. And the constraints (3·10⁴ interleaved calls,
   words up to 2000 characters) rule out anything per-call that touches every stored word.
2. *First idea: a `set` of the inserted words.* Tempting because `search` becomes one line and
   is genuinely Θ(L). Rejected on the other method: `startsWith("app")` has no implementation
   except `any(w.startswith(p) for w in words)`, which is Θ(n·L) per call — ≈10¹² character
   comparisons over the call budget. Hashing is *designed* to destroy prefix relationships;
   that is what makes a hash function good, and it is exactly why it cannot help here.
3. *Second idea: keep the words in a sorted list and `bisect` for the prefix range.* This is
   actually right for a read-only dictionary — a prefix is a contiguous range in sorted order.
   Rejected because the problem **interleaves inserts with queries**, and keeping a list sorted
   costs O(n) per insert to shift elements. The observation it hands me is the useful one: I do
   not need the *words* at all, I need somewhere to stand that represents a *prefix*.
4. *The pattern becomes visible* when I re-read `startsWith`: it is not a question about any
   individual word, it is a question about **the set of words sharing `p`**. Give every distinct
   prefix its own node and that question becomes "does this node exist". Cue: "starts with" plus
   "build once, query many" ⇒ prefix trie. And then both methods are the **same Θ(L) walk**,
   differing only in what you look at when you arrive — which is precisely why the `is_word`
   flag has to exist: without it the structure genuinely cannot tell a key from a prefix.

**b. Brute force.** Keep a `list` of inserted words. `search` is `word in words` → O(n·L).
`startsWith` is `any(w.startswith(p) for w in words)` → O(n·L). Total over 3·10⁴ calls:
O(calls × n × L) ≈ 10¹² character comparisons. Dead.

Upgrade: a `set` fixes `search` to Θ(L) but does nothing for `startsWith`, which stays
Θ(n·L) — you cannot ask a hash table a prefix question.

**c. Key observation.** `startsWith(p)` is not a question about any individual word; it is a
question about **the set of words sharing the prefix `p`**. If the data structure had one
place per distinct prefix, the question would be "does that place exist", which is O(1) once
you have walked there — and walking there costs Θ(\|p\|) regardless of n.

**d. Derivation.** Give every distinct prefix a node; give each node one child slot per
next-character. Then:
- "is `p` a prefix of some key" ⟺ the node for `p` exists (invariant II);
- "is `w` a key" ⟺ the node for `w` exists **and** is marked terminal.

Both are the same Θ(L) walk. `insert` is the same walk with creation on miss.

**e. Dry run.** `insert("apple")`, `search("app")`, `startsWith("app")`, `insert("app")`,
`search("app")`. Nodes are named by the prefix they represent; `*` = `is_word`.

| # | Call | Walk | Nodes after | Returns |
|---|---|---|---|---|
| 1 | `insert("apple")` | root→a→ap→app→appl→apple, creating each | `root, a, ap, app, appl, apple*` | — |
| 2 | `search("app")` | root→a→ap→app, all present | unchanged | node `app` exists but `is_word=False` → **False** |
| 3 | `startsWith("app")` | root→a→ap→app | unchanged | node exists → **True** |
| 4 | `insert("app")` | root→a→ap→app, **nothing created** (all exist) | `app` becomes `app*` | — |
| 5 | `search("app")` | root→a→ap→app | unchanged | `is_word=True` → **True** |

Step 4 is the one to internalise: inserting `"app"` after `"apple"` allocates **zero** nodes.
The word is already spelled in the tree; all that was missing was the claim that a key ends
there. *The path was already the key — only the marker was absent.*

**f. Code** (executed):

```python
t = Trie()
t.insert("apple")
assert t.search("apple") is True
assert t.search("app") is False          # prefix present, not a key
assert t.startsWith("app") is True
t.insert("app")
assert t.search("app") is True
assert t.startsWith("appx") is False
```

**g. Complexity.**
- `insert(w)`: **Θ(L)** time — exactly L iterations, each a dict `get` (O(1) expected: a
  1-character string's hash is cached in the interned string object) plus at most one node
  allocation. **Θ(L) space worst case** — at most one new node per character, exactly when no
  prefix of `w` was present.
- `search` / `startsWith`: **Θ(L)** time, **O(1)** space — the same walk with no allocation,
  and the loop exits early on a miss.
- Whole structure: **Θ(N)** nodes where N = number of distinct prefixes ≤ 1 + Σ|wᵢ|, because
  `insert` creates a node only for a prefix that had none.

## 5. Why it is correct

By induction on `|s|`, the walk `node = root; for ch in s: node = node.children[ch]` reaches
the unique node representing `s`, or fails.

*Base:* `s = ""` reaches `root`, which represents the empty prefix — present in every
non-empty trie by construction.

*Step:* suppose the walk on `s` reaches the node for `s` (or fails; if it failed, no key has
prefix `s`, hence none has prefix `s+ch`, and failing is right). Children are keyed by
character, so `children[ch]` is the unique node for `s+ch` if it exists. It exists iff some
`insert` created it, and `insert(w)` creates exactly the nodes for the prefixes of `w` —
so it exists iff `s+ch` is a prefix of some inserted key. That is invariant II.

`startsWith(p)` returns "node exists", which by II is exactly "some key has prefix `p`". ∎

`search(w)` additionally reads `is_word`, which `insert` sets on the final node of each
inserted word and never elsewhere; so `is_word` is true at the node for `w` iff `w` was
inserted. ∎

**Nothing can be missed** because the walk is deterministic — there is no choice to make, so
there is no branch to get wrong. This is the reason tries have no "did I explore everything"
anxiety the way backtracking does; that anxiety returns in Pattern 2, where `.` reintroduces
choice.

## 6. Mistakes, with counterexamples

**M1 — "a word ends where the node has no children."** Using `len(node.children) == 0` as the
terminal test.

```python
def search_leaf_test(root, word):           # WRONG
    node = root
    for ch in word:
        node = node.children.get(ch)
        if node is None:
            return False
    return len(node.children) == 0
```
Insert `"app"` and `"apple"`. `search_leaf_test(root, "app")` → **False**. Correct answer:
**True**. The node for `app` has a child `l`, so the leaf test rejects a word that is a
genuine key. The structure *cannot* know where words end without a flag, because a key that
is a proper prefix of another key ends at an internal node.

**M2 — `search` implemented as `startsWith`.** Forgetting `and node.is_word`:
insert `"apple"`, then `search("app")` → **True**. Correct: **False**. This is the single
most common LC 208 failure and it passes any test set where no word is a prefix of another —
so it survives casual testing.

**M3 — marking `is_word` on every node during insert.** Then `insert("apple")` makes
`search("app")` → **True**. Correct: **False**. The flag belongs on the last node only.

**M4 — `defaultdict` for `children`.**

```python
from collections import defaultdict

def make_autoviv_trie():                    # WRONG for queries
    def node():
        return defaultdict(node)
    return node()

def startswith_autoviv(root, prefix):       # WRONG
    node = root
    for ch in prefix:
        node = node[ch]                     # __getitem__ CREATES the missing node
    return True
```
Insert `"apple"` into such a trie, then `startswith_autoviv(root, "zzz")` → **True**.
Correct: **False**. Worse, the root now has a phantom `z → z → z` chain: the query
*mutated the data structure*, so memory grows with the number of failed queries and later
`startsWith` calls on other prefixes start lying too. Verified: after that one call,
`sorted(root)` is `['a', 'z']`.

**M5 — assuming `''` cannot be a key.** LC 208 forbids it, but a general implementation should
handle it: `insert("")` marks `root.is_word`, and `search("")` must then return `True`. The
template above does this correctly with no special case, because the empty walk lands on
`root`. If you special-case `if not word: return False`, you have a bug in the general version.

**M6 — a class without `__slots__` on a large dictionary.** Not a correctness bug; costs
~296 B per node (13 MB on the corpus in 0.6). Interviewers at the systems end of the range
ask about this.

## 7. Interview variations

- **`delete(word)`** — the operation LC 208 omits and interviewers ask for. Walk down keeping
  the parent chain, clear the flag, then unlink upward while a node has no children *and* no
  terminal. The reverse walk must stop at the first non-empty node, or you delete `car` while
  removing `card`. Reference-counting (`below` in the code that follows) makes this trivial.
- **Counting trie (LC 1804, Implement Trie II).** Keep `words` (keys ending exactly here) and
  `below` (keys in this subtree) per node. Now `countWordsStartingWith` is Θ(\|p\|) instead of
  a subtree DFS, duplicates are supported, and `erase` is exact:

```python
class CountNode:
    __slots__ = ('children', 'words', 'below')
    def __init__(self):
        self.children = {}
        self.words = 0     # keys ending exactly here
        self.below = 0     # keys passing through or ending here

class TrieII:
    def __init__(self):
        self.root = CountNode()

    def insert(self, word):
        node = self.root
        node.below += 1
        for ch in word:
            node = node.children.setdefault(ch, CountNode())
            node.below += 1
        node.words += 1

    def _walk(self, s):
        node = self.root
        for ch in s:
            node = node.children.get(ch)
            if node is None:
                return None
        return node

    def countWordsEqualTo(self, word):
        n = self._walk(word)
        return n.words if n else 0

    def countWordsStartingWith(self, prefix):
        n = self._walk(prefix)
        return n.below if n else 0

    def erase(self, word):
        """Precondition: word is present. Unlinks subtrees that become empty."""
        node = self.root
        node.below -= 1
        path = []
        for ch in word:
            path.append((node, ch))
            node = node.children[ch]
            node.below -= 1
        node.words -= 1
        for parent, ch in reversed(path):
            if parent.children[ch].below == 0:
                del parent.children[ch]      # nothing lives below: safe to unlink
            else:
                break                        # a sibling key still needs this node — stop

tt = TrieII()
tt.insert("apple"); tt.insert("apple"); tt.insert("app")
assert tt.countWordsEqualTo("apple") == 2
assert tt.countWordsStartingWith("app") == 3
tt.erase("apple")
assert tt.countWordsStartingWith("app") == 2
app_node = tt.root.children['a'].children['p'].children['p']
assert 'l' in app_node.children          # the "apple" tail is still needed
tt.erase("apple")
assert 'l' not in app_node.children      # last "apple" gone: tail unlinked
assert tt.countWordsEqualTo("app") == 1  # ...but "app" itself survives
```
  The `break` in `erase` is the whole correctness argument: `below == 0` is exactly "no key
  passes through here", and the moment it is non-zero, every ancestor is also non-zero, so
  continuing would delete live nodes.

- **Non-character alphabets.** File paths keyed by segment (`"usr"`, `"local"`, `"bin"`) —
  LC 1233 / 1948. Sentences keyed by word. The dict representation supports these unchanged;
  the 26-array does not.
- **Case-insensitive / normalised keys.** Normalise at the boundary (`word.lower()`), never
  inside the walk — normalising per character is a latent bug when normalisation changes
  length (`'ß' → 'ss'`).
- **Persistent / versioned trie.** Copy the O(L) nodes on the insert path and share the rest —
  gives immutable snapshots at O(L) cost each. Nice answer to "how would you support undo?"

## 8. Practice

208 Implement Trie (Prefix Tree) · 1804 Implement Trie II (Prefix Tree) ·
14 Longest Common Prefix (do it *without* a trie, then argue why) ·
1233 Remove Sub-Folders from the Filesystem

---

# Pattern 2 — DFS over the trie (wildcards and fuzzy matching)

## 1. Intuition — no code

In Pattern 1 the query determined the path: at each step there was exactly one child to move
to. A wildcard breaks that. `.` says "any character here", which means "step into **every**
child and see if any of them can finish the job."

So the walk becomes a **search**: a depth-first exploration of the trie, where fixed
characters are forced moves and wildcards are branch points. The trie is doing something a
hash set cannot even approximate: it lets you commit to a prefix and only *then* fan out, so
the branching happens over **characters that actually occur in the dictionary at that
position**, not over all 26 letters.

That is the whole efficiency argument. Searching `".ad"` in a dictionary of 10⁵ words does not
try 26 letters — it tries the handful of first characters the dictionary actually has, and for
each one, immediately dies if `a` doesn't follow. The trie has pre-pruned the search space
into the shape of the data.

## 2. Recognition

Legal when:
- you have a **fixed dictionary** and queries are **patterns**, not exact strings;
- the pattern is matched **positionally** — position `i` of the pattern against position `i`
  of the word, so the trie depth stays in lockstep with the pattern index;
- the number of wildcards per query is small, or the dictionary is small enough that the
  fan-out is bounded by the node count.

The lockstep is the real precondition. A `.` consumes exactly one character, so `i` and depth
advance together. **`*` (zero-or-more) breaks it** and turns the problem into DP over
(pattern index × trie node) — LC 44 territory. If a problem says "`*` matches any sequence",
you are not in this pattern.

**Looks applicable and is not: LC 676, Implement Magic Dictionary** ("is there a word at
Hamming distance exactly 1?"). You *can* trie-DFS it, carrying a "budget of one mismatch",
and that is a good answer. But the constraints (≤100 words) make a `defaultdict` keyed by
`word with position i blanked` strictly simpler and faster to write, and the trie DFS is
easy to get wrong (**exactly** one edit, not at most one). Recognise it, then choose.

**Also not this pattern:** "does the dictionary contain a word that is a *subsequence* of the
query". Subsequence matching lets the query index advance without the trie depth advancing —
the lockstep is gone, and you need a different structure (next-occurrence tables).

## 3. Template, derived from the invariant

The state of a partial match is a **pair**: `(node, i)` — the trie node reached and how much
of the pattern is consumed. Invariant I guarantees the node is exactly "the prefix matched so
far", and lockstep guarantees the prefix has length `i`. So:

> **DFS invariant:** at `(node, i)`, `node` represents a prefix of length `i` that matches
> `pattern[:i]`, and every such matching prefix is represented by some reachable state.

- **Base case at `i == len(pattern)`.** The matched prefix is the whole pattern, and the
  question "is this a *word*" is Pattern 1's question: `return node.is_word`. Returning `True`
  here instead would answer `startsWith`, and returning `True` for a shorter match would break
  lockstep — hence the base case tests `i == len(pattern)` and nothing else.

- **Fixed character.** Only one child can preserve the invariant, so recurse into it or fail.
  This is Pattern 1's step, wrapped in a `None` check.

- **Wildcard.** *Every* child preserves the invariant, so all of them must be tried before
  concluding failure. `any(...)` — with short-circuit, so a success stops the search.
  Returning inside the loop after the first child is the classic bug (M3 below).

- **Termination.** Each recursive call strictly increases `i`, bounded by `len(pattern)`. No
  visited-set is needed: the trie is a tree, so no state repeats.

```python
class WordDictionary:
    def __init__(self):
        self.root = TrieNode()

    def addWord(self, word: str) -> None:
        node = self.root
        for ch in word:
            node = node.children.setdefault(ch, TrieNode())
        node.is_word = True

    def search(self, word: str) -> bool:
        def dfs(node, i):
            if i == len(word):
                return node.is_word          # lockstep: full pattern consumed
            ch = word[i]
            if ch != '.':
                nxt = node.children.get(ch)  # forced move
                return nxt is not None and dfs(nxt, i + 1)
            for nxt in node.children.values():   # branch: EVERY child
                if dfs(nxt, i + 1):
                    return True
            return False
        return dfs(self.root, 0)
```

## 4. Worked example — LC 211, Design Add and Search Words Data Structure

**a. Problem.** `addWord(word)`; `search(word)` where `word` may contain `.`, each `.`
matching any single letter. Return whether some added word matches.
*Constraints:* `1 ≤ word.length ≤ 25`; `addWord` uses lowercase letters only; `search` may use
`.`; **at most 2 dots** in a search word; up to 10⁴ calls.

The "**at most 2 dots**" constraint is the one to read out loud in an interview: it caps the
fan-out at ≤26² = 676 root-level branchings, which is what makes the naive DFS fine. Without
it, `"........................."` (25 dots) would sweep the entire trie.

**Thought process — what actually goes through your head, in order:**

1. *There is a `.` in the query.* That single fact rules out every hash-based membership test:
   the query is a **pattern**, not a key, so there is nothing to hash. It also rules *in*
   positional matching, because `.` consumes **exactly one** character — the match length is
   pinned to the pattern length, so pattern index and match depth can move together.
2. *First idea: regex.* `re.fullmatch(pattern, w)` over the stored list, or precompile the
   pattern once per query. Tempting because it is two lines and obviously correct. Rejected on
   cost, not correctness: 10⁴ queries × 10⁴ words × 25 characters ≈ 2.5·10⁹ character
   comparisons — and it re-scans, in full, words whose **first letter** already disqualified
   them. The regex engine cannot know that `bee` and `bad` share a first character.
3. *Second idea: an inverted index — bucket words by `(position, letter)`, or by
   `word with position i blanked`.* That trick works beautifully for the "exactly one
   wildcard at a known place" variant. Rejected here because the dots can be at **any**
   positions, so I would be intersecting posting lists for each fixed character and unioning
   over the dots: more code than the trie, no faster, and a nightmare to reason about with two
   dots.
4. *The observation:* matching `".ad"` against `bad`, `bat`, `bay` makes the *same* decision at
   position 0 three times, and again at position 1. If the words are grouped by shared prefix,
   each decision is made once per **prefix** rather than once per word — and a mismatch on a
   fixed character kills an entire subtree, however many words are in it, in one dict lookup.
   That is the cue: dictionary + positional pattern queries ⇒ trie, walked as a DFS whose state
   is `(node, i)`. A fixed character is Pattern 1's forced step; `.` is the same step over
   **every** child. Nothing else about Pattern 1 changes.

**b. Brute force.** Keep a list of words; per query, `re.fullmatch` or a manual positional
compare against every word: O(n·L) per query, so O(10⁴ × 10⁴ × 25) = 2.5·10⁹ character
comparisons. Too slow, and it re-scans words whose *first letter* already disqualifies them.

**c. Key observation.** The brute force re-does shared work: comparing `".ad"` against
`bad`, `bat`, `bay` all repeat the same decision at position 0, and again at position 1. If
the dictionary is stored **grouped by prefix**, a decision at position `i` is made once for
*every* word sharing that prefix, not once per word. And a mismatch on a fixed character kills
an entire subtree — an unbounded number of words — in one comparison.

**d. Derivation.** Store the words in a trie (Pattern 1). Match the pattern positionally
against the trie: at depth `i` compare `pattern[i]` against the *edge labels*. A fixed
character selects one edge; a dot selects all. That is a DFS whose state is `(node, i)` — and
because the trie is a tree, the DFS explores each `(node, i)` pair at most once, so the total
work is bounded by the number of nodes at depth `< len(pattern)`.

**e. Dry run.** Dictionary `["bee", "bad", "dad"]` (chosen over LC's example because it forces
a backtrack), query `search("b.d")`.

Trie, children in insertion order: `root → {b, d}`, `b → {e, a}`, `be → {e*}`, `ba → {d*}`,
`d → {a}`, `da → {d*}`.

| Step | State `(node, i)` | `word[i]` | Action | Result |
|---|---|---|---|---|
| 1 | `(root, 0)` | `'b'` | fixed → child `b` exists | recurse `(b, 1)` |
| 2 | `(b, 1)` | `'.'` | wildcard → children of `b` are `e`, `a`; try `e` first | recurse `(be, 2)` |
| 3 | `(be, 2)` | `'d'` | fixed → children of `be` are `{e}`; no `d` | **False**, backtrack to step 2 |
| 4 | `(ba, 2)` | `'d'` | fixed → child `d` exists | recurse `(bad, 3)` |
| 5 | `(bad, 3)` | — | `i == len(word)` | `is_word` is `True` → **True** |
| 6 | unwind | | `any()` short-circuits; child `a` of `b`... already used | returns **True** |

Six states visited for a dictionary of three words — and note step 3: the entire `bee` branch
died on one character comparison. In a dictionary with 10,000 words under `be`, it would
still be one comparison.

For contrast, `search("pad")` visits exactly **one** state: `root` has no `p` child, so the
answer is known after a single dict lookup, independent of dictionary size.

**f. Code** (executed):

```python
wd = WordDictionary()
for w in ["bad", "dad", "mad"]:
    wd.addWord(w)
assert wd.search("pad") is False
assert wd.search("bad") is True
assert wd.search(".ad") is True
assert wd.search("b..") is True
assert wd.search("b.")  is False      # length must match exactly
assert wd.search("....") is False
wd.addWord("a")
assert wd.search(".") is True
```

**g. Complexity.** Let `N` = total nodes, `L` = pattern length, `k` = number of dots, `Σ` = 26.

- `addWord`: **Θ(L)** — Pattern 1's insert.
- `search` with **no dots**: **Θ(L)** — a single forced path, one dict lookup per character.
- `search` with `k` dots: **O(min(N, Σᵏ · L))**.
  *Why the first bound:* the DFS state is `(node, i)` and `i` is determined by the node's
  depth, so each node is visited at most once — the work cannot exceed the trie size.
  *Why the second:* each dot multiplies the number of live branches by at most `Σ`; between
  dots the path is forced, costing O(L) steps per branch. With LC's `k ≤ 2`, this is
  **O(676·L) ≈ O(L)** with a large constant — which is why the naive DFS passes.
- Space: **O(L)** recursion depth (the trie depth equals the pattern length), plus Θ(N) for
  the trie itself.

## 5. Why it is correct

**Soundness** (never says True wrongly). `dfs(node, i)` returns `True` only from the base case
`i == len(word) and node.is_word`. By the DFS invariant, reaching that state means the path
from root to `node` has length `len(word)` and matched the pattern position-by-position; and
`is_word` means that path is an inserted key. So a `True` corresponds to an actual matching
key. ∎

**Completeness** (never misses a match). Induction on `len(word) - i`. Claim: `dfs(node, i)`
returns `True` iff the subtree at `node` contains a key whose remaining suffix matches
`word[i:]`.

*Base* `i == len(word)`: the only candidate suffix is `""`, present iff `node.is_word`. ✓

*Step:* suppose a matching key exists, whose next character is `c`. Then `node.children[c]`
exists (it is on that key's path) and its subtree contains the key.
- If `word[i]` is a fixed character, matching forces `c == word[i]`, and the code recurses
  into exactly `children[word[i]]` — the only child that could contain a match.
- If `word[i] == '.'`, `c` may be anything, and the code recurses into **all** children, so
  `children[c]` is among them. By the inductive hypothesis that call returns `True`, and
  `any` propagates it.
Conversely if no matching key exists, every recursive call returns `False` by induction, and
so does `any`. ∎

**Why short-circuiting is safe:** the question is existential ("is there a match"), so one
witness suffices. If the problem asked to *count* or *enumerate* matches, `any` would be wrong
and you would need to sum/collect over all children — a genuinely different function.

## 6. Mistakes, with counterexamples

**M1 — `return` inside the wildcard loop.**
```python
def search_wild_first_child(root, word):        # WRONG
    def dfs(node, i):
        if i == len(word):
            return node.is_word
        ch = word[i]
        if ch != '.':
            nxt = node.children.get(ch)
            return nxt is not None and dfs(nxt, i + 1)
        for nxt in node.children.values():
            return dfs(nxt, i + 1)              # returns after the FIRST child
        return False
    return dfs(root, 0)
```
Dictionary `["bee", "bad"]` (inserted in that order), query `"b.d"` → **False**.
Correct: **True**. The loop commits to child `e` and never tries `a`. This passes on any
dictionary where the first child happens to work, so it survives small tests.

**M2 — treating `.` as "skip a character".** Writing `dfs(node, i+1)` for a dot *without*
descending. Dictionary `["bad"]`, query `"b.d"` → the code would try to match `d` at depth 1,
fail, and return **False**; and query `".."` would return **True** for `"bad"` because the
pattern index outruns the depth. Correct: `"b.d"` → True, `".."` → False. **A dot consumes one
trie edge and one pattern character. Always both.**

**M3 — base case `if not node.children: return True`.** Dictionary `["bad"]`, query `"ba"` →
**False** correctly by accident, but dictionary `["ba", "bad"]`, query `"ba"` → the node for
`ba` has a child, so → **False**. Correct: **True**. Same disease as Pattern 1's M1: only the
flag knows where words end.

**M4 — length mismatch.** Dictionary `["bad"]`. `search("ba")` must be **False** (the node
exists but is not a word) and `search("bad.")` must be **False** (the walk runs off the end).
Both work in the template because the base case tests `i == len(word)` and the missing-child
check handles the overrun. Code that tests `if not node: return True` gets `"bad."` wrong.

**M5 — bucketing by length "for speed", incorrectly.** A popular optimisation keeps a separate
trie per word length, since `.` cannot change length:
```python
from collections import defaultdict

class WordDictionaryByLen:
    def __init__(self):
        self.roots = defaultdict(TrieNode)      # length -> root

    def addWord(self, w):
        node = self.roots[len(w)]
        for ch in w:
            node = node.children.setdefault(ch, TrieNode())
        node.is_word = True

    def search(self, w):
        if len(w) not in self.roots:
            return False                        # no word of this length: O(1)
        def dfs(node, i):
            if i == len(w):
                return node.is_word
            ch = w[i]
            if ch != '.':
                nxt = node.children.get(ch)
                return nxt is not None and dfs(nxt, i + 1)
            return any(dfs(c, i + 1) for c in node.children.values())
        return dfs(self.roots[len(w)], 0)

wd2 = WordDictionaryByLen()
for w in ["bad", "dad", "mad", "a"]:
    wd2.addWord(w)
assert [wd2.search(q) for q in ["pad", "bad", ".ad", "b..", "b.", "...", "....", "."]] \
       == [False, True, True, True, False, True, False, True]
```
This is correct **and** it destroys cross-length prefix sharing, so memory goes up. The
trap is the `defaultdict`: `self.roots[len(w)]` inside `search` would create an empty root for
every unseen length, so the `if len(w) not in self.roots` guard must come **first** and must
use `not in`, not indexing. Writing `if not self.roots[len(w)].children` instead creates the
entry and leaks a root per distinct query length.

## 7. Interview variations

- **`?` and `*` (glob).** `*` breaks lockstep; the state becomes `(node, i)` with memoisation —
  a DP over trie × pattern. Say this out loud: "`.` keeps depth and pattern index in lockstep,
  so plain DFS suffices; `*` decouples them, so I need memoisation over (node, index)."
- **Edit distance ≤ k.** Carry a budget: at each node try match (budget unchanged),
  substitute/insert/delete (budget−1). Prune when budget < 0. This is the classic "fuzzy
  dictionary search"; the trie makes it feasible because a whole subtree dies at once.
- **Exactly one difference (LC 676).** Same DFS with `used_edit` as a boolean, and the base
  case must require `used_edit is True` — "at most one" and "exactly one" differ by that one
  clause, and it is the standard wrong answer.
- **Return the matching word, not a boolean.** Thread a `path` list, `append`/`pop` around the
  recursion (Pattern 3 does this), or store the word itself at the terminal (Pattern 7's
  trick — cheaper: no string building).
- **Count matches instead of existence.** Replace `any(...)` with a sum over all children and
  **remove the short-circuit** — the most commonly botched twist on this problem.
- **Streaming queries (LC 1032, Stream of Characters).** Keep the *reversed* trie and a
  bounded suffix buffer, or use Aho–Corasick. Reversal is the trick: a stream lets you extend
  on the right, and matching "does some word end here" is a *suffix* question.

## 8. Practice

211 Design Add and Search Words Data Structure · 676 Implement Magic Dictionary ·
1032 Stream of Characters · 745 Prefix and Suffix Search

---

# Pattern 3 — Constrained DFS: descend only through terminal nodes

## 1. Intuition — no code

Some problems do not ask "is this word present" but "can this word be **grown** from shorter
words in the set" — build `w` one character at a time, and every intermediate string must also
be in the set.

Read that as a statement about the trie: *the path to `w` passes only through terminal nodes.*
Buildability is not a property to test after the fact; it is a property of the **path**. So
restrict the DFS: from a node, step into a child only if that child is itself a word. Then
every node the DFS can reach is automatically buildable, and the search space is exactly the
set of valid answers.

This is the general move worth taking away: **push the constraint into the traversal instead
of into a test at the leaves.** Nothing invalid is ever generated, so there is nothing to
filter.

## 2. Recognition

Legal when the property being asked about is **closed under prefixes** — that is,
`P(w)` requires `P(prefix)` for every prefix. Then the valid set forms a connected subtree
containing the root, and a restricted DFS enumerates it exactly.

Signals: "can be built one character at a time", "every prefix is also a word", "the chain of
words each obtained by adding one letter".

**Looks applicable and is not: LC 472, Concatenated Words** ("a word made by concatenating
two or more shorter words in the list"). The property is not prefix-closed: `catsdog` is
valid while `catsdo` is not. The trie still helps, but as a *dictionary oracle inside a DP*:
`dp[i] = any(dp[j] and s[j:i] in dict)`, where the trie makes the inner loop a single walk.
Different pattern — the trie is a subroutine, not the traversal.

Same distinction for **LC 139, Word Break**: prefix-closure fails, so it is DP with a trie
speed-up, not a trie walk.

## 3. Template, derived from the invariant

Invariant III says the node for `s` represents the keys with prefix `s`. Add the restriction:

> **Restricted-DFS invariant:** every node the DFS visits has `is_word == True` for itself and
> for **all** of its ancestors except the root.

- **Establishing it:** start at the root (vacuously true — the root is not required to be a
  word since `""` is not one of the given words) and only ever step into a child with
  `is_word == True`. That single condition maintains the invariant inductively.
- **Consequence:** every visited node's path is a buildable word — no post-filtering.
- **Choosing the answer:** because *all* reachable nodes are valid, the objective (longest,
  then lexicographically smallest) is applied by comparing every visited path. The comparison,
  not the traversal order, is what makes it correct — so an iterative stack (which visits
  children in reverse order) is as correct as an ordered recursion.

```python
def longestWord(words):
    root = TrieNode()
    for w in words:
        node = root
        for ch in w:
            node = node.children.setdefault(ch, TrieNode())
        node.is_word = True

    best = ""
    stack = [(root, "")]
    while stack:
        node, path = stack.pop()
        if len(path) > len(best) or (len(path) == len(best) and path < best):
            best = path                       # objective applied to EVERY reachable node
        for ch, child in node.children.items():
            if child.is_word:                 # the constraint, pushed into the traversal
                stack.append((child, path + ch))
    return best
```

## 4. Worked example — LC 720, Longest Word in Dictionary

**a. Problem.** Given `words`, return the longest word that can be built one character at a
time by other words in `words`. If several tie, return the lexicographically smallest. If none,
return `""`.
*Constraints:* `1 ≤ words.length ≤ 1000`, `1 ≤ words[i].length ≤ 30`, lowercase letters.

Note the tie-break — it is half the problem, and the half people drop.

**Thought process — what actually goes through your head, in order:**

1. *"Built one character at a time by other words in `words`"* — so it is not a membership
   question, it is a question about **the whole chain of prefixes**. `apple` counts only if
   `a`, `ap`, `app` and `appl` are all present. And the tie-break ("lexicographically
   smallest") is stated in the same breath as the objective, so it is part of the answer, not a
   footnote to it.
2. *First idea: sort `words` and sweep left to right, keeping a set of the words I have already
   proved buildable.* Tempting: one pass, no structure. I write it and it is **wrong** — a
   plain lexicographic sort puts `"apple"` before `"ap"`, so when I test `apple` the set does
   not yet contain its own prefix and I reject a valid word. The fix is to sort by
   `(len(w), w)`, which does work — but I only found that after producing the bug, and it is a
   sorting subtlety rather than an insight about the problem.
3. *Second idea: `S = set(words)`, and for each `w` test `all(w[:i] in S for i in range(1,
   len(w)))`.* This is O(n·L²) ≈ 9·10⁵ at the limits, so it **passes** — I say so out loud
   before proposing anything else. Its flaw is redundancy: checking `apple` re-tests `a`, `ap`,
   `app`, `appl`, every one of which was already tested while checking `appl`.
4. *The pattern becomes visible* when I name the redundancy: buildability is **prefix-closed**,
   so it propagates *down* — if `s` is buildable and `s + c` is a word, `s + c` is buildable.
   Restated on the trie, that is "the root-to-`w` path passes only through terminal nodes."
   Cue: a property closed under prefixes ⇒ push it into the **traversal**, not into a test at
   the leaves. Refuse to enter a non-word child and the set of reachable nodes *is* the set of
   valid answers, computed for every word simultaneously in one pass. What is left is only the
   objective — and since every reachable node is valid, the tie-break belongs in an explicit
   comparison at each node, not in the order I happen to visit them.

**b. Brute force.** `S = set(words)`; for each word check `all(w[:i] in S for i in
range(1, len(w)))`, keep the best. That is O(n·L) prefix slices, each slice costing O(L) to
build and O(L) to hash → **O(n·L²)** = 1000 × 900 = 9·10⁵. This is *fine* for the constraints.
Say so in an interview — then show the trie version and explain what it buys.

**c. Key observation.** The brute force re-derives the same fact many times: checking `apple`
re-tests `a`, `ap`, `app`, `appl`, all of which were already tested while checking `appl`.
Buildability is **prefix-closed**, so it propagates *down* the trie: if the node for `s` is
reachable under the restriction and `s+c` is a word, then `s+c` is buildable. One pass over
the trie computes it for all words simultaneously.

**d. Derivation.** Build the trie. A word `w` is buildable ⟺ every non-empty prefix of `w` is
a word ⟺ every node on the root-to-`w` path (excluding root) has `is_word`. So run a DFS from
the root that refuses to enter a non-word child; the set of reachable nodes is exactly the set
of buildable words. Track the objective as you go.

**e. Dry run.** `words = ["a","banana","app","appl","ap","apply","apple"]`.

Terminals: `a`, `ap`, `app`, `appl`, `apple`, `apply`, `banana`. The node `b` is **not** a
terminal (`"b"` is not in the list), so the whole `banana` branch is unreachable — this is the
pruning doing its job on the first step.

| Pop | `path` | `len` vs `best` | `best` after | Children pushed (`is_word` only) |
|---|---|---|---|---|
| 1 | `""` | 0 vs 0, `"" < ""` false | `""` | `a` ✓ ( `b` skipped: not a word ) |
| 2 | `"a"` | 1 > 0 | `"a"` | `ap` ✓ |
| 3 | `"ap"` | 2 > 1 | `"ap"` | `app` ✓ |
| 4 | `"app"` | 3 > 2 | `"app"` | `appl` ✓ |
| 5 | `"appl"` | 4 > 3 | `"appl"` | `apple` ✓, `apply` ✓ |
| 6 | `"apply"` | 5 > 4 | `"apply"` | none |
| 7 | `"apple"` | 5 == 5, `"apple" < "apply"` | **`"apple"`** | none |

Answer `"apple"`. **Look at rows 6 and 7.** The stack pops `apply` *before* `apple`, so the
traversal order alone gives the wrong answer — it is the explicit lexicographic comparison in
row 7 that fixes it. If you rely on "DFS in sorted order visits the smallest first" you must
actually sort the children *and* push them in reverse for a stack; the explicit comparison is
robust to both and costs nothing.

Contrast `words = ["ab", "abc"]` → `""`, because `"a"` is missing, so even `"ab"` is not
buildable. Verified below.

**f. Code** (executed):

```python
assert longestWord(["w","wo","wor","worl","world"]) == "world"
assert longestWord(["a","banana","app","appl","ap","apply","apple"]) == "apple"
assert longestWord(["yo","ew","fc","zrc","yodn","fcm","qm","fcmz","z","ewq","yod","ewqz","y"]) == "yodn"
assert longestWord(["ab","abc"]) == ""      # "a" absent -> nothing is buildable
assert longestWord(["a","b"]) == "a"        # tie on length -> lexicographically smaller
```

Cross-checked against the brute force on 400 random inputs over the alphabet `{a,b}` — all
agreed.

**g. Complexity.**
- Build: **Θ(Σ|wᵢ|)** — one step per character of input; that is 3·10⁴ steps at the limits.
- DFS: **O(N)** node visits where `N ≤ 1 + Σ|wᵢ|`, since each node is pushed at most once (a
  tree has no cycles). Each visit does O(1) work plus the string concatenation `path + ch`,
  which is O(depth) — so **O(N · L)** total in the worst case, `L ≤ 30`.
  Building `path` from a list and `''.join` at the end removes the factor; at these constraints
  it does not matter, and `path + ch` is clearer.
- Space: **Θ(N)** for the trie, plus O(N·L) for the paths sitting on the stack in the worst
  case (a wide, all-terminal trie).

## 5. Why it is correct

**Claim:** the DFS visits node `v` (with path `p`) **iff** `p` is buildable.

*(⇒)* Induction on depth. The root is visited and its path `""` is vacuously buildable. If `v`
was pushed by `u` then `u` was visited (so `u`'s path is buildable, by IH) and `v.is_word` was
checked before pushing. Buildable(`u`) plus "`v`'s path is a word" is exactly the definition of
Buildable(`v`), since `v`'s path is `u`'s path plus one character. ✓

*(⇐)* Induction on `|p|`. If `p` is buildable and `|p| ≥ 1`, then `p[:-1]` is buildable and
shorter, so by IH its node `u` is visited. `p` is a word, so `u`'s child on `p[-1]` has
`is_word == True`, so the loop pushes it. ✓ ∎

Given that, the objective is applied to **every** element of the valid set, so the maximum is
found. The comparison `len(path) > len(best) or (len(path) == len(best) and path < best)` is a
total order on (length descending, lexicographic ascending) — it is a valid `max` because it
is transitive and every candidate is compared against the incumbent.

**Why no answer is missed:** the valid set is *connected through the root* (prefix-closure
guarantees it), so a DFS from the root reaches all of it. If the property were not
prefix-closed, valid nodes could sit under invalid ones, the restriction would cut them off,
and this whole approach would silently under-report — which is precisely why LC 472 is a
different pattern.

## 6. Mistakes, with counterexamples

**M1 — filtering after the DFS instead of during it.** Visiting all nodes and checking
buildability at the end re-introduces the O(L) test per word and loses the entire point.
Not wrong, just pointless — but it also tempts you into M2.

**M2 — forgetting the lexicographic tie-break.** On `["a","b"]` a length-only comparison
returns whichever is popped first: **`"b"`**. Correct: **`"a"`**. And on the dry-run input,
length-only returns **`"apply"`** instead of **`"apple"`**.

**M3 — requiring the root to be a word.** Writing the loop as "push child if `child.is_word`"
but *starting* with `if not root.is_word: return ""` — the empty string is never in `words`,
so this returns `""` always.

**M4 — using `>=` in the length comparison.** `len(path) >= len(best)` overwrites `best` with
a *later, larger* equal-length word. `["a","b"]` → **`"b"`**. Correct: **`"a"`**. The `>` plus
an explicit `<` on ties is the only combination that is right.

**M5 — assuming words are unique or sorted.** Duplicates are harmless here (the trie collapses
them), but code that sorts `words` and then does a single left-to-right pass with a `set`
must sort by `(len, word)` — sorting lexicographically alone processes `"apple"` before
`"ap"`, and the incremental set is then missing the prefix.

## 7. Interview variations

- **Return *all* buildable words**, not the best one — collect every visited path.
- **Words buildable by *removing* one character at a time** (LC 1048, Longest String Chain):
  now the predecessor is a *subsequence*, not a prefix, so prefix-closure is gone and this
  becomes DP over words sorted by length. Good "why this pattern does not apply" answer.
- **Build using words from a *different* dictionary.** Two tries, or one trie with two flags
  per node — the restriction reads the second flag, the objective reads the first.
- **Longest word where every prefix of length ≥ 2 is a word.** The restriction shifts by a
  constant; the traversal is unchanged. Shows you understand the constraint is a *predicate on
  the edge*, not a fixed rule.
- **Online version:** words arrive one at a time and each query asks for the current best.
  Maintain `best` incrementally — inserting `w` can only make `w` (and words that were blocked
  only by `w`) buildable, so you re-run the restricted DFS from `w`'s node.

## 8. Practice

720 Longest Word in Dictionary · 2416 Sum of Prefix Scores of Strings ·
1048 Longest String Chain (do it, then explain why it is *not* this pattern) ·
472 Concatenated Words

---

# Pattern 4 — Walk the query down, stop at the first terminal

## 1. Intuition — no code

Two facts combine into a one-liner.

1. The terminals encountered along a single root-to-node path appear in **increasing order of
   length** — trivially, because the path is a chain and depth is length.
2. So "the shortest key that is a prefix of `q`" is the **first** terminal you meet while
   walking `q` down the trie.

No comparison, no minimum, no candidate list. Walk and stop. The trie has already sorted the
candidates for you by putting them on a chain.

The dual is just as useful: keep walking and remember the **last** terminal seen, and you have
the *longest* key that is a prefix of `q` (the "longest matching prefix", which is what an IP
routing table computes with a binary trie).

## 2. Recognition

Legal when:
- the question is "which **dictionary key is a prefix of** this query string";
- you need the shortest (stop early) or longest (remember the last) such key;
- there are many queries against one dictionary.

Signals: "replace each word by its root", "the shortest root in the dictionary that forms
it", "longest matching prefix", "which registered code does this number start with".

**Looks applicable and is not: LC 14, Longest Common Prefix.** Again — that is the common
prefix of *the inputs themselves*, not a lookup of inputs against a dictionary. No dictionary,
no pattern.

**Also not:** "which dictionary key is a **substring** of the query". Prefix-anchored walking
does not find matches that start in the middle. Restarting the walk at every index gives
O(|q|·L) and is exactly the naive multi-pattern search that Aho–Corasick fixes.

## 3. Template, derived from the invariant

Walk `q` down the trie. Invariant I gives the unique node for `q[:i+1]` after `i+1` steps, so
the loop index and the node depth stay in lockstep, and `q[:i+1]` is the string spelled so far
— which is why the answer can be produced by **slicing the query**, never by rebuilding a
string from edge labels.

Three exits, and each is forced by the invariant:

1. **`node.is_word` is true** → `q[:i+1]` is a dictionary key and a prefix of `q`. Because
   depth increases monotonically, it is the *shortest* such key. Return it. Continuing would
   find longer ones (that is the "longest" variant).
2. **Child missing** → by II, no key has prefix `q[:i+1]`; and any key that is a prefix of `q`
   and longer than `i` characters would have to have that prefix. So no longer key can match,
   and no shorter one matched (or we would have exited at 1). Return `q` unchanged.
3. **Loop completes** → we walked all of `q` without hitting a terminal, so no key is a prefix
   of `q`. This is the `for ... else` branch — a rare place where Python's `for/else` is
   exactly the right construct, since `else` runs precisely when no `break` fired.

```python
def replaceWords(dictionary, sentence):
    root = TrieNode()
    for w in dictionary:
        node = root
        for ch in w:
            node = node.children.setdefault(ch, TrieNode())
        node.is_word = True

    out = []
    for tok in sentence.split():
        node = root
        for i, ch in enumerate(tok):
            node = node.children.get(ch)
            if node is None:
                out.append(tok)             # exit 2: fell off the trie
                break
            if node.is_word:
                out.append(tok[:i + 1])     # exit 1: FIRST terminal = shortest root
                break
        else:
            out.append(tok)                 # exit 3: never terminal
    return ' '.join(out)
```

## 4. Worked example — LC 648, Replace Words

**a. Problem.** Given `dictionary` of roots and a `sentence`, replace every word in the
sentence that has a root as a prefix with that root. If a word has several roots, use the
**shortest**.
*Constraints:* `1 ≤ dictionary.length ≤ 1000`, `1 ≤ dictionary[i].length ≤ 100`;
`1 ≤ sentence.length ≤ 10⁶`, at most 1000 words in the sentence.

`sentence.length ≤ 10⁶` with ≤1000 words means individual words can be very long (up to ~1000
characters each). Roots are ≤100 characters, so the walk can stop after 100 steps — worth
noting, but the code gets it for free by falling off the trie.

**Thought process — what actually goes through your head, in order:**

1. *"If a word has several roots, use the shortest."* So this is not a membership test — it is
   a **minimisation over the prefixes of the query**. And the shape is asymmetric: the roots
   are a fixed dictionary (≤1000, ≤100 chars) while the sentence is a stream of queries
   (≤1000 words, up to ~1000 characters each). Fixed dictionary + many queries is the standing
   precondition for building anything at all.
2. *First idea: for each sentence word, loop over the dictionary and test `startswith`, keeping
   the shortest hit.* It is the direct transcription of the statement, which is why it is the
   reflex. Rejected on cost: 1000 × 1000 × 100 = 10⁸ character comparisons, borderline-to-dead
   in Python. It also makes "shortest" an explicit `min` over the matches, when the answer
   ought to fall out of the order I find them in.
3. *Second idea: put the roots in a `set` and test `word[:i] in S` for `i = 1, 2, 3, …`,
   stopping at the first hit.* This is a real improvement — increasing `i` means the first hit
   **is** the shortest root, no `min` needed. But each slice costs O(i) to build and another
   O(i) to hash, so a single 1000-character sentence word costs O(M²) even though every root is
   at most 100 characters long. I am paying to re-read and re-hash the same prefix over and
   over.
4. *The observation that makes it work:* every root that could match a given word is a **prefix
   of that word**, so all the candidates lie on **one chain** in the trie, ordered by depth =
   length. Walking the word down that chain tests all of them at once, one character at a time,
   and never re-reads a character. Cue: "which dictionary key is a prefix of this string, and I
   want the shortest" ⇒ walk the query down and **stop at the first terminal**. The idea-3
   version was already walking that chain — the trie is what stops it from rebuilding and
   rehashing every prefix. (And the dual falls out for free: keep walking, remember the *last*
   terminal, and you have longest-matching-prefix, which is a routing table.)

**b. Brute force.** For each sentence word, for each root, test `word.startswith(root)`, keep
the shortest match: **O(W · D · R)** where W = words, D = dictionary size, R = root length =
1000 × 1000 × 100 = **10⁸ character comparisons**. Borderline-to-dead in Python.

**c. Key observation.** For a single word, all the roots that could match are prefixes of that
word — so they lie on **one chain** in the trie, ordered by length. Testing them separately is
redundant: the walk down that chain tests all of them simultaneously, one character at a time,
and the first terminal is by construction the shortest.

**d. Derivation.** Build a trie of the roots (Θ(Σ root lengths), once). For each sentence word,
walk it down. First terminal → answer, and stop. Missing child → no root matches, and stop.
Total per word: O(min(|word|, max root length)) instead of O(D · R).

**e. Dry run.** `dictionary = ["cat","bat","rat"]`, `sentence = "the cattle was rattled by the
battery"`. Trie: `root → {c,b,r}`, `c→a→t*`, `b→a→t*`, `r→a→t*`.

| Token | Walk | Exit | Output |
|---|---|---|---|
| `the` | `t` not a child of root | 2 (missing child, i=0) | `the` |
| `cattle` | `c` → `ca` → `cat` is terminal at i=2 | 1 | **`cat`** |
| `was` | `w` not a child of root | 2 (i=0) | `was` |
| `rattled` | `r` → `ra` → `rat` terminal at i=2 | 1 | **`rat`** |
| `by` | `b` ok, then `y` not a child of `b` | 2 (i=1) | `by` |
| `the` | `t` missing | 2 | `the` |
| `battery` | `b` → `ba` → `bat` terminal at i=2 | 1 | **`bat`** |

Result: `"the cat was rat by the bat"`. Note `battery` costs **three** steps, not seven — the
walk stops at the terminal, so long words are not fully scanned.

**f. Code** (executed):

```python
assert replaceWords(["cat","bat","rat"], "the cattle was rattled by the battery") \
       == "the cat was rat by the bat"
assert replaceWords(["a","b","c"], "aadsfasf absbs bbab") == "a a b"
assert replaceWords(["a","aa","aaa","aaaa"],
                    "a aa a aaaa aaa aaa aaa aaaaaa bbb baba ababa") \
       == "a a a a a a a a bbb baba a"
assert replaceWords(["catt","cat","bat","rat"],
                    "the cattle was rattled by the battery") \
       == "the cat was rat by the bat"      # "cat" wins over "catt": shortest, not first-inserted
```

**g. Complexity.** Let `D` = number of roots, `R` = max root length, `W` = number of sentence
words, `M` = max sentence-word length.
- Build: **Θ(Σ root lengths)** ≤ Θ(D·R) = 10⁵ — one step per input character.
- Per query word: **O(min(M, R))** — the walk cannot go deeper than the trie, and the trie's
  depth is `R`. So the answer is found in ≤100 steps even for a 1000-character word.
- Total: **Θ(D·R + W·min(M,R))** ≈ 10⁵ + 10⁵ — three orders of magnitude under the brute force.
- Space: **Θ(D·R)** nodes worst case (no shared prefixes among roots), plus O(sentence) output.

## 5. Why it is correct

**Every key that is a prefix of `q` lies on the root-to-`q` walk.** If `k` is a prefix of `q`,
then by invariant I the node for `k` is reached by spelling `k`, and spelling `q` passes
through it after `|k|` steps. So the walk enumerates **all** candidates, in increasing length
order, and misses none.

**The first terminal is the shortest key that is a prefix of `q`.** The walk visits depths
1, 2, 3, … in order; a terminal at depth `d` means a key of length `d`. The first one
encountered therefore has minimum length among candidates. ∎

**Stopping on a missing child loses nothing.** If `children[q[i]]` is absent, invariant II says
no key has prefix `q[:i+1]`. Any key that is a prefix of `q` with length > `i` would have
`q[:i+1]` as its own prefix, so no such key exists. All candidates of length ≤ `i` have already
been tested. Hence nothing remains. ∎

**`for/else` is exactly right for exit 3.** `else` executes iff no `break` occurred, i.e. iff
neither exit 1 nor exit 2 fired, i.e. iff we consumed all of `q` with no terminal. Using a
sentinel variable instead is equivalent but more error-prone; using `if not matched` after the
loop without resetting `matched` per token is a real bug that produces stale replacements.

## 6. Mistakes, with counterexamples

**M1 — taking the longest match instead of the first.**
```python
def replaceWords_longest(dictionary, sentence):    # WRONG for LC 648
    root = TrieNode()
    for w in dictionary:
        node = root
        for ch in w:
            node = node.children.setdefault(ch, TrieNode())
        node.is_word = True
    out = []
    for tok in sentence.split():
        node, best = root, None
        for i, ch in enumerate(tok):
            node = node.children.get(ch)
            if node is None:
                break
            if node.is_word:
                best = tok[:i + 1]          # keeps going -> keeps the LONGEST
        out.append(best if best else tok)
    return ' '.join(out)
```
`dictionary = ["cat", "cattle"]`, `sentence = "cattle"` → **`"cattle"`**.
Correct: **`"cat"`**. (This exact code *is* the right answer for a longest-matching-prefix
problem — the bug is using it for LC 648.)

**M2 — assuming the dictionary order decides ties.** With `["catt","cat", ...]` a
first-inserted-wins implementation returns `"catt"` for `"cattle"`. Correct: **`"cat"`**. The
trie makes order irrelevant, which is one of its quiet advantages here.

**M3 — `sentence.split(' ')` instead of `sentence.split()`.** On any input with a double space
or leading space, `split(' ')` yields `''` entries; the walk on `''` hits the `for/else` and
emits an empty token, and `' '.join` then produces doubled spaces. LC's inputs are clean, but
the habit is wrong.

**M4 — rebuilding the root from edge labels.** Accumulating `chars.append(ch)` and joining is
O(L) extra work and a place to get the off-by-one wrong. `tok[:i+1]` is the same string,
already materialised: the walked prefix **is** a slice of the query. (`i+1`, not `i`, because
`i` is the index of the character *just consumed*.)

**M5 — checking `is_word` before descending.** Testing `root.is_word` at the top would allow
the empty root to match. Descend first, then test — the loop body order matters.

## 7. Interview variations

- **Longest matching prefix** (IP routing, phone-number prefix billing): keep walking, remember
  the last terminal, return it. Two lines' difference, opposite semantics.
- **Return which root matched, not the replacement.** Store the root string on the terminal
  node (Pattern 7's trick) — avoids the slice and generalises to normalised keys.
- **Roots may be added/removed online.** The trie handles it; a sorted-array + `bisect`
  alternative does not (O(n) per insert).
- **Case- or accent-insensitive matching.** Normalise both the roots and the query *before*
  the walk. Normalising mid-walk breaks lockstep whenever normalisation changes length.
- **Numeric prefixes (phone plans, IP CIDR).** Same pattern over digits or bits — this is
  literally what a routing trie is, and it is the bridge to Pattern 8.
- **Count how many roots are prefixes of `q`.** Do not stop; count terminals along the walk.
  Θ(|q|), and impossible for a hash set without trying every prefix.

## 8. Practice

648 Replace Words · 720 Longest Word in Dictionary · 820 Short Encoding of Words ·
1233 Remove Sub-Folders from the Filesystem

---

# Pattern 5 — Payloads on nodes: subtree aggregates

## 1. Intuition — no code

So far a node carried one bit: "a key ends here". Nothing stops it carrying a number, a
string, or a cached list.

The powerful case is an **aggregate over the node's subtree**. By invariant III the subtree at
node `s` holds exactly the keys with prefix `s` — so a field on that node that summarises its
subtree is, by definition, the answer to a prefix query. "Sum of values of keys starting with
`s`" becomes one field read after an Θ(|s|) walk.

Maintaining it is the interesting part, and the trick is **delta propagation**: the nodes whose
subtree contains key `k` are precisely the nodes on the root-to-`k` path — there are exactly
`|k| + 1` of them, and they are exactly the nodes you walk through when inserting `k`. So an
update to `k`'s value is applied to those nodes on the way down. Θ(L), not Θ(subtree).

**The delta, not the value.** If you add the new value you get "sum of everything ever
inserted"; if the operation is an *overwrite*, the correct increment is `new - old`, and you
need a side table to know `old`. That side table is not a hack — it is where the *current*
value of each key lives; the trie stores only aggregates.

## 2. Recognition

Legal when:
- queries are **aggregates over all keys sharing a prefix** — sum, count, max, min, or any
  operation that is *decomposable* (computable from children's values);
- updates touch **one key at a time**, so only one root-to-leaf path needs changing.

The aggregate must be **incrementally maintainable under the update you support**. Sum and
count are, under both insert and overwrite (subtract the old, add the new). **Max is not**
under decrease: lowering a key's value can lower a subtree max, and you cannot recompute it
from the path alone — you would need to rescan the subtree, or store a heap/multiset per node.
That asymmetry is a good interview question and a real design constraint.

**Looks applicable and is not: "sum of values of all keys that *contain* substring s".**
Substrings are not prefixes; the keys sharing a substring are scattered across the trie, not
gathered in a subtree. Invariant III does not apply, and no per-node field can answer it.

## 3. Template, derived from the invariant

> **Aggregate invariant:** for every node `v`, `v.total == Σ { value(k) : k is a key in the
> subtree of v }`. Equivalently, by III: the sum over keys whose prefix is `v`'s path.

- **Which nodes change when `value(k)` changes by `δ`?** Exactly those `v` with `k` in their
  subtree, i.e. those whose path is a prefix of `k` — the root and the `|k|` nodes on `k`'s
  path. Nothing else. So the update walks `k` and adds `δ` at every step, **including the
  root** (the root's subtree is everything, and its aggregate is the total).
- **What is `δ`?** For "insert overwrites", `δ = new − old`, with `old = 0` if `k` is new.
  Requires remembering `old`: a plain dict `key → value`.
- **Query.** `sum(prefix)` is one walk plus one field read; a missing child means no key has
  that prefix, so the sum over the empty set is `0`.
- **Why the root gets `+= δ` outside the loop:** the loop body updates the node *after*
  stepping, so the root would otherwise never be touched — and `sum("")` must return the
  grand total.

```python
class SumNode:
    __slots__ = ('children', 'total')
    def __init__(self):
        self.children = {}
        self.total = 0

class MapSum:
    def __init__(self):
        self.root = SumNode()
        self.vals = {}                       # the authoritative key -> value map

    def insert(self, key: str, val: int) -> None:
        delta = val - self.vals.get(key, 0)  # overwrite semantics live HERE
        self.vals[key] = val
        node = self.root
        node.total += delta                  # the root's subtree is everything
        for ch in key:
            node = node.children.setdefault(ch, SumNode())
            node.total += delta

    def sum(self, prefix: str) -> int:
        node = self.root
        for ch in prefix:
            node = node.children.get(ch)
            if node is None:
                return 0                     # no key has this prefix: empty sum
        return node.total
```

## 4. Worked example — LC 677, Map Sum Pairs

**a. Problem.** `insert(key, val)` — if `key` already exists, **overwrite** its value.
`sum(prefix)` — total of the values of all keys starting with `prefix`.
*Constraints:* `1 ≤ key.length, prefix.length ≤ 50`, lowercase letters, `1 ≤ val ≤ 1000`, at
most 50 calls.

The constraints are tiny — a `dict` plus a linear scan passes easily. Say that first. The
problem is a *design* question: it is testing whether you can maintain a derived quantity
incrementally, and the trie is the vehicle.

**Thought process — what actually goes through your head, in order:**

1. *The word "overwrite" in the `insert` spec.* That is the whole problem. It means the
   structure must support a **decrease**, not just accumulation — and any design that only ever
   adds is dead on arrival. The constraints (≤50 calls, keys ≤50 chars) are tiny, which tells
   me speed is not what is being tested: this is a *design* question about maintaining a
   derived quantity.
2. *First idea: a plain `dict` plus `sum(v for k, v in d.items() if k.startswith(p))`.* Correct,
   three lines, instant at these limits — I state it first, because refusing to say the simple
   answer is its own mistake. Rejected as the *final* answer because every query re-reads the
   entire map: the cost is O(n·L) per `sum`, and the point of the problem is the workload where
   that fails (autocomplete scoring, where `sum` is called on every keystroke).
3. *Second idea: build a trie, store each key's value on its terminal node, and DFS the subtree
   on query.* This felt like progress — the trie at least groups the right keys together.
   Rejected because it is **O(subtree) per query**, which for a shallow prefix like `"a"` visits
   nearly every node: the same amount of work as the dict scan, plus pointer chasing, so it is
   strictly *slower* than the thing I was trying to beat.
4. *The flip:* the query prefix **is** a node, and the answer is a property of that node's
   subtree — so do not compute the aggregate at query time, **store** it on the node. Then the
   only real question is maintenance: which nodes' aggregates contain key `k`? Exactly the
   `|k| + 1` nodes whose path is a prefix of `k` — which is precisely the walk `insert` already
   performs. Cue: "sum/count over all keys with a given prefix" ⇒ node payload, maintained by
   pushing a **delta** down one root-to-key path in Θ(|k|). And because `insert` overwrites, the
   delta is `new − old`, which forces a side `dict` to remember `old`: the trie holds only
   aggregates, and no aggregate can tell you one key's value back.

**b. Brute force.** `d = {}`; `sum(p)` is `sum(v for k, v in d.items() if k.startswith(p))` →
**O(n·L)** per query. Correct, and at 50 calls, instant. Its flaw is that every query re-reads
the entire map, so it does not scale to a real autocomplete-scoring workload.

**c. Key observation.** Every query prefix corresponds to a node, and the answer is a property
of that node's **subtree**. Subtrees are nested along a path, so a single key's value belongs
to exactly the aggregates on its own root-to-leaf path — `|k| + 1` of them. That is a small,
*known* set of places to update, which converts the O(n·L) query into an O(1) read after an
O(|p|) walk.

**d. Derivation.** Add `total` to every node with the aggregate invariant. On update, push the
**delta** down `k`'s path (Θ(|k|)). On query, walk to the prefix node and read `total`
(Θ(|p|)). Keep the authoritative `key → value` map on the side so the delta is computable.

**e. Dry run.** `insert("apple",3)`, `sum("ap")`, `insert("app",2)`, `sum("ap")`,
`insert("apple",2)`, `sum("ap")`.

Nodes on the path: `root, a, ap, app, appl, apple`.

| # | Call | δ | `root` | `a` | `ap` | `app` | `appl` | `apple` | Returns |
|---|---|---|---|---|---|---|---|---|---|
| 0 | (empty) | — | 0 | – | – | – | – | – | |
| 1 | `insert("apple",3)` | `3−0 = 3` | 3 | 3 | 3 | 3 | 3 | 3 | — |
| 2 | `sum("ap")` | — | 3 | 3 | **3** | 3 | 3 | 3 | **3** |
| 3 | `insert("app",2)` | `2−0 = 2` | 5 | 5 | 5 | 5 | 3 | 3 | — |
| 4 | `sum("ap")` | — | 5 | 5 | **5** | 5 | 3 | 3 | **5** |
| 5 | `insert("apple",2)` | `2−3 = −1` | 4 | 4 | 4 | 4 | 2 | 2 | — |
| 6 | `sum("ap")` | — | 4 | 4 | **4** | 4 | 2 | 2 | **4** |

Row 3 is the point of the whole pattern: inserting `"app"` bumps `root..app` but leaves `appl`
and `apple` at 3, because `"app"` is not in *their* subtrees. Row 5 is the second point: the
negative delta silently corrects five nodes at once, with no knowledge of what else is stored.

**f. Code** (executed):

```python
ms = MapSum()
ms.insert("apple", 3);  assert ms.sum("ap") == 3
ms.insert("app", 2);    assert ms.sum("ap") == 5
ms.insert("apple", 2);  assert ms.sum("ap") == 4       # overwrite, not add
assert ms.sum("apple") == 2
assert ms.sum("b") == 0
assert ms.sum("") == 4                                  # root holds the grand total
```

Cross-checked against a dict + `startswith` scan on 300 random operation sequences — all
agreed.

**g. Complexity.**
- `insert(key, val)`: **Θ(|key|)** time — one dict lookup, one possible allocation and one
  `+=` per character; the delta lookup is O(|key|) to hash the key. **O(|key|)** space in the
  worst case (all-new path).
- `sum(prefix)`: **Θ(|prefix|)** time, **O(1)** space — a walk plus one field read. Crucially
  **independent of how many keys share the prefix**, which is the entire improvement over the
  brute force.
- Space: **Θ(N)** nodes + **Θ(Σ|keys|)** for the side map.

## 5. Why it is correct

**Invariant:** after every `insert`, for every node `v`, `v.total == Σ { vals[k] : v's path is
a prefix of k, k ∈ vals }`.

*Initially* the trie is a lone root with `total = 0` and `vals` is empty. ✓

*Preservation.* Consider `insert(key, val)` with `old = vals.get(key, 0)` and `δ = val − old`.
Partition the nodes into two sets:
- **Nodes whose path is a prefix of `key`.** These are exactly the `|key| + 1` nodes visited
  by the walk (by invariant I, spelling `key` passes through exactly the nodes for its
  prefixes, and no others have a path that is a prefix of `key`). Their sums each contain the
  term `vals[key]`, which changes by exactly `δ`; the code adds `δ` to each. ✓
- **All other nodes.** Their path is not a prefix of `key`, so `key` is not in their subtree,
  so their sum does not contain `vals[key]` and must not change; the code does not touch them
  (the walk visits only the first set). ✓

Newly created nodes start at `total = 0` and immediately receive `+= δ`. Their subtree contains
exactly `key` (they were just created on `key`'s path and have no other descendants), so their
correct sum is `vals[key] = old + δ = 0 + δ` — `old` is 0 for a node that did not exist. ✓ ∎

**Then `sum(prefix)` is correct** because the node for `prefix` (if any) satisfies the
invariant, and if there is no such node, invariant II says no key has that prefix, so the empty
sum `0` is right.

**Why the side map is not optional.** The trie stores only aggregates; from `total` alone you
cannot recover a single key's value (many keys may sit under a node). Without `old`, an
overwrite is indistinguishable from an addition — mistake M1.

## 6. Mistakes, with counterexamples

**M1 — adding instead of applying a delta.**
```python
class MapSumAdd:                              # WRONG
    def __init__(self):
        self.root = SumNode()
    def insert(self, key, val):
        node = self.root
        node.total += val                     # no delta, no overwrite semantics
        for ch in key:
            node = node.children.setdefault(ch, SumNode())
            node.total += val
    def sum(self, prefix):
        node = self.root
        for ch in prefix:
            node = node.children.get(ch)
            if node is None:
                return 0
        return node.total

m = MapSumAdd()
m.insert("apple", 3)
m.insert("apple", 2)
assert m.sum("ap") == 5        # WRONG OUTPUT: 5. Correct answer: 2.
```
`insert("apple",3)` then `insert("apple",2)` gives `sum("ap") == 5`. Correct: **2**. The
problem says *overwrite*. This is the single most common LC 677 failure.

**M2 — forgetting the root.** Updating only inside the loop leaves `root.total` at 0, so
`sum("")` returns **0** while the correct grand total is nonzero. LC never queries `""`
(prefix length ≥ 1), so this bug ships undetected and then breaks the moment the structure is
reused.

**M3 — storing the value on the terminal node only, and summing the subtree per query.** That
is correct but O(subtree) per query — it throws away the entire benefit and is slower than the
dict brute force for shallow prefixes.

**M4 — maintaining `max` with the same delta trick.** `insert("a", 5)`, `insert("b", 3)`, then
`insert("a", 1)`. A path-only update cannot lower `root.max` from 5 to 3, because the new
maximum lives in a *sibling* subtree that the walk never visits. Wrong output: **5**. Correct:
**3**. Sum and count are group operations with inverses; max is not. Fix: store a
`Counter`/heap of values per node, or recompute from children on the way back up (Θ(L·Σ)).

**M5 — negative values plus lazy deletion.** If values may be negative, `total == 0` no longer
means "empty subtree", so you cannot use it to prune nodes during deletion. Keep a separate
count if you want to unlink.

## 7. Interview variations

- **Count instead of sum** (`countWordsStartingWith`) — same structure, `δ = ±1`. This is
  Pattern 1's `TrieII`.
- **Min/max under insert-only.** Fine with the path trick (both are monotone under insert).
  Breaks under overwrite/delete, as in M4.
- **Weighted autocomplete**: each node caches the top-k `(score, word)` under it. Now updates
  are Θ(L·k) and queries Θ(|p|) — this is Pattern 6 with a heap-shaped payload, and it is
  what LC 642 (Design Search Autocomplete System) actually asks for.
- **`sum` over a *range* of keys** (`"apx" ≤ k ≤ "aqz"`): a trie can do it (two walks and a
  subtree-sum difference) but a sorted array + prefix sums is simpler unless keys change.
- **Concurrent updates.** The path-update pattern touches O(L) nodes, so per-node locks give
  fine-grained concurrency — a good answer to "how would you make this thread-safe?"
- **Deletion.** `insert(key, 0)` is not deletion — the key stays in `vals` and the nodes stay
  allocated. Real deletion needs a count per node to know when to unlink (Pattern 1's `erase`).

## 8. Practice

677 Map Sum Pairs · 1804 Implement Trie II (Prefix Tree) · 2416 Sum of Prefix Scores of Strings ·
642 Design Search Autocomplete System

---

# Pattern 6 — Top-k under a prefix (precomputed at build time)

## 1. Intuition — no code

Autocomplete asks the same question at every keystroke: "the 3 lexicographically smallest
products with this prefix". Answering it by DFS-ing the subtree costs O(subtree) per keystroke.

But notice: the answer for a node **never changes** once the dictionary is fixed. So compute
it during the build.

And there is a trick that makes the build almost free. Insert the words **in sorted order**.
Then the first three words to pass through any node are, by construction, the three smallest
words under it — because sorted order means every earlier word is smaller, and a word passes
through node `v` exactly when `v`'s path is its prefix. So "append to `v.top` if
`len(v.top) < 3`" is all the maintenance there is. No comparisons, no heap, no sorting per
node.

At query time, each keystroke is one edge step, and the answer is already sitting there.

## 2. Recognition

Legal when:
- the dictionary is **static** (or rebuilt in batches);
- queries ask for the **top-k under a prefix** by a fixed order (lexicographic, score, freq);
- `k` is small and known at build time.

Signals: "return up to 3 suggested products after each character typed", "top k completions",
"autocomplete".

**Looks applicable and is not: LC 692, Top K Frequent Words.** There is no prefix in the
question — it is a global top-k, which is a heap over a counter. A trie adds nothing because
there is no prefix structure to exploit.

**Also weakly applicable: LC 1268 itself.** With `products.length ≤ 1000` and
`Σ|products[i]| ≤ 2·10⁴`, sorting and `bisect` is five lines and measurably competitive
(0.0013 s vs 0.0008 s on the 13k-word corpus in 0.5). Build the trie when the dictionary
**changes**, when `k` is large, or when the order is by a score you also maintain incrementally.

## 3. Template, derived from the invariant

Invariant III: node `v`'s subtree is exactly the keys with prefix `v`'s path. So "top-3 under
`v`" is well-defined per node, and it is what we cache.

> **Cache invariant:** `v.top` holds the ≤3 lexicographically smallest keys with prefix
> `v`'s path, in increasing order.

**Establishing it during insertion.** Insert keys in increasing lexicographic order. When key
`w` is inserted, it walks through exactly the nodes for its own prefixes (invariant I) — i.e.
exactly the nodes under which `w` belongs. At each such node, every key already inserted is
smaller than `w`. Therefore:
- if `len(v.top) < 3`, `w` is among the 3 smallest seen so far → append, and it lands in
  sorted position because insertions are in increasing order;
- if `len(v.top) == 3`, all three are smaller than `w` → `w` cannot be in the top 3, so skip.

That is the entire maintenance rule, and it is *derived*, not memorised: the `< 3` test is
correct **only** because insertion order is sorted. Insert unsorted and it silently produces
"the first 3 inserted", which is a different (wrong) answer — mistake M1.

**Querying.** One edge step per typed character. Once the node is `None`, every longer prefix
is also absent (invariant II), so all remaining answers are empty — the `if node is not None`
guard carries that forward without a special case.

```python
class SugNode:
    __slots__ = ('children', 'top')
    def __init__(self):
        self.children = {}
        self.top = []

def suggestedProducts(products, searchWord):
    root = SugNode()
    for w in sorted(set(products)):          # sorted: the "< 3" rule depends on it
        node = root
        for ch in w:
            node = node.children.setdefault(ch, SugNode())
            if len(node.top) < 3:
                node.top.append(w)
    res, node = [], root
    for ch in searchWord:
        node = node.children.get(ch) if node is not None else None
        res.append(node.top if node is not None else [])
    return res
```

## 4. Worked example — LC 1268, Search Suggestions System

**a. Problem.** After each character of `searchWord` is typed, return **at most 3** products
from `products` that share the prefix typed so far, choosing the three lexicographically
smallest.
*Constraints:* `1 ≤ products.length ≤ 1000`, `Σ|products[i]| ≤ 2·10⁴`,
`1 ≤ searchWord.length ≤ 1000`, lowercase letters.

**Thought process — what actually goes through your head, in order:**

1. *"After each character is typed."* The queries are not independent lookups — they are the
   **nested prefixes of one string**, in order. That nesting is a gift I should not throw away.
   Two more things are pinned by the statement: `k = 3` is fixed at build time, and the order
   is plain lexicographic, so "which three" is decided by a total order I already have.
2. *First idea: per prefix, filter and sort —* `sorted(p for p in products if
   p.startswith(prefix))[:3]`. It passes on LeetCode and it is the right first answer to say
   out loud. Rejected as the *design* because it wastes twice over: the filter is redone for
   every prefix even though the candidate set only ever **shrinks** as characters are typed,
   and the sort is redone per prefix even though **one** global sort determines every answer in
   the problem.
3. *Second idea: build the trie, walk to the prefix node, then DFS its subtree in sorted child
   order and stop after 3.* Correct, and it fixes the first waste. Rejected because it still
   pays O(subtree) per keystroke — and the answer for a node **never changes** once the
   dictionary is fixed, so recomputing it 1000 times is work I can move to build time and
   never repeat.
4. *The moment:* if the answer per node is fixed, cache it — and the maintenance is nearly free
   **if I insert in sorted order**. A word passes through exactly the nodes for its own
   prefixes, and every word inserted before it is smaller, so the first three words to pass
   through a node are by construction the three smallest under it. `if len(node.top) < 3:
   append` is the entire rule — no heap, no per-node sort, no comparison. Cue: static
   dictionary + top-k under a prefix by a fixed order ⇒ precompute at build time and make
   insertion order agree with the objective. The second cue, the one that is easy to miss:
   because prefixes nest, the query is **one monotone descent** across the whole search word,
   and a node that dies stays dead — never restart from the root.

**b. Brute force.** For each of the `|searchWord|` prefixes, filter and sort:
`sorted(p for p in products if p.startswith(prefix))[:3]` →
**O(|searchWord| · (n·L + n log n · L))** ≈ 1000 × (1000·20 + …) = ~10⁷–10⁸ character
operations. It passes on LeetCode, and it is the right *first* answer to state.

**c. Key observation.** Two independent wastes. (i) The same filtering work is redone for
every prefix, even though the candidate set only ever **shrinks** as characters are typed.
(ii) Sorting is redone per prefix, even though one global sort determines every answer.

Fix (i) with the trie (nested prefixes = nested subtrees). Fix (ii) by sorting once — and
then the "top 3" per node falls out of insertion order for free.

**d. Derivation.** Sort products once: **O(n·L·log n)**. Insert in that order, appending to
`v.top` while it has room: **O(Σ|products|)** total, since each insertion touches |w| nodes and
does O(1) work at each. Query: one step per typed character, answer read directly:
**O(|searchWord|)**.

**e. Dry run.** `products = ["mobile","mouse","moneypot","monitor","mousepad"]`,
`searchWord = "mouse"`. Sorted: `mobile, moneypot, monitor, mouse, mousepad`.

Building — `top` after each insertion, at the interesting nodes:

| Insert | `m` | `mo` | `mob` | `mon` | `mou` | `mous` |
|---|---|---|---|---|---|---|
| `mobile` | `[mobile]` | `[mobile]` | `[mobile]` | – | – | – |
| `moneypot` | `[mobile,moneypot]` | same | – | `[moneypot]` | – | – |
| `monitor` | `[mobile,moneypot,monitor]` | same | – | `[moneypot,monitor]` | – | – |
| `mouse` | **full, skipped** | full | – | – | `[mouse]` | `[mouse]` |
| `mousepad` | full, skipped | full | – | – | `[mouse,mousepad]` | `[mouse,mousepad]` |

Querying `"mouse"`:

| Typed | Node | Answer |
|---|---|---|
| `m` | `m` | `["mobile","moneypot","monitor"]` |
| `mo` | `mo` | `["mobile","moneypot","monitor"]` |
| `mou` | `mou` | `["mouse","mousepad"]` |
| `mous` | `mous` | `["mouse","mousepad"]` |
| `mouse` | `mouse` | `["mouse","mousepad"]` |

Row `mouse` in the build table is the one to study: node `m` is already full when `mouse`
arrives, and skipping is **correct** precisely because the three words already there are
lexicographically smaller. That is the sorted-insertion argument in action.

**f. Code** (executed):

```python
assert suggestedProducts(["mobile","mouse","moneypot","monitor","mousepad"], "mouse") == [
    ["mobile","moneypot","monitor"],
    ["mobile","moneypot","monitor"],
    ["mouse","mousepad"],
    ["mouse","mousepad"],
    ["mouse","mousepad"]]
assert suggestedProducts(["havana"], "havana") == [["havana"]] * 6
assert suggestedProducts(["bags","baggage","banner","box","cloths"], "bags") == [
    ["baggage","bags","banner"], ["baggage","bags","banner"], ["baggage","bags"], ["bags"]]
assert suggestedProducts(["havana"], "tatiana") == [[]] * 7    # dies at 't', stays dead
```

**The five-line alternative** — worth knowing, and often the better interview answer here:

```python
import bisect

def suggestedProducts_bisect(products, searchWord):
    ps = sorted(products)
    res, prefix, lo = [], "", 0
    for ch in searchWord:
        prefix += ch
        lo = bisect.bisect_left(ps, prefix, lo)   # lo only grows: prefixes are nested
        res.append([w for w in ps[lo:lo + 3] if w.startswith(prefix)])
    return res
```
A prefix defines a **contiguous range** in sorted order, and the ranges nest as characters are
typed — so `lo` is monotone and the binary search can start from the previous `lo`. Verified
identical to the trie version on the four fixed cases and 300 random inputs.

**g. Complexity.**
- Build: **O(n·L·log n)** to sort (comparisons cost up to L) + **Θ(Σ|products|)** to insert —
  one node step and O(1) work per character.
- Query: **Θ(|searchWord|)** — one edge step per character, answer read, no copying if you
  return the cached list by reference.
- Space: **Θ(N + 3·N)** = Θ(N) — each node stores ≤3 *references* to existing strings, not
  copies. The 3 is `k`; for large `k` this becomes Θ(k·N) and the approach stops paying.
- `bisect` version: **O(n·L·log n)** to sort, then **O(log n · L)** per character with **O(1)**
  extra space beyond the sorted list.

## 5. Why it is correct

**Claim:** after inserting all keys in increasing order, `v.top` is the sorted list of the ≤3
smallest keys with `v`'s path as a prefix.

Fix a node `v` and let `K_v = {k : v's path is a prefix of k}`, listed in increasing order as
`k₁ < k₂ < …`. By invariant I, insertion of `k` walks through `v` **iff** `k ∈ K_v`. Insertions
happen in increasing order, so `v` is visited by `k₁, k₂, k₃, …` in that order. The rule
appends while `len < 3`, so `v.top = [k₁, k₂, k₃]` (or all of `K_v` if fewer) — sorted, because
they were appended in increasing order. ∎

**Skipping is safe** because when `v.top` is full, the arriving key is larger than all three
(sorted order), so it is not in the top 3.

**The query is correct** because the node for `searchWord[:i+1]` is exactly the node whose
cached list answers keystroke `i`; and if it does not exist, invariant II says no product has
that prefix, so `[]` is right — and no longer prefix can exist either, which is why the guard
propagates `None` forward instead of restarting from the root.

**Why `sorted(set(products))`:** with duplicate products, the same string would be appended
twice to a node's `top`, returning `["mouse","mouse","mousepad"]`. LC 1268 guarantees
uniqueness; the `set` costs nothing and makes the code robust to the variant that does not.

## 6. Mistakes, with counterexamples

**M1 — inserting unsorted.** With `products = ["mobile","mouse","moneypot","monitor",
"mousepad"]` inserted in the given order, the query `"mo"` returns
**`["mobile","mouse","moneypot"]`**. Correct: **`["mobile","moneypot","monitor"]`**. The cache
holds "first three inserted", not "three smallest", and the `< 3` rule is only valid under
sorted insertion. Verified.

**M2 — sorting each node's `top` at the end instead of inserting sorted.** That fixes the
*order* of the three but not *which* three: sorting `["mobile","mouse","moneypot"]` gives
`["mobile","moneypot","mouse"]` — still wrong, `monitor` is missing.

**M3 — restarting the walk from the root for each prefix.** Correct but O(|searchWord|²)
steps; on a 1000-character search word that is 5·10⁵ steps instead of 10³. The nesting of
prefixes is exactly what makes the single monotone walk valid — and it is the same insight
that makes `lo` monotone in the `bisect` version.

**M4 — returning `[]` for a missing node but then continuing from the root.** After a dead
prefix every later answer must also be `[]` (invariant II: no key has a prefix of the dead
prefix's extensions). Code that resets `node = root` on failure returns non-empty answers for
later characters. On `products=["havana"], searchWord="tatiana"`, a reset-on-failure version
returns `[[], ["havana"], ...]` at the `a` positions. Correct: seven empty lists.

**M5 — mutating the returned lists.** `res.append(node.top)` shares the cached list by
reference. If the caller mutates a returned list, the trie is corrupted for all later queries.
Return `list(node.top)` if the API is public; keep the reference if you own both sides (LC
does).

## 7. Interview variations

- **Top-k by frequency/score, not lexicographic.** Sorted insertion no longer helps; keep a
  size-k min-heap per node, or sort by `(-score, word)` before insertion — then the same
  `< k` rule works again, because "sorted by the objective" is the actual precondition.
- **Dictionary changes online** (LC 642). Cached tops must be repaired along the inserted
  word's path: Θ(L·k) per insert with a small heap per node. Deletion is much harder — a
  removed word may be replaced by one that was never cached, so nodes need the full candidate
  set or a rebuild.
- **k given at query time.** Caching a fixed 3 stops working; store the subtree's sorted key
  list at nodes near the root only (a hybrid), or just DFS the subtree in sorted child order
  and stop after k — Θ(|p| + k·L).
- **Prefix *and* suffix constraints** (LC 745): index keys by `suffix + '#' + word` in one
  trie, so a single walk enforces both. A genuinely clever trick worth knowing.
- **Fuzzy autocomplete.** Combine with Pattern 2's budgeted DFS.
- **Very large dictionary, few queries.** Skip the trie: sort + `bisect`, as above.

## 8. Practice

1268 Search Suggestions System · 642 Design Search Autocomplete System ·
745 Prefix and Suffix Search · 692 Top K Frequent Words (argue why a trie does *not* help)

---

# Pattern 7 — Trie × grid backtracking (the pruning trie)

**This is the most important trie problem there is.** Not because the trie is hard, but because
it is the cleanest example of the general move: *two search spaces are being explored at once,
and the trie is the one that does the pruning.*

## 1. Intuition — no code

Naively, "find which of these 3·10⁴ words appear in this 12×12 grid" is 3·10⁴ independent grid
searches. Each one wanders the grid guided by *its own* word.

Turn it inside out. Walk the **grid** — but carry a **trie node** alongside the cell, and
require that the letter you step onto is a valid next character *in the trie*. Now one traversal
explores all words simultaneously, and the moment the grid path spells something that is not a
prefix of **any** word, the trie says so in one dict lookup and the entire branch dies.

The pairing is the idea: the DFS state is `(cell, trie node)`, and the two components must stay
consistent — the grid path *is* the trie path. Backtracking undoes the grid mark; the trie node
needs no undoing because you passed it down by argument rather than mutating it.

Then the two prunings that turn a passing solution into a fast one:

- **Delete a word once found.** Reporting it twice is a bug; leaving it behind is also wasted
  work, since finding it again adds nothing.
- **Unlink dead branches.** If, after exploring, a trie node has no children and no word, then
  *no word will ever be found through it again*. Cut the edge from its parent. Over a run this
  progressively erodes the trie down to the words that are still findable — measured below:
  **2,442,397 → 4,636 DFS calls**, a 99.8% reduction.

## 2. Recognition

The pattern applies when:
- you are enumerating **paths in some space** (grid, graph, string positions, board states);
- and simultaneously matching those paths against a **set of target sequences**;
- and the target set is large enough that per-target search is wasteful.

Signals: "given a board and a **list of words**, find all words that can be formed",
"which of these patterns occur", "match many dictionary words against a maze".

**Looks applicable and is not: LC 79, Word Search** (a single word). One target, so there is no
sharing to exploit; a trie of one word is a linked list, and `word[i]` is the same information
with no allocation. Build the trie when the *number of targets* is the problem. This is the
same discriminator as Pattern 1 vs LC 14: **machinery pays off across many queries, not one.**

**Also not this pattern: matching words against a *string* rather than a grid.** There the
positions are linear and the right tool is Aho–Corasick (a trie plus failure links) or DP —
the grid version needs backtracking only because a grid path may not revisit cells.

## 3. Template, derived from the invariant

> **Paired invariant:** at every DFS call, the sequence of letters on the current grid path
> equals the sequence of edge labels from the trie root to the current trie node. Both
> components describe *the same string*.

Every line follows from maintaining that:

- **Step together or not at all.** Moving to a neighbouring cell must be matched by moving to
  the trie child labelled with that cell's letter. If that child is absent, invariant II says
  no word has this prefix — no completion exists, so return immediately. **This single check is
  the entire speed-up.**
- **Mark the cell, not the node.** The grid constraint is "no cell twice"; the trie has no such
  constraint (it is a tree, so a path cannot revisit a node anyway). So `board[r][c] = '#'`
  before recursing and restore after — and the trie node needs no save/restore because it is a
  parameter, not shared mutable state.
- **Report on arrival, then keep going.** A terminal node means the path spells a word. But
  longer words may continue through this node, so you must **not** return — you record and
  continue. (Mistake M1.)
- **Store the word at the terminal instead of a boolean.** Then reporting is `out.append(word)`
  with no string building; the alternative threads a `path` list through the recursion at O(L)
  per report.
- **`pop` the terminal to deduplicate.** The same word can be spelled by several grid paths.
  Removing the marker the first time makes "report at most once" structural rather than a
  post-`set()`. It is also the first half of the pruning.
- **Unlink empty nodes on the way out.** After the four recursions and after popping the word,
  if `node` has no entries at all, nothing reachable through it can ever match. Delete the
  edge from `parent`. Safe because `node` being empty means invariant III's set is empty.
- **Pass the *parent* into the DFS, not the node.** Deleting an edge requires a handle on the
  parent dict. Signature `dfs(r, c, parent)` and look up `parent[board[r][c]]` inside — this is
  what makes the unlink a one-liner, and it is why the template looks "off by one level"
  compared to a plain grid DFS.

```python
def findWords(board, words):
    if not board or not board[0]:
        return []
    root = {}
    for w in words:
        node = root
        for ch in w:
            node = node.setdefault(ch, {})
        node['$'] = w                      # terminal marker STORES the word itself

    R, C = len(board), len(board[0])
    out = []

    def dfs(r, c, parent):
        ch = board[r][c]
        node = parent.get(ch)
        if node is None:                   # no word continues this way -> whole branch dies
            return
        word = node.pop('$', None)         # pop: report each word at most once
        if word is not None:
            out.append(word)               # ...and DO NOT return: longer words may continue

        board[r][c] = '#'                  # grid constraint: no cell twice
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= nr < R and 0 <= nc < C and board[nr][nc] != '#':
                dfs(nr, nc, node)
        board[r][c] = ch                   # undo

        if not node:                       # dead leaf: no word reachable through it, ever
            del parent[ch]

    for r in range(R):
        for c in range(C):
            dfs(r, c, root)
    return out
```

## 4. Worked example — LC 212, Word Search II

**a. Problem.** Given an `m × n` board of letters and a list `words`, return all words that can
be constructed from sequentially adjacent (horizontally/vertically) cells, where a cell may not
be used more than once in a single word.
*Constraints:* `1 ≤ m, n ≤ 12`; `1 ≤ words.length ≤ 3·10⁴`; `1 ≤ words[i].length ≤ 10`;
lowercase letters.

Read them: the board is tiny (≤144 cells) but there are **30,000 words** of length ≤10. The
asymmetry is the whole problem — the word list is three orders of magnitude bigger than the
board, so the algorithm must be driven by the board and indexed by the words.

**Thought process — what actually goes through your head, in order:**

1. *The asymmetry in the constraints.* The board is at most 12×12 = 144 cells; the word list is
   3·10⁴ words. Three orders of magnitude apart. That immediately rules out any algorithm whose
   outer loop is "for each word", and rules in "walk the board once, carrying something that
   knows about all the words at once."
2. *First idea: run LC 79 (single-word search) once per word.* It is the reflex, because I have
   just solved LC 79 and this looks like it with a loop around it. Rejected by arithmetic:
   144 starts × 4 × 3⁹ per word ≈ 1.1·10⁷, times 3·10⁴ words ≈ **3·10¹¹**. And the reason it is
   so bad is instructive — any two words sharing the prefix `ab` walk *the same grid paths* for
   their first two steps, and there is no mechanism for the second search to benefit from the
   first.
3. *Second idea: turn it round completely — enumerate every string the board can spell (all
   self-avoiding paths of length ≤ 10), put them in a set, and intersect with the word list.*
   Tempting because it makes the word list irrelevant and the intersection trivial. Rejected on
   the same explosion from the other side: the number of self-avoiding paths of length ≤10 on a
   12×12 grid is astronomically larger than 3·10⁴, so I would be fully enumerating exactly the
   search space I am trying to prune. It does contain the right half-thought, though — the
   traversal *should* be over the board.
4. *The moment:* I want the traversal driven by the board (idea 3) but **pruned by the word set**
   (which idea 2 had and threw away). That means one DFS whose state is a cell *and* a position
   in the word set — and "position in a set of strings, extendable by one character" is exactly
   a trie node. Cue: paths in one space × **many** target sequences ⇒ pair the state,
   `dfs(r, c, parent)`. A grid path is worth extending iff it spells a prefix of some word,
   which is one dict lookup; a miss kills the branch at depth 1 or 2 instead of depth 10, and
   the trie's own depth caps the recursion with no length check. The two prunings come after,
   once I notice a found word never needs finding again: pop the terminal, and unlink nodes
   that end up empty.

**b. Brute force.** Run LC 79's single-word search once per word: from each of the 144 cells,
DFS up to depth 10 with ≤4 then ≤3 choices. Per word: O(m·n·4·3^(L−1)) ≈ 144 × 4 × 3⁹ ≈ 1.1·10⁷.
Times 3·10⁴ words = **3·10¹¹**. Hopeless.

Measured on a 10×10 grid with 2,787 words: **615,722** DFS calls for the per-word approach.

**c. Key observation.** Those 30,000 searches redo each other's work. Any two words sharing the
prefix `ab` explore *the same grid paths* for their first two steps. There are at most
Σ|words| = 3·10⁵ distinct prefixes but far more word-pairs; if the searches shared their prefix
work, the grid would be walked **once** per distinct prefix rather than once per word.

Sharing prefix work across a word set is precisely what a trie is.

**d. Derivation.** Invert the loops: iterate over grid paths, and use the trie to decide which
paths are worth extending. A grid path is worth extending iff the string it spells is a prefix
of some word — one dict lookup (invariant II). Depth is implicitly capped at 10 because the
trie is 10 deep: **the trie bounds the search depth without any explicit length check.**

Measured on the same 10×10 grid: **27,537** DFS calls, a 22× reduction from 615,722.

Then add the two prunings from §3. On that grid: **22,251** calls (19% fewer). On a harder
instance — a 12×12 board over `{a,b}` with 387 ten-letter words, where the branching is
brutal — the effect is enormous:

| Method | DFS calls |
|---|---|
| trie, no pruning | 2,442,397 |
| **trie, with pruning** | **4,636** |

**99.8% fewer.** That is not a micro-optimisation; on adversarial inputs it is the difference
between passing and timing out. The reason it is so large here: once all 387 words are found,
every terminal has been popped and every node unlinked, so the trie collapses toward empty and
subsequent starts return after a single failed lookup at the root.

**e. Dry run.** `board = [["a","b"],["c","d"]]`, `words = ["acdb", "abcd"]`.

Trie: `root → a → { c → d → b:{$:"acdb"},  b → c → d:{$:"abcd"} }`.

| # | Cell | Trie node | Event |
|---|---|---|---|
| 1 | (0,0)=`a` | `root` → `a` | ok; mark (0,0); neighbours (1,0)=`c`, (0,1)=`b` |
| 2 | (1,0)=`c` | `a` → `ac` | ok; mark (1,0); neighbours (0,0)=`#`, (1,1)=`d` |
| 3 | (1,1)=`d` | `ac` → `acd` | ok; mark (1,1); neighbours (0,1)=`b`, (1,0)=`#` |
| 4 | (0,1)=`b` | `acd` → `acdb` | `$` popped → **report `"acdb"`**; node now `{}` |
| 5 | unwind 4 | `acdb` empty | `del acd['b']` — first prune |
| 6 | unwind 3 | `acd` empty | `del ac['d']` |
| 7 | unwind 2 | `ac` empty | `del a['c']` — the whole `acdb` branch is gone |
| 8 | (0,1)=`b` | `a` → `ab` | ok; mark (0,1); neighbours (0,0)=`#`, (1,1)=`d` |
| 9 | (1,1)=`d` | `ab` has children `{c}`, no `d` | **dead immediately** — one lookup |
| 10 | unwind 8 | `ab` still holds `c → d → $abcd` | no prune |
| 11 | start (0,1)=`b` | `root` has no `b` | dead on the first lookup |
| 12 | start (1,0)=`c` | `root` has no `c` | dead |
| 13 | start (1,1)=`d` | `root` has no `d` | dead |

Output: `["acdb"]`. `"abcd"` is genuinely unreachable — after `a` at (0,0) and `b` at (0,1), the
next letter must be `c`, but `c` is at (1,0) which is not adjacent to (0,1). Row 9 shows the
trie rejecting it in a single dict lookup rather than exploring; rows 5–7 show the branch that
*did* succeed being erased so no later start re-explores it.

**f. Code** (executed):

```python
b = [["o","a","a","n"],["e","t","a","e"],["i","h","k","r"],["i","f","l","v"]]
assert sorted(findWords([row[:] for row in b], ["oath","pea","eat","rain"])) == ["eat","oath"]
assert findWords([["a","b"],["c","d"]], ["abcb"]) == []
assert sorted(findWords([["a","b"],["c","d"]], ["acdb","abcd"])) == ["acdb"]
assert sorted(findWords([["a","a"]], ["a"])) == ["a"]        # reported once, not twice
assert sorted(findWords([["a","a"]], ["aa","aaa"])) == ["aa"]
```

Cross-checked against the per-word brute force on **3,000 random grids** (1–3 rows/cols,
alphabets `{a,b}` and `{a,b,c}`, 1–8 random words of length 1–5) — identical results on every
case.

**g. Complexity.** Let `W = Σ|words[i]|`, `L` = max word length, `R×C` the board.
- Build: **Θ(W)** — one node step per input character. At the limits, 3·10⁵.
- Search: **O(R·C·4·3^(L−1))** worst case — from each start cell the first move has ≤4 choices
  and every later move ≤3 (you cannot step back onto the marked previous cell), and depth is
  capped at `L` **by the trie**, not by a length test. With L ≤ 10: 144 × 4 × 3⁹ ≈ 1.1·10⁷ —
  and that bound is reached only if the trie contains every path, which it never does. In
  practice the trie prunes almost all of it (see the measured table).
- Space: **Θ(W)** for the trie + **O(L)** recursion depth. The board is mutated in place, so
  no visited set — O(1) extra.
- **Why the trie changed the exponent's base:** it did not. It changed *how often the exponent
  is reached*, by killing branches at depth 1–2 instead of depth L. Be precise about this in an
  interview — claiming the trie improves the asymptotic bound is wrong; it improves the
  effective branching factor from "every neighbour" to "every neighbour that continues a word".

## 5. Why it is correct

**Completeness.** Claim: for every word `w` and every valid grid path `p` spelling `w`, the DFS
reaches the terminal for `w` — *unless* `w` was already reported.

The outer loops start a DFS at every cell, so `p`'s first cell is a start. Inductively, if the
DFS is at `p`'s `i`-th cell with the trie node for `w[:i]`, then: the next cell of `p` is
adjacent and unvisited (as `p` is a valid path and the marks mirror `p`'s used cells exactly),
so the neighbour loop visits it; and the trie child for `w[i]` exists (it is on `w`'s path) —
unless it was unlinked, which happens only when its subtree became empty, which happens only
after every word beneath it was reported. So either the DFS proceeds, or the word is already in
`out`. ∎

**Soundness.** A word is appended only when popped from a node reached by a grid path spelling
it — by the paired invariant, that path spells exactly the word, uses each cell at most once
(marks are set on entry and cleared only on exit, so all cells on the current path are marked),
and the word was in the input (it was written there at build time). ∎

**No duplicates.** `dict.pop` removes the marker atomically; a second arrival finds no `'$'`.

**Pruning is safe.** `del parent[ch]` runs only when `node` is an empty dict — no children, no
`'$'`. By invariant III, the set of words with this prefix is empty. Any future DFS reaching
here could only report words from that set. Removing the edge therefore cannot lose a word. ∎

**The unlink cannot corrupt an in-flight iteration** because the neighbour loop iterates over
*grid coordinates*, never over `node.children`. If you restructure the DFS to iterate over the
trie's children instead, deleting from that dict during iteration raises `RuntimeError:
dictionary changed size during iteration` or `KeyError` (verified — see M4).

**Why marking with `'#'` is safe:** LC guarantees lowercase letters, so `'#'` cannot be a real
board value and cannot collide with a trie edge label. If the alphabet were unconstrained you
would need a separate `visited` set — the same `O(1)` per check, one extra allocation.

## 6. Mistakes, with counterexamples

**M1 — returning after a match.**
```python
def findWords_early_return(board, words):        # WRONG
    root = {}
    for w in words:
        node = root
        for ch in w:
            node = node.setdefault(ch, {})
        node['$'] = w
    R, C = len(board), len(board[0])
    out = []
    def dfs(r, c, parent):
        ch = board[r][c]
        node = parent.get(ch)
        if node is None:
            return
        if '$' in node:
            out.append(node.pop('$'))
            return                        # WRONG: longer words continue through this node
        board[r][c] = '#'
        for nr, nc in ((r-1,c), (r+1,c), (r,c-1), (r,c+1)):
            if 0 <= nr < R and 0 <= nc < C and board[nr][nc] != '#':
                dfs(nr, nc, node)
        board[r][c] = ch
    for r in range(R):
        for c in range(C):
            dfs(r, c, root)
    return out

bad = [["o","a"], ["x","n"]]
assert sorted(findWords_early_return([r[:] for r in bad], ["oa","oan"])) == ["oa"]
assert sorted(findWords([r[:] for r in bad], ["oa","oan"]))            == ["oa", "oan"]
```
`board = [["o","a"],["x","n"]]`, `words = ["oa","oan"]` → **`["oa"]`**.
Correct: **`["oa","oan"]`**. A word that is a prefix of another word hides it.

**M2 — not removing the terminal, deduplicating with a `set` afterwards.**
```python
def findWords_no_pop(board, words):              # WRONG
    root = {}
    for w in words:
        node = root
        for ch in w:
            node = node.setdefault(ch, {})
        node['$'] = w
    R, C = len(board), len(board[0])
    out = []
    def dfs(r, c, parent):
        ch = board[r][c]
        node = parent.get(ch)
        if node is None:
            return
        if '$' in node:
            out.append(node['$'])         # WRONG: never removed
        board[r][c] = '#'
        for nr, nc in ((r-1,c), (r+1,c), (r,c-1), (r,c+1)):
            if 0 <= nr < R and 0 <= nc < C and board[nr][nc] != '#':
                dfs(nr, nc, node)
        board[r][c] = ch
    for r in range(R):
        for c in range(C):
            dfs(r, c, root)
    return out

assert findWords_no_pop([["a","a"]], ["a"]) == ["a", "a"]
assert findWords([["a","a"]], ["a"])        == ["a"]
assert findWords_no_pop([["a","b"],["b","a"]], ["ab"]) == ["ab", "ab", "ab", "ab"]
assert findWords([["a","b"],["b","a"]], ["ab"])        == ["ab"]
```
`board = [["a","a"]]`, `words = ["a"]` → **`["a","a"]`**. Correct: **`["a"]`**.
Worse: `board = [["a","b"],["b","a"]]`, `words = ["ab"]` → **`["ab","ab","ab","ab"]`**.
Correct: **`["ab"]`**. Wrapping in `set()` fixes the output but keeps the wasted work — and on
the measured 12×12 case that is the difference between 4,636 and 2,442,397 DFS calls.

**M3 — forgetting to restore `board[r][c]`.** The cell stays `'#'` forever, so every later
start treats it as visited and words through it vanish. On the LC example board, omitting the
restore yields `[]` instead of `["eat","oath"]`.

**M4 — iterating the children dict while pruning deletes from it.** Restructuring the DFS as
"for each child character of the trie node, look for a neighbour with that letter" and then
deleting during the loop:
```python
def findWords_iterate_children(board, words):    # WRONG
    root = {}
    for w in words:
        node = root
        for ch in w:
            node = node.setdefault(ch, {})
        node['$'] = w
    R, C = len(board), len(board[0])
    out = []
    def dfs(r, c, node):
        for ch in node:                   # WRONG: live iteration over a dict we delete from
            if ch == '$':
                continue
            for nr, nc in ((r-1,c), (r+1,c), (r,c-1), (r,c+1)):
                if 0 <= nr < R and 0 <= nc < C and board[nr][nc] == ch:
                    child = node[ch]
                    w = child.pop('$', None)
                    if w:
                        out.append(w)
                    tmp = board[nr][nc]; board[nr][nc] = '#'
                    dfs(nr, nc, child)
                    board[nr][nc] = tmp
                    if not child:
                        del node[ch]      # mutates the dict being iterated
    for r in range(R):
        for c in range(C):
            dfs(r, c, root)
    return out

try:
    findWords_iterate_children([["a","b"],["b","a"]], ["ab", "ba", "aba"])
    raise SystemExit("expected a failure")
except (KeyError, RuntimeError) as e:
    assert type(e).__name__ in ("KeyError", "RuntimeError")
```
On `board=[["a","b"],["b","a"]]`, `words=["ab","ba","aba"]` this raises
**`KeyError: 'a'`** (a deeper frame deleted the key this frame is about to read); with a
slightly different shape it raises `RuntimeError: dictionary changed size during iteration`.
Fix: iterate grid neighbours (as the template does), or snapshot with `list(node)`.

**M5 — pruning *before* the recursion.** Checking `if not node: del parent[ch]` on entry rather
than on exit deletes nodes whose children are still to be discovered — it is meaningless on
entry (the node was just reached, so it is non-empty unless the word was already popped) and
deletes the edge you are standing on. The unlink belongs after the loop and after the pop.

**M6 — building the trie with `is_word` and reconstructing the word from the path.** Correct
but pays O(L) per report to join characters, and needs a `path` list threaded through the
recursion with matching `append`/`pop` — two more places to get backtracking wrong. Storing the
word at the terminal costs one reference per word and removes both problems.

## 7. Interview variations

- **Return the *paths*, not just the words.** Now you do need a `path` list with
  `append`/`pop` around the recursive call — and you cannot pop the terminal, since a word may
  have several paths.
- **Diagonal moves / 8 directions.** Only the neighbour tuple changes; the branching becomes
  ≤8 then ≤7, so the bound is O(R·C·8·7^(L−1)) and pruning matters far more.
- **Cells may be reused** (drop the no-repeat rule). Then the state is `(cell, trie node)` with
  no path history, the search space is finite, and it becomes **BFS/DP over (cell, node)** —
  O(R·C·N) — not backtracking at all. A good "what changes?" answer.
- **Board is huge, words are few.** Invert back: search per word, or index the board by letter
  and only start where the word's first letter occurs. The trie's benefit scales with the
  number of words.
- **Words may wrap around the edges** (torus): only the neighbour computation changes
  (`(r±1) % R`), but the no-repeat rule now matters much more.
- **Streaming words**: words arrive after the board. Insert into the trie incrementally; note
  that the pruning deletions are destructive, so you cannot prune if the trie will be reused —
  use a `found` set instead, or rebuild.
- **Boggle scoring** (longest word, or sum of scores): store the score at the terminal instead
  of the word — Pattern 5's payload idea, inside Pattern 7's traversal.

## 8. Practice

212 Word Search II · 79 Word Search (do it first, without a trie) ·
425 Word Squares · 2707 Extra Characters in a String

---

# Pattern 8 — The binary trie: numbers as fixed-width bit strings

**This is the pattern most people never learn**, and it converts a family of "obviously O(n²)"
XOR problems into O(n·32). It deserves to be treated as a first-class structure, not a footnote.

## 1. Intuition — no code

A 32-bit integer *is* a string of 32 characters over the alphabet `{0, 1}`. Write it with its
leading zeros and it has fixed length. So a set of integers is a set of equal-length strings,
and a trie over them is a **perfect binary tree of depth 32** — every node has slots for `0`
and `1`, every inserted number occupies exactly one root-to-leaf path of exactly 32 edges.

Two consequences, and they are what make the structure work:

1. **Every level is a real decision point.** Unlike a word trie, there are no short strings and
   no terminal-vs-internal ambiguity — depth `i` always corresponds to bit `i`. "Does the
   sibling branch exist?" is therefore a well-formed question at every level and it means
   exactly "**is there a stored number whose bit `i` differs from mine, given that we agree on
   all higher bits**".

2. **XOR is bitwise and independent per position.** `x ^ y` has a 1 at bit `i` iff `x` and `y`
   differ there. So "make `x ^ y` big" = "differ at the highest possible bits" = "at each level,
   go to the *opposite* child if it exists". Descending the trie and greedily taking the
   opposite branch **is** maximising the XOR.

Why greedy works, in one sentence: a single 1 at bit `i` is worth `2^i`, and **every** bit
below it put together is worth `2^i − 1`. Winning bit `i` beats losing all the bits under it,
so there is never a reason to trade down.

That sentence — `2^i > 2^i − 1` — is the entire correctness proof, and it is the thing to be
able to say out loud.

## 2. Recognition

Signals:
- **XOR between pairs of numbers**: maximise, minimise, count, or "in a range";
- "maximum XOR of two numbers in an array";
- queries of the form "best partner for `x` among a set", where "best" is decided **bit by bit
  from the most significant end**;
- longest-matching-prefix over IP addresses (a routing trie is literally this).

The structural precondition: **the objective must be decidable greedily from the high bit
down** — that is, the choice at bit `i` must be optimal regardless of what happens below.
True for max-XOR and min-XOR. Also true for "count pairs with XOR < limit" (with a different
descent rule). **False for max SUM** (`+` carries between positions, so a low-bit choice can
change a high bit) — this is the classic reason "max XOR pair" is easy and "max sum pair"
needs a different idea entirely.

**Looks applicable and is not: "maximum AND of two numbers", "maximum OR".** OR is maximised by
picking the two numbers with the most high bits — no pairing structure is needed, and greedy
descent does not apply because OR bits are not decided by *difference*. AND-max is a
bit-by-bit *filter* over the whole array (keep candidates with the current high bit), not a
trie descent.

**Also not: subarray XOR problems** (LC 1310, 560-style). Those are prefix-XOR plus a hash map;
the trie only enters when you need *max/min over pairs* rather than *equality of pairs*
(LC 1803 is where they combine).

## 3. Template, derived from the invariant

> **Fixed-width invariant:** every stored number occupies a full-depth path; the node at depth
> `d` reached by bits `b_{B−1} … b_{B−d}` represents exactly the set of stored numbers whose
> top `d` bits are those. (This is invariant III, over `{0,1}` and with the width fixed.)

- **Choose `B`.** `B = max(nums).bit_length()`. Bits above that are 0 in **every** number, so
  they are 0 in every XOR and cannot affect the maximum — dropping them is free. (`or 1` for
  the all-zeros case, so the loop body runs at least once.) A constant `B = 32` is equally
  correct and marginally slower.
- **Insert.** Loop `i` from `B−1` down to `0`, take bit `b = (x >> i) & 1`, create the child if
  absent, descend. Descending order is forced: greedy needs the most significant bit first, so
  the tree must be ordered that way.
- **Query for `x`.** Maintain `cur` = the XOR value built so far. At bit `i`, `want = b ^ 1` is
  the bit that would make the XOR bit **1**.
  - If `node[want]` exists, the invariant says some stored number agrees with all our previous
    choices *and* differs at bit `i`. Take it and set bit `i` of `cur`.
  - Otherwise **every** number in this subtree has bit `b` — the XOR bit is forced to 0 — so
    descend into `node[b]` and leave `cur`'s bit at 0.
  - `node[b]` is guaranteed non-`None` in that branch: the node was reached, so its subtree is
    non-empty, and with `node[want]` empty the numbers must all be under `node[b]`. **That
    is why no `None` check is needed on the else branch** — a line people add defensively and
    then cannot justify.
- **Answer.** `max` over all `x` of the query result. Querying `x` against a trie that contains
  `x` is harmless because `x ^ x = 0` is the minimum possible value.

```python
def findMaximumXOR(nums):
    if len(nums) < 2:
        return 0
    B = max(nums).bit_length() or 1          # bits above this are 0 in every number
    root = [None, None]                      # a node is just [child0, child1]

    for x in nums:
        node = root
        for i in range(B - 1, -1, -1):       # MSB first: greedy needs the big bits first
            b = (x >> i) & 1
            if node[b] is None:
                node[b] = [None, None]
            node = node[b]

    best = 0
    for x in nums:
        node, cur = root, 0
        for i in range(B - 1, -1, -1):
            b = (x >> i) & 1
            want = b ^ 1                     # the bit that makes this XOR bit 1
            if node[want] is not None:
                cur |= 1 << i
                node = node[want]
            else:
                node = node[b]               # forced: XOR bit is 0 here
        if cur > best:
            best = cur
    return best
```

`[None, None]` instead of a class: two slots, no attribute lookup, no allocation of a dict.
At B=32 and n=2·10⁵ that is up to 6.4·10⁶ nodes, so the constant matters.

## 4. Worked example — LC 421, Maximum XOR of Two Numbers in an Array

**a. Problem.** Return the maximum value of `nums[i] ^ nums[j]` over all `i, j`.
*Constraints:* `1 ≤ nums.length ≤ 2·10⁵`; `0 ≤ nums[i] ≤ 2³¹ − 1`.

`0 ≤ nums[i] ≤ 2³¹ − 1` is the licence for the whole approach: **non-negative, bounded width**.
Change either and the code changes (see §7).

**Thought process — what actually goes through your head, in order:**

1. *The question is over **pairs**, and `n` is 2·10⁵.* n² = 2·10¹⁰, so whatever I do must never
   enumerate a pair — the answer has to be produced without ever naming the two numbers that
   achieve it. The other half of the statement, `0 ≤ nums[i] ≤ 2³¹ − 1`, says non-negative and
   **bounded width**: 31 positions, each independent under XOR. That is a licence to reason
   position by position rather than element by element.
2. *First idea: sort, then only check adjacent (or near-adjacent) elements.* This is a real
   technique and it is genuinely correct for **minimum** XOR, which is why it is the first thing
   I try. Rejected in seconds by a counterexample: max-XOR wants numbers that **differ** at the
   top bit, and sorting places those as far apart as possible. On `[8, 10, 2]` the answer is
   `8 ^ 2 = 10` — the two ends of the sorted array, the pair adjacency would never look at.
3. *Second idea: partition by the top bit and recurse — everything with bit 30 set on one side,
   everything without on the other, then take the max across the two sides.* Better instinct:
   it is at least attacking the problem bit by bit from the top. Rejected because it leaves me
   with a cross product I still have to search, and I have no rule for what to do at the next
   bit down, so it is not actually a recursion — it is the same problem, one bit smaller, with
   two of them.
4. *The reframing:* stop searching over pairs and **construct the answer bit by bit, from the
   top**, because a 1 at bit `i` is worth `2^i` and every lower bit put together is worth
   `2^i − 1` — so a high bit is never worth trading. Then the question at each level is "can bit
   `i` be 1, given the higher bits I have already fixed?", and for a fixed `x` that is
   "is there a stored `y` whose top bits equal `x`'s top bits XOR the pattern I want?" — a
   **membership query on a prefix of bits**. Cue: prefix membership in O(1) per level *is* a
   trie, over the alphabet `{0,1}` at fixed depth. Build it once, then each `x` descends 31
   levels taking the opposite child whenever it exists. 31 decisions instead of 2·10¹⁰ pairs.

**b. Brute force.** All pairs: `max(a ^ b for a, b in combinations(nums, 2))` — **O(n²)**, i.e.
`n(n−1)/2 ≈ 2·10¹⁰` XORs at the constraint limit. Dead by four orders of magnitude, but write
it down: it is the cross-check you test against, and it is what you must beat out loud before
proposing anything.

**c. Key observation.** The answer is a 31-bit number, and we can decide its bits **one at a
time, from the top**, because bit `i` of the answer is worth more than every lower bit combined
(`2^i > 2^i − 1`). So instead of searching over `n²` pairs, search over **31 binary decisions**:
"can the answer have a 1 here, given the bits we already fixed?"

That reframing — *from searching pairs to constructing the answer bit by bit* — is the actual
insight, and it is reusable far beyond this problem.

**d. Derivation.** To answer "can bit `i` be 1, given the higher bits are already fixed to some
pattern `P`", you need: *is there a pair `(x, y)` whose XOR starts with `P` followed by 1?*
Fix `x`. Then `y`'s top bits are determined by `x`'s top bits XOR `P·1`. So the question is a
**membership query on a prefix of bits** — which is exactly what a trie answers in O(1) per
level. Build the trie of all numbers, then for each `x` descend greedily; the descent is the
31 decisions, made in one pass and specialised to that `x`.

**e. Dry run.** `nums = [3, 10, 5, 25, 2, 8]`, so `B = 25`.bit_length() = 5.

```
 3 = 00011      10 = 01010       5 = 00101
25 = 11001       2 = 00010       8 = 01000
```
Query `x = 5 = 00101`. `cur` is the XOR built so far.

| bit `i` | `x`'s bit `b` | `want = b^1` | children present at this node | taken | XOR bit | `cur` |
|---|---|---|---|---|---|---|
| 4 | 0 | 1 | both (`25` has 1; the rest have 0) | **1** | 1 | `10000` = 16 |
| 3 | 0 | 1 | only `1` (under `1…`, only 25, whose bit 3 is 1) | **1** | 1 | `11000` = 24 |
| 2 | 1 | 0 | only `0` (25 is `110…`) | **0** | 1 | `11100` = 28 |
| 1 | 0 | 1 | only `0` (25 is `1100…`) | 0 | 0 | `11100` = 28 |
| 0 | 1 | 0 | only `1` (25 is `11001`) | 1 | 0 | `11100` = 28 |

Result `28`, and indeed `5 ^ 25 = 00101 ^ 11001 = 11100 = 28`. (Trace produced by running the
code, not by hand.)

Rows 4 and 3 are the greedy winning: it commits to the branch containing only `25`, giving up
every other number, because bit 4 alone is worth more than everything below. Rows 1 and 0 are
the greedy being *forced*: only one child exists, so the XOR bit is 0 whether we like it or not.
No other `x` produces a larger `cur`, so the answer is 28.

**f. Code** (executed):

```python
assert findMaximumXOR([3, 10, 5, 25, 2, 8]) == 28
assert findMaximumXOR([14, 70, 53, 83, 49, 91, 36, 80, 92, 51, 66, 70]) == 127
assert findMaximumXOR([0]) == 0
assert findMaximumXOR([0, 0]) == 0
assert findMaximumXOR([8, 10, 2]) == 10
```

Cross-checked against the O(n²) brute force on **4,000 random arrays** (lengths 1–12, value
ceilings 3 / 15 / 255 / 2³¹−1) — identical on every case.

**The trie-free alternative**, worth knowing because it is shorter and uses the same idea:

```python
def findMaximumXOR_set(nums):
    """Build the answer bit by bit; a hash set replaces the trie's prefix membership test."""
    if len(nums) < 2:
        return 0
    B = max(nums).bit_length() or 1
    best = 0
    for i in range(B - 1, -1, -1):
        best <<= 1
        cand = best | 1                              # can we set this bit?
        prefixes = {x >> i for x in nums}            # top (B-i) bits of every number
        if any(cand ^ p in prefixes for p in prefixes):   # a^b = cand  <=>  cand^a = b
            best = cand
    return best
```
Same O(n·B) time, O(n) space, no structure to build — it replaces "walk the trie" with "hash
the prefix". Also cross-checked against brute force on the same 4,000 arrays. Know both: the
trie generalises to per-query problems (LC 1707, 1938), the set version does not.

**g. Complexity.**
- Build: **Θ(n·B)** time and **O(n·B)** nodes — each of the `n` numbers walks `B` levels and
  creates at most `B` nodes. With B = 31 and n = 2·10⁵ that is 6.2·10⁶ steps; the node count is
  far lower in practice because the top levels are shared (at depth `d` there are at most
  `min(2^d, n)` nodes).
- Query: **Θ(B) per number, Θ(n·B) total** — one comparison and one pointer move per bit, no
  backtracking, because at every level exactly one child is chosen.
- Overall **Θ(n·B) = Θ(31n) ≈ 6·10⁶** versus the brute force's ≈2·10¹⁰: a **~3,000×** reduction.
- Space: **O(n·B)** for the trie. If that is too much, use `findMaximumXOR_set` — O(n).

## 5. Why the greedy is correct

This is the part worth being able to prove, because "greedy" and "obviously optimal" are not
the same thing and the interviewer will ask.

**Lemma (the bit-value lemma).** For non-negative integers `u, v` of width `B` that agree on all
bits above `i`: if `u` has bit `i` = 1 and `v` has bit `i` = 0, then `u > v`.
*Proof:* their difference is `2^i` plus the difference of the low `i` bits, which lies in
`[−(2^i − 1), 2^i − 1]`. So `u − v ≥ 2^i − (2^i − 1) = 1 > 0`. ∎
**One high bit outweighs every lower bit combined.** Everything else follows.

**Theorem.** For a fixed `x`, the greedy descent returns `max{ x ^ y : y ∈ S }`.

*Proof.* Define `S_d` = the set of `y ∈ S` consistent with the greedy's first `d` choices —
i.e. the numbers in the subtree at the node the greedy occupies after `d` steps. Let `c_d` be
the top `d` bits of `cur`. Claim, by induction on `d`:

> `S_d ≠ ∅`, and `c_d` is the **maximum** achievable value of the top `d` bits of `x ^ y` over
> all `y ∈ S`; moreover `S_d` is exactly the set of `y` achieving it.

*Base `d = 0`:* `S_0 = S ≠ ∅`, and the empty prefix is trivially maximal. ✓

*Step:* assume the claim at `d`, at the node whose subtree is `S_d`, looking at bit
`i = B − 1 − d`. Every `y ∈ S_d` gives the same top `d` XOR bits, namely `c_d`; by the induction
hypothesis no `y ∉ S_d` can match `c_d`, and by the bit-value lemma applied at the highest
disagreeing position, any such `y` gives a strictly smaller top-`d` prefix — **so no `y` outside
`S_d` can ever beat one inside it, no matter what happens at lower bits.** Discarding them is
safe. Now, within `S_d`:
- If some `y ∈ S_d` has bit `i` equal to `x_i ^ 1`, the XOR bit can be 1. The set of such `y` is
  exactly the subtree `node[want]`, which is therefore non-empty — and the greedy takes it. By
  the lemma, `c_d·1` beats `c_d·0` regardless of lower bits, so the maximum lies in that
  subtree. `S_{d+1} = node[want]`'s subtree ≠ ∅ and `c_{d+1} = c_d·1` is maximal. ✓
- Otherwise every `y ∈ S_d` has bit `i` = `x_i`, so the XOR bit is 0 for all of them; the
  maximum prefix is `c_d·0` and it is achieved by all of `S_d`. The greedy descends into
  `node[b]`, which holds all of `S_d`. ✓ (And `node[b]` is non-empty precisely because
  `S_d ≠ ∅` and nothing is under `node[want]` — this is the justification for the missing
  `None` check.)

At `d = B`, `S_B ≠ ∅` and `c_B = cur` is the maximum of the full `x ^ y`. ∎

**From per-`x` optimal to global optimal.** `max_{i<j} (nums[i] ^ nums[j]) = max_x max_{y ∈ S}
(x ^ y)` — the outer loop tries every `x`, so every unordered pair is examined (twice, once
from each side, which is harmless). The only spurious pair is `y = x`, contributing `x ^ x = 0`,
which never exceeds a real pair's value since XOR is non-negative here. Hence no
over-estimation and no missed pair. ∎

**Why `B = max(nums).bit_length()` is safe.** For `i ≥ B`, every number has bit `i` = 0, so
every XOR has bit `i` = 0. Truncating those positions removes only zeros from every candidate
and preserves the ordering. ∎

## 6. Mistakes, with counterexamples

**M1 — descending from the least significant bit.** `for i in range(B)` instead of
`range(B-1, -1, -1)`. The greedy then optimises the *cheap* bits first, which is simply a
different (wrong) objective. On `[3, 10, 5, 25, 2, 8]` an LSB-first greedy has no reason to
find 28. The bit-value lemma is a statement about the **most** significant differing bit; using
it bottom-up is not an approximation, it is a non-theorem.

**M2 — negative numbers with `bit_length()`.** `nums = [-4, -5, 0]` → the code returns **1**.
Correct: **7** (`-4 ^ -5 = 7`). Two independent breakages: `max(nums).bit_length()` is computed
from `0`, giving `B = 1`; and in Python `-4 >> i` never becomes 0 (arbitrary-precision two's
complement has infinitely many leading 1s), so all negatives collapse onto the all-ones path.
Fix in §7.

**M3 — assuming the answer needs `i ≠ j`, and "fixing" it by removing `x` before querying.**
Unnecessary for max-XOR (`x ^ x = 0` can never win) and it costs a counting trie. It *is*
necessary if the objective can be maximised by 0 — e.g. **minimum** XOR, or the signed variant
in §7, where `x ^ x = 0` beats every genuinely negative pair. Know which case you are in.

**M4 — a `None` check on the forced branch that silently `break`s.**
```python
def findMaximumXOR_defensive(nums, B_query_offset=0):    # the defensive `break`
    if len(nums) < 2:
        return 0
    B = (max(nums).bit_length() or 1)
    root = [None, None]
    for x in nums:
        node = root
        for i in range(B - 1, -1, -1):
            b = (x >> i) & 1
            if node[b] is None:
                node[b] = [None, None]
            node = node[b]
    best = 0
    BQ = B + B_query_offset                  # a query width that disagrees with the build
    for x in nums:
        node, cur = root, 0
        for i in range(BQ - 1, -1, -1):
            b = (x >> i) & 1
            want = b ^ 1
            if node[want] is not None:
                cur |= 1 << i
                node = node[want]
            else:
                if node[b] is None:
                    break                # WRONG: silently truncates cur
                node = node[b]
        best = max(best, cur)
    return best

assert findMaximumXOR_defensive([3, 10, 5, 25, 2, 8])    == 28   # agrees when widths match
assert findMaximumXOR_defensive([3, 10, 5, 25, 2, 8], 2) == 124  # silent WRONG answer

def findMaximumXOR_nocheck(nums, B_query_offset=0):
    """The same width mismatch, without the defensive break: it crashes instead of lying."""
    B = max(nums).bit_length() or 1
    root = [None, None]
    for x in nums:
        node = root
        for i in range(B - 1, -1, -1):
            b = (x >> i) & 1
            if node[b] is None:
                node[b] = [None, None]
            node = node[b]
    best = 0
    for x in nums:
        node, cur = root, 0
        for i in range(B + B_query_offset - 1, -1, -1):
            b = (x >> i) & 1
            want = b ^ 1
            if node[want] is not None:
                cur |= 1 << i
                node = node[want]
            else:
                node = node[b]           # no check: a width mismatch fails loudly
        best = max(best, cur)
    return best

assert findMaximumXOR_nocheck([3, 10, 5, 25, 2, 8]) == 28
try:
    findMaximumXOR_nocheck([3, 10, 5, 25, 2, 8], 2)
    raise SystemExit("expected TypeError")
except TypeError as e:
    assert "not subscriptable" in str(e)
```
The `break` cannot trigger on a correctly built trie — the proof above shows `node[b]` is
non-empty. But if the trie is built with a different `B` than the query loop uses, it converts
a crash into a **silent wrong answer**: with a query width two bits too wide the defensive
version returns **124** instead of **28**, while the version with no check raises
`TypeError: 'NoneType' object is not subscriptable` on the very first query. Prefer the loud
failure — a defensive check you cannot justify from the invariant is not safety, it is a
silencer.

**M5 — a query-time `B` that differs from the build-time `B`.** Real bug, found while testing
the LC 1707 variant below: computing `B` from `nums` only, while queries carry larger values.
`maximizeXor([5,2,4,6,6,3], [[12,4],[8,1],[6,3]])` returned **`[7, -1, 5]`**; correct is
**`[15, -1, 5]`**. `12` needs 4 bits, the trie was built with 3, and the top bit of the query
was silently discarded. **`B` must cover every value that will be shifted, on both sides.**

**M6 — `B = 0` when all values are zero.** `max([0,0]).bit_length()` is `0`, so
`range(-1, -1, -1)` is empty, the trie has a lone root, and the query loop never runs — it
returns 0, which happens to be right, but only by luck. `or 1` makes the structure well-formed.

## 7. Interview variations

- **Minimum XOR of a pair.** Flip the preference: prefer the **same** bit. Now `x ^ x = 0`
  would win spuriously, so you must exclude self-pairs — or note that sorting and checking
  adjacent elements also solves min-XOR (the minimum XOR pair is adjacent in sorted order),
  which is a nicer answer.

- **Max XOR with an upper bound (LC 1707).** "For each query `(x, m)`, max `x ^ y` over
  `y ≤ m`." Sort `nums`, sort the queries by `m`, and insert numbers into the trie as `m`
  grows — an **offline** sweep. Each number is inserted once overall.

```python
def maximizeXor(nums, queries):
    nums = sorted(nums)
    order = sorted(range(len(queries)), key=lambda k: queries[k][1])
    # B must cover the QUERY values too - x's high bits still XOR against 0 (mistake M5)
    B = max([*nums, *(x for x, _ in queries)]).bit_length() or 1
    root = [None, None]
    ans = [-1] * len(queries)
    j = 0
    for k in order:
        x, m = queries[k]
        while j < len(nums) and nums[j] <= m:
            node = root
            for i in range(B - 1, -1, -1):
                b = (nums[j] >> i) & 1
                if node[b] is None:
                    node[b] = [None, None]
                node = node[b]
            j += 1
        if j == 0:
            continue                       # trie empty: no y <= m
        node, cur = root, 0
        for i in range(B - 1, -1, -1):
            b = (x >> i) & 1
            want = b ^ 1
            if node[want] is not None:
                cur |= 1 << i
                node = node[want]
            else:
                node = node[b]
        ans[k] = cur
    return ans

assert maximizeXor([0,1,2,3,4], [[3,1],[1,3],[5,6]]) == [3, 3, 7]
assert maximizeXor([5,2,4,6,6,3], [[12,4],[8,1],[6,3]]) == [15, -1, 5]
```
  Cross-checked against brute force on 600 random cases. Total cost **Θ((n + q)·B + n log n +
  q log q)** — each number inserted once, each query descends once.

- **Count pairs with XOR < limit (the core of LC 1803).** Store a **count** in each node; then
  a descent can *add whole subtrees at once*. At bit `i`: if `limit`'s bit is 1, every `y` whose
  bit matches `x`'s gives XOR bit 0 < 1 and therefore satisfies the bound **for the entire
  subtree** — add its count and continue into the opposite child to stay tied with `limit`. If
  `limit`'s bit is 0, only XOR bit 0 keeps us ≤ `limit`, so descend into the matching child.

```python
def count_pairs_xor_less_than(nums, limit):
    """#unordered pairs i<j with nums[i]^nums[j] < limit."""
    if limit <= 0 or len(nums) < 2:
        return 0
    B = max(max(nums).bit_length(), limit.bit_length()) or 1
    root = [None, None, 0]                    # [child0, child1, count]
    for x in nums:
        node = root
        for i in range(B - 1, -1, -1):
            b = (x >> i) & 1
            if node[b] is None:
                node[b] = [None, None, 0]
            node = node[b]
            node[2] += 1

    total = 0
    for x in nums:
        node = root
        for i in range(B - 1, -1, -1):
            if node is None:
                break
            xb = (x >> i) & 1
            lb = (limit >> i) & 1
            if lb == 1:
                same = node[xb]               # XOR bit 0 < 1: whole subtree qualifies
                if same is not None:
                    total += same[2]
                node = node[xb ^ 1]           # stay tied with limit's prefix
            else:
                node = node[xb]               # only XOR bit 0 keeps us <= limit
    total -= len(nums)                        # each x paired with itself: 0 < limit
    return total // 2                         # every real pair counted from both ends

assert count_pairs_xor_less_than([1, 4, 2, 7], 6) == 4   # 1^4=5, 1^2=3, 4^7=3, 2^7=5
assert count_pairs_xor_less_than([1, 4, 2, 7], 5) == 2   # only the two 3s
assert count_pairs_xor_less_than([1, 4, 2, 7], 7) == 6   # every pair
assert count_pairs_xor_less_than([1, 4, 2, 7], 0) == 0
```
  Cross-checked against brute force on 2,000 random arrays. **Θ(n·B)**. `LC 1803` asks for a
  range `[low, high]`, which is `count(< high+1) − count(< low)` — the standard
  "range = difference of prefixes" move.

- **Negative values / signed maximum.** Decide the semantics out loud first, because there are
  two different right answers. If the values are `W`-bit two's complement and you want the
  largest **signed** result, the greedy inverts *only at the sign bit* (prefer the **same** bit
  there, so the XOR's sign bit is 0 and the result is non-negative), then maximises normally
  below. Self-pairing must be excluded, since `x ^ x = 0` beats every negative pair — so query
  against only the previously-inserted numbers:

```python
def max_xor_signed(nums, width=32):
    """Max of (x^y) over i<j with values read as signed `width`-bit two's complement."""
    mask = (1 << width) - 1
    root, inserted, best = [None, None], 0, None
    for raw in nums:
        x = raw & mask
        if inserted:                                   # query first: never pairs x with itself
            node, cur = root, 0
            for i in range(width - 1, -1, -1):
                b = (x >> i) & 1
                want = b if i == width - 1 else b ^ 1  # sign bit: prefer XOR 0
                if node[want] is None:
                    want ^= 1
                if want != b:
                    cur |= 1 << i
                node = node[want]
            val = cur - (1 << width) if (cur >> (width - 1)) & 1 else cur
            best = val if best is None else max(best, val)
        node = root
        for i in range(width - 1, -1, -1):
            b = (x >> i) & 1
            if node[b] is None:
                node[b] = [None, None]
            node = node[b]
        inserted += 1
    return best if best is not None else 0

assert max_xor_signed([-1, 1], 8) == -2            # the only pair; -1 ^ 1 == -2
assert max_xor_signed([-4, -5, 0], 8) == 7         # -4 ^ -5 == 7
```
  Cross-checked against brute force on 5,000 random signed arrays at width 8 and 2,000 at
  width 32. Note the query-then-insert order: it is what makes "never pair `x` with itself"
  structural rather than a special case — and it also halves the work, since each pair is
  considered once instead of twice.

- **Single-pass max-XOR.** The same query-then-insert interleaving works for LC 421 and removes
  the second loop: pair `(i, j)` is found when the later element is queried. Slightly fewer
  operations and one fewer pass over `nums`.
- **Maximum XOR along a tree path with node-value constraints (LC 1938).** Binary trie plus
  DFS, inserting on the way down and **removing on the way back up** (needs counts per node so
  removal is exact). This is Pattern 5's payload idea inside Pattern 8's structure, and it is
  the natural "hard" extension.
- **k-th largest XOR pair.** Binary search on the answer plus the counting trie above.
- **Longest matching IP prefix.** Pattern 4 over bits: walk the address down a binary trie of
  CIDR blocks and keep the last terminal. This is production routing-table code, and saying so
  lands well.

## 8. Practice

421 Maximum XOR of Two Numbers in an Array · 1707 Maximum XOR With an Element From Array ·
2935 Maximum Strong Pair XOR II · 1803 Count Pairs With XOR in a Range ·
1938 Maximum Genetic Difference Query

---

# Part 9 — Practice, no solutions

Rules: attempt for 20 minutes before opening this file's relevant section; do not read a
worked example for a problem you have not attempted.

**Entry ticket — do these before reading the file**
| # | Title |
|---|---|
| 14 | Longest Common Prefix *(solve it **without** a trie, then say why a trie is wrong here)* |
| 79 | Word Search *(the single-word precursor to 212)* |
| 208 | Implement Trie (Prefix Tree) |
| 720 | Longest Word in Dictionary |
| 648 | Replace Words |
| 1268 | Search Suggestions System |

**Core**
| # | Title |
|---|---|
| 211 | Design Add and Search Words Data Structure |
| 212 | Word Search II |
| 421 | Maximum XOR of Two Numbers in an Array |
| 677 | Map Sum Pairs |
| 676 | Implement Magic Dictionary |
| 1804 | Implement Trie II (Prefix Tree) |
| 820 | Short Encoding of Words |
| 1233 | Remove Sub-Folders from the Filesystem |
| 1032 | Stream of Characters |
| 139 | Word Break *(trie as a dictionary oracle inside DP)* |
| 472 | Concatenated Words |
| 2416 | Sum of Prefix Scores of Strings |
| 1707 | Maximum XOR With an Element From Array |
| 745 | Prefix and Suffix Search |

**Stretch**
| # | Title |
|---|---|
| 336 | Palindrome Pairs |
| 425 | Word Squares |
| 642 | Design Search Autocomplete System |
| 527 | Word Abbreviation |
| 588 | Design In-Memory File System |
| 1948 | Delete Duplicate Folders in System |
| 1803 | Count Pairs With XOR in a Range |
| 2935 | Maximum Strong Pair XOR II |
| 1938 | Maximum Genetic Difference Query |
| 2707 | Extra Characters in a String |
| 3093 | Longest Common Suffix Queries |
| 386 | Lexicographical Numbers *(an **implicit** 10-ary trie — no structure is built)* |
| 440 | K-th Smallest in Lexicographical Order *(implicit trie + subtree counting)* |

---

# Pattern-to-signal summary

| Pattern | Signal in the statement | Move | Anchor |
|---|---|---|---|
| 1 · plain prefix trie | "starts with", "prefix exists", dictionary + many queries | walk; existence = prefix, flag = key | 208 |
| 2 · DFS over the trie | wildcard `.`, fuzzy match, edit budget | state `(node, i)`; fixed char = forced move, wildcard = branch | 211 |
| 3 · constrained DFS | "built one character at a time", prefix-closed property | push the constraint into the traversal; only enter valid children | 720 |
| 4 · walk-and-stop | "shortest root", "longest matching prefix" | first terminal on the walk = shortest; last = longest | 648 |
| 5 · node payloads | "sum/count over all keys with prefix" | aggregate per node; push **deltas** down the key's path | 677 |
| 6 · cached top-k | "top 3 suggestions after each keystroke" | insert in sorted order; append while `len < k` | 1268 |
| 7 · trie × backtracking | board/graph + **many** target words | state `(cell, node)`; pop found words, unlink dead nodes | 212 |
| 8 · binary trie | "maximum/minimum/count XOR over pairs" | fixed-width bit strings; greedy to the opposite child, MSB first | 421 |

---

# The five mistakes most likely to cost points

**1. `search` that is really `startsWith`.** Omitting `and node.is_word`. Insert `"apple"`,
query `"app"` → `True`; correct is `False`. Survives any test set with no word a prefix of
another, so it is not caught by casual testing. *The path is the key; the flag is the only
thing that says which paths are complete.*

**2. LC 212 without popping the found word.** `board = [["a","b"],["b","a"]]`, `words = ["ab"]`
→ `["ab","ab","ab","ab"]`; correct is `["ab"]`. Wrapping in `set()` hides the wrong output but
keeps the wasted work — measured 2,442,397 vs 4,636 DFS calls on a 12×12 adversarial board.
And its sibling: `return`ing after a match, which loses every word that extends it
(`["oa","oan"]` → `["oa"]`).

**3. Stating the complexity in `n`.** Trie operations are Θ(L), independent of the number of
stored keys — and a hash set is **also** Θ(L), because hashing reads every character. Saying
"the trie makes lookup O(1) instead of O(n)" is wrong twice and is heard as not understanding
either structure. The trie's win is prefix queries and order, not exact lookup — where it is
measurably ~7× *slower* and ~7× larger.

**4. Not deriving the binary trie's greedy.** Being able to write the max-XOR descent but not
say *why* is the difference between recall and understanding. The whole proof is one line:
`2^i > 2^i − 1`, so winning bit `i` beats every lower bit combined — therefore the maximum must
lie in the opposite-bit subtree whenever it is non-empty. Say that sentence.

**5. Reaching for a trie when something simpler wins.** LC 14 (one query, no dictionary),
exact-membership-only workloads (hash set), and static dictionaries with prefix queries
(sort + `bisect`: measured 0.0013 s vs the trie's 0.0008 s, at zero extra memory). A trie is
a *build-once, query-many, prefixes-are-shared* structure. When those three conditions do not
hold, using one signals pattern-matching rather than thinking.

---

## Related files

Deciding whether a structure is worth building at all → **00** (problem-solving framework).
Why Θ(L) for both trie and hash, and the CPython cost tables behind §0.5–0.6 → **01**.
Hash maps and sets, the trie's main competitor → **04**. Backtracking, the other half of
Pattern 7 → **17**. Tree DFS shapes that Patterns 2, 3 and 7 all reuse → **18**.
XOR identities, bit tricks and `bit_length` behaviour behind Pattern 8 → **26**.
String matching proper — KMP, Z, rolling hash, and Aho–Corasick (a trie **plus failure links**)
→ **29**. Designing data structures to an API, the framing of 208 / 211 / 677 / 1804 → **32**.
