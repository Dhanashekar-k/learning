# 341. Flatten Nested List Iterator: model 7-step loop

[LeetCode 341](https://leetcode.com/problems/flatten-nested-list-iterator/) · Day 45, optional · Tools allowed: Days 1 to 45 (design: composing structures, Day 45)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 500 elements, depth up to 500 [Likely].
- A stack of (list, index) frames gives amortised O(1) per call and O(depth) space [Certain].

**Common wrong turn here:** recursive flattening at depth 500 (near Python's recursion limit in some judges).

## 2. Contract
- **Input:** NestedIterator(nestedList) over NestedInteger objects (isInteger, getInteger, getList); calls next(), hasNext().
- **Output:** the integers in order, left to right [Certain].
- **Edge cases the output must handle:**
  - empty inner lists;
  - all lists empty (hasNext False at once);
  - deep nesting.

**Common wrong turn here:** returning True from hasNext when only empty lists remain.

## 3. Brute force
Flatten everything in the constructor with an explicit stack. Time O(total size) once, O(1) per call, space O(total size) [Certain].

**Common wrong turn here:** recursing without a raised limit.

## 4. Target complexity
Amortised O(1) per call, O(depth) space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Eager flattening stores every integer up front, though only the position of the next integer matters, which a stack of (list, index) frames tracks lazily.

**Common wrong turn here:** not naming lazy frames.

## 6. Tool and invariant
> After hasNext returns True, the top frame points at an integer; frames below are the enclosing lists with their indices already past the descended element.

**Common wrong turn here:** advancing the index before descending, then reading the wrong element.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Stack of [list, index].
2. hasNext: pop finished frames, descend into lists, stop at an integer.
3. next: call hasNext, return the integer, advance.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["NestedIterator", "hasNext", "next", "hasNext", "next", "hasNext", "next", "hasNext", "next", "hasNext", "next", "hasNext"], args = [[[[1, 1], 2, [1, 1]]], [], [], [], [], [], [], [], [], [], [], []]` | `[None, True, 1, True, 1, True, 2, True, 1, True, 1, False]` | the ordinary case |
| `ops = ["NestedIterator", "hasNext", "next", "hasNext", "next", "hasNext", "next", "hasNext"], args = [[[1, [4, [6]]]], [], [], [], [], [], [], []]` | `[None, True, 1, True, 4, True, 6, False]` | nested |
| `ops = ["NestedIterator", "hasNext"], args = [[[]], []]` | `[None, False]` | empty |
| `ops = ["NestedIterator", "hasNext"], args = [[[[], [[]]]], []]` | `[None, False]` | only empty lists |

**Common wrong turn here:** no only-empty-lists test.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the stack for [1, [4, [6]]].
- **At step 5:** the real algorithmic difficulty. What must hasNext guarantee about the top frame?
- **At step 7:** an implementation problem. Skip empty lists inside hasNext.
