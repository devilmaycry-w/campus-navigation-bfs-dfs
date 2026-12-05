"""
Campus Navigation System - BFS vs DFS live visualizer
DSA Activity 2, Question 4

Run:  python campus_bfs_dfs_visualizer.py
Needs: Python 3.8+ with tkinter (included with the standard Python installer).
No pip installs required.

What it shows
  1. BFS and DFS searching the campus graph side by side, step by step.
  2. Real measured run time of each algorithm (average of many runs).
  3. A benchmark on a large random campus (1,000 to 100,000 locations)
     so the time difference becomes visible.
"""

import random
import time
import tkinter as tk
from collections import deque
from tkinter import ttk

# ----------------------------------------------------------------------------
# Campus graph (same graph as the report, same neighbour order)
# ----------------------------------------------------------------------------
CAMPUS = {
    "MG":  ["AB", "LIB", "CAF"],
    "AB":  ["MG", "B1"],
    "LIB": ["MG", "B1", "SH"],
    "CAF": ["MG", "SH"],
    "B1":  ["AB", "LIB", "B2"],
    "SH":  ["LIB", "CAF", "B2", "LAB"],
    "B2":  ["B1", "SH", "LAB"],
    "LAB": ["B2", "SH"],
}
NAMES = {
    "MG": "Main Gate", "AB": "Admin Block", "LIB": "Library",
    "CAF": "Cafeteria", "B1": "Block 1", "SH": "Seminar Hall",
    "B2": "Block 2", "LAB": "Computer Lab",
}
SOURCE, TARGET = "MG", "LAB"

POS = {  # canvas coordinates
    "MG": (60, 170), "AB": (170, 60), "LIB": (170, 170), "CAF": (170, 280),
    "B1": (295, 65), "SH": (305, 280), "B2": (415, 115), "LAB": (460, 235),
}


# ----------------------------------------------------------------------------
# Core algorithms (these are the functions that get timed)
# ----------------------------------------------------------------------------
def build_path(parent, target):
    if target not in parent:
        return None
    path, node = [], target
    while node is not None:
        path.append(node)
        node = parent[node]
    return path[::-1]


def bfs_path(adj, start, goal):
    """Breadth First Search: queue, level by level. Fewest edges."""
    parent = {start: None}
    queue = deque([start])
    expanded = 0
    while queue:
        u = queue.popleft()
        expanded += 1
        if u == goal:
            break
        for v in adj[u]:
            if v not in parent:
                parent[v] = u
                queue.append(v)
    return build_path(parent, goal), expanded


def dfs_path(adj, start, goal):
    """Depth First Search: stack, deep first (iterative, same order as recursion)."""
    parent = {start: None}
    stack = [(start, iter(adj[start]))]
    while stack:
        u, it = stack[-1]
        if u == goal:
            break
        for v in it:
            if v not in parent:
                parent[v] = u
                stack.append((v, iter(adj[v])))
                break
        else:
            stack.pop()
    return build_path(parent, goal), len(parent)


def measure_ns(fn, adj, start, goal, repeats):
    """Average run time of fn in nanoseconds over `repeats` runs."""
    fn(adj, start, goal)  # warm-up
    t0 = time.perf_counter_ns()
    for _ in range(repeats):
        fn(adj, start, goal)
    return (time.perf_counter_ns() - t0) / repeats


# ----------------------------------------------------------------------------
# Step-by-step snapshots for the animation
# ----------------------------------------------------------------------------
def bfs_steps(adj, start, goal):
    steps, queue, seen, parent, done = [], deque([start]), {start}, {}, []
    steps.append(dict(cur=None, wait=[start], done=[], parent={}, final=False,
                      msg="Start: the queue holds " + start + "."))
    while queue:
        u = queue.popleft()
        added = []
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                parent[v] = u
                queue.append(v)
                added.append(v)
        steps.append(dict(
            cur=u, wait=list(queue), done=list(done), parent=dict(parent),
            final=(u == goal),
            msg="Remove " + u + " from the queue. "
                + ("Add " + ", ".join(added) + "." if added else "Nothing new to add.")))
        done.append(u)
        if u == goal:
            break
    return steps


def dfs_steps(adj, start, goal):
    stack, visited, parent, finished = [[start, 0]], {start}, {}, []
    path = lambda: [x[0] for x in stack]
    steps = [dict(cur=start, wait=[], done=[], parent={}, final=False,
                  stack=path(), msg="Visit " + start + " and go deeper.")]
    while stack:
        top = stack[-1]
        if top[0] == goal:
            break
        if top[1] < len(adj[top[0]]):
            v = adj[top[0]][top[1]]
            top[1] += 1
            if v not in visited:
                visited.add(v)
                parent[v] = top[0]
                stack.append([v, 0])
                p = path()
                steps.append(dict(
                    cur=v, wait=p[:-1], done=list(finished), parent=dict(parent),
                    stack=p, final=(v == goal),
                    msg="Reached " + v + ". Stop." if v == goal
                        else "Go deeper to " + v + "."))
        else:
            gone = stack.pop()[0]
            finished.append(gone)
            if stack:
                p = path()
                steps.append(dict(
                    cur=stack[-1][0], wait=p[:-1], done=list(finished),
                    parent=dict(parent), stack=p, final=False,
                    msg="Dead end at " + gone + ". Backtrack to " + stack[-1][0] + "."))
    return steps


# ----------------------------------------------------------------------------
# Large random campus for the benchmark
# ----------------------------------------------------------------------------
def make_big_campus(n, seed=7):
    rng = random.Random(seed)
    adj = [[] for _ in range(n)]
    for i in range(1, n):                      # random tree keeps it connected
        p = rng.randrange(i)
        adj[i].append(p)
        adj[p].append(i)
    for _ in range(n * 2):                     # extra paths
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            adj[a].append(b)
            adj[b].append(a)
    return adj


def farthest_node(adj, start):
    dist = {start: 0}
    q = deque([start])
    last = start
    while q:
        u = q.popleft()
        last = u
        for v in adj[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return last


# ----------------------------------------------------------------------------
# GUI
# ----------------------------------------------------------------------------
C_UN, C_WAIT, C_CUR, C_DONE = "#EEEDE6", "#FAC775", "#378ADD", "#97C459"
C_TREE, C_ROUTE = "#888780", "#185FA5"


class Panel:
    def __init__(self, parent, title, steps, mode):
        self.title, self.steps, self.mode, self.idx = title, steps, mode, 0
        self.frame = ttk.LabelFrame(parent, text=" " + title + " ", padding=6)
        self.canvas = tk.Canvas(self.frame, width=520, height=330, bg="white",
                                highlightthickness=0)
        self.canvas.pack()
        self.lst = ttk.Label(self.frame, text="", font=("Arial", 11, "bold"))
        self.lst.pack(anchor="w", pady=(6, 0))
        self.msg = ttk.Label(self.frame, text="", font=("Arial", 11))
        self.msg.pack(anchor="w")
        self.res = ttk.Label(self.frame, text="", font=("Arial", 12, "bold"),
                             foreground="#185FA5")
        self.res.pack(anchor="w", pady=(2, 0))

    def at_end(self):
        return self.idx >= len(self.steps) - 1

    def draw(self):
        c, s = self.canvas, self.steps[self.idx]
        c.delete("all")
        route, route_edges = [], set()
        if s["final"]:
            par = dict(s["parent"])
            par[SOURCE] = None
            route = build_path(par, TARGET)
            route_edges = {frozenset(e) for e in zip(route, route[1:])}
        tree_edges = {frozenset((k, v)) for k, v in s["parent"].items()}
        drawn = set()
        for a, nbrs in CAMPUS.items():
            for b in nbrs:
                e = frozenset((a, b))
                if e in drawn:
                    continue
                drawn.add(e)
                col, w = "#B4B2A9", 1
                if e in tree_edges:
                    col, w = C_TREE, 2
                if e in route_edges:
                    col, w = C_ROUTE, 5
                c.create_line(*POS[a], *POS[b], fill=col, width=w, capstyle="round")
        x, y = POS[TARGET]
        c.create_oval(x - 34, y - 34, x + 34, y + 34, outline="#5F5E5A", dash=(3, 3))
        for n, (x, y) in POS.items():
            fill, txt = C_UN, "#2C2C2A"
            if n in s["wait"]:
                fill = C_WAIT
            if n in s["done"]:
                fill = C_DONE
            if n == s["cur"]:
                fill, txt = C_CUR, "white"
            c.create_oval(x - 27, y - 27, x + 27, y + 27, fill=fill, outline="#5F5E5A")
            c.create_text(x, y, text=n, fill=txt, font=("Arial", 11, "bold"))
        items = s["wait"] if self.mode == "BFS" else s.get("stack", [])
        label = "Queue: " if self.mode == "BFS" else "Stack: "
        self.lst.config(text=label + (", ".join(items) if items else "(empty)"))
        self.msg.config(text="Step %d of %d.  %s" % (self.idx, len(self.steps) - 1, s["msg"]))
        if route:
            self.res.config(text="Route (%d paths): %s" % (len(route) - 1, " > ".join(route)))
        else:
            self.res.config(text="")


class App:
    def __init__(self, root):
        self.root = root
        root.title("Campus Navigation: BFS vs DFS live visualizer")
        root.configure(padx=10, pady=8)
        ttk.Label(root, font=("Arial", 15, "bold"),
                  text="Campus Navigation: find Main Gate to Computer Lab with the fewest paths"
                  ).pack(anchor="w")
        ttk.Label(root, font=("Arial", 10), foreground="#5F5E5A",
                  text="Amber = waiting   Blue = current   Green = finished   "
                       "Thick blue line = final route").pack(anchor="w", pady=(0, 6))

        row = ttk.Frame(root)
        row.pack()
        self.bfs = Panel(row, "BFS (queue, level by level)", [], "BFS")
        self.dfs = Panel(row, "DFS (stack, deep first)", [], "DFS")
        self.bfs.frame.grid(row=0, column=0, padx=6)
        self.dfs.frame.grid(row=0, column=1, padx=6)

        bar = ttk.Frame(root)
        bar.pack(fill="x", pady=8)
        self.btn_run = ttk.Button(bar, text="Start", command=self.toggle)
        self.btn_run.pack(side="left", padx=3)
        ttk.Button(bar, text="Step", command=self.step_once).pack(side="left", padx=3)
        ttk.Button(bar, text="Reset", command=self.reset).pack(side="left", padx=3)
        ttk.Label(bar, text="  Speed:").pack(side="left")
        self.speed = tk.Scale(bar, from_=1, to=10, orient="horizontal", length=140)
        self.speed.set(4)
        self.speed.pack(side="left")
        ttk.Button(bar, text="Re-measure time", command=self.measure).pack(side="left", padx=12)

        lower = ttk.Frame(root)
        lower.pack(fill="x")
        t = ttk.LabelFrame(lower, text=" Measured run time on the campus graph ", padding=8)
        t.grid(row=0, column=0, padx=6, sticky="n")
        self.time_lbl = ttk.Label(t, font=("Consolas", 11), justify="left")
        self.time_lbl.pack(anchor="w")
        self.bars = tk.Canvas(t, width=360, height=66, bg="white", highlightthickness=0)
        self.bars.pack(pady=(6, 0))

        b = ttk.LabelFrame(lower, text=" Benchmark on a large random campus ", padding=8)
        b.grid(row=0, column=1, padx=6, sticky="n")
        top = ttk.Frame(b)
        top.pack(anchor="w")
        ttk.Label(top, text="Locations:").pack(side="left")
        self.size = ttk.Combobox(top, width=9, state="readonly",
                                 values=["1000", "10000", "50000", "100000"])
        self.size.set("10000")
        self.size.pack(side="left", padx=4)
        ttk.Button(top, text="Run benchmark", command=self.benchmark).pack(side="left")
        self.bench_lbl = ttk.Label(b, font=("Consolas", 10), justify="left",
                                   text="Press 'Run benchmark'.")
        self.bench_lbl.pack(anchor="w", pady=(6, 0))

        self.running, self.job = False, None
        self.reset()
        self.measure()

    # -- animation ---------------------------------------------------------
    def reset(self):
        self.stop()
        self.bfs.steps = bfs_steps(CAMPUS, SOURCE, TARGET)
        self.dfs.steps = dfs_steps(CAMPUS, SOURCE, TARGET)
        self.bfs.idx = self.dfs.idx = 0
        self.bfs.draw()
        self.dfs.draw()

    def stop(self):
        self.running = False
        if self.job:
            self.root.after_cancel(self.job)
            self.job = None
        self.btn_run.config(text="Start")

    def toggle(self):
        if self.running:
            self.stop()
            return
        if self.bfs.at_end() and self.dfs.at_end():
            self.reset()
        self.running = True
        self.btn_run.config(text="Pause")
        self.tick()

    def advance(self):
        for p in (self.bfs, self.dfs):
            if not p.at_end():
                p.idx += 1
                p.draw()

    def step_once(self):
        self.stop()
        self.advance()

    def tick(self):
        if not self.running:
            return
        if self.bfs.at_end() and self.dfs.at_end():
            self.stop()
            return
        self.advance()
        self.job = self.root.after(int(1600 - self.speed.get() * 150), self.tick)

    # -- timing ------------------------------------------------------------
    def measure(self):
        reps = 20000
        b = measure_ns(bfs_path, CAMPUS, SOURCE, TARGET, reps) / 1000
        d = measure_ns(dfs_path, CAMPUS, SOURCE, TARGET, reps) / 1000
        bp, bx = bfs_path(CAMPUS, SOURCE, TARGET)
        dp, dx = dfs_path(CAMPUS, SOURCE, TARGET)
        faster = "BFS" if b < d else "DFS"
        ratio = max(b, d) / min(b, d)
        self.time_lbl.config(text=(
            "          time/run   vertices   paths in route\n"
            "BFS     %7.2f us   %5d      %d\n"
            "DFS     %7.2f us   %5d      %d\n"
            "Faster to run: %s (%.2fx)\n"
            "(average of %d runs each)"
            % (b, bx, len(bp) - 1, d, dx, len(dp) - 1, faster, ratio, reps)))
        self.draw_bars(b, d)

    def draw_bars(self, b, d):
        c = self.bars
        c.delete("all")
        top = max(b, d)
        for i, (name, v, col) in enumerate((("BFS", b, "#378ADD"), ("DFS", d, "#EF9F27"))):
            y = 8 + i * 28
            c.create_text(4, y + 10, text=name, anchor="w", font=("Arial", 10, "bold"))
            w = 280 * v / top
            c.create_rectangle(40, y, 40 + w, y + 20, fill=col, outline="")
            c.create_text(46 + w, y + 10, text="%.2f us" % v, anchor="w", font=("Arial", 9))

    def benchmark(self):
        n = int(self.size.get())
        self.bench_lbl.config(text="Building a campus with %d locations..." % n)
        self.root.update_idletasks()
        adj = make_big_campus(n)
        goal = farthest_node(adj, 0)
        reps = 5 if n >= 50000 else 20
        b = measure_ns(bfs_path, adj, 0, goal, reps) / 1e6
        d = measure_ns(dfs_path, adj, 0, goal, reps) / 1e6
        bp, bx = bfs_path(adj, 0, goal)
        dp, dx = dfs_path(adj, 0, goal)
        edges = sum(len(a) for a in adj) // 2
        faster = "BFS" if b < d else "DFS"
        self.bench_lbl.config(text=(
            "V = %d, E = %d\n"
            "          time/run   expanded   paths in route\n"
            "BFS     %8.2f ms  %8d   %d  (minimum)\n"
            "DFS     %8.2f ms  %8d   %d\n"
            "Faster to run: %s (%.2fx)\n"
            "Both are O(V + E). DFS may finish sooner or later\n"
            "depending on the map, but BFS always gives the\n"
            "shortest route."
            % (n, edges, b, bx, len(bp) - 1, d, dx, len(dp) - 1,
               faster, max(b, d) / min(b, d))))


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
