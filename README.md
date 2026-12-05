# Campus Navigation System: BFS vs DFS

A live visualizer that compares **Breadth First Search (BFS)** and **Depth First Search (DFS)** on a university campus graph. It finds a route from the **Main Gate** to the **Computer Lab** and shows which algorithm gives the fewest paths.

DSA Activity 2, Question 4

**Team:** Ankrit Maity, Abhay Vishal, Hari Kishan

## Problem

A university wants a campus navigation app. Buildings, classrooms and labs are vertices, and the connecting paths are edges. A student wants the route with the **minimum number of connecting paths**.

## Graph model

- 8 vertices and 11 edges
- Undirected and unweighted (every path counts as 1 step)
- Stored as an adjacency list, which takes O(V + E) space

| Short name | Location |
|---|---|
| MG | Main Gate |
| AB | Admin Block |
| LIB | Library |
| CAF | Cafeteria |
| B1, B2 | Classroom blocks |
| SH | Seminar Hall |
| LAB | Computer Lab |

## Features

- BFS and DFS shown side by side, step by step
- Live view of the queue (BFS) and the stack (DFS)
- Colour coding: amber is waiting, blue is current, green is finished, and a thick blue line is the final route
- Start, Pause, Step and Reset controls with a speed slider
- Measured run time of each algorithm (average of 20,000 runs)
- Benchmark on a large random campus (1,000 to 100,000 locations)

## How to run

Requires Python 3.8 or newer with tkinter. No other packages are needed.

```
python campus_bfs_dfs_visualizer.py
```

On Linux, if tkinter is missing: `sudo apt install python3-tk`

## Results on the sample campus

| Algorithm | Route | Paths |
|---|---|---|
| BFS | MG > LIB > SH > LAB | 3 (minimum) |
| DFS | MG > AB > B1 > LIB > SH > B2 > LAB | 6 |

## Complexity

| | BFS | DFS |
|---|---|---|
| Strategy | Level by level, using a queue | Deep first, using a stack |
| Time | O(V + E) | O(V + E) |
| Space | O(V) | O(V) |
| Fewest paths guaranteed | Yes | No |

Both algorithms have the same Big-O cost, so run times are close. The deciding factor is correctness.

## Conclusion

**BFS is the recommended algorithm** for the minimum number of paths between two locations, because it visits the nearest buildings first and so guarantees the shortest route. DFS is better suited to connectivity checks and cycle detection.

If paths have distances (a weighted graph), Dijkstra's algorithm should be used instead.

## Files

- `campus_bfs_dfs_visualizer.py`: the visualizer and the algorithms
