# 1268. Search Suggestions System: model 7-step loop

[LeetCode 1268](https://leetcode.com/problems/search-suggestions-system/) · Day 26, core · Tools allowed: Days 1 to 26 (sorting with binary search, Days 10 and 13; tries, Day 26).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 1000 distinct products, total length up to 2·10^4; searchWord up to 1000 letters [Likely].
- Filtering and sorting all products for every prefix is O(L·n·log n·L): borderline. Sorting once and binary-searching each prefix is O(n log n + L·log n·L) [Certain].

**Common wrong turn here:** re-sorting the matching products for every prefix.

## 2. Contract
- **Input:** `products` and `searchWord`.
- **Output:** for each prefix of searchWord (length 1 to L), the up-to-3 lexicographically smallest products that start with it [Certain].
- **Edge cases the output must handle:**
  - a prefix with no matches (empty list, and all longer prefixes empty);
  - fewer than 3 matches;
  - a product equal to the search word.

**Common wrong turn here:** stopping the output early when a prefix has no matches (the output must still have L lists).

## 3. Brute force
For each prefix, filter products by `startswith`, sort, take 3. Time O(L·(n·L + n log n)), space O(n) [Certain].

**Common wrong turn here:** taking the first 3 matches in input order.

## 4. Target complexity
O(n log n · L + L·(log n + 3)·L) [Certain].

**Common wrong turn here:** a trie that stores all words at every node (memory heavy).

## 5. Redundancy
> The brute force filters and sorts the same products for every prefix, though in sorted order all products with a given prefix form one contiguous block, whose first 3 entries are the answer and whose start a binary search finds.

**Common wrong turn here:** "sorting repeats" without the contiguous-block fact.

## 6. Tool and invariant
> Sort products once; for each prefix, `bisect_left(products, prefix)` gives the first candidate, and the next up to 3 products that still start with the prefix are the suggestions, already in order.

**Common wrong turn here:** forgetting to check that the 3 candidates actually start with the prefix.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `products.sort()`.
2. For each prefix: `i = bisect_left(products, prefix)`.
3. Append `[p for p in products[i:i + 3] if p.startswith(prefix)]`.

| Input | Expected | What it catches |
|---|---|---|
| `products = ["mobile", "mouse", "moneypot", "monitor", "mousepad"], searchWord = "mouse"` | `[["mobile", "moneypot", "monitor"], ["mobile", "moneypot", "monitor"], ["mouse", "mousepad"], ["mouse", "mousepad"], ["mouse", "mousepad"]]` | the ordinary case |
| `products = ["havana"], searchWord = "havana"` | `[["havana"], ["havana"], ["havana"], ["havana"], ["havana"], ["havana"]]` | a product equal to the word |
| `products = ["bags", "baggage", "banner", "box", "cloths"], searchWord = "bags"` | `[["baggage", "bags", "banner"], ["baggage", "bags", "banner"], ["baggage", "bags"], ["bags"]]` | shrinking matches |
| `products = ["a", "b"], searchWord = "c"` | `[[]]` | no matches |
| `products = ["abc", "abd", "abe", "abf"], searchWord = "ab"` | `[["abc", "abd", "abe"], ["abc", "abd", "abe"]]` | more than 3 matches |

**Common wrong turn here:** no test where matches run out partway.

## If you got stuck
- **At step 3:** a comprehension gap. Sort the first test's products and mark each prefix's block.
- **At step 5:** the real algorithmic difficulty. Products sharing a prefix are contiguous after sorting.
- **At step 7:** an implementation problem. Check `startswith` on the 3 candidates; emit L lists.
