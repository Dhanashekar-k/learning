# Prime factorisation of a Number: model 7-step loop

[Prime factorisation of a Number (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/prime-factorisation-of-a-number?category=sieve-of-eratosthenes&source=strivers-a2z-dsa-sheet) · Day 36, optional · Tools allowed: Days 1 to 36 (bits and number theory, Day 36)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: for each query value, return its prime factors with multiplicity in ascending order (1 has none); signature `primeFactors(self, queries)` [Unclear].

## 1. Constraints
- Up to 10^5 queries, values up to 10^5 [Unclear].
- A smallest-prime-factor sieve makes each query O(log v) [Certain].

**Common wrong turn here:** trial division per query when there are many queries.

## 2. Contract
- **Input:** `queries`.
- **Output:** a list of factor lists [Certain].
- **Edge cases the output must handle:**
  - 1 (empty list);
  - a prime (itself);
  - a prime power.

**Common wrong turn here:** listing distinct primes only.

## 3. Brute force
Trial-divide each query up to √v. Time O(q · √v), space O(log v) per answer [Certain].

**Common wrong turn here:** forgetting the leftover prime factor above √v.

## 4. Target complexity
O(V log log V + q log V) [Certain].

**Common wrong turn here:** O(q √V) with trial division.

## 5. Redundancy
> Trial division re-discovers small primes for every query, though one sieve can store each number's smallest prime factor, after which factoring is repeated division by spf[v].

**Common wrong turn here:** not naming the smallest-prime-factor table.

## 6. Tool and invariant
> spf[v] is the smallest prime dividing v; dividing v by spf[v] repeatedly yields the factors in nondecreasing order.

**Common wrong turn here:** initialising spf[p] for primes after the marking loop (each prime is its own spf).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. spf sieve up to max(queries).
2. For each v: while v > 1, append spf[v] and divide.
3. Return the lists.

| Input | Expected | What it catches |
|---|---|---|
| `queries = [2, 3, 4, 5, 6]` | `[[2], [3], [2, 2], [5], [2, 3]]` | the ordinary case |
| `queries = [12]` | `[[2, 2, 3]]` | repeated factor |
| `queries = [97]` | `[[97]]` | prime |
| `queries = [1]` | `[[]]` | one |

**Common wrong turn here:** no 1 test.

## If you got stuck
- **At step 3:** a comprehension gap. Factor 12 by repeated division.
- **At step 5:** the real algorithmic difficulty. What single table answers 'smallest factor' instantly?
- **At step 7:** an implementation problem. Fill spf with the sieve.
