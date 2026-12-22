"""Generates curriculum/sources/dsa/dsa50-extension.json: ten new DSA days (36-45), written for DSA 50.
Format follows dsa40.json exactly; every problem number was chosen to avoid the 328 already in DSA 40."""
import json, re, sys

def slug(title):
    s = title.lower().replace("'", "").replace("`", "")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s

SLUG = {50: "powx-n", 307: "range-sum-query-mutable", 381: "insert-delete-getrandom-o1-duplicates-allowed",
        432: "all-oone-data-structure"}
LIMIT = {"Easy": 15, "Medium": 30, "Hard": 45}

def P(i, title, diff, role, topic):
    sl = SLUG.get(i) or slug(title)
    return {"id": i, "title": title, "url": f"https://leetcode.com/problems/{sl}/", "diff": diff,
            "role": role, "topic": topic, "limit": LIMIT[diff]}

CONCEPT_BLOCKS = [
    {"min": 40, "label": "Warm-up: review queue", "detail": "Re-solve what is due, from a blank editor. Say the invariant before you type."},
    {"min": 20, "label": "Discovery task", "detail": "Attempt the task under \"Before the lesson\". Write your answer down, right or wrong."},
    {"min": 50, "label": "Lesson with your coach", "detail": "Reveal the lesson card, then ask Claude for the lesson (Ask Claude button). One idea at a time."},
    {"min": 150, "label": "Core problems", "detail": "Run the full seven-step loop on each. Start the timer, stop at the limit, log every attempt."},
    {"min": 30, "label": "Variation drill", "detail": "Take two problems you solved. For each line under \"When the question changes\", say which approach you would switch to and why."},
    {"min": 35, "label": "Mixed problem", "detail": "One unlabeled problem from an earlier topic. Timed. No hints before the limit."},
    {"min": 25, "label": "Debrief", "detail": "Tag what broke, paste Claude's feedback into the attempts, write the day note."},
]

def day(n, topic, title, goal, lesson, problems, notes=""):
    return {"n": n, "kind": "concept", "phase": 5, "topic": topic, "title": title, "goal": goal,
            "blocks": CONCEPT_BLOCKS, "lesson": lesson, "notes": notes, "sims": [], "problems": problems, "origin": "new"}

D = []

# ---------------------------------------------------------------- Day 36
D.append(day(36, "bitmath", "Bits and number theory: what the representation gives you for free",
    "Use XOR, masks and modular arithmetic as tools with invariants, not tricks, and know the four number-theory routines interviews expect.",
    {"derive": "Every number in [3, 1, 3, 2, 1] appears twice except one. Without a hash map, find it in one pass and O(1) space. Then: what does x & (x - 1) do to 12 (binary 1100)? Write the bits before and after and say in one sentence what changed.",
     "idea": "**XOR is addition without carry**: a ^ a = 0, a ^ 0 = a, and order does not matter, so pairs cancel and the odd one survives. **x & (x - 1)** clears the lowest set bit; **x & -x** isolates it. When counts are not pairs (every number three times), count each bit position modulo 3 instead. **Number theory**: gcd(a, b) = gcd(b, a mod b) in O(log min); fast power squares the base and halves the exponent, O(log n); the sieve of Eratosthenes crosses out multiples starting at p*p, O(n log log n); work modulo 10^9 + 7 by reducing after every multiplication, never only at the end.",
     "invariant": "Fast power: after each step, answer * base^exp equals the original x^n. Bit counting mod 3: for every bit position, the count of numbers with that bit set, mod 3, is exactly the single number's bit.",
     "cues": ["\"Every element appears twice/three times except\", \"without extra space\".",
              "\"Power\", \"modulo 10^9 + 7\", \"count primes below n\", \"divisible\", \"gcd\".",
              "Values up to about 20 or a \"subset of a small set\": a bitmask can stand for the set."],
     "switch": ["Two odd ones out (Single Number III): XOR everything, split the numbers by any set bit of the result, XOR each group.",
                "Counts other than 2: count bits mod k.",
                "Range AND of [m, n]: the answer is the common binary prefix; shift both right until they meet.",
                "Exponent can be negative: invert the base first; in Python watch float precision only at the end."],
     "traps": ["Python ints do not overflow: problems that assume 32-bit (Reverse Bits, Sum of Two Integers) need an explicit mask 0xFFFFFFFF and a sign fix.",
               "Operator precedence: in C, Java and JavaScript x & 1 == 0 parses as x & (1 == 0); Python parses it as (x & 1) == 0. Write the parentheses anyway: interviewers read across languages.",
               "Sieve starting at 2*p instead of p*p is correct but slow; starting at p is wrong (it crosses out p).",
               "Reducing modulo only at the end lets intermediate values grow huge (slow in Python, wrong elsewhere)."],
     "ref": "knowledge-base-2026-09/26-bit-manipulation.md"},
    [P(268, "Missing Number", "Easy", "drill", "bitmath"), P(190, "Reverse Bits", "Easy", "drill", "bitmath"),
     P(137, "Single Number II", "Medium", "core", "bitmath"), P(260, "Single Number III", "Medium", "core", "bitmath"),
     P(201, "Bitwise AND of Numbers Range", "Medium", "core", "bitmath"), P(1922, "Count Good Numbers", "Medium", "core", "bitmath"),
     P(204, "Count Primes", "Medium", "core", "bitmath"),
     P(371, "Sum of Two Integers", "Medium", "more", "bitmath"), P(172, "Factorial Trailing Zeroes", "Medium", "more", "bitmath"),
     P(43, "Multiply Strings", "Medium", "more", "bitmath"), P(1071, "Greatest Common Divisor of Strings", "Easy", "more", "bitmath"),
     P(2275, "Largest Combination With Bitwise AND Greater Than Zero", "Medium", "stretch", "bitmath"),
     P(2958, "Length of Longest Subarray With at Most K Frequency", "Medium", "mixed", "window")],
    "New in DSA 50. Your knowledge base has the full treatment in 26-bit-manipulation and 27-math-number-theory (Library)."))

# ---------------------------------------------------------------- Day 37
D.append(day(37, "strings", "String algorithms: prefix function, rolling hash and Z",
    "Find patterns in text in linear time, and know when hashing substrings is the honest answer.",
    {"derive": "Pattern \"abab\" in text \"abababc\". The naive matcher fails at text index 4 after matching \"abab\" from index 0. How far can it safely shift the pattern, and which property of \"abab\" tells you? Write the longest proper prefix that is also a suffix for each prefix of \"abab\".",
     "idea": "The naive matcher recomputes comparisons it has already made. The **prefix function** pi[i] (length of the longest proper prefix of s[:i+1] that is also its suffix) tells you where to resume after a mismatch, so **KMP** never moves backwards in the text: O(n + m). Build pi for pattern + \"#\" + text and every position where pi equals len(pattern) is a match. The **Z-array** z[i] = length of the longest substring starting at i that matches a prefix; same power, sometimes easier to reason about. **Rolling hash** turns \"compare two substrings\" into comparing two numbers in O(1) after O(n) preprocessing; combine it with binary search on the length when the question is \"the longest substring that ...\". Hashes can collide: use a large modulus (or two) and verify on match when correctness matters.",
     "invariant": "While computing pi, j is always the length of the current border: the longest proper prefix of s[:i] that is also its suffix. On mismatch, the next candidate border is pi[j - 1], never anything in between.",
     "cues": ["\"Find the pattern\", \"repeated substring\", \"longest prefix that is also a suffix\", \"shortest palindrome by adding in front\".",
              "\"Longest duplicate substring\", \"distinct substrings\": rolling hash plus binary search on length.",
              "Comparing many substrings for equality."],
     "switch": ["One pattern, one text: KMP or Z. Many patterns: a trie (Aho-Corasick is beyond interviews).",
                "Palindromes: expand around centres (O(n^2)) is usually enough; Manacher is rarely asked.",
                "Anagram windows: counts and a sliding window, not string algorithms."],
     "traps": ["Python's s.find and slicing are fine in production but the interviewer asked for the algorithm; say both.",
               "Building pi with i starting at 0 instead of 1.",
               "Rolling hash with a small modulus: collisions give wrong answers on adversarial tests.",
               "Slicing s[i:i+k] inside a loop costs O(k) each time; hashing exists to avoid that."],
     "ref": "knowledge-base-2026-09/29-advanced-strings.md"},
    [P(28, "Find the Index of the First Occurrence in a String", "Easy", "drill", "strings"), P(796, "Rotate String", "Easy", "drill", "strings"),
     P(459, "Repeated Substring Pattern", "Easy", "core", "strings"), P(187, "Repeated DNA Sequences", "Medium", "core", "strings"),
     P(686, "Repeated String Match", "Medium", "core", "strings"), P(1392, "Longest Happy Prefix", "Hard", "core", "strings"),
     P(214, "Shortest Palindrome", "Hard", "core", "strings"),
     P(1910, "Remove All Occurrences of a Substring", "Medium", "more", "strings"),
     P(1044, "Longest Duplicate Substring", "Hard", "stretch", "strings"), P(2223, "Sum of Scores of Built Strings", "Hard", "stretch", "strings"),
     P(2799, "Count Complete Subarrays in an Array", "Medium", "mixed", "window")],
    "New in DSA 50. Library: 29-advanced-strings and 03-strings from your knowledge base."))

# ---------------------------------------------------------------- Day 38
D.append(day(38, "sweep", "Sweep line and scheduling: events in order, state in a heap",
    "Turn interval problems into a sorted stream of events, and scheduling problems into \"process in time order, choose the best available with a heap\".",
    {"derive": "Bookings [10, 20), [15, 25), [20, 30). Without drawing, what is the maximum number of overlapping bookings? Do it by listing events (time, +1 or -1), sorting them, and keeping a running sum. What must happen when an end and a start share time 20?",
     "idea": "A **sweep line** replaces \"compare every pair of intervals\" (O(n^2)) with \"visit every endpoint once in sorted order\" (O(n log n)). Each event changes a small state: a counter (overlaps), a multiset of heights (skyline), or a heap of active items. **Scheduling** problems add a choice at each time: put the items that have become available into a heap keyed by what you want next (shortest job, earliest free server, largest profit) and pop. The heap holds exactly the candidates that are legal now. **Greedy with a heap and regret** (Course Schedule III): take every course in deadline order; when the total exceeds the deadline, drop the longest course taken so far. Exchange argument: dropping the longest frees the most time and never reduces the count.",
     "invariant": "After processing all events with time <= t, the state describes exactly the intervals active at t. In the regret greedy, the heap always holds the largest set of courses that fits within the current deadline, with the smallest total duration among sets of that size.",
     "cues": ["\"Maximum overlap\", \"minimum rooms\", \"booking\", \"double booking\", \"merge or insert intervals online\".",
              "\"Process tasks in order\", \"servers\", \"CPU\", \"earliest available\".",
              "\"Maximise count subject to deadlines\", \"pick projects with capital\"."],
     "switch": ["Only need counts at query points: a difference array over sorted coordinates, then prefix sums.",
                "Intervals arrive online with removals: a sorted container (or a balanced tree); a heap cannot delete arbitrary items cheaply.",
                "Queries ask \"smallest interval containing x\": sort queries too and sweep both (offline)."],
     "traps": ["Tie order at the same time: decide whether an end at t frees space for a start at t (half-open intervals: ends first).",
               "Lazy deletion from a heap: pop stale entries before reading the top.",
               "Meeting Rooms III: when no room is free, the delayed meeting keeps its duration, not its end time.",
               "Skyline: emitting a key point when the height does not change."],
     "ref": "knowledge-base-2026-09/28-advanced-data-structures.md"},
    [P(729, "My Calendar I", "Medium", "drill", "sweep"), P(1834, "Single-Threaded CPU", "Medium", "drill", "sweep"),
     P(731, "My Calendar II", "Medium", "core", "sweep"), P(2402, "Meeting Rooms III", "Hard", "core", "sweep"),
     P(630, "Course Schedule III", "Hard", "core", "sweep"), P(502, "IPO", "Hard", "core", "sweep"),
     P(218, "The Skyline Problem", "Hard", "core", "sweep"),
     P(1851, "Minimum Interval to Include Each Query", "Hard", "more", "sweep"), P(352, "Data Stream as Disjoint Intervals", "Hard", "more", "sweep"),
     P(732, "My Calendar III", "Hard", "stretch", "sweep"),
     P(1052, "Grumpy Bookstore Owner", "Medium", "mixed", "window")],
    "New in DSA 50. Five hards in the core set: give each the full 45 minutes and log honestly; partial progress with a correct brute force is a result."))

# ---------------------------------------------------------------- Day 39
D.append(day(39, "advgraph", "Shortest paths beyond Dijkstra: counting, 0-1 BFS, all pairs",
    "Choose the shortest-path algorithm from the edge weights and the question asked, and extend Dijkstra to count paths and find second-best paths.",
    {"derive": "A grid where moving in the arrow's direction costs 0 and any other move costs 1. Plain BFS treats every move as cost 1: give a 2x2 example where it returns the wrong answer. Then: what single change to BFS's queue handling fixes it?",
     "idea": "Pick by weights: **all equal** → BFS. **0 or 1** → 0-1 BFS with a deque (push 0-edges to the front, 1-edges to the back), O(V + E). **Non-negative** → Dijkstra, O(E log V). **Negative edges or \"at most k edges\"** → Bellman-Ford rounds (k + 1 rounds, copy the array each round). **All pairs with small V (<= ~400)** → Floyd-Warshall, O(V^3), three lines. Dijkstra extends: **count shortest paths** by adding counts when you find an equal distance and resetting when you find a shorter one; **second shortest** by keeping two distances per node and allowing each node to be settled twice.",
     "invariant": "Dijkstra: when a node is popped with distance d and d equals its best known distance, no shorter path to it exists, because every other path must leave the settled set through an edge of non-negative weight. Floyd-Warshall: after processing intermediate k, dist[i][j] is the shortest path using only intermediates 0..k.",
     "cues": ["\"Minimum cost\", \"number of ways to arrive\", \"modulo\", \"second minimum time\".",
              "Costs of 0 and 1 (\"change direction\", \"remove obstacle\").",
              "Small number of cities and \"for every pair\", \"threshold distance\", \"is a prerequisite of\"."],
     "switch": ["Edge limit k: Bellman-Ford with k + 1 rounds, not Dijkstra (Dijkstra's greedy choice ignores edge counts).",
                "Need paths from many sources to one target: run Dijkstra once from the target on the reversed graph.",
                "Distances bounded and small: a bucket queue (Dial) instead of a heap."],
     "traps": ["Not skipping stale heap entries (if d > dist[u]: continue): correct but can blow up time.",
               "Counting paths modulo 10^9 + 7 but comparing distances after taking the modulo.",
               "Floyd-Warshall with k as the inner loop: wrong order, wrong answers.",
               "Second Minimum Time: traffic-light waiting depends on the arrival time, so you must carry time, not edge count, through the search."],
     "ref": "knowledge-base-2026-09/30-advanced-graphs.md"},
    [P(1334, "Find the City With the Smallest Number of Neighbors at a Threshold Distance", "Medium", "drill", "advgraph"),
     P(1976, "Number of Ways to Arrive at Destination", "Medium", "core", "advgraph"),
     P(1368, "Minimum Cost to Make at Least One Valid Path in a Grid", "Hard", "core", "advgraph"),
     P(1462, "Course Schedule IV", "Medium", "core", "advgraph"),
     P(2045, "Second Minimum Time to Reach Destination", "Hard", "core", "advgraph"),
     P(1786, "Number of Restricted Paths From First to Last Node", "Medium", "more", "advgraph"),
     P(882, "Reachable Nodes In Subdivided Graph", "Hard", "more", "advgraph"),
     P(2203, "Minimum Weighted Subgraph With the Required Paths", "Hard", "stretch", "advgraph"),
     P(2096, "Step-By-Step Directions From a Binary Tree Node to Another", "Medium", "mixed", "tree")],
    "New in DSA 50. Day 25 introduced Dijkstra; today assumes it. If Day 25 is still marked hinted, re-solve 743 first."))

# ---------------------------------------------------------------- Day 40
D.append(day(40, "advgraph", "Graph structure: spanning trees, bridges and ordering with values",
    "Build minimum spanning trees, find the edges a network cannot lose, and run DP over a topological order.",
    {"derive": "Four cities with roads (cost): A-B 1, B-C 2, A-C 3, C-D 4. Which roads would you build to connect everything at minimum total cost? Now say the rule you used as a sentence about the cheapest edge that does not form a cycle, and why it is safe.",
     "idea": "**Kruskal**: sort edges by weight, add an edge if union-find says its ends are in different components. Safe by the **cut property**: the cheapest edge crossing any cut belongs to some MST. **Critical and pseudo-critical edges**: an edge is critical if removing it raises the MST weight (or disconnects); pseudo-critical if forcing it in keeps the weight optimal. **Bridges** (Tarjan): in a DFS, edge (u, v) is a bridge when low[v] > disc[u], where low[v] is the earliest discovery time reachable from v's subtree using one back edge. **DP on a DAG**: compute a topological order (Kahn's algorithm), then relax values along it; longest paths and \"max colour count on any path\" are one pass. A cycle shows up as nodes never reaching in-degree zero.",
     "invariant": "Kruskal: the chosen edges are always a subset of some minimum spanning tree. Kahn: every node is processed only after all its predecessors, so its DP value is final when it leaves the queue.",
     "cues": ["\"Connect all\", \"minimum cost to connect\", \"remove the maximum number of edges and stay connected\".",
              "\"Critical connections\", \"single point of failure\".",
              "\"Minimum time to finish all courses with durations\", \"largest value along any path\", \"detect a cycle and otherwise compute\"."],
     "switch": ["Dense graph given as points: Prim with a heap, or O(V^2) Prim without one.",
                "Need ordering inside groups too (Sort Items by Groups): two levels of topological sort.",
                "Undirected cycle detection only: union-find is simpler than DFS colouring."],
     "traps": ["Union-find without path compression or union by rank on large inputs.",
               "Bridges: treating the edge back to the parent as a back edge (skip the parent edge, not the parent node, if multi-edges exist).",
               "Kahn's algorithm: forgetting nodes with no edges at all.",
               "Building a Matrix With Conditions: rows and columns are two independent orders; a cycle in either means no answer."],
     "ref": "knowledge-base-2026-09/30-advanced-graphs.md"},
    [P(1061, "Lexicographically Smallest Equivalent String", "Medium", "drill", "advgraph"),
     P(1489, "Find Critical and Pseudo-Critical Edges in Minimum Spanning Tree", "Hard", "core", "advgraph"),
     P(1192, "Critical Connections in a Network", "Hard", "core", "advgraph"),
     P(2050, "Parallel Courses III", "Hard", "core", "advgraph"),
     P(1857, "Largest Color Value in a Directed Graph", "Hard", "core", "advgraph"),
     P(2392, "Build a Matrix With Conditions", "Hard", "core", "advgraph"),
     P(1203, "Sort Items by Groups Respecting Dependencies", "Hard", "more", "advgraph"),
     P(1579, "Remove Max Number of Edges to Keep Graph Fully Traversable", "Hard", "stretch", "advgraph"),
     P(2033, "Minimum Operations to Make a Uni-Value Grid", "Medium", "mixed", "greedy")],
    "New in DSA 50. Heavy day: if the five hards do not fit, keep 1192 and 2050 and move the rest to your review queue yourself."))

# ---------------------------------------------------------------- Day 41
D.append(day(41, "rangeq", "Range queries: Fenwick trees and segment trees",
    "Answer range queries under updates in O(log n), and recognise \"count smaller elements so far\" as a Fenwick tree over values.",
    {"derive": "nums = [5, 2, 6, 1]. For each element, count the smaller elements to its right, by hand. The brute force is O(n^2). Walk the array from the right while keeping a table count[value]: what question do you ask the table at each step, and why is a plain prefix-sum array too slow when the table changes?",
     "idea": "Prefix sums answer range sums in O(1) but an update costs O(n). A **Fenwick tree** (binary indexed tree) stores partial sums so both update and prefix query are O(log n): i += i & -i to update, i -= i & -i to query. Use it over **positions** (range sums with updates) or over **values** after coordinate compression (\"how many seen so far are smaller than x\", inversion counts). A **segment tree** generalises to any associative operation (min, max, gcd, sum) and to range updates with lazy propagation; it is the tool when the query is not a prefix (range max) or the update is a range assignment. Merge sort can answer offline counting questions too (Reverse Pairs, Count of Range Sum): count during the merge, while both halves are sorted.",
     "invariant": "Fenwick: tree[i] holds the sum of the range (i - lowbit(i), i]; a prefix query adds disjoint such ranges that exactly cover [1, i]. Segment tree: each node's value is the operation applied to its children's ranges, and a lazy tag means \"this pending update applies to the whole subtree\".",
     "cues": ["\"Update and query ranges many times\", \"mutable\".",
              "\"Count smaller after self\", \"reverse pairs\", \"inversions\", \"number of elements less than x inserted so far\".",
              "\"Max over a range with updates\", \"falling squares\", \"booking with capacity per row\"."],
     "switch": ["No updates: prefix sums (sum) or a sparse table (min/max), O(1) queries.",
                "Values are huge: coordinate-compress to ranks first.",
                "Only need intervals added/removed and coverage queries: a sorted list of disjoint intervals (Range Module) can be simpler than a segment tree."],
     "traps": ["Fenwick trees are 1-indexed: index 0 loops forever.",
               "Compressing coordinates but forgetting the query values (Count of Range Sum needs prefix - upper and prefix - lower too).",
               "Segment tree arrays sized 2n for the iterative version, 4n for recursive.",
               "Lazy propagation: pushing the tag down before reading children, every time."],
     "ref": "knowledge-base-2026-09/28-advanced-data-structures.md"},
    [P(307, "Range Sum Query - Mutable", "Medium", "drill", "rangeq"),
     P(315, "Count of Smaller Numbers After Self", "Hard", "core", "rangeq"), P(493, "Reverse Pairs", "Hard", "core", "rangeq"),
     P(699, "Falling Squares", "Hard", "core", "rangeq"), P(2407, "Longest Increasing Subsequence II", "Hard", "core", "rangeq"),
     P(327, "Count of Range Sum", "Hard", "more", "rangeq"), P(1649, "Create Sorted Array through Instructions", "Hard", "more", "rangeq"),
     P(715, "Range Module", "Hard", "more", "rangeq"),
     P(2286, "Booking Concert Tickets in Groups", "Hard", "stretch", "rangeq"),
     P(2563, "Count the Number of Fair Pairs", "Medium", "mixed", "twoptr")],
    "New in DSA 50. Range structures are asked less often than the core topics; the value today is the Fenwick-over-values idea, which turns several hards into mediums."))

# ---------------------------------------------------------------- Day 42
D.append(day(42, "advdp", "Dynamic programming V: intervals and bitmasks",
    "Recognise problems whose state is a range [i, j] or a subset, and derive the transition from the last decision.",
    {"derive": "Balloons [3, 1, 5]: bursting balloon i earns left * nums[i] * right with its current neighbours. Try \"which balloon do I burst first?\" as the recursion and say why the subproblems stop being independent. Then try \"which balloon do I burst last in the range (l, r)?\" and write what its neighbours are.",
     "idea": "**Interval DP**: dp[i][j] = best answer for the range i..j, built from smaller ranges, iterating by length. The key move is choosing the **last** (or first) action in the range so the two sides become independent: Burst Balloons picks the last balloon, polygon triangulation picks the triangle on edge (i, j), Minimum Cost to Cut a Stick picks the first cut. O(n^3) is normal. **Bitmask DP**: when n <= ~20 and the state is \"which items are used\", dp[mask] (plus maybe the last item) replaces the set; transitions add one item. 2^n * n states with an O(n) transition is the budget: about 20 million at n = 20.",
     "invariant": "Interval DP: when computing dp[i][j], every strictly shorter range is final, so iterating by length (or i downward, j upward) is a valid order. Bitmask DP: masks are processed in increasing numeric order, and adding an item only increases the mask, so every predecessor is final.",
     "cues": ["\"Burst\", \"merge stones\", \"cut a stick\", \"triangulate\", \"palindromic subsequence\", \"strange printer\": operations that split a range.",
              "n <= 15 to 20 and \"assign each\", \"visit all\", \"partition into k groups\", \"smallest team covering all skills\"."],
     "switch": ["Operations only at the ends of the array: a smaller dp on (left taken, right taken) or a sliding window.",
                "Visiting all nodes of a small graph with shortest paths: BFS over (node, mask), not DP over masks alone.",
                "n around 40: meet in the middle; around 100+: the state is not a subset."],
     "traps": ["Iterating i upward in interval DP reads ranges that are not computed yet.",
               "Burst Balloons without padding the array with 1 at both ends.",
               "Bitmask loops written as for mask in range(1 << n) with a nested subset loop: O(3^n), check it fits.",
               "Partition to K Equal Sum Subsets without first checking total % k and sorting descending for pruning."],
     "ref": "knowledge-base-2026-09/24-dp-advanced.md"},
    [P(516, "Longest Palindromic Subsequence", "Medium", "drill", "advdp"), P(526, "Beautiful Arrangement", "Medium", "drill", "advdp"),
     P(1039, "Minimum Score Triangulation of Polygon", "Medium", "core", "advdp"), P(312, "Burst Balloons", "Hard", "core", "advdp"),
     P(1547, "Minimum Cost to Cut a Stick", "Hard", "core", "advdp"), P(698, "Partition to K Equal Sum Subsets", "Medium", "core", "advdp"),
     P(847, "Shortest Path Visiting All Nodes", "Hard", "core", "advdp"),
     P(375, "Guess Number Higher or Lower II", "Medium", "more", "advdp"), P(664, "Strange Printer", "Hard", "more", "advdp"),
     P(1986, "Minimum Number of Work Sessions to Finish the Tasks", "Medium", "more", "advdp"),
     P(1125, "Smallest Sufficient Team", "Hard", "more", "advdp"),
     P(943, "Find the Shortest Superstring", "Hard", "stretch", "advdp"),
     P(2401, "Longest Nice Subarray", "Medium", "mixed", "window")],
    "New in DSA 50. Derive every recurrence from the brute-force recursion first, as on Day 29; the memoised version is the answer, the table is optional."))

# ---------------------------------------------------------------- Day 43
D.append(day(43, "advdp", "Dynamic programming VI: trees, LIS in n log n, and digits",
    "Run DP over a tree with one DFS (and rerooting), compute LIS-style answers in O(n log n), and count numbers by their digits.",
    {"derive": "A binary tree 3 → (2 → right 3), (3 → right 1). You cannot rob two directly linked houses. For each node, which two numbers do you need from each child to decide the node's best? Write them as a pair (rob this node, skip this node).",
     "idea": "**Tree DP**: return a small tuple from each subtree (with node / without node, or the best path ending here) and combine at the parent in O(1); one post-order DFS. **Rerooting** (Sum of Distances in Tree): compute the answer for the root, then move the root to a child in O(1): ans[child] = ans[parent] - size[child] + (n - size[child]). **LIS in O(n log n)**: tails[k] = the smallest possible tail of an increasing subsequence of length k + 1; for each x, binary-search the first tail >= x and replace it. Russian Doll Envelopes is LIS after sorting width ascending and height descending. **Digit DP**: count numbers <= N with a property by walking N's digits with state (position, tight, any extra state); tight means \"so far equal to N's prefix\".",
     "invariant": "tails is strictly increasing, and tails[k] is the minimum tail among all increasing subsequences of length k + 1 seen so far. Digit DP: the count for (position, tight = False, state) does not depend on N's remaining digits, so it can be memoised.",
     "cues": ["\"Houses on a tree\", \"cameras\", \"longest path with a condition\" on a tree.",
              "\"Sum of distances from every node\": rerooting.",
              "\"Nest\", \"chain\", \"longest increasing\" with n up to 10^5.",
              "\"How many numbers from 1 to N have/avoid digit property\"."],
     "switch": ["n <= 2000: O(n^2) LIS is fine and easier to extend (counting LIS needs it).",
                "Path through a node (diameter-like): return the best single branch, update a global with the best two branches.",
                "Counting numbers in [L, R]: f(R) - f(L - 1)."],
     "traps": ["Russian dolls: sorting heights ascending for equal widths lets equal widths nest.",
               "tails does not hold an actual subsequence; reconstructing needs parent pointers.",
               "Binary Tree Cameras: the three states (covered without camera, has camera, not covered) are all needed; two states fail on a chain of three.",
               "Digit DP: leading zeros count as digits unless you track \"started\"."],
     "ref": "knowledge-base-2026-09/24-dp-advanced.md"},
    [P(337, "House Robber III", "Medium", "drill", "advdp"), P(1048, "Longest String Chain", "Medium", "drill", "advdp"),
     P(968, "Binary Tree Cameras", "Hard", "core", "advdp"), P(834, "Sum of Distances in Tree", "Hard", "core", "advdp"),
     P(354, "Russian Doll Envelopes", "Hard", "core", "advdp"), P(673, "Number of Longest Increasing Subsequence", "Medium", "core", "advdp"),
     P(2246, "Longest Path With Different Adjacent Characters", "Hard", "core", "advdp"),
     P(233, "Number of Digit One", "Hard", "more", "advdp"), P(902, "Numbers At Most N Given Digit Set", "Hard", "more", "advdp"),
     P(1012, "Numbers With Repeated Digits", "Hard", "stretch", "advdp"),
     P(1609, "Even Odd Tree", "Medium", "mixed", "tree")],
    "New in DSA 50."))

# ---------------------------------------------------------------- Day 44
D.append(day(44, "design", "Design problems II: composing structures for O(1) and O(log n) operations",
    "Design classes whose every operation meets a stated bound by combining a hash map with the right ordered structure, and justify each bound.",
    {"derive": "LFU cache with capacity 2: put(1), put(2), get(1), put(3). Which key is evicted, and what extra information did you need beyond what an LRU cache keeps? Sketch the data you would store so that finding the key to evict is O(1).",
     "idea": "Design questions are about **invariants across two or more structures**. Write the operations and their required costs first, then pick one structure per need: a hash map for lookup by key, a doubly linked list (or OrderedDict) for recency, a frequency → ordered-set map plus a min-frequency pointer for LFU, a heap with lazy deletion or a sorted container for \"current max/min with updates\", an array plus index map for O(1) random choice. **Snapshots** store per-index history as (snap_id, value) lists and binary-search them. For each operation, say aloud which structures it touches and why each stays consistent.",
     "invariant": "After every public method returns, all structures describe the same set of keys and values (for LFU: every key is in exactly one frequency bucket, buckets keep recency order, and min_freq is the smallest non-empty bucket).",
     "cues": ["\"Design a class\", \"implement\", every method with a required complexity.",
              "\"Most/least frequently\", \"latest price that can be corrected\", \"snapshot\", \"iterator\", \"random element\"."],
     "switch": ["Max/min that never needs deletion: a heap. With deletion or updates: lazy-deletion heap or a sorted container.",
                "Iterators over trees: an explicit stack of the left spine, amortised O(1) next().",
                "Duplicates in RandomizedCollection: map value → set of indices, not a single index."],
     "traps": ["Updating one structure and forgetting the other on overwrite (put on an existing key).",
               "LFU: forgetting to reset min_freq to 1 on inserting a new key.",
               "Lazy deletion: the top of the heap may be stale; check it against the source of truth before returning.",
               "Removing from the middle of a Python list is O(n): swap with the last element and pop."],
     "ref": "knowledge-base-2026-09/28-advanced-data-structures.md"},
    [P(706, "Design HashMap", "Easy", "drill", "design"), P(641, "Design Circular Deque", "Medium", "drill", "design"),
     P(1146, "Snapshot Array", "Medium", "core", "design"), P(2034, "Stock Price Fluctuation", "Medium", "core", "design"),
     P(2353, "Design a Food Rating System", "Medium", "core", "design"), P(460, "LFU Cache", "Hard", "core", "design"),
     P(432, "All O`one Data Structure", "Hard", "core", "design"),
     P(284, "Peeking Iterator", "Medium", "more", "design"), P(341, "Flatten Nested List Iterator", "Medium", "more", "design"),
     P(173, "Binary Search Tree Iterator", "Medium", "more", "design"),
     P(381, "Insert Delete GetRandom O(1) - Duplicates allowed", "Hard", "more", "design"),
     P(1206, "Design Skiplist", "Hard", "stretch", "design"),
     P(2780, "Minimum Index of a Valid Split", "Medium", "mixed", "hash")],
    "New in DSA 50. These also feed the LLD track: the same habit (state invariants, then structures) is what machine-coding rounds grade."))

# ---------------------------------------------------------------- Day 45 (checkpoint)
D.append({"n": 45, "kind": "checkpoint", "phase": 5, "topic": None, "origin": "new",
    "title": "Checkpoint 6: the advanced topics, and simulation",
    "goal": "Measure Days 36 to 44 on unseen problems under exam conditions, then decide which advanced topics deserve repair time in the final week.",
    "blocks": [
        {"min": 30, "label": "Warm-up: review queue", "detail": "Clear what is due before you start the clock."},
        {"min": 165, "label": "Cold set, exam conditions", "detail": "Five problems at their limits. No hints, no notes, no searching. Classify each one before you code: which day's tool is it?"},
        {"min": 70, "label": "Online-assessment simulation 6", "detail": "Start the 70-minute clock. Two problems. No help until the clock stops."},
        {"min": 60, "label": "Post-mortem", "detail": "Tag the first failed step for every miss. Ask Claude to review both sets."},
        {"min": 15, "label": "Read your gate", "detail": "Open Progress. Pick at most two advanced topics to repair on Days 46 and 49; the core topics come first."}],
    "lesson": None,
    "notes": "New in DSA 50. Advanced topics are asked less often than the core ones: a miss here is information, not a reason to skip the final week's core review.",
    "sims": [{"kind": "oa", "label": "Online-assessment simulation 6", "minutes": 70}],
    "problems": [P(1371, "Find the Longest Substring Containing Vowels in Even Counts", "Medium", "cold", "bitmath"),
                 P(1882, "Process Tasks Using Servers", "Medium", "cold", "sweep"),
                 P(2092, "Find All People With Secret", "Hard", "cold", "advgraph"),
                 P(1043, "Partition Array for Maximum Sum", "Medium", "cold", "advdp"),
                 P(1310, "XOR Queries of a Subarray", "Medium", "cold", "bitmath"),
                 P(1915, "Number of Wonderful Substrings", "Medium", "oa", "bitmath"),
                 P(2276, "Count Integers in Intervals", "Hard", "oa", "rangeq")]})

EXT = {
    "version": "2026-12-22",
    "note": "DSA 50 extension: ten new days inserted after Day 35. The original Days 36-40 follow as Days 46-50, unchanged.",
    "insertAfter": 35,
    "phase": {"id": 5, "order": 3.5, "name": "Advanced patterns", "why": "Bits, strings, sweep lines, advanced graphs, range queries, advanced DP and design structures: what separates a strong pass on hard rounds from a borderline one."},
    "topics": [{"id": "bitmath", "name": "Bits and number theory"}, {"id": "strings", "name": "String algorithms"},
               {"id": "sweep", "name": "Sweep line and scheduling"}, {"id": "advgraph", "name": "Advanced graphs"},
               {"id": "rangeq", "name": "Range queries"}, {"id": "advdp", "name": "Advanced dynamic programming"}],
    "topicFiles": {"bitmath": ["kb-26-bit-manipulation", "kb-27-math-number-theory"], "strings": ["kb-29-advanced-strings", "kb-03-strings"],
                   "sweep": ["11-heaps-intervals-complete", "kb-28-advanced-data-structures"], "advgraph": ["kb-30-advanced-graphs", "06-graphs-complete"],
                   "rangeq": ["kb-28-advanced-data-structures"], "advdp": ["kb-24-dp-advanced", "14-greedy-dp-complete"]},
    "notesOnOriginalDays": {
        "1": "DSA 50: the final measurement is now Day 50, not Day 40. Everything else on this page is the original plan.",
        "35": "DSA 50: Days 36 to 45 are the new advanced block; the original final week (repair, simulations, mocks, final assessment) is now Days 46 to 50. Your gate today sets your mode for Days 46 to 50."},
    "days": D,
}

if __name__ == "__main__":
    existing = set(json.loads(sys.stdin.read()))
    ids = [p["id"] for d in D for p in d["problems"]]
    dup = [i for i in ids if i in existing]
    rep = sorted({i for i in ids if ids.count(i) > 1})
    assert not dup, f"already in DSA 40: {dup}"
    assert not rep, f"repeated in extension: {rep}"
    for d in D:
        assert sum(b["min"] for b in d["blocks"]) in (340, 350), (d["n"], sum(b["min"] for b in d["blocks"]))
    print(json.dumps(EXT, ensure_ascii=False, indent=1))
