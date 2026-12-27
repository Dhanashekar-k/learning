# 1233. Remove Sub-Folders from the Filesystem: solutions

[LeetCode 1233](https://leetcode.com/problems/remove-sub-folders-from-the-filesystem/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Folders may be returned in any order; the checker sorts them.

## Brute force
**Idea.** Every folder against every other, with a "/" boundary.

**Complexity.** Time O(N^2 · L), space O(N) [Certain].

```python
class Solution:
    def removeSubfolders(self, folder: List[str]) -> List[str]:
        return [f for f in folder if not any(f.startswith(g + "/") for g in folder if g != f)]
```

## Approach 1: Sort and compare with the last kept folder
**Idea.** After sorting, a folder's sub-folders follow it directly. Sorting is taught on Day 13.

**Why it works.** For a folder p, every path starting with p + "/" sorts after p and before any path that is greater than p but does not start with p + "/" (since "/" is smaller than every letter, nothing can sort between them). So when a path is not inside the last kept folder, it is not inside any earlier kept folder either, and any removed folder's own sub-folders are also inside the kept ancestor [Certain].

**Complexity.** Time O(N · L log N), space O(N) [Certain].

```python
class Solution:
    def removeSubfolders(self, folder: List[str]) -> List[str]:
        out = []
        for f in sorted(folder):
            if not out or not f.startswith(out[-1] + "/"):
                out.append(f)
        return out
```

## Approach 2: Set lookup of every ancestor path
**Idea.** For each folder, cut it at each "/" and check whether that ancestor is in the set. Hashing is taught on Day 3.

**Why it works.** A folder must be removed exactly when one of its proper ancestors (prefixes ending just before a "/") is listed [Certain].

**Complexity.** Time O(N · L^2) character work in the worst case because of slices (O(N · L) lookups), space O(N · L) [Certain].

```python
class Solution:
    def removeSubfolders(self, folder: List[str]) -> List[str]:
        present = set(folder)
        out = []
        for f in folder:
            i = f.find("/", 1)
            while i != -1 and f[:i] not in present:
                i = f.find("/", i + 1)
            if i == -1:
                out.append(f)
        return out
```

## Approach 3: Trie of path components
**Idea.** Insert each folder's components; a folder is kept when no node on its path is marked as a folder end before its own end. Tries are taught on Day 26.

**Why it works.** Components are whole names, so prefixes in the trie are exactly path ancestors [Certain].

**Complexity.** Time O(N · L), space O(N · L) [Certain].

```python
class Solution:
    def removeSubfolders(self, folder: List[str]) -> List[str]:
        root = {}
        for f in folder:
            node = root
            for part in f.split("/")[1:]:
                node = node.setdefault(part, {})
            node["#"] = True
        out = []
        for f in folder:
            node = root
            parts = f.split("/")[1:]
            for k, part in enumerate(parts):
                node = node[part]
                if "#" in node and k < len(parts) - 1:
                    break
            else:
                out.append(f)
        return out
```

## Interview choice
Approach 1 [Likely]; state why "/" sorting before letters makes it correct.
