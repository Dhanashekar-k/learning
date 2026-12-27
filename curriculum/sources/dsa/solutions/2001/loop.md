# 2001. Number of Pairs of Interchangeable Rectangles: model 7-step loop

[LeetCode 2001](https://leetcode.com/problems/number-of-pairs-of-interchangeable-rectangles/) · Day 47 (simulation) · Tools allowed: Days 1 to 47 (hash counting, Day 3; gcd, Day 36).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; widths and heights 1 to 10^5 [Likely].
- All pairs is 5·10^9: too slow. Grouping by ratio is O(n log V) [Certain].

**Common wrong turn here:** float ratios, which can collide or split equal ratios through rounding.

## 2. Contract
- **Input:** `rectangles[i] = [w, h]`.
- **Output:** the number of pairs i < j with w_i / h_i = w_j / h_j [Certain].
- **Edge cases the output must handle:**
  - all rectangles equal ratio (n(n − 1)/2);
  - n = 1 (0);
  - equal ratios written differently (2/4 and 3/6).

**Common wrong turn here:** counting ordered pairs.

## 3. Brute force
Compare every pair with cross-multiplication w_i · h_j == w_j · h_i. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** comparing w and h separately.

## 4. Target complexity
O(n log V) [Certain].

**Common wrong turn here:** sorting by float ratio.

## 5. Redundancy
> Comparing every pair repeats the same ratio tests, though each rectangle's ratio has one canonical key (w/g, h/g with g = gcd), so counting keys and adding c(c − 1)/2 per key counts all pairs at once.

**Common wrong turn here:** "pairs repeat" without an exact canonical key.

## 6. Tool and invariant
> Key = (w // g, h // g); scanning left to right, each rectangle forms a pair with every earlier rectangle of the same key, so add the current count before incrementing it.

**Common wrong turn here:** incrementing before adding, which counts a rectangle with itself.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Counter of reduced keys.
2. For each rectangle, add count[key] then increment.
3. Return the total.

| Input | Expected | What it catches |
|---|---|---|
| `rectangles = [[4, 8], [3, 6], [10, 20], [15, 30]]` | `6` | the ordinary case |
| `rectangles = [[4, 5], [7, 8]]` | `0` | no pairs |
| `rectangles = [[1, 1]]` | `0` | one rectangle |
| `rectangles = [[2, 4], [3, 6], [1, 3]]` | `1` | reduced keys |
| `rectangles = [[99999, 100000], [99998, 99999]]` | `0` | ratios that floats might confuse |

**Common wrong turn here:** no near-equal-ratio test.

## If you got stuck
- **At step 3:** a comprehension gap. Which pairs in the first test match?
- **At step 5:** the real algorithmic difficulty here is small: an exact key per ratio.
- **At step 7:** an implementation problem. Add before incrementing.
