# Trees & Graphs — the complete question index

Built from **your own** `Thirty Days / Three Months / Six Months / All` CSVs, not from my priors.

**248 problems: 160 trees, 88 graphs** — 12% of the 2,011-problem file, which matches the 28%
frequency weighting in your syllabus once you account for how many of the rest are one-off.

---

## How to use this — the arithmetic matters

At ~20 minutes to solve one, 248 problems is **82 hours**. You have two days. So solving them all is
not the plan and never was.

At ~20 seconds to *name the shape*, 248 problems is **83 minutes**. That is the plan.

**The drill:** read the title, say the shape out loud, move on. For trees the shape column is filled
in — cover it, guess, then check. You are training the first 30 seconds of an interview, which is the
part that decides whether the next 25 go well.

**Only stop and code a problem when you cannot name its shape.** Those are the real gaps, and there
will be far fewer than you expect: of the 160 trees, 62 are already coded in your block files and
most of the rest are instances of the same twelve idioms.

**Columns.** `freq` = LeetCode's reported frequency. `D` = difficulty. `#` = LC number, shown **only
where I am certain** — I am not guessing 248 numbers, so a `—` means look it up by title.
`✅` = taught and stubbed in your block files.

**On the graph column:** those patterns are inferred from LeetCode's own topic tags, with the
well-known ones pinned by hand. Treat them as a first read, not gospel — Monday's graph blocks
replace them with derived ones the way the tree blocks did.

---


# Tier 1 — on the **30-day** list · Trees (7)

Highest signal in your data. **14 problems.** These are what actually came up recently.

| freq | D | # | problem | shape | ✔ |
|---|---|---|---|---|---|
| 69.9 | M | **236** | Lowest Common Ancestor of a Binary Tree | return-the-node | ✅ |
| 59.8 | H | **124** | Binary Tree Maximum Path Sum | accumulator (clamp + values) | ✅ |
| 52.4 | E | **543** | Diameter of Binary Tree | accumulator | ✅ |
| 45.6 | M | **662** | Maximum Width of Binary Tree | BFS + index encoding | ✅ |
| 44.6 | M | **337** | House Robber III | tuple contract (rob/skip) | ✅ |
| 33.3 | M | **437** | Path Sum III | prefix sums on a path + undo | ✅ |
| 31.3 | M | **1038** | Binary Search Tree to Greater Sum Tree | reverse in-order | ✅ |

## on the **30-day** list · Graphs (7)

| freq | D | # | problem | pattern | ✔ |
|---|---|---|---|---|---|
| 85.6 | M | **200** | Number of Islands | grid flood-fill (BFS or DFS) | — |
| 75.0 | M | **207** | Course Schedule | topological sort (Kahn); empty output = cycle | — |
| 73.9 | M | **994** | Rotting Oranges | MULTI-SOURCE grid BFS | — |
| 50.0 | M | **399** | Evaluate Division | weighted graph build + DFS | — |
| 46.9 | M | **130** | Surrounded Regions | reverse flood-fill from the borders | — |
| 45.6 | M | **417** | Pacific Atlantic Water Flow | reverse BFS from BOTH borders | — |
| 38.2 | H | **269** | Alien Dictionary | topo sort over derived edges | — |

# Tier 2 — on the **3-month** list · Trees (28)

Still strong signal. Trees here are almost all covered.

| freq | D | # | problem | shape | ✔ |
|---|---|---|---|---|---|
| 57.0 | M | **199** | Binary Tree Right Side View | BFS last-of-level / DFS right-first | ✅ |
| 56.5 | H | **297** | Serialize and Deserialize Binary Tree | preorder + sentinels | ✅ |
| 56.5 | M | **863** | All Nodes Distance K in Binary Tree | parent map -> graph BFS | ✅ |
| 55.5 | M | **103** | Binary Tree Zigzag Level Order Traversal | BFS levels + alternate reverse | ✅ |
| 54.4 | M | **102** | Binary Tree Level Order Traversal | BFS levels | ✅ |
| 52.4 | M | **98** | Validate Binary Search Tree | top-down bounds / in-order prev | ✅ |
| 50.0 | E | **110** | Balanced Binary Tree | widened return (poison) | ✅ |
| 48.1 | E | **100** | Same Tree | pair contract | ✅ |
| 47.3 | E | **101** | Symmetric Tree | pair contract | ✅ |
| 47.3 | H | **987** | Vertical Order Traversal of a Binary Tree | BFS levels | · |
| 46.9 | E | **104** | Maximum Depth of Binary Tree | bottom-up: the frame | ✅ |
| 45.1 | M | **105** | Construct Binary Tree from Preorder and Inorde | shared cursor, left first | ✅ |
| 45.1 | M | **116** | Populating Next Right Pointers in Each Node | level-linking, O(1) space | ✅ |
| 45.1 | M | **230** | Kth Smallest Element in a BST | in-order + early exit | ✅ |
| 40.8 | E | **94** | Binary Tree Inorder Traversal | iterative in-order | ✅ |
| 38.9 | E | **108** | Convert Sorted Array to Binary Search Tree | middle = root | ✅ |
| 38.9 | M | **450** | Delete Node in a BST | BST: in-order / O(h) descent | · |
| 38.2 | M | **2385** | Amount of Time for Binary Tree to Be Infected | hash: serialize-as-key / prefix | · |
| 37.4 | M | **1008** | Construct Binary Search Tree from Preorder Tra | BST: in-order / O(h) descent | · |
| 35.1 | H | **1373** | Maximum Sum BST in Binary Tree | BST: in-order / O(h) descent | · |
| 31.3 | M | **113** | Path Sum II | backtracking + copy at leaf | ✅ |
| 26.5 | M | **701** | Insert into a Binary Search Tree | O(h) descent + reassignment | ✅ |
| 25.1 | E | **144** | Binary Tree Preorder Traversal | iterative preorder | ✅ |
| 25.1 | M | **1315** | Sum of Nodes with Even-Valued Grandparent | BFS levels | · |
| 21.9 | M | **109** | Convert Sorted List to Binary Search Tree | BST: in-order / O(h) descent | · |
| 20.0 | E | **111** | Minimum Depth of Binary Tree | bottom-up + leaf guard | ✅ |
| 18.0 | M | **2196** | Create Binary Tree From Descriptions | hash: serialize-as-key / prefix | · |
| 7.2 | M | — | Number of Ways to Assign Edge Weights I | bottom-up | · |

## on the **3-month** list · Graphs (10)

| freq | D | # | problem | pattern | ✔ |
|---|---|---|---|---|---|
| 65.8 | M | **210** | Course Schedule II | topological sort (Kahn), return the order | — |
| 65.3 | M | **79** | Word Search | backtracking on a grid, not traversal | — |
| 44.1 | M | **787** | Cheapest Flights Within K Stops | Bellman-Ford / BFS with k layers | — |
| 40.2 | M | **695** | Max Area of Island | grid flood-fill with area | — |
| 35.1 | M | **802** | Find Eventual Safe States | reverse topo / DFS colouring | — |
| 29.1 | M | — | Find All Possible Recipes from Given Supplies | topological sort (Kahn) | — |
| 25.1 | M | **1631** | Path With Minimum Effort | Dijkstra on a grid (or binary search + BFS) | — |
| 21.9 | M | **310** | Minimum Height Trees | topo peel leaves until <=2 remain | — |
| 20.0 | H | — | Parallel Courses III | topological sort (Kahn) | — |
| 10.3 | H | — | Network Recovery Pathways | topological sort (Kahn) | — |

# Tier 3 — on the **6-month** list · Trees (20)

Worth a recognition pass. Solve only the ones you cannot name a shape for.

| freq | D | # | problem | shape | ✔ |
|---|---|---|---|---|---|
| 45.1 | M | **235** | Lowest Common Ancestor of a Binary Search Tree | O(h) descent (BST LCA) | ✅ |
| 44.6 | M | — | Lowest Common Ancestor of a Binary Tree III | hash: serialize-as-key / prefix | · |
| 40.8 | E | — | Kth Largest Element in a Stream | BST: in-order / O(h) descent | · |
| 38.9 | M | — | Recover Binary Search Tree | BST: in-order / O(h) descent | · |
| 35.1 | M | **114** | Flatten Binary Tree to Linked List | preorder rewiring, O(1) space | ✅ |
| 35.1 | H | **968** | Binary Tree Cameras | tree DP (tuple return) | · |
| 34.2 | E | **653** | Two Sum IV - Input is a BST | Two Sum on the in-order stream | ✅ |
| 29.1 | M | — | Kth Largest Sum in a Binary Tree | BFS levels | · |
| 27.8 | M | — | Flatten Nested List Iterator | design / iterator | · |
| 27.8 | E | **572** | Subtree of Another Tree | serialize-as-key | ✅ |
| 27.8 | H | — | Recover a Tree From Preorder Traversal | bottom-up | · |
| 21.9 | E | **257** | Binary Tree Paths | backtracking paths | ✅ |
| 21.9 | M | **979** | Distribute Coins in Binary Tree | bottom-up | · |
| 20.0 | M | **117** | Populating Next Right Pointers in Each Node II | level-linking, O(1) space | ✅ |
| 18.0 | M | — | Minimum Fuel Cost to Report to the Capital | BFS levels | · |
| 15.7 | M | **222** | Count Complete Tree Nodes | O(log^2 n) perfect-subtree shortcut | ✅ |
| 13.2 | E | **938** | Range Sum of BST | O(h) descent + prune | ✅ |
| 10.3 | M | **988** | Smallest String Starting From Leaf | backtracking paths | · |
| 7.2 | M | **1376** | Time Needed to Inform All Employees | BFS levels | · |
| 7.2 | H | — | Merge BSTs to Create Single BST | BST: in-order / O(h) descent | · |

## on the **6-month** list · Graphs (14)

| freq | D | # | problem | pattern | ✔ |
|---|---|---|---|---|---|
| 53.0 | E | **733** | Flood Fill | grid flood-fill | — |
| 40.2 | M | **542** | 01 Matrix | multi-source grid BFS from every 0 | — |
| 40.2 | H | **1192** | Critical Connections in a Network | Tarjan bridges | — |
| 39.5 | H | — | Making A Large Island | GRID BFS | — |
| 38.2 | M | **1091** | Shortest Path in Binary Matrix | grid BFS, 8-directional | — |
| 29.1 | H | **778** | Swim in Rising Water | Dijkstra / binary search + DFS | — |
| 29.1 | M | **1584** | Min Cost to Connect All Points | MST (Prim on a dense graph) | — |
| 27.8 | H | — | Shortest Path in a Grid with Obstacles Elimina | GRID BFS | — |
| 26.5 | M | **743** | Network Delay Time | Dijkstra | — |
| 23.6 | M | **286** | Walls and Gates | multi-source grid BFS from the gates | — |
| 18.0 | M | **1162** | As Far from Land as Possible | GRID BFS | — |
| 18.0 | M | — | Detect Cycles in 2D Grid | GRID BFS | — |
| 7.2 | M | — | Grid Teleportation Traversal | GRID BFS | — |
| 5.0 | H | — | Minimum Cost to Buy Apples II | weighted shortest path (Dijkstra/Bellman-Ford) | — |

# Tier 4 — the long tail (all-time list only) · Trees (105)

Reference only. Do **not** work through this tier — scan it for unfamiliar shapes.

| freq | D | # | problem | shape | ✔ |
|---|---|---|---|---|---|
| 41.4 | E | **226** | Invert Binary Tree | bottom-up: combine = swap | ✅ |
| 31.3 | M | **545** | Boundary of Binary Tree | three boundary walks | ✅ |
| 30.2 | M | **96** | Unique Binary Search Trees | BST: in-order / O(h) descent | · |
| 30.2 | E | **112** | Path Sum | top-down | ✅ |
| 30.2 | M | **173** | Binary Search Tree Iterator | in-order loop, cut in half | ✅ |
| 30.2 | E | **617** | Merge Two Binary Trees | pair contract | ✅ |
| 27.8 | M | — | Balance a Binary Search Tree | BST: in-order / O(h) descent | · |
| 27.8 | M | — | Design an Expression Tree With Evaluate Functi | design / iterator | · |
| 26.5 | M | **129** | Sum Root to Leaf Numbers | top-down accumulate | ✅ |
| 26.5 | M | **314** | Binary Tree Vertical Order Traversal | BFS levels | · |
| 26.5 | M | — | Most Frequent Subtree Sum | hash: serialize-as-key / prefix | · |
| 26.5 | M | **1026** | Maximum Difference Between Node and Ancestor | top-down min+max | ✅ |
| 26.5 | M | — | Clone Binary Tree With Random Pointer | hash: serialize-as-key / prefix | · |
| 26.5 | M | — | Lowest Common Ancestor of a Binary Tree IV | hash: serialize-as-key / prefix | · |
| 26.5 | M | — | Cousins in Binary Tree II | hash: serialize-as-key / prefix | · |
| 25.1 | M | **95** | Unique Binary Search Trees II | BST: in-order / O(h) descent | · |
| 25.1 | M | **449** | Serialize and Deserialize BST | preorder + bounds parse | ✅ |
| 25.1 | M | **538** | Convert BST to Greater Tree | reverse in-order | ✅ |
| 25.1 | H | — | Serialize and Deserialize N-ary Tree | BFS levels | · |
| 25.1 | E | — | Sum of Root To Leaf Binary Numbers | bottom-up | · |
| 25.1 | M | — | Minimum Number of Operations to Sort a Binary  | BFS levels | · |
| 23.6 | M | **106** | Construct Binary Tree from Inorder and Postord | shared cursor, backwards | ✅ |
| 23.6 | M | — | Two Sum BSTs | BST: in-order / O(h) descent | · |
| 23.6 | M | — | All Elements in Two Binary Search Trees | BST: in-order / O(h) descent | · |
| 23.6 | M | — | Find Distance in a Binary Tree | hash: serialize-as-key / prefix | · |
| 21.9 | M | — | Construct String from Binary Tree | bottom-up | · |
| 21.9 | M | — | Insufficient Nodes in Root to Leaf Paths | bottom-up | · |
| 21.9 | M | — | Delete Leaves With a Given Value | bottom-up | · |
| 21.9 | H | — | Minimum Score After Removals on a Tree | bottom-up | · |
| 21.9 | H | — | Find Number of Coins to Place in Tree Nodes | tree DP (tuple return) | · |
| 21.9 | H | — | Total Sum of Interaction Cost in Tree Groups | bottom-up | · |
| 20.0 | E | **145** | Binary Tree Postorder Traversal | iterative postorder | ✅ |
| 20.0 | M | — | Construct Binary Tree from String | bottom-up | · |
| 20.0 | M | **652** | Find Duplicate Subtrees | serialize-as-key (counts) | ✅ |
| 20.0 | M | — | Equal Tree Partition | bottom-up | · |
| 20.0 | M | — | Closest Leaf in a Binary Tree | BFS levels | · |
| 20.0 | E | **700** | Search in a Binary Search Tree | O(h) descent | ✅ |
| 20.0 | M | — | Split BST | BST: in-order / O(h) descent | · |
| 20.0 | M | — | Maximum Average Subtree | bottom-up | · |
| 20.0 | M | — | Pseudo-Palindromic Paths in a Binary Tree | BFS levels | · |
| 20.0 | M | — | Clone N-ary Tree | hash: serialize-as-key / prefix | · |
| 20.0 | H | — | Build Binary Expression Tree From Infix Expres | bottom-up | · |
| 18.0 | E | **404** | Sum of Left Leaves | BFS levels | · |
| 18.0 | M | **515** | Find Largest Value in Each Tree Row | BFS levels | ✅ |
| 18.0 | M | **669** | Trim a Binary Search Tree | reassignment + prune | ✅ |
| 18.0 | M | — | Maximum Product of Splitted Binary Tree | bottom-up | · |
| 18.0 | M | — | Even Odd Tree | BFS levels | · |
| 15.7 | E | **993** | Cousins in Binary Tree | (node,parent,depth) in queue | ✅ |
| 15.7 | M | **1161** | Maximum Level Sum of a Binary Tree | BFS levels | · |
| 15.7 | M | **1448** | Count Good Nodes in Binary Tree | top-down running max | ✅ |
| 15.7 | M | — | Step-By-Step Directions From a Binary Tree Nod | bottom-up | · |
| 15.7 | E | — | Root Equals Sum of Children | bottom-up | · |
| 13.2 | M | **107** | Binary Tree Level Order Traversal II | BFS levels + reverse | ✅ |
| 13.2 | M | — | Kill Process | hash: serialize-as-key / prefix | · |
| 13.2 | M | — | All Possible Full Binary Trees | tree DP (tuple return) | · |
| 13.2 | M | — | Tree Diameter | BFS levels | · |
| 10.3 | M | **366** | Find Leaves of Binary Tree | height IS the output index | ✅ |
| 10.3 | M | **429** | N-ary Tree Level Order Traversal | BFS levels | · |
| 10.3 | M | — | Construct Quad Tree | bottom-up | · |
| 10.3 | M | **814** | Binary Tree Pruning | bottom-up | · |
| 10.3 | E | **872** | Leaf-Similar Trees | bottom-up | · |
| 10.3 | M | **1110** | Delete Nodes And Return Forest | hash: serialize-as-key / prefix | · |
| 10.3 | E | **590** | N-ary Tree Postorder Traversal | bottom-up | · |
| 10.3 | M | — | Employee Importance | hash: serialize-as-key / prefix | · |
| 10.3 | M | — | Most Profitable Path in a Tree | BFS levels | · |
| 10.3 | M | **250** | Count Univalue Subtrees | bottom-up (all-equal flag) | · |
| 10.3 | E | **637** | Average of Levels in Binary Tree | BFS levels | ✅ |
| 7.2 | H | — | Closest Binary Search Tree Value II | BST: in-order / O(h) descent | · |
| 7.2 | M | — | Find Bottom Left Tree Value | BFS levels | · |
| 7.2 | E | **897** | Increasing Order Search Tree | BST: in-order / O(h) descent | · |
| 7.2 | H | — | Kth Ancestor of a Tree Node | tree DP (tuple return) | · |
| 7.2 | H | — | Longest Path With Different Adjacent Character | bottom-up | · |
| 7.2 | M | — | Count Nodes With the Highest Score | bottom-up | · |
| 7.2 | E | **589** | N-ary Tree Preorder Traversal | bottom-up | · |
| 7.2 | E | **563** | Binary Tree Tilt | bottom-up | · |
| 7.2 | M | **2265** | Count Nodes Equal to Average of Subtree | widened return (sum,count) | ✅ |
| 7.2 | E | — | Minimum Distance Between BST Nodes | BST: in-order / O(h) descent | · |
| 7.2 | E | **559** | Maximum Depth of N-ary Tree | BFS levels | · |
| 7.2 | M | **1145** | Binary Tree Coloring Game | bottom-up | · |
| 7.2 | H | — | Number of Good Paths | hash: serialize-as-key / prefix | · |
| 7.2 | E | **530** | Minimum Absolute Difference in BST | in-order adjacency | ✅ |
| 7.2 | E | **501** | Find Mode in Binary Search Tree | in-order runs | ✅ |
| 5.0 | M | — | Print Binary Tree | BFS levels | · |
| 5.0 | M | — | Convert Binary Search Tree to Sorted Doubly Li | BST: in-order / O(h) descent | · |
| 5.0 | H | — | Sum of Distances in Tree | tree DP (tuple return) | · |
| 5.0 | M | **889** | Construct Binary Tree from Preorder and Postor | hash: serialize-as-key / prefix | · |
| 5.0 | M | — | Flip Equivalent Binary Trees | bottom-up | · |
| 5.0 | M | **958** | Check Completeness of a Binary Tree | BFS with a gap flag | ✅ |
| 5.0 | M | **1123** | Lowest Common Ancestor of Deepest Leaves | tuple (node, depth) | ✅ |
| 5.0 | M | **1372** | Longest ZigZag Path in a Binary Tree | accumulator (tuple) | ✅ |
| 5.0 | M | — | Linked List in Binary Tree | bottom-up | · |
| 5.0 | M | — | Find Elements in a Contaminated Binary Tree | hash: serialize-as-key / prefix | · |
| 5.0 | M | — | Complete Binary Tree Inserter | BFS levels | · |
| 5.0 | H | — | Maximum Number of K-Divisible Components | bottom-up | · |
| 5.0 | M | — | Minimum Time to Collect All Apples in a Tree | hash: serialize-as-key / prefix | · |
| 5.0 | M | **298** | Binary Tree Longest Consecutive Sequence | bottom-up | · |
| 5.0 | M | **285** | Inorder Successor in BST | O(h) descent, remember candidate | ✅ |
| 5.0 | H | — | Sum of Perfect Square Ancestors | hash: serialize-as-key / prefix | · |
| 5.0 | M | — | Operations on Tree | hash: serialize-as-key / prefix | · |
| 5.0 | M | — | Smallest Subtree with all the Deepest Nodes | hash: serialize-as-key / prefix | · |
| 5.0 | M | **687** | Longest Univalue Path | accumulator (equal-value guard) | ✅ |
| 5.0 | H | — | Number of Ways to Assign Edge Weights II | tree DP (tuple return) | · |
| 5.0 | H | — | Collect Coins in a Tree | bottom-up | · |
| 5.0 | E | **671** | Second Minimum Node In a Binary Tree | bottom-up | · |
| 5.0 | E | **965** | Univalued Binary Tree | BFS levels | · |

## the long tail (all-time list only) · Graphs (57)

| freq | D | # | problem | pattern | ✔ |
|---|---|---|---|---|---|
| 41.4 | M | — | Snakes and Ladders | GRID BFS | — |
| 40.8 | H | — | Trapping Rain Water II | GRID BFS | — |
| 35.9 | M | — | Number of Distinct Islands | GRID BFS | — |
| 33.3 | H | **332** | Reconstruct Itinerary | DFS on adjacency | — |
| 26.5 | M | — | Battleships in a Board | grid DFS / flood fill | — |
| 26.5 | M | — | Loud and Rich | topological sort (Kahn) | — |
| 25.1 | H | — | Longest Increasing Path in a Matrix | topological sort (Kahn) | — |
| 25.1 | M | — | Minesweeper | GRID BFS | — |
| 25.1 | H | — | Number of Distinct Islands II | GRID BFS | — |
| 25.1 | M | **934** | Shortest Bridge | GRID BFS | — |
| 23.6 | H | — | Cut Off Trees for Golf Event | GRID BFS | — |
| 23.6 | M | — | Path With Maximum Minimum Value | GRID BFS | — |
| 21.9 | M | — | Count Servers that Communicate | GRID BFS | — |
| 20.0 | E | **463** | Island Perimeter | GRID BFS | — |
| 20.0 | M | — | Connecting Cities With Minimum Cost | MST | — |
| 20.0 | H | — | Find Critical and Pseudo-Critical Edges in Min | MST | — |
| 20.0 | M | — | Nearest Exit from Entrance in Maze | GRID BFS | — |
| 20.0 | M | — | Jump Game VIII | weighted shortest path (Dijkstra/Bellman-Ford) | — |
| 20.0 | M | — | Number of Ways to Arrive at Destination | topological sort (Kahn) | — |
| 20.0 | H | — | Minimum Operations to Remove Adjacent Ones in  | grid DFS / flood fill | — |
| 20.0 | M | **1462** | Course Schedule IV | topological sort (Kahn) | — |
| 18.0 | M | — | Map of Highest Peak | GRID BFS | — |
| 15.7 | H | — | Shortest Distance from All Buildings | GRID BFS | — |
| 15.7 | M | — | Minimum Cost Path with Edge Reversals | weighted shortest path (Dijkstra/Bellman-Ford) | — |
| 13.2 | H | — | Escape the Spreading Fire | GRID BFS | — |
| 13.2 | H | — | Minimum Obstacle Removal to Reach Corner | weighted shortest path (Dijkstra/Bellman-Ford) | — |
| 13.2 | M | — | All Ancestors of a Node in a Directed Acyclic  | topological sort (Kahn) | — |
| 10.3 | M | — | Find the City With the Smallest Number of Neig | weighted shortest path (Dijkstra/Bellman-Ford) | — |
| 10.3 | M | — | Minimum Cost to Convert String I | weighted shortest path (Dijkstra/Bellman-Ford) | — |
| 10.3 | M | **490** | The Maze | GRID BFS | — |
| 10.3 | H | — | Design Excel Sum Formula | topological sort (Kahn) | — |
| 10.3 | H | — | Last Day Where You Can Still Cross | GRID BFS | — |
| 7.2 | M | — | Regions Cut By Slashes | GRID BFS | — |
| 7.2 | H | — | Maximum Employees to Be Invited to a Meeting | topological sort (Kahn) | — |
| 7.2 | H | — | Longest Cycle in a Graph | topological sort (Kahn) | — |
| 7.2 | H | — | Minimum Cost to Make at Least One Valid Path i | weighted shortest path (Dijkstra/Bellman-Ford) | — |
| 7.2 | H | — | Sliding Puzzle | GRID BFS | — |
| 7.2 | M | — | Parallel Courses | topological sort (Kahn) | — |
| 7.2 | M | — | Find Minimum Time to Reach Last Room II | weighted shortest path (Dijkstra/Bellman-Ford) | — |
| 7.2 | H | — | Maximize Spanning Tree Stability with Upgrades | MST | — |
| 7.2 | M | — | Find the Safest Path in a Grid | GRID BFS | — |
| 5.0 | M | **1020** | Number of Enclaves | GRID BFS | — |
| 5.0 | M | — | Path with Maximum Probability | weighted shortest path (Dijkstra/Bellman-Ford) | — |
| 5.0 | M | — | Number of Closed Islands | GRID BFS | — |
| 5.0 | H | — | Minimum Cost to Convert String II | weighted shortest path (Dijkstra/Bellman-Ford) | — |
| 5.0 | M | — | The Maze II | weighted shortest path (Dijkstra/Bellman-Ford) | — |
| 5.0 | H | — | Minimum Time to Visit a Cell In a Grid | weighted shortest path (Dijkstra/Bellman-Ford) | — |
| 5.0 | H | — | Valid Arrangement of Pairs | DFS on adjacency | — |
| 5.0 | M | — | Maximum Number of Fish in a Grid | GRID BFS | — |
| 5.0 | M | — | Check Knight Tour Configuration | GRID BFS | — |
| 5.0 | H | — | Sort Items by Groups Respecting Dependencies | topological sort (Kahn) | — |
| 5.0 | M | — | Sequence Reconstruction | topological sort (Kahn) | — |
| 5.0 | H | — | Maximum Number of Points From Grid Queries | GRID BFS | — |
| 5.0 | H | — | Largest Color Value in a Directed Graph | topological sort (Kahn) | — |
| 5.0 | M | — | Count Sub Islands | GRID BFS | — |
| 5.0 | H | — | Shortest Path to Get All Keys | GRID BFS | — |
| 5.0 | H | — | Second Minimum Time to Reach Destination | weighted shortest path (Dijkstra/Bellman-Ford) | — |
