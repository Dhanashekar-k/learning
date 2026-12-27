# Assign Cookies: model 7-step loop

[Assign Cookies (LeetCode 455, Striver A2Z item)](https://leetcode.com/problems/assign-cookies/) · Day 32, optional · Tools allowed: Days 1 to 32 (greedy with an exchange argument, Day 32)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 3 · 10^4 children and cookies [Likely].
- Sorting dominates: O(n log n + m log m) [Certain].

**Common wrong turn here:** giving each child the largest cookie.

## 2. Contract
- **Input:** greed factors `g`, cookie sizes `s`.
- **Output:** the maximum number of content children [Certain].
- **Edge cases the output must handle:**
  - no cookies;
  - every cookie too small;
  - duplicates.

**Common wrong turn here:** giving one child two cookies.

## 3. Brute force
Maximum bipartite matching between children and cookies that satisfy them, by augmenting paths. Time O(n · m · (n + m)), space O(n · m) [Certain].

**Common wrong turn here:** greedily matching in input order (not a brute force; it can fail).

## 4. Target complexity
O(n log n + m log m) [Certain].

**Common wrong turn here:** nothing faster with comparison sorting.

## 5. Redundancy
> General matching ignores that satisfiability is a threshold (cookie ≥ greed), so after sorting, the smallest cookie that satisfies the least greedy child can always be given to that child.

**Common wrong turn here:** not naming the threshold structure.

## 6. Tool and invariant
> With both sorted, pointer i (children) advances only when cookie j satisfies child i; skipping a too-small cookie loses nothing because it satisfies no remaining child.

**Common wrong turn here:** advancing the child pointer on a failed cookie.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort g and s.
2. Two pointers: if s[j] ≥ g[i], i += 1; always j += 1.
3. Return i.

| Input | Expected | What it catches |
|---|---|---|
| `g = [1, 2, 3], s = [1, 1]` | `1` | the ordinary case |
| `g = [1, 2], s = [1, 2, 3]` | `2` | enough cookies |
| `g = [5], s = []` | `0` | no cookies |
| `g = [1, 1], s = [1]` | `1` | duplicates |

**Common wrong turn here:** no empty-cookie test.

## If you got stuck
- **At step 3:** a comprehension gap. Sort both lists of the first test.
- **At step 5:** the real algorithmic difficulty. Which child should the smallest usable cookie go to?
- **At step 7:** an implementation problem. Advance the cookie pointer every step.
