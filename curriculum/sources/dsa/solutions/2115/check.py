import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from harness import *


def gen(rng):
    R, S = rng.randint(1, 5), rng.randint(0, 4)
    recipes = [f"r{i}" for i in range(R)]
    supplies = [f"s{i}" for i in range(S)]
    items = recipes + supplies + ["x0", "x1"]
    ingredients = []
    for r in recipes:
        pool = [x for x in items if x != r]
        ingredients.append(rng.sample(pool, rng.randint(1, min(3, len(pool)))))
    return (recipes, ingredients, supplies)


def big():
    recipes = [f"r{i}" for i in range(100)]
    supplies = [f"s{i}" for i in range(100)]
    ingredients = [supplies[:99] + ([recipes[i - 1]] if i else [supplies[99]]) for i in range(100)]
    return [(recipes, ingredients, supplies)]


run(__file__, method="findAllRecipes", gen=gen, edge=[(["a", "b"], [["b"], ["a"]], [])], big=big, norm=sorted)
