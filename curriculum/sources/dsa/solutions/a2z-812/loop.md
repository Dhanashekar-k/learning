# Pascal's Triangle II: model 7-step loop

[Pascal's Triangle II (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/pascal-triangle0652/1) · Day 6, optional · Tools allowed: Days 1 to 6 (prefix sums and difference arrays, Day 6; hash maps, Day 3)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: return the n-th row (1-based) of Pascal's triangle as exact integers; signature `nthRowOfPascalTriangle(self, n)` [Unclear]. The site may ask for values modulo 10^9 + 7.

## 1. Constraints
- 1 ≤ n ≤ about 1000 [Unclear].
- The multiplicative formula gives the row in O(n) arithmetic operations [Certain].

**Common wrong turn here:** building every earlier row, which is O(n^2).

## 2. Contract
- **Input:** n (1-based).
- **Output:** the n-th row: C(n − 1, 0), …, C(n − 1, n − 1) [Certain].
- **Edge cases the output must handle:**
  - n = 1 ([1]);
  - n = 2 ([1, 1]);
  - large n (big integers).

**Common wrong turn here:** returning row n + 1 by mixing 0-based and 1-based rows.

## 3. Brute force
Build all rows with Pascal's rule and return the last. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** keeping all rows in memory.

## 4. Target complexity
O(n) arithmetic operations [Certain].

**Common wrong turn here:** factorials for every entry, O(n^2) multiplications.

## 5. Redundancy
> Building every earlier row computes numbers that are never returned, though consecutive entries of one row satisfy C(r, c) = C(r, c − 1) · (r − c + 1) / c.

**Common wrong turn here:** not naming the ratio between neighbours.

## 6. Tool and invariant
> With r = n − 1, start from 1 and multiply by (r − c + 1) then divide by c for c = 1..r; the division is exact at every step.

**Common wrong turn here:** dividing before multiplying, which truncates.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. r = n − 1, row = [1].
2. For c from 1 to r: append row[-1] * (r − c + 1) // c.
3. Return row.

| Input | Expected | What it catches |
|---|---|---|
| `n = 1` | `[1]` | first row |
| `n = 4` | `[1, 3, 3, 1]` | the ordinary case |
| `n = 5` | `[1, 4, 6, 4, 1]` | odd length |
| `n = 2` | `[1, 1]` | second row |

**Common wrong turn here:** no n = 1 test.

## If you got stuck
- **At step 3:** a comprehension gap. Write row 5 and divide neighbours.
- **At step 5:** the real algorithmic difficulty. What is C(r, c) / C(r, c − 1)?
- **At step 7:** an implementation problem. Multiply first, then divide.
