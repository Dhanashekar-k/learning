# 2115. Find All Possible Recipes from Given Supplies: model 7-step loop

[LeetCode 2115](https://leetcode.com/problems/find-all-possible-recipes-from-given-supplies/) · Day 24, optional · Tools allowed: Days 1 to 24 (adjacency lists, cycle detection and topological order, Day 24)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 100 recipes, each with up to 100 ingredients; up to 100 supplies [Likely].
- Kahn's algorithm is O(total ingredients) [Certain].

**Common wrong turn here:** DFS without cycle handling (recipes can depend on each other in a cycle).

## 2. Contract
- **Input:** `recipes`, `ingredients`, `supplies`.
- **Output:** every recipe that can be made, in any order [Certain].
- **Edge cases the output must handle:**
  - a cycle of recipes (none of them);
  - an ingredient nobody supplies;
  - a recipe needing another recipe.

**Common wrong turn here:** assuming ingredients are only basic supplies.

## 3. Brute force
Repeat passes over all recipes, making any whose ingredients are all available, until a pass changes nothing. Time O(R · I) per pass, up to R passes [Certain].

**Common wrong turn here:** stopping after one pass.

## 4. Target complexity
O(R + I) with a topological order [Certain].

**Common wrong turn here:** nothing faster: every ingredient is read.

## 5. Redundancy
> Each pass rechecks recipes whose ingredients have not changed, though counting each recipe's missing ingredients and decrementing when an item becomes available touches every dependency once.

**Common wrong turn here:** not naming the missing-count.

## 6. Tool and invariant
> need[r] = number of r's ingredients not yet available; r becomes available exactly when need[r] reaches 0.

**Common wrong turn here:** decrementing need for duplicates of the same item (ingredient lists have no duplicates here).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. need[r] = len(ingredients); users[x] = recipes using x.
2. Queue the supplies; pop x, decrement need of its users, enqueue a recipe at 0.
3. Return the recipes enqueued.

| Input | Expected | What it catches |
|---|---|---|
| `recipes = ["bread"], ingredients = [["yeast", "flour"]], supplies = ["yeast", "flour", "corn"]` | `["bread"]` | the ordinary case |
| `recipes = ["bread", "sandwich"], ingredients = [["yeast", "flour"], ["bread", "meat"]], supplies = ["yeast", "flour", "meat"]` | `["bread", "sandwich"]` | recipe as ingredient |
| `recipes = ["a", "b"], ingredients = [["b"], ["a"]], supplies = []` | `[]` | cycle |
| `recipes = ["x"], ingredients = [["y"]], supplies = []` | `[]` | missing ingredient |

**Common wrong turn here:** no cycle test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the dependency graph of the second test.
- **At step 5:** the real algorithmic difficulty. What changes when an item becomes available?
- **At step 7:** an implementation problem. Count missing ingredients.
