# Sum of First N Numbers: model 7-step loop

[Sum of First N Numbers (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/recursively-sum-n-numbers/1) · Day 15, optional · Tools allowed: Days 1 to 15 (recursion, Day 15; sorting, Day 13)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `sumOfNaturals(self, n)` returning 1 + 2 + … + n [Unclear]. The exercise is the recursion; the formula is the optimisation.

## 1. Constraints
- 1 ≤ n ≤ 10^4 or so [Unclear].
- Recursion depth n; the closed form is O(1) [Certain].

**Common wrong turn here:** recursion without a base case.

## 2. Contract
- **Input:** n.
- **Output:** n(n + 1) / 2 [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - n = 0 if allowed (0);
  - large n (recursion depth).

**Common wrong turn here:** off-by-one (summing to n − 1).

## 3. Brute force
Recursion: sum(n) = n + sum(n − 1), sum(0) = 0. Time O(n), space O(n) stack [Certain].

**Common wrong turn here:** base case at n = 1 only, which breaks n = 0.

## 4. Target complexity
O(1) [Certain].

**Common wrong turn here:** a loop is O(n); the formula is O(1).

## 5. Redundancy
> The recursion adds the numbers one at a time, though pairing 1 with n, 2 with n − 1, and so on gives n(n + 1)/2 directly.

**Common wrong turn here:** not deriving the formula.

## 6. Tool and invariant
> sum(n) = n(n + 1) // 2 (exact in integers because n(n + 1) is even).

**Common wrong turn here:** using / and returning a float.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Return n * (n + 1) // 2.
2. (The recursive version is the brute force.)
3. Check n = 1.

| Input | Expected | What it catches |
|---|---|---|
| `n = 5` | `15` | the ordinary case |
| `n = 1` | `1` | one |
| `n = 0` | `0` | zero |
| `n = 100` | `5050` | Gauss |

**Common wrong turn here:** no n = 0 test.

## If you got stuck
- **At step 3:** a comprehension gap. Write 1 + 2 + 3 + 4 + 5 forwards and backwards.
- **At step 5:** the real algorithmic difficulty. What does pairing the ends give?
- **At step 7:** an implementation problem. Use integer division.
