# 2353. Design a Food Rating System: model 7-step loop

[LeetCode 2353](https://leetcode.com/problems/design-a-food-rating-system/) · Day 45 · Tools allowed: Days 1 to 45 (per-group heaps with lazy deletion, Days 18 and 45).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 2·10^4 foods and 2·10^4 calls; ratings up to 10^8; food names are distinct [Likely].
- Scanning a cuisine's foods per query is O(n): up to 4·10^8 total. Lazy heaps give O(log n) amortised [Certain].

**Common wrong turn here:** breaking ties by insertion order instead of by name.

## 2. Contract
- **Input:** `FoodRatings(foods, cuisines, ratings)`, then `changeRating(food, newRating)` and `highestRated(cuisine)`.
- **Output:** `highestRated` returns the food with the highest current rating in that cuisine, and on ties the lexicographically smallest name [Certain].
- **Edge cases the output must handle:**
  - ties in rating;
  - lowering the rating of the current best;
  - a cuisine with one food.

**Common wrong turn here:** forgetting that a food's old heap entry is still there after a change.

## 3. Brute force
Keep food → (cuisine, rating); scan all foods of the cuisine for the best (rating, name). Time O(n) per query, space O(n) [Certain].

**Common wrong turn here:** comparing names with the wrong direction on ties.

## 4. Target complexity
O(log n) amortised per call [Certain].

**Common wrong turn here:** rebuilding a sorted list per cuisine on each change.

## 5. Redundancy
> Scanning a cuisine's foods per query repeats comparisons, though a heap per cuisine keyed by (−rating, name) keeps the best at the top, and stale entries left by rating changes can be discarded when they surface.

**Common wrong turn here:** "scans repeat" without lazy deletion.

## 6. Tool and invariant
> Each cuisine heap contains the current (−rating, name) of every food in it plus stale entries; a top is valid exactly when its rating equals the food's current rating.

**Common wrong turn here:** popping the top on every query, including valid ones.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Maps food → cuisine, food → rating; cuisine → heap.
2. changeRating: update the map, push a new entry.
3. highestRated: pop stale tops, return the top's name.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["FoodRatings", "highestRated", "highestRated", "changeRating", "highestRated", "changeRating", "highestRated"], args = [[["kimchi", "miso", "sushi", "moussaka", "ramen", "bulgogi"], ["korean", "japanese", "japanese", "greek", "japanese", "korean"], [9, 12, 8, 15, 14, 7]], ["korean"], ["japanese"], ["sushi", 16], ["japanese"], ["ramen", 16], ["japanese"]]` | `[None, "kimchi", "ramen", None, "sushi", None, "ramen"]` | the ordinary case with a tie |
| `ops = ["FoodRatings", "highestRated"], args = [[["a"], ["x"], [1]], ["x"]]` | `[None, "a"]` | one food |
| `ops = ["FoodRatings", "changeRating", "highestRated"], args = [[["a", "b"], ["x", "x"], [5, 3]], ["a", 1], ["x"]]` | `[None, None, "b"]` | lowering the best |
| `ops = ["FoodRatings", "highestRated"], args = [[["b", "a"], ["x", "x"], [4, 4]], ["x"]]` | `[None, "a"]` | tie by name |
| `ops = ["FoodRatings", "changeRating", "changeRating", "highestRated"], args = [[["a", "b"], ["x", "x"], [5, 6]], ["a", 9], ["a", 2], ["x"]]` | `[None, None, None, "b"]` | stale entry above the true best |

**Common wrong turn here:** no test where a stale entry sits on top.

## If you got stuck
- **At step 3:** a comprehension gap. Track the japanese foods through the first test.
- **At step 5:** the real algorithmic difficulty here is small: one lazy heap per cuisine.
- **At step 7:** an implementation problem. Validate the top against the current rating.
