# 1233. Remove Sub-Folders from the Filesystem: model 7-step loop

[LeetCode 1233](https://leetcode.com/problems/remove-sub-folders-from-the-filesystem/) · Day 31 (review) · Tools allowed: Days 1 to 31 (sorting, Day 13; tries, Day 26; hash sets, Day 3).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 4·10^4 distinct folder paths, each 2 to 100 characters of "/" and lowercase letters, always starting with "/" [Likely].
- Comparing every pair is 1.6·10^9: too slow. Sorting is O(N L log N); a set of paths is O(N L) prefix checks [Certain].

**Common wrong turn here:** plain `startswith(parent)`, which treats "/a/bc" as inside "/a/b".

## 2. Contract
- **Input:** `folder`, a list of distinct paths.
- **Output:** the folders that are not inside any other listed folder, in any order [Certain].
- **Edge cases the output must handle:**
  - a name that is a string prefix but not a path prefix ("/a/b" and "/a/bc");
  - deep nesting under one root;
  - a single folder.

**Common wrong turn here:** removing a folder whose parent is not itself in the list.

## 3. Brute force
For each folder, check every other folder f with `startswith(f + "/")`. Time O(N^2 · L), space O(N) [Certain].

**Common wrong turn here:** forgetting the trailing "/" in the check.

## 4. Target complexity
O(N · L log N) with sorting, or O(N · L) expected with a set or trie (ignoring slice copies) [Certain].

**Common wrong turn here:** a trie on characters instead of path components, which brings back the "/a/bc" mistake.

## 5. Redundancy
> Checking each folder against every other one ignores that, after sorting, a sub-folder always comes right after its nearest kept ancestor's block, so comparing with the last kept folder suffices.

**Common wrong turn here:** "pairs are many" without explaining why sorting groups sub-folders after their parent.

## 6. Tool and invariant
> Sort the paths; keep a path if it does not start with `last_kept + "/"`; because "/" sorts before every letter, all paths inside a folder come immediately after it in sorted order.

**Common wrong turn here:** comparing with the previous path instead of the last kept one.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort.
2. Keep the first path; for each later path, keep it unless it starts with `last + "/"`.
3. Return the kept list.

| Input | Expected | What it catches |
|---|---|---|
| `folder = ["/a", "/a/b", "/c/d", "/c/d/e", "/c/f"]` | `["/a", "/c/d", "/c/f"]` | the ordinary case |
| `folder = ["/a", "/a/b/c", "/a/b/d"]` | `["/a"]` | deep nesting |
| `folder = ["/a/b/c", "/a/b/ca", "/a/b/d"]` | `["/a/b/c", "/a/b/ca", "/a/b/d"]` | string prefix is not a path prefix |
| `folder = ["/a"]` | `["/a"]` | one folder |
| `folder = ["/c/d/e", "/c/d"]` | `["/c/d"]` | child listed before parent |

**Common wrong turn here:** comparing output order; the checker sorts.

## If you got stuck
- **At step 3:** a comprehension gap. Why is "/a/b/ca" not inside "/a/b/c"?
- **At step 5:** the real algorithmic difficulty here is small: sort, then compare with the last kept folder plus "/".
- **At step 7:** an implementation problem. Append "/" before startswith.
