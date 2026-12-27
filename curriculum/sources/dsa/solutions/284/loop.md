# 284. Peeking Iterator: model 7-step loop

[LeetCode 284](https://leetcode.com/problems/peeking-iterator/) · Day 45, optional · Tools allowed: Days 1 to 45 (design: composing structures, Day 45)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 1000 calls; peek and next are only called when an element remains [Likely].
- One cached element gives O(1) per call and O(1) extra space [Certain].

**Common wrong turn here:** copying the whole underlying iterator into a list (works, but uses O(n) space).

## 2. Contract
- **Input:** PeekingIterator(iterator) wrapping an object with next() and hasNext(); calls peek(), next(), hasNext().
- **Output:** peek returns the next element without consuming it; next consumes it [Certain].
- **Edge cases the output must handle:**
  - peek repeatedly;
  - empty iterator;
  - peek after the last next.

**Common wrong turn here:** advancing the underlying iterator on peek without remembering the value.

## 3. Brute force
Drain the underlying iterator into a list in the constructor and walk an index. Time O(1) per call after O(n) setup, space O(n) [Certain].

**Common wrong turn here:** draining lazily on every peek.

## 4. Target complexity
O(1) time and space per call [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Copying everything stores elements that are not needed yet, though peek only ever needs one element ahead, so a single cached value is enough.

**Common wrong turn here:** not naming the one-element lookahead.

## 6. Tool and invariant
> cache holds the next element (if has_cache) and the underlying iterator is positioned just after it.

**Common wrong turn here:** forgetting to clear the cache in next.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Constructor: prefetch one element if available.
2. peek returns the cache; next returns it and refills.
3. hasNext reports whether the cache is filled.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["PeekingIterator", "next", "peek", "next", "next", "hasNext"], args = [[[1, 2, 3]], [], [], [], [], []]` | `[None, 1, 2, 2, 3, False]` | the ordinary case |
| `ops = ["PeekingIterator", "hasNext"], args = [[[]], []]` | `[None, False]` | empty |
| `ops = ["PeekingIterator", "peek", "peek", "next", "hasNext"], args = [[[5]], [], [], [], []]` | `[None, 5, 5, 5, False]` | repeated peek |
| `ops = ["PeekingIterator", "hasNext", "next", "hasNext", "peek"], args = [[[1, 2]], [], [], [], []]` | `[None, True, 1, True, 2]` | peek after next |

**Common wrong turn here:** no repeated-peek test.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the first test with a one-element cache.
- **At step 5:** the real algorithmic difficulty. How far ahead does peek ever look?
- **At step 7:** an implementation problem. Refill the cache in next.
