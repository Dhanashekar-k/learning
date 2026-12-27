# 71. Simplify Path: model 7-step loop

[LeetCode 71](https://leetcode.com/problems/simplify-path/) · Day 8, optional · Tools allowed: Days 1 to 8 (stacks, Day 8)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(path) ≤ 3000; letters, digits, '.', '/', '_' [Likely].
- One split and a stack are O(n) [Certain].

**Common wrong turn here:** replacing '..' with string operations on the raw path.

## 2. Contract
- **Input:** `path`, an absolute Unix path.
- **Output:** the canonical path: single slashes, no '.' or '..' parts, no trailing slash (except the root) [Certain].
- **Edge cases the output must handle:**
  - '..' at the root (stays at the root);
  - '...' (a real name);
  - repeated slashes.

**Common wrong turn here:** treating '...' as a parent reference.

## 3. Brute force
Repeatedly rewrite the string: collapse '//', remove '/./', replace '/name/..' until nothing changes. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** rewriting in one pass, which misses rewrites created by earlier ones.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> String rewriting rescans the whole path after every change, though each component only affects the most recent kept directory, which is the top of a stack.

**Common wrong turn here:** not naming the stack.

## 6. Tool and invariant
> The stack holds the canonical directories of the components processed so far: names push, '..' pops if non-empty, '' and '.' do nothing.

**Common wrong turn here:** popping from an empty stack on '..'.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Split on '/'.
2. Apply the push/pop rules.
3. Return '/' + '/'.join(stack).

| Input | Expected | What it catches |
|---|---|---|
| `path = "/home/"` | `"/home"` | trailing slash |
| `path = "/../"` | `"/"` | '..' at the root |
| `path = "/home//foo/"` | `"/home/foo"` | double slash |
| `path = "/a/./b/../../c/"` | `"/c"` | the ordinary case |
| `path = "/.../a/../b"` | `"/.../b"` | three dots is a name |

**Common wrong turn here:** no '...' test.

## If you got stuck
- **At step 3:** a comprehension gap. Process '/a/./b/../../c/' component by component.
- **At step 5:** the real algorithmic difficulty. What does '..' undo?
- **At step 7:** an implementation problem. Ignore empty parts and '.'.
