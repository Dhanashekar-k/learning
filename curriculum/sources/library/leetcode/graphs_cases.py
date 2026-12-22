"""
graphs_cases.py — test data and the grader for every gblockN.py.

This file holds NO solutions. It holds the cases your code is graded against,
the hints, and the runner. Reading it spoils nothing.

Used by gblock1.py .. gblock8.py, gexit.py, gdrill.py.
"""
import time
from collections import deque, defaultdict

TODO = object()
INF = 2**31 - 1


# ─────────────────────────────────────────────── helpers used by cases

class Node:
    def __init__(self, val=0, neighbors=None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []


def build_graph(adj):
    """[[2,4],[1,3],[2,4],[1,3]] -> the LC 133 graph, 1-indexed. [] -> None."""
    if not adj:
        return None
    ns = {i + 1: Node(i + 1) for i in range(len(adj))}
    for i, nb in enumerate(adj):
        ns[i + 1].neighbors = [ns[v] for v in nb]
    return ns[1]


def serialize(root):
    if not root:
        return []
    seen, st = {}, [root]
    while st:
        u = st.pop()
        if u.val in seen:
            continue
        seen[u.val] = u
        st.extend(u.neighbors)
    return sorted((v, sorted(x.val for x in seen[v].neighbors)) for v in seen)


def _ids(root):
    if not root:
        return set()
    seen, st = {}, [root]
    while st:
        u = st.pop()
        if id(u) in seen:
            continue
        seen[id(u)] = u
        st.extend(u.neighbors)
    return set(seen)


# ─────────────────────────────────────────────── custom comparators

def cmp_clone(got, want, args):
    """The clone must match structurally AND share no objects with the original."""
    orig = args[0]
    if orig is None:
        return got is None
    return serialize(got) == serialize(orig) and not (_ids(got) & _ids(orig))


def cmp_topo(got, want, args):
    """Accept ANY valid course ordering; [] only when a cycle exists."""
    n, pre = args[0], args[1]
    valid_exists = want != []
    if not valid_exists:
        return got == []
    if len(got) != n or sorted(got) != list(range(n)):
        return False
    pos = {c: i for i, c in enumerate(got)}
    return all(pos[b] < pos[a] for a, b in pre)


def cmp_alien(got, want, args):
    """Accept ANY valid alien ordering; "" only when impossible."""
    words = args[0]
    if want == "":
        return got == ""
    letters = {c for w in words for c in w}
    if set(got) != letters or len(got) != len(letters):
        return False
    pos = {c: i for i, c in enumerate(got)}
    for first, second in zip(words, words[1:]):
        for a, b in zip(first, second):
            if a != b:
                if pos[a] >= pos[b]:
                    return False
                break
        else:
            if len(first) > len(second):
                return False
    return True


def cmp_sorted(got, want, args):
    try:
        return sorted(got) == sorted(want)
    except TypeError:
        return got == want


def cmp_sorted_pairs(got, want, args):
    return sorted(sorted(x) for x in got) == sorted(sorted(x) for x in want)


def cmp_dsu_class(got, want, args):
    """gexit item 3: `got` is the student's DSU class."""
    DSU = got
    try:
        d = DSU(5)
        for u, v in [(0, 1), (1, 2), (3, 4)]:
            d.union(u, v)
        if d.count != 2:
            return False
        if d.union(0, 2) is not False:
            return False
        if d.find(0) != d.find(2):
            return False
        if d.find(0) == d.find(3):
            return False
        # the p[b]=a bug: this input must report 2 components
        d2 = DSU(5)
        for u, v in [(0, 1), (0, 2), (3, 1), (2, 1)]:
            d2.union(u, v)
        if d2.count != 2:
            return False
        # 200k unions must not blow the stack (iterative find)
        big = DSU(200000)
        for i in range(1, 200000):
            big.union(i - 1, i)
        return big.count == 1 and big.find(0) == big.find(199999)
    except Exception:
        return False


# ─────────────────────────────────────────────── the cases

G1 = [[1,1,1],[1,1,0],[1,0,1]]
CASES = {

# ---------------- block 1
"flood_fill": [
    (([[1,1,1],[1,1,0],[1,0,1]], 1, 1, 2), [[2,2,2],[2,2,0],[2,0,1]]),
    (([[0,0,0],[0,0,0]], 0, 0, 0), [[0,0,0],[0,0,0]]),
    (([[0,0,0],[0,1,1]], 1, 1, 1), [[0,0,0],[0,1,1]]),
],
"num_islands": [
    (([list("11110"),list("11010"),list("11000"),list("00000")],), 1),
    (([list("11000"),list("11000"),list("00100"),list("00011")],), 3),
    (([list("1")],), 1),
    (([list("0")],), 0),
    (([list("101")],), 2),
    (([list("1"),list("0"),list("1")],), 2),
    (([list("100"),list("000"),list("100")],), 2),
],
"max_area_of_island": [
    (([[0,0,1,0,0,0,0,1,0,0,0,0,0],[0,0,0,0,0,0,0,1,1,1,0,0,0],
       [0,1,1,0,1,0,0,0,0,0,0,0,0],[0,1,0,0,1,1,0,0,1,0,1,0,0],
       [0,1,0,0,1,1,0,0,1,1,1,0,0],[0,0,0,0,0,0,0,0,0,0,1,0,0],
       [0,0,0,0,0,0,0,1,1,1,0,0,0],[0,0,0,0,0,0,0,1,1,0,0,0,0]],), 6),
    (([[0,0,0,0,0,0,0,0]],), 0),
    (([[1]],), 1),
],
"num_distinct_islands": [
    (([[1,1,0,0,0],[1,1,0,0,0],[0,0,0,1,1],[0,0,0,1,1]],), 1),
    (([[1,1,0,1,1],[1,0,0,0,0],[0,0,0,0,1],[1,1,0,1,1]],), 3),
    (([[0,0],[0,0]],), 0),
],
"largest_island": [
    (([[1,0],[0,1]],), 3),
    (([[1,1],[1,0]],), 4),
    (([[1,1],[1,1]],), 4),
    (([[0,0],[0,0]],), 1),
],
"count_battleships": [
    (([list("X..X"),list("...X"),list("...X")],), 2),
    (([list(".")],), 0),
    (([list("XXX")],), 1),
],
"island_perimeter": [
    (([[0,1,0,0],[1,1,1,0],[0,1,0,0],[1,1,0,0]],), 16),
    (([[1]],), 4),
    (([[1,0]],), 4),
],

# ---------------- block 2
"shortest_path_binary_matrix": [
    (([[0,1],[1,0]],), 2),
    (([[0,0,0],[1,1,0],[1,1,0]],), 4),
    (([[1,0,0],[1,1,0],[1,1,0]],), -1),
    (([[0]],), 1),
],
"oranges_rotting": [
    (([[2,1,1],[1,1,0],[0,1,1]],), 4),
    (([[2,1,1],[0,1,1],[1,0,1]],), -1),
    (([[0,2]],), 0),
    (([[2]],), 0),
    (([[1]],), -1),
    (([[0]],), 0),
],
"update_matrix": [
    (([[0,0,0],[0,1,0],[0,0,0]],), [[0,0,0],[0,1,0],[0,0,0]]),
    (([[0,0,0],[0,1,0],[1,1,1]],), [[0,0,0],[0,1,0],[1,2,1]]),
],
"walls_and_gates": [
    (([[INF,-1,0,INF],[INF,INF,INF,-1],[INF,-1,INF,-1],[0,-1,INF,INF]],),
     [[3,-1,0,1],[2,2,1,-1],[1,-1,2,-1],[0,-1,3,4]]),
    (([[-1]],), [[-1]]),
],
"max_distance": [
    (([[1,0,1],[0,0,0],[1,0,1]],), 2),
    (([[1,0,0],[0,0,0],[0,0,0]],), 4),
    (([[1,1],[1,1]],), -1),
    (([[0,0],[0,0]],), -1),
],
"shortest_bridge": [
    (([[0,1],[1,0]],), 1),
    (([[0,1,0],[0,0,0],[0,0,1]],), 2),
    (([[1,1,1,1,1],[1,0,0,0,1],[1,0,1,0,1],[1,0,0,0,1],[1,1,1,1,1]],), 1),
],
"nearest_exit": [
    (([list("+++"),list(".+."),list("+++")], [1,0]), -1),
    (([list("+++"),list("..."),list("+++")], [1,0]), 2),
    (([list(".+")], [0,0]), -1),
    (([list("..")], [0,0]), 1),
],

# ---------------- block 3
"find_circle_num": [
    (([[1,1,0],[1,1,0],[0,0,1]],), 2),
    (([[1,0,0],[0,1,0],[0,0,1]],), 3),
    (([[1]],), 1),
],
"count_components": [
    ((5, [[0,1],[1,2],[3,4]]), 2),
    ((5, [[0,1],[1,2],[2,3],[3,4]]), 1),
    ((4, []), 4),
],
"valid_path": [
    ((3, [[0,1],[1,2],[2,0]], 0, 2), True),
    ((6, [[0,1],[0,2],[3,5],[5,4],[4,3]], 0, 5), False),
    ((1, [], 0, 0), True),
],
"can_visit_all_rooms": [
    (([[1],[2],[3],[]],), True),
    (([[1,3],[3,0,1],[2],[0]],), False),
],
"clone_graph": [
    ((build_graph([[2,4],[1,3],[2,4],[1,3]]),), None),
    ((None,), None),
    ((build_graph([[]]),), None),
],
"is_bipartite": [
    (([[1,2,3],[0,2],[0,1,3],[0,2]],), False),
    (([[1,3],[0,2],[1,3],[0,2]],), True),
    (([[],[],[]],), True),
],
"possible_bipartition": [
    ((4, [[1,2],[1,3],[2,4]]), True),
    ((3, [[1,2],[1,3],[2,3]]), False),
    ((5, [[1,2],[2,3],[3,4],[4,5],[1,5]]), False),
],
"eventual_safe_nodes": [
    (([[1,2],[2,3],[5],[0],[5],[],[]],), [2,4,5,6]),
    (([[1,2,3,4],[1,2],[3,4],[0,4],[]],), [4]),
    (([[]],), [0]),
    (([[0]],), []),
],
"count_pairs": [
    ((3, [[0,1],[0,2],[1,2]]), 0),
    ((7, [[0,2],[0,5],[2,4],[1,6],[5,4]]), 14),
    ((2, []), 1),
],
"find_judge": [
    ((2, [[1,2]]), 2),
    ((3, [[1,3],[2,3]]), 3),
    ((3, [[1,3],[2,3],[3,1]]), -1),
    ((1, []), 1),
],
"valid_tree": [
    ((5, [[0,1],[0,2],[0,3],[1,4]]), True),
    ((5, [[0,1],[1,2],[2,3],[1,3],[1,4]]), False),
    ((4, [[0,1],[1,2],[2,0]]), False),
    ((1, []), True),
],

# ---------------- block 4
"solve_surrounded": [
    (([list("XXXX"),list("XOOX"),list("XXOX"),list("XOXX")],),
     [list("XXXX"),list("XXXX"),list("XXXX"),list("XOXX")]),
    (([list("X")],), [list("X")]),
    (([list("OOO"),list("OOO"),list("OOO")],), [list("OOO"),list("OOO"),list("OOO")]),
    (([list("OXO")],), [list("OXO")]),
    (([list("XOX"),list("XOX")],), [list("XOX"),list("XOX")]),
],
"pacific_atlantic": [
    (([[1,2,2,3,5],[3,2,3,4,4],[2,4,5,3,1],[6,7,1,4,5],[5,1,1,2,4]],),
     [[0,4],[1,3],[1,4],[2,2],[3,0],[3,1],[4,0]]),
    (([[1]],), [[0,0]]),
    (([[2,1],[1,2]],), [[0,0],[0,1],[1,0],[1,1]]),
    (([[1,2,3]],), [[0,0],[0,1],[0,2]]),
],
"num_enclaves": [
    (([[0,0,0,0],[1,0,1,0],[0,1,1,0],[0,0,0,0]],), 3),
    (([[0,1,1,0],[0,0,1,0],[0,0,1,0],[0,0,0,0]],), 0),
    (([[1]],), 0),
],

# ---------------- block 5
"can_finish": [
    ((2, [[1,0]]), True),
    ((2, [[1,0],[0,1]]), False),
    ((1, []), True),
    ((5, [[1,4],[2,4],[3,1],[3,2]]), True),
],
"find_order": [
    ((2, [[1,0]]), [0,1]),
    ((4, [[1,0],[2,0],[3,1],[3,2]]), [0,1,2,3]),
    ((1, []), [0]),
    ((2, [[1,0],[0,1]]), []),
],
"alien_order": [
    ((["wrt","wrf","er","ett","rftt"],), "wertf"),
    ((["z","x","z"],), ""),
    ((["abc","ab"],), ""),
    ((["z","x"],), "zx"),
    ((["ab","abc"],), "abc"),
    ((["ac","ab","zc","zb"],), "acbz"),
],
"find_all_recipes": [
    ((["bread"], [["yeast","flour"]], ["yeast","flour","corn"]), ["bread"]),
    ((["bread","sandwich"], [["yeast","flour"],["bread","meat"]],
      ["yeast","flour","meat"]), ["bread","sandwich"]),
    ((["bread","sandwich","burger"],
      [["yeast","flour"],["bread","meat"],["sandwich","meat","bread"]],
      ["yeast","flour","meat"]), ["bread","sandwich","burger"]),
    ((["a","b"], [["ghost"],["a"]], ["c"]), []),
],
"find_min_height_trees": [
    ((4, [[1,0],[1,2],[1,3]]), [1]),
    ((6, [[3,0],[3,1],[3,2],[3,4],[5,4]]), [3,4]),
    ((1, []), [0]),
    ((2, [[0,1]]), [0,1]),
],
"minimum_time": [
    ((3, [[1,3],[2,3]], [3,2,5]), 8),
    ((5, [[1,5],[2,5],[3,5],[3,4],[4,5]], [1,2,3,4,5]), 12),
    ((1, [], [7]), 7),
],
"check_if_prerequisite": [
    ((2, [[1,0]], [[0,1],[1,0]]), [False, True]),
    ((2, [], [[1,0],[0,1]]), [False, False]),
    ((3, [[1,2],[1,0],[2,0]], [[1,0],[1,2]]), [True, True]),
],
"get_ancestors": [
    ((8, [[0,3],[0,4],[1,3],[2,4],[2,7],[3,5],[3,6],[3,7],[4,6]]),
     [[],[],[],[0,1],[0,2],[0,1,3],[0,1,2,3,4],[0,1,2,3]]),
    ((5, [[0,1],[0,2],[0,3],[0,4],[1,2],[1,3],[1,4],[2,3],[2,4],[3,4]]),
     [[],[0],[0,1],[0,1,2],[0,1,2,3]]),
],
"remaining_methods": [
    ((4, 1, [[1,2],[0,1],[3,2]]), [0,1,2,3]),
    ((5, 0, [[1,2],[0,2],[0,1],[3,4]]), [3,4]),
    ((3, 2, [[1,2],[0,1],[2,0]]), []),
    ((1, 0, []), []),
],

# ---------------- block 6
"find_redundant_connection": [
    (([[1,2],[1,3],[2,3]],), [2,3]),
    (([[1,2],[2,3],[3,4],[1,4],[1,5]],), [1,4]),
],
"make_connected": [
    ((4, [[0,1],[0,2],[1,2]]), 1),
    ((6, [[0,1],[0,2],[0,3],[1,2],[1,3]]), 2),
    ((6, [[0,1],[0,2],[0,3],[1,2]]), -1),
    ((1, []), 0),
],
"remove_stones": [
    (([[0,0],[0,1],[1,0],[1,2],[2,1],[2,2]],), 5),
    (([[0,0],[0,2],[1,1],[2,0],[2,2]],), 3),
    (([[0,0]],), 0),
],
"equations_possible": [
    ((["a==b","b!=a"],), False),
    ((["b==a","a==b"],), True),
    ((["a==b","b==c","a==c"],), True),
    ((["a==b","b!=c","c==a"],), False),
    ((["a!=a"],), False),
],
"smallest_equivalent_string": [
    (("parker","morris","parser"), "makkek"),
    (("hello","world","hold"), "hdld"),
    (("leetcode","programs","sourcecode"), "aauaaaaada"),
],
"accounts_merge": [
    (([["John","johnsmith@mail.com","john_newyork@mail.com"],
       ["John","johnsmith@mail.com","john00@mail.com"],
       ["Mary","mary@mail.com"],
       ["John","johnnybravo@mail.com"]],),
     [["John","john00@mail.com","john_newyork@mail.com","johnsmith@mail.com"],
      ["John","johnnybravo@mail.com"], ["Mary","mary@mail.com"]]),
    (([["Alex","a@x.com"],["Alex","b@x.com"]],),
     [["Alex","a@x.com"],["Alex","b@x.com"]]),
],

# ---------------- block 7
"ladder_length": [
    (("hit","cog",["hot","dot","dog","lot","log","cog"]), 5),
    (("hit","cog",["hot","dot","dog","lot","log"]), 0),
    (("a","c",["a","b","c"]), 2),
    (("hot","dog",["hot","dog"]), 0),
],
"min_mutation": [
    (("AACCGGTT","AACCGGTA",["AACCGGTA"]), 1),
    (("AACCGGTT","AAACGGTA",["AACCGGTA","AACCGCTA","AAACGGTA"]), 2),
    (("AACCGGTT","AACCCCCC",[]), -1),
],
"open_lock": [
    ((["0201","0101","0102","1212","2002"], "0202"), 6),
    ((["8888"], "0009"), 1),
    ((["8887","8889","8878","8898","8788","8988","7888","9888"], "8888"), -1),
    ((["0000"], "8888"), -1),
    (([], "0000"), 0),
],
"snakes_and_ladders": [
    (([[-1,-1,-1,-1,-1,-1],[-1,-1,-1,-1,-1,-1],[-1,-1,-1,-1,-1,-1],
       [-1,35,-1,-1,13,-1],[-1,-1,-1,-1,-1,-1],[-1,15,-1,-1,-1,-1]],), 4),
    (([[-1,-1],[-1,3]],), 1),
],
"num_buses_to_destination": [
    (([[1,2,7],[3,6,7]], 1, 6), 2),
    (([[7,12],[4,5,15],[6],[15,19],[9,12,13]], 15, 12), -1),
    (([[1,2,7],[3,6,7]], 1, 1), 0),
],
"shortest_alternating_paths": [
    ((3, [[0,1],[1,2]], []), [0,1,-1]),
    ((3, [[0,1]], [[2,1]]), [0,1,-1]),
    ((5, [[0,1],[1,2],[2,3],[3,4]], [[1,2],[2,3],[3,1]]), [0,1,2,3,7]),
],
"shortest_path_elim": [
    (([[0,0,0],[1,1,0],[0,0,0],[0,1,1],[0,0,0]], 1), 6),
    (([[0,1,1],[1,1,1],[1,0,0]], 1), -1),
    (([[0]], 0), 0),
    (([[0,0],[1,0]], 0), 2),
],
"min_knight_moves": [
    ((2,1), 1), ((5,5), 4), ((0,0), 0), ((1,1), 2), ((-5,5), 4),
],
"find_ladders": [
    (("hit","cog",["hot","dot","dog","lot","log","cog"]),
     [["hit","hot","dot","dog","cog"],["hit","hot","lot","log","cog"]]),
    (("hit","cog",["hot","dot","dog","lot","log"]), []),
    (("a","c",["a","b","c"]), [["a","c"]]),
],

# ---------------- block 8
"calc_equation": [
    (([["a","b"],["b","c"]], [2.0,3.0],
      [["a","c"],["b","a"],["a","e"],["a","a"],["x","x"]]), [6.0,0.5,-1.0,1.0,-1.0]),
    (([["a","b"],["b","c"],["bc","cd"]], [1.5,2.5,5.0],
      [["a","c"],["c","b"],["bc","cd"],["cd","bc"]]), [3.75,0.4,5.0,0.2]),
    (([["a","b"]], [0.5], [["a","b"],["b","a"],["a","c"],["x","y"]]),
     [0.5,2.0,-1.0,-1.0]),
],
"find_cheapest_price": [
    ((4, [[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]], 0, 3, 1), 700),
    ((3, [[0,1,100],[1,2,100],[0,2,500]], 0, 2, 1), 200),
    ((3, [[0,1,100],[1,2,100],[0,2,500]], 0, 2, 0), 500),
    ((2, [], 0, 1, 5), -1),
],
"network_delay_time": [
    (([[2,1,1],[2,3,1],[3,4,1]], 4, 2), 2),
    (([[1,2,1]], 2, 1), 1),
    (([[1,2,1]], 2, 2), -1),
],
"minimum_effort_path": [
    (([[1,2,2],[3,8,2],[5,3,5]],), 2),
    (([[1,2,3],[3,8,4],[5,3,5]],), 1),
    (([[1,2,1,1,1],[1,2,1,2,1],[1,2,1,2,1],[1,2,1,2,1],[1,1,1,2,1]],), 0),
    (([[3]],), 0),
],
"swim_in_water": [
    (([[0,2],[1,3]],), 3),
    (([[0,1,2,3,4],[24,23,22,21,5],[12,13,14,15,16],
       [11,17,18,19,20],[10,9,8,7,6]],), 16),
],
"min_cost_connect_points": [
    (([[0,0],[2,2],[3,10],[5,2],[7,0]],), 20),
    (([[3,12],[-2,5],[-4,1]],), 18),
    (([[0,0]],), 0),
],
"critical_connections": [
    ((4, [[0,1],[1,2],[2,0],[1,3]]), [[1,3]]),
    ((2, [[0,1]]), [[0,1]]),
    ((3, [[0,1],[1,2],[2,0]]), []),
],
"find_itinerary": [
    (([["MUC","LHR"],["JFK","MUC"],["SFO","SJC"],["LHR","SFO"]],),
     ["JFK","MUC","LHR","SFO","SJC"]),
    (([["JFK","SFO"],["JFK","ATL"],["SFO","ATL"],["ATL","JFK"],["ATL","SFO"]],),
     ["JFK","ATL","JFK","SFO","ATL","SFO"]),
    (([["JFK","KUL"],["JFK","NRT"],["NRT","JFK"]],), ["JFK","NRT","JFK","KUL"]),
],
"longest_increasing_path": [
    (([[9,9,4],[6,6,8],[2,1,1]],), 4),
    (([[3,4,5],[3,2,6],[2,2,1]],), 4),
    (([[1]],), 1),
],

# ---------------- drill (block 10)
"min_reorder": [
    ((6, [[0,1],[1,3],[2,3],[4,0],[4,5]]), 3),
    ((5, [[1,0],[1,2],[3,2],[3,4]]), 2),
    ((3, [[1,0],[2,0]]), 0),
],
"count_servers": [
    (([[1,0],[0,1]],), 0),
    (([[1,0],[1,1]],), 3),
    (([[1,1,0,0],[0,0,1,0],[0,0,1,0],[0,0,0,1]],), 4),
],
"maximum_detonation": [
    (([[2,1,3],[6,1,4]],), 2),
    (([[1,1,5],[10,10,5]],), 1),
    (([[1,2,3],[2,3,1],[3,4,2],[4,5,3],[5,6,4]],), 5),
],
"highest_peak": [
    (([[0,1],[0,0]],), [[1,0],[2,1]]),
    (([[0,0,1],[1,0,0],[0,0,0]],), [[1,1,0],[0,1,1],[1,2,2]]),
],
"contains_cycle": [
    (([list("aaaa"),list("abba"),list("abba"),list("aaaa")],), True),
    (([list("ccca"),list("cdcc"),list("ccec"),list("fccc")],), True),
    (([list("abb"),list("bzb"),list("bba")],), False),
    (([list("AB"),list("BA")],), False),
    (([list("AA"),list("AA")],), True),
],
}

CMP = {
    "clone_graph": cmp_clone,
    "find_order": cmp_topo,
    "alien_order": cmp_alien,
    "find_all_recipes": cmp_sorted,
    "pacific_atlantic": cmp_sorted_pairs,
    "accounts_merge": cmp_sorted,
    "find_ladders": cmp_sorted,
    "critical_connections": cmp_sorted_pairs,
    "find_min_height_trees": cmp_sorted,
    "DSU": cmp_dsu_class,
}

HINTS = {
"flood_fill": "if old == color: return image  -- otherwise you loop forever.",
"num_islands": "count in the OUTER loop; sink each cell as you push; bounds->value->visited.",
"max_area_of_island": "num_islands plus `area += 1` on pop.",
"num_distinct_islands": "record (r-i, c-j) -- offsets RELATIVE to the anchor -- and key on a frozenset.",
"largest_island": "pass 1: paint each island with an id and record its size. pass 2: for each 0, "
                  "sum the sizes of the DISTINCT neighbouring ids. The set() is the problem.",
"count_battleships": "no traversal: count cells with no 'X' above and no 'X' to the left.",
"island_perimeter": "+4 per land cell, -2 for each neighbour above or to the left.",
"shortest_path_binary_matrix": "8 directions; the distance starts at 1; check both endpoints first.",
"oranges_rotting": "seed EVERY 2 at distance 0; carry t in the tuple; the last popped t is the answer.",
"update_matrix": "seed every 0, not every 1. dist == -1 doubles as visited.",
"walls_and_gates": "seed every gate (0); spread only into INF; -1 is a wall.",
"max_distance": "seed all land; the answer is the last level. Guard all-land and all-water -> -1.",
"shortest_bridge": "phase 1 DFS paints island A and fills the queue; phase 2 BFS from ALL of A.",
"nearest_exit": "test the exit condition when you GENERATE a neighbour; the entrance never counts.",
"find_circle_num": "the input is a MATRIX: scanning a row is O(n), so this is O(n^2). Outer loop.",
"count_components": "adj = {i: [] for i in range(n)} -- a defaultdict misses isolated nodes.",
"valid_path": "guard source == destination first.",
"can_visit_all_rooms": "one traversal from room 0; answer is len(seen) == len(rooms).",
"clone_graph": "old->new dict. REGISTER THE COPY BEFORE RECURSING, or a cycle never terminates.",
"is_bipartite": "one colour dict doubling as visited; loop over ALL nodes (it may be disconnected).",
"possible_bipartition": "785 with the graph built from dislikes; nodes are 1..n.",
"eventual_safe_nodes": "three colours. GREY means 'on the current path'. A plain visited set gives "
                       "a false positive on the diamond 0->1->3, 0->2->3.",
"count_pairs": "get each component's size; ans += size * (nodes counted so far).",
"find_judge": "score[a] -= 1, score[b] += 1; the judge has score n-1. No traversal.",
"valid_tree": "len(edges) != n-1 -> False immediately, then ONE traversal must reach all n.",
"solve_surrounded": "seed the border 'O's, mark everything they reach 'S', then sweep: 'S'->'O', "
                    "everything else->'X'.",
"pacific_atlantic": "start AT the oceans and walk UPHILL (>=, not >). Two traversals, then intersect.",
"num_enclaves": "same as 130: sink everything reachable from the border, then count what's left.",
"can_finish": "edge is b -> a ('take b before a'); indeg[a] += 1; answer is done == numCourses.",
"find_order": "same as 207 but collect the order. Check with n=2,[[1,0]] -> must be [0,1].",
"alien_order": "one fact per adjacent pair, from the FIRST differing char, then break. If no "
               "difference and the first word is longer -> return ''. Seed indeg from ALL letters.",
"find_all_recipes": "only recipe->recipe pairs are edges; an ingredient that is neither a supply "
                    "nor a recipe blocks that recipe forever.",
"find_min_height_trees": "peel degree-1 leaves layer by layer until <= 2 remain. Special-case n<=2.",
"minimum_time": "Kahn, but relax finish[v] = max(finish[v], finish[u] + time[v-1]).",
"check_if_prerequisite": "boolean Floyd-Warshall. k OUTERMOST.",
"get_ancestors": "DFS from every source; record that source as an ancestor of everything it reaches.",
"remaining_methods": "mark everything reachable from k, then sweep the edge list for an edge "
                     "entering the set from outside -> remove nothing.",
"find_redundant_connection": "DSU; the FIRST union that returns False is the answer. Size it n+1.",
"make_connected": "if len(connections) < n-1 -> -1. Otherwise components - 1.",
"remove_stones": "union each stone with the first stone seen in its row and in its column. "
                 "Answer is n - components.",
"equations_possible": "two passes: ALL the == first, then check the !=.",
"smallest_equivalent_string": "union by SMALLEST letter, not by rank -- the root is the answer.",
"accounts_merge": "union account indices through an email->first-owner map; group by find(i). "
                  "The node is the EMAIL, never the name.",
"ladder_length": "wildcard buckets: 'h*t' -> [hot, hat]. Build O(V*L^2), lookup O(1). Length starts at 1.",
"min_mutation": "word ladder with alphabet ACGT; distance starts at 0 and failure is -1.",
"open_lock": "put the deadends straight into seen. Check '0000' in deadends AND target == '0000'.",
"snakes_and_ladders": "the node is ONE integer 1..n*n. Convert with divmod, flip the row, flip "
                      "alternate columns. Follow at most ONE jump.",
"num_buses_to_destination": "the node is a ROUTE, not a stop. Build stop -> [routes]. Two seen sets.",
"shortest_alternating_paths": "the node is (vertex, colour of the arriving edge). Seed BOTH colours "
                              "at node 0.",
"shortest_path_elim": "the node is (r, c, obstacles_used). seen holds TRIPLES.",
"min_knight_moves": "fold to one quadrant with abs(), and bound the board at [-2, x+2] -- the "
                    "optimal path dips slightly negative.",
"find_ladders": "BFS level by level building a parent map, then walk it backwards. Mark the whole "
                "level visited AFTER the level, or you lose equally-short parents.",
"calc_equation": "DFS carrying a running PRODUCT. Store the reciprocal edge. Check 'not in adj' "
                 "BEFORE 'src == dst', or x/x returns 1.0 for an unknown x.",
"find_cheapest_price": "Bellman-Ford, k+1 rounds, reading from a COPY of the previous round.",
"network_delay_time": "Dijkstra; answer -1 unless len(dist) == n.",
"minimum_effort_path": "Dijkstra where the path cost is a MAX, not a sum.",
"swim_in_water": "same shape as 1631: nt = max(t, grid[nr][nc]).",
"min_cost_connect_points": "Prim on the complete graph -- never materialise the edges.",
"critical_connections": "Tarjan: low[v] > disc[u] is a bridge. Skip the parent EDGE, not the vertex.",
"find_itinerary": "Hierholzer: walk until stuck, then append on the way back UP. Reverse-sort so "
                  "pop() gives the smallest.",
"longest_increasing_path": "DFS + memo. Strictly increasing means no cycles, so no visited set.",
"min_reorder": "traverse UNDIRECTED, carrying cost 1 for edges that point away from 0.",
"count_servers": "no traversal -- row and column counts answer it in two passes.",
"maximum_detonation": "edges are DIRECTED (i reaches j if j is inside i's radius). Traverse from "
                      "every node, take the max.",
"highest_peak": "multi-source BFS seeded from every water cell.",
"contains_cycle": "undirected cycle detection: carry the cell you came FROM, or every edge looks "
                  "like a 2-cycle.",
}

BLOCKS = {
1: ("Grid flood fill", ["flood_fill","num_islands","max_area_of_island",
        "num_distinct_islands","largest_island","count_battleships","island_perimeter"]),
2: ("Grid BFS: shortest path and multi-source", ["shortest_path_binary_matrix",
        "oranges_rotting","update_matrix","walls_and_gates","max_distance",
        "shortest_bridge","nearest_exit"]),
3: ("DFS on general graphs", ["find_circle_num","count_components","valid_path",
        "can_visit_all_rooms","clone_graph","is_bipartite","possible_bipartition",
        "eventual_safe_nodes","count_pairs","find_judge","valid_tree"]),
4: ("Reverse the direction, seed from the border",
        ["solve_surrounded","pacific_atlantic","num_enclaves"]),
5: ("Topological sort", ["can_finish","find_order","alien_order","find_all_recipes",
        "find_min_height_trees","minimum_time","check_if_prerequisite","get_ancestors",
        "remaining_methods"]),
6: ("Union-find", ["find_redundant_connection","make_connected","remove_stones",
        "equations_possible","smallest_equivalent_string","accounts_merge"]),
7: ("Implicit graphs and state spaces", ["ladder_length","min_mutation","open_lock",
        "snakes_and_ladders","num_buses_to_destination","shortest_alternating_paths",
        "shortest_path_elim","min_knight_moves","find_ladders"]),
8: ("Weighted graphs", ["calc_equation","find_cheapest_price","network_delay_time",
        "minimum_effort_path","swim_in_water","min_cost_connect_points",
        "critical_connections","find_itinerary","longest_increasing_path"]),
10: ("Cold drill", ["min_reorder","count_servers","maximum_detonation",
        "highest_peak","contains_cycle"]),
}


# ─────────────────────────────────────────────── the runner

def _copy(x):
    if isinstance(x, list):
        return [_copy(e) for e in x]
    if isinstance(x, dict):
        return {k: _copy(v) for k, v in x.items()}
    return x


def run(names, ns, start, target_min, label, pass_at=None):
    total = done = 0
    for name in names:
        fn = ns.get(name)
        total += 1
        if fn is None:
            print(f"  ....  {name:28} missing"); continue
        cases = CASES[name]
        try:
            probe = tuple(_copy(a) for a in cases[0][0])
            if fn(*probe) is TODO:
                print(f"  ....  {name:28} not written")
                print(f"        hint: {HINTS.get(name,'')}")
                continue
        except Exception:
            pass
        cmp = CMP.get(name)
        bad = None
        for args, want in cases:
            a = tuple(_copy(x) for x in args)
            try:
                got = fn(*a)
            except Exception as e:
                bad = (args, f"{type(e).__name__}: {e}", want); break
            ok = cmp(got, want, a) if cmp else (got == want)
            if not ok:
                bad = (args, got, want); break
        if bad is None:
            done += 1
            print(f"  PASS  {name:28} all {len(cases)} cases")
        else:
            args, got, want = bad
            s = str(args)
            print(f"  FAIL  {name:28} {s[:46]}")
            print(f"        got  {str(got)[:90]}")
            print(f"        want {str(want)[:90]}")
            print(f"        hint: {HINTS.get(name,'')}")
    mins = (time.time() - start) / 60
    need = pass_at if pass_at is not None else total
    print(f"\n  {'='*64}")
    print(f"  {label}: {done}/{total}     elapsed {mins:.1f} min  (target {target_min})")
    print("  " + ("PASSED." if done >= need else f"Not yet — need {need}."))
    print(f"  {'='*64}\n")
    return done, total


def run_block(n, ns, start):
    title, names = BLOCKS[n]
    print(f"\n  ---- BLOCK {n}: {title} ----")
    targets = {1:45, 2:50, 3:40, 4:60, 5:50, 6:40, 7:55, 8:55, 10:40}
    return run(names, ns, start, targets.get(n, 45), f"BLOCK {n}")
