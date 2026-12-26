"""
DS Visualizer - Data Structures & Algorithms Visualizer
-------------------------------------------------------
Run:   python ds_visualizer.py
Needs: Python 3.8+ with tkinter (tkinter comes built-in with Python,
       no pip install is required).
"""
import random
import tkinter as tk
from tkinter import ttk, messagebox
from collections import deque

# ----------------------------------------------------------------- THEME ---
BG = "#0d0824"
SIDEBAR = "#120c33"
PANEL = "#1a1347"
PANEL2 = "#2a2070"
CANVAS_BG = "#0a061d"
BORDER = "#3b2f93"
ACCENT = "#7c4dff"
TEXT = "#ffffff"
MUTED = "#a9a3d6"
GREEN = "#2ecc71"
ORANGE = "#ff9f43"
RED = "#ff5c7a"
BLUE = "#4da3ff"
YELLOW = "#ffd93d"
PINK = "#e84a9c"
FONT = "Segoe UI"


def lighten(color, f=0.18):
    if len(color) == 4:  # expand short form like #555 -> #555555
        color = "#" + "".join(ch * 2 for ch in color[1:])
    r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
    r, g, b = [int(c + (255 - c) * f) for c in (r, g, b)]
    return "#%02x%02x%02x" % (r, g, b)


def round_rect(cv, x1, y1, x2, y2, r, **kw):
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return cv.create_polygon(pts, smooth=True, **kw)


class RoundCard(tk.Canvas):
    """A rounded, optionally clickable card drawn on a canvas."""

    def __init__(self, master, fill, content, command=None, radius=16,
                 parent_bg=BG, height=80, outline=BORDER):
        super().__init__(master, bg=parent_bg, highlightthickness=0, height=height)
        self.fill, self.content, self.command = fill, content, command
        self.radius, self.outline, self._hover = radius, outline, False
        self.bind("<Configure>", lambda e: self.draw())
        if command:
            self.configure(cursor="hand2")
            self.bind("<Button-1>", lambda e: command())
            self.bind("<Enter>", lambda e: self._set_hover(True))
            self.bind("<Leave>", lambda e: self._set_hover(False))

    def _set_hover(self, value):
        self._hover = value
        self.draw()

    def draw(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        color = lighten(self.fill, 0.15) if self._hover else self.fill
        round_rect(self, 2, 2, w - 2, h - 2, self.radius, fill=color, outline=self.outline)
        self.content(self, w, h)


# ------------------------------------------------------ COMPLEXITY TABLES ---
# (best, average, worst, space, description)
SORT_INFO = {
    "Bubble Sort": ("O(n)", "O(n²)", "O(n²)", "O(1)",
                    "Repeatedly swaps adjacent elements that are in the wrong order."),
    "Selection Sort": ("O(n²)", "O(n²)", "O(n²)", "O(1)",
                       "Finds the minimum of the unsorted part and puts it in place."),
    "Insertion Sort": ("O(n)", "O(n²)", "O(n²)", "O(1)",
                       "Inserts each element into its correct place in the sorted part."),
    "Merge Sort": ("O(n log n)", "O(n log n)", "O(n log n)", "O(n)",
                   "Divides the array into halves, sorts them and merges them back."),
    "Quick Sort": ("O(n log n)", "O(n log n)", "O(n²)", "O(log n)",
                   "Partitions the array around a pivot and sorts both sides."),
}
SEARCH_INFO = {
    "Linear Search": ("O(1)", "O(n)", "O(n)", "O(1)",
                      "Checks every element one by one from the start."),
    "Binary Search": ("O(1)", "O(log n)", "O(log n)", "O(1)",
                      "Needs a sorted array; halves the search range at every step."),
}


# ------------------------------------------------------------ ALGORITHMS ---
# Every algorithm is a generator: each `yield` is one animation frame.
def bubble_sort(a):
    n = len(a)
    for i in range(n):
        done = {k: GREEN for k in range(n - i, n)}
        swapped = False
        for j in range(n - i - 1):
            yield a, {**done, j: YELLOW, j + 1: YELLOW}, f"Compare {a[j]} and {a[j + 1]}"
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
                yield a, {**done, j: RED, j + 1: RED}, f"Swap -> {a[j]} and {a[j + 1]}"
        if not swapped:
            break
    yield a, {k: GREEN for k in range(n)}, "Array is sorted!"


def selection_sort(a):
    n = len(a)
    for i in range(n):
        done = {k: GREEN for k in range(i)}
        m = i
        for j in range(i + 1, n):
            yield a, {**done, m: BLUE, j: YELLOW}, f"Looking for minimum: compare {a[j]} with {a[m]}"
            if a[j] < a[m]:
                m = j
        if m != i:
            a[i], a[m] = a[m], a[i]
            yield a, {**done, i: RED, m: RED}, f"Swap minimum {a[i]} into position {i}"
    yield a, {k: GREEN for k in range(n)}, "Array is sorted!"


def insertion_sort(a):
    n = len(a)
    for i in range(1, n):
        key = a[i]
        j = i - 1
        yield a, {i: BLUE}, f"Take {key} and insert it into the sorted part"
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            yield a, {j: RED, j + 1: YELLOW}, f"Shift {a[j]} one step to the right"
            j -= 1
        a[j + 1] = key
        yield a, {j + 1: GREEN}, f"Place {key} at index {j + 1}"
    yield a, {k: GREEN for k in range(n)}, "Array is sorted!"


def merge_sort(a):
    def ms(lo, hi):
        if hi - lo <= 1:
            return
        mid = (lo + hi) // 2
        yield from ms(lo, mid)
        yield from ms(mid, hi)
        left, right = a[lo:mid], a[mid:hi]
        i = j = 0
        k = lo
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                a[k] = left[i]
                i += 1
            else:
                a[k] = right[j]
                j += 1
            yield a, {k: ORANGE}, f"Merge: place {a[k]} at index {k}"
            k += 1
        while i < len(left):
            a[k] = left[i]
            i += 1
            yield a, {k: ORANGE}, f"Merge: place {a[k]} at index {k}"
            k += 1
        while j < len(right):
            a[k] = right[j]
            j += 1
            yield a, {k: ORANGE}, f"Merge: place {a[k]} at index {k}"
            k += 1

    yield from ms(0, len(a))
    yield a, {k: GREEN for k in range(len(a))}, "Array is sorted!"


def quick_sort(a):
    def qs(lo, hi):
        if lo >= hi:
            return
        pivot = a[hi]
        i = lo
        for j in range(lo, hi):
            yield a, {hi: PINK, j: YELLOW, i: BLUE}, f"Compare {a[j]} with pivot {pivot}"
            if a[j] < pivot:
                a[i], a[j] = a[j], a[i]
                yield a, {hi: PINK, i: RED, j: RED}, f"Swap {a[i]} and {a[j]}"
                i += 1
        a[i], a[hi] = a[hi], a[i]
        yield a, {i: GREEN}, f"Pivot {pivot} is now at its final index {i}"
        yield from qs(lo, i - 1)
        yield from qs(i + 1, hi)

    yield from qs(0, len(a) - 1)
    yield a, {k: GREEN for k in range(len(a))}, "Array is sorted!"


SORT_ALGOS = {
    "Bubble Sort": bubble_sort,
    "Selection Sort": selection_sort,
    "Insertion Sort": insertion_sort,
    "Merge Sort": merge_sort,
    "Quick Sort": quick_sort,
}


def linear_search(a, t):
    for i, v in enumerate(a):
        yield {i: YELLOW}, f"Checking index {i}: value is {v}"
        if v == t:
            yield {i: GREEN}, f"Found {t} at index {i} after {i + 1} comparison(s)"
            return
    yield {}, f"{t} was not found in the array ({len(a)} comparisons)"


def binary_search(a, t):
    lo, hi, steps = 0, len(a) - 1, 0
    while lo <= hi:
        mid = (lo + hi) // 2
        steps += 1
        rng = {i: BLUE for i in range(lo, hi + 1)}
        yield {**rng, mid: YELLOW}, f"lo={lo}, hi={hi}, mid={mid} -> value {a[mid]}"
        if a[mid] == t:
            yield {mid: GREEN}, f"Found {t} at index {mid} in {steps} step(s)"
            return
        if a[mid] < t:
            lo = mid + 1
        else:
            hi = mid - 1
    yield {}, f"{t} was not found ({steps} steps)"


SEARCH_ALGOS = {"Linear Search": linear_search, "Binary Search": binary_search}

GRAPH_NODES = {"A": (0.10, 0.50), "B": (0.28, 0.18), "C": (0.28, 0.82), "D": (0.50, 0.18),
               "E": (0.50, 0.82), "F": (0.70, 0.50), "G": (0.90, 0.22), "H": (0.90, 0.78)}
GRAPH_EDGES = [("A", "B"), ("A", "C"), ("B", "D"), ("C", "E"), ("D", "F"),
               ("E", "F"), ("F", "G"), ("F", "H"), ("G", "H"), ("B", "C")]
ADJ = {n: [] for n in GRAPH_NODES}
for _u, _v in GRAPH_EDGES:
    ADJ[_u].append(_v)
    ADJ[_v].append(_u)
for _n in ADJ:
    ADJ[_n].sort()


def bfs(start):
    visited, q, order = {start}, deque([start]), []
    yield {start: BLUE}, f"Start at {start}. Queue = [{start}]"
    while q:
        u = q.popleft()
        order.append(u)
        col = {v: GREEN for v in order[:-1]}
        col.update({v: BLUE for v in q})
        col[u] = ORANGE
        yield col, f"Dequeue {u}.  Visit order: {' -> '.join(order)}"
        for v in ADJ[u]:
            if v not in visited:
                visited.add(v)
                q.append(v)
                col = {x: GREEN for x in order}
                col.update({x: BLUE for x in q})
                col[u] = ORANGE
                yield col, f"Discover {v}, enqueue it.  Queue = {list(q)}"
    yield {v: GREEN for v in order}, f"BFS complete: {' -> '.join(order)}"


def dfs(start):
    visited, stack, order = set(), [start], []
    yield {start: BLUE}, f"Start at {start}. Stack = [{start}]"
    while stack:
        u = stack.pop()
        if u in visited:
            continue
        visited.add(u)
        order.append(u)
        col = {v: GREEN for v in order[:-1]}
        col.update({v: BLUE for v in stack if v not in visited})
        col[u] = ORANGE
        yield col, f"Pop {u}.  Visit order: {' -> '.join(order)}   Stack = {stack}"
        for v in reversed(ADJ[u]):
            if v not in visited:
                stack.append(v)
    yield {v: GREEN for v in order}, f"DFS complete: {' -> '.join(order)}"


class Node:
    def __init__(self, val):
        self.val, self.left, self.right = val, None, None
        self.h = 1  # subtree height - maintained only by the AVL tree


# ---- tree types --------------------------------------------------------------
T_BST = "Binary Search Tree"
T_STRICT = "Strictly Binary Search Tree"
T_AVL = "AVL Tree"


# ---- insert / delete with animation frames (BST and AVL share the code) -------
# `tree` is any object with a `.root` attribute (the page itself). The generators
# change the real tree step by step, so every `yield` shows the tree as it is.
def tree_insert_steps(tree, val, avl):
    path, cur = [], tree.root
    while cur:
        if val == cur.val:
            yield {val: YELLOW}, f"{val} already exists - duplicates are not stored"
            return
        path.append(cur)
        yield {cur.val: YELLOW}, f"Compare {val} with {cur.val}: go {'left' if val < cur.val else 'right'}"
        cur = cur.left if val < cur.val else cur.right
    node = Node(val)
    if not path:
        tree.root = node
    elif val < path[-1].val:
        path[-1].left = node
    else:
        path[-1].right = node
    yield {val: GREEN}, f"Inserted {val} as a new leaf"
    if avl:
        yield from avl_retrace(tree, path)


def tree_delete_steps(tree, val, avl):
    path, cur = [], tree.root
    while cur and cur.val != val:
        path.append(cur)
        yield {cur.val: YELLOW}, f"Compare {val} with {cur.val}: go {'left' if val < cur.val else 'right'}"
        cur = cur.left if val < cur.val else cur.right
    if cur is None:
        yield {}, f"{val} is not in the tree"
        return
    yield {val: RED}, f"Found {val}"
    if cur.left and cur.right:
        # two children: copy the in-order successor (smallest value of the right subtree)
        path.append(cur)
        parent, succ = cur, cur.right
        while succ.left:
            path.append(succ)
            parent, succ = succ, succ.left
        yield {val: RED, succ.val: YELLOW}, f"{val} has two children: replace it with its in-order successor {succ.val}"
        if parent is cur:
            cur.right = succ.right
        else:
            parent.left = succ.right
        cur.val = succ.val
        yield {cur.val: GREEN}, f"Successor node removed; {cur.val} now sits where {val} was"
    else:
        child = cur.left or cur.right
        if not path:
            tree.root = child
        elif path[-1].left is cur:
            path[-1].left = child
        else:
            path[-1].right = child
        kind = "leaf" if child is None else "node with one child"
        yield {}, f"Removed {val} ({kind})"
    if avl:
        yield from avl_retrace(tree, path)


# ---- AVL helpers ---------------------------------------------------------------
def avl_h(n):
    return n.h if n else 0


def avl_update(n):
    n.h = 1 + max(avl_h(n.left), avl_h(n.right))


def avl_bf(n):
    """Balance factor = height(left) - height(right)."""
    return avl_h(n.left) - avl_h(n.right) if n else 0


def rotate_right(y):
    x = y.left
    y.left, x.right = x.right, y
    avl_update(y)
    avl_update(x)
    return x


def rotate_left(x):
    y = x.right
    x.right, y.left = y.left, x
    avl_update(x)
    avl_update(y)
    return y


def avl_case(n):
    bf = avl_bf(n)
    if bf > 1:
        return "LL" if avl_bf(n.left) >= 0 else "LR"
    if bf < -1:
        return "RR" if avl_bf(n.right) <= 0 else "RL"
    return None


def avl_fix(n):
    case = avl_case(n)
    if case == "LL":
        return rotate_right(n)
    if case == "RR":
        return rotate_left(n)
    if case == "LR":
        n.left = rotate_left(n.left)
        return rotate_right(n)
    if case == "RL":
        n.right = rotate_right(n.right)
        return rotate_left(n)
    return n


AVL_CASE_TEXT = {
    "LL": "Left-Left case -> single right rotation",
    "RR": "Right-Right case -> single left rotation",
    "LR": "Left-Right case -> left rotation on the child, then right rotation",
    "RL": "Right-Left case -> right rotation on the child, then left rotation",
}


def avl_retrace(tree, path):
    """Walk from the changed spot back up to the root, fixing heights and rotating."""
    for i in range(len(path) - 1, -1, -1):
        n = path[i]
        avl_update(n)
        bf = avl_bf(n)
        yield {n.val: YELLOW}, f"Check node {n.val}: height = {n.h}, balance factor = {bf}"
        case = avl_case(n)
        if case:
            yield {n.val: RED}, f"Node {n.val} is unbalanced (balance factor {bf}): {AVL_CASE_TEXT[case]}"
            top = avl_fix(n)
            if i == 0:
                tree.root = top
            elif path[i - 1].left is n:
                path[i - 1].left = top
            else:
                path[i - 1].right = top
            yield {top.val: GREEN}, f"Rotation done: {top.val} is now the root of this subtree"
    yield {}, "Balanced: every balance factor is -1, 0 or +1"


# ---- strictly binary tree (every node has exactly 0 or 2 children) -------------
def build_strict(vals):
    """Build a strictly binary search tree from a sorted list with an ODD length."""
    n = len(vals)
    if n == 0:
        return None
    if n == 1:
        return Node(vals[0])
    k = (n - 1) // 2
    left = k if k % 2 == 1 else k - 1  # odd size, so both sides are odd -> 0 or 2 children
    root = Node(vals[left])
    root.left = build_strict(vals[:left])
    root.right = build_strict(vals[left + 1:])
    return root


def strict_insert(vals, pending, v):
    """A strict tree always has an odd node count, so values are added in pairs.
    Returns (vals, pending, message, values_to_highlight)."""
    if v in vals or v == pending:
        return vals, pending, f"{v} already exists - duplicates are not stored", [v]
    if not vals:
        return [v], pending, f"Inserted {v} as the root (1 node)", [v]
    if pending is None:
        return vals, v, (f"{v} is waiting for a partner. A strictly binary tree needs an odd number "
                         f"of nodes (1, 3, 5, ...), so insert one more value to add both."), []
    new = sorted(vals + [pending, v])
    return new, None, (f"Inserted {pending} and {v} together ({len(new)} nodes). "
                       f"Every node still has 0 or 2 children."), [pending, v]


def strict_delete(vals, pending, v):
    """Returns (vals, pending, message, values_to_highlight)."""
    if v == pending:
        return vals, None, f"Removed {v} from the waiting slot", []
    if v not in vals:
        return vals, pending, f"{v} is not in the tree", []
    vals = [x for x in vals if x != v]
    if pending is not None:
        vals = sorted(vals + [pending])
        return vals, None, f"Deleted {v}. The waiting value {pending} joined the tree to keep it strictly binary.", [pending]
    if vals:
        moved = vals.pop()  # largest value
        return vals, moved, (f"Deleted {v}. To keep every node at 0 or 2 children, "
                             f"the largest value {moved} moved to the waiting slot."), []
    return vals, None, f"Deleted {v}. The tree is now empty.", []


def bst_search(root, t):
    cur, steps = root, 0
    while cur:
        steps += 1
        yield {cur.val: YELLOW}, f"Visit {cur.val}: go {'left' if t < cur.val else 'right'}" \
            if t != cur.val else f"Visit {cur.val}: match!"
        if t == cur.val:
            yield {cur.val: GREEN}, f"Found {t} after {steps} step(s)"
            return
        cur = cur.left if t < cur.val else cur.right
    yield {}, f"{t} is not in the tree ({steps} steps)"


def bst_traversal(root, kind):
    out = []

    def visit(n):
        out.append(n.val)
        col = {v: GREEN for v in out[:-1]}
        col[n.val] = ORANGE
        return col, f"{kind}: " + " -> ".join(map(str, out))

    def rec(n):
        if not n:
            return
        if kind == "Preorder":
            yield visit(n)
        yield from rec(n.left)
        if kind == "Inorder":
            yield visit(n)
        yield from rec(n.right)
        if kind == "Postorder":
            yield visit(n)

    if kind == "Level-order":
        q = deque([root]) if root else deque()
        while q:
            n = q.popleft()
            yield visit(n)
            if n.left:
                q.append(n.left)
            if n.right:
                q.append(n.right)
    else:
        yield from rec(root)
    yield {v: GREEN for v in out}, f"{kind} complete: " + " -> ".join(map(str, out))


# ------------------------------------------------------------ UI HELPERS ---
def make_button(parent, text, cmd, color=ACCENT):
    b = tk.Button(parent, text=text, command=cmd, bg=color, fg="white",
                  activebackground=lighten(color), activeforeground="white",
                  relief="flat", bd=0, padx=12, pady=5, font=(FONT, 10, "bold"),
                  cursor="hand2")
    b.pack(side="left", padx=4, pady=8)
    return b


def make_entry(parent, width=8):
    e = tk.Entry(parent, width=width, bg=CANVAS_BG, fg="white", insertbackground="white",
                 relief="flat", font=(FONT, 11), highlightthickness=1,
                 highlightbackground=BORDER, highlightcolor=ACCENT)
    e.pack(side="left", padx=4, pady=8, ipady=3)
    return e


def make_label(parent, text, color=MUTED, size=10, bold=False):
    lb = tk.Label(parent, text=text, bg=parent["bg"], fg=color,
                  font=(FONT, size, "bold" if bold else "normal"))
    lb.pack(side="left", padx=(10, 2))
    return lb


class StaticPage(tk.Frame):
    def __init__(self, app):
        super().__init__(app.content, bg=BG)
        self.app = app

    def stop(self):
        pass


class BasePage(tk.Frame):
    """Common layout: header, control bars, canvas, info bar + animation player."""

    def __init__(self, app, title, subtitle):
        super().__init__(app.content, bg=BG)
        self.app = app
        self.gen = None
        self.after_id = None
        self.paused = False
        self.msg = tk.StringVar(value="")
        self.cx = tk.StringVar(value="")
        self.speed = tk.IntVar(value=10)

        tk.Label(self, text=title, bg=BG, fg=TEXT, font=(FONT, 22, "bold")).pack(
            anchor="w", padx=24, pady=(16, 0))
        tk.Label(self, text=subtitle, bg=BG, fg=MUTED, font=(FONT, 11)).pack(
            anchor="w", padx=24, pady=(0, 8))
        self.controls = tk.Frame(self, bg=PANEL)
        self.controls.pack(fill="x", padx=24)
        self.controls2 = tk.Frame(self, bg=PANEL)
        self.controls2.pack(fill="x", padx=24)

        info = tk.Frame(self, bg=PANEL)
        info.pack(side="bottom", fill="x", padx=24, pady=(6, 14))
        self.desc = tk.Label(info, text="", bg=PANEL, fg=MUTED, font=(FONT, 10),
                             anchor="w")
        self.desc.pack(fill="x", padx=14, pady=(8, 0))
        tk.Label(info, textvariable=self.cx, bg=PANEL, fg=YELLOW,
                 font=(FONT, 11, "bold"), anchor="w").pack(fill="x", padx=14, pady=2)
        tk.Label(info, textvariable=self.msg, bg=PANEL, fg=TEXT, font=(FONT, 11),
                 anchor="w").pack(fill="x", padx=14, pady=(0, 8))

        self.canvas = tk.Canvas(self, bg=CANVAS_BG, highlightthickness=1,
                                highlightbackground=BORDER)
        self.canvas.pack(fill="both", expand=True, padx=24, pady=(6, 0))
        self.canvas.bind("<Configure>", lambda e: self.redraw())

    # ---- speed slider & player
    def add_speed(self, parent):
        make_label(parent, "Speed")
        tk.Scale(parent, from_=1, to=20, orient="horizontal", variable=self.speed,
                 length=100, bg=PANEL, fg="white", highlightthickness=0,
                 troughcolor=CANVAS_BG, showvalue=False).pack(side="left", padx=4)

    def delay(self):
        return max(25, 900 - self.speed.get() * 42)

    def play(self, gen):
        self.stop()
        self.gen = gen
        self._tick()

    def _tick(self):
        if self.gen is None or self.paused:
            return
        try:
            item = next(self.gen)
        except StopIteration:
            self.gen = None
            self.on_done()
            return
        self.on_frame(item)
        self.after_id = self.after(self.delay(), self._tick)

    def pause_toggle(self):
        if self.gen is None:
            return
        self.paused = not self.paused
        if self.paused:
            if self.after_id:
                self.after_cancel(self.after_id)
                self.after_id = None
        else:
            self._tick()

    def stop(self):
        if self.after_id:
            self.after_cancel(self.after_id)
        self.after_id, self.gen, self.paused = None, None, False

    def on_frame(self, item):
        pass

    def on_done(self):
        pass

    def redraw(self):
        pass

    def show_info(self, info):
        best, avg, worst, space, desc = info
        self.cx.set(f"Time -> Best: {best}    Average: {avg}    Worst: {worst}    |    Space: {space}")
        self.desc.config(text=desc)


# ----------------------------------------------------------------- PAGES ---
class SortingPage(BasePage):
    def __init__(self, app):
        super().__init__(app, "Sorting Algorithms",
                         "Watch how each algorithm rearranges the data step by step.")
        c = self.controls
        self.algo = tk.StringVar(value="Bubble Sort")
        self.size = tk.IntVar(value=25)
        self.arr, self.original, self.colors = [], [], {}
        make_label(c, "Algorithm")
        cb = ttk.Combobox(c, textvariable=self.algo, values=list(SORT_ALGOS),
                          state="readonly", width=15)
        cb.pack(side="left", padx=4)
        cb.bind("<<ComboboxSelected>>", lambda e: self.update_info())
        make_label(c, "Size")
        tk.Scale(c, from_=5, to=60, orient="horizontal", variable=self.size, length=100,
                 bg=PANEL, fg="white", highlightthickness=0, troughcolor=CANVAS_BG,
                 command=lambda v: self.generate()).pack(side="left", padx=4)
        self.add_speed(c)
        c2 = self.controls2
        make_button(c2, "New Array", self.generate, "#3b5bdb")
        make_button(c2, "▶ Start", self.start, "#12805c")
        make_button(c2, "⏯ Pause / Resume", self.pause_toggle, "#c4561f")
        make_button(c2, "↺ Reset", self.reset, "#a8791a")
        tk.Label(c2, text="Yellow = compare   Red = swap   Pink = pivot   Green = sorted",
                 bg=PANEL, fg=MUTED, font=(FONT, 9)).pack(side="right", padx=10)
        self.update_info()
        self.generate()

    def update_info(self):
        self.show_info(SORT_INFO[self.algo.get()])

    def generate(self):
        self.stop()
        self.arr = [random.randint(10, 100) for _ in range(self.size.get())]
        self.original = self.arr[:]
        self.colors = {}
        self.msg.set("New array generated. Press Start.")
        self.redraw()

    def reset(self):
        self.stop()
        self.arr = self.original[:]
        self.colors = {}
        self.msg.set("Array restored to its original order.")
        self.redraw()

    def start(self):
        self.msg.set(f"Running {self.algo.get()}...")
        self.play(SORT_ALGOS[self.algo.get()](self.arr))

    def on_frame(self, item):
        _, self.colors, text = item
        self.msg.set(text)
        self.redraw()

    def redraw(self):
        cv = self.canvas
        cv.delete("all")
        w, h, n = cv.winfo_width(), cv.winfo_height(), len(self.arr)
        if n == 0 or h < 80:
            return
        pad, mx = 20, max(self.arr)
        bw = (w - 2 * pad) / n
        for i, v in enumerate(self.arr):
            x1, x2 = pad + i * bw + 1, pad + (i + 1) * bw - 1
            y1 = h - 28 - (h - 60) * v / mx
            cv.create_rectangle(x1, y1, x2, h - 28, fill=self.colors.get(i, ACCENT), outline="")
            if n <= 30:
                cv.create_text((x1 + x2) / 2, h - 14, text=str(v), fill=MUTED, font=(FONT, 8))


class SearchingPage(BasePage):
    def __init__(self, app):
        super().__init__(app, "Searching Algorithms",
                         "Compare how Linear Search and Binary Search find a value.")
        c = self.controls
        self.algo = tk.StringVar(value="Linear Search")
        self.arr, self.colors = [], {}
        make_label(c, "Algorithm")
        cb = ttk.Combobox(c, textvariable=self.algo, values=list(SEARCH_ALGOS),
                          state="readonly", width=15)
        cb.pack(side="left", padx=4)
        cb.bind("<<ComboboxSelected>>", lambda e: self.algo_changed())
        make_label(c, "Target")
        self.entry = make_entry(c, 6)
        self.add_speed(c)
        c2 = self.controls2
        make_button(c2, "New Array", self.generate, "#3b5bdb")
        make_button(c2, "▶ Search", self.start, "#12805c")
        make_button(c2, "⏯ Pause / Resume", self.pause_toggle, "#c4561f")
        make_button(c2, "Pick Random Target", self.pick_target, "#a8791a")
        self.show_info(SEARCH_INFO[self.algo.get()])
        self.generate()

    def algo_changed(self):
        self.show_info(SEARCH_INFO[self.algo.get()])
        if self.algo.get() == "Binary Search":
            self.stop()
            self.arr.sort()
            self.colors = {}
            self.msg.set("Binary Search needs a sorted array, so the array was sorted.")
            self.redraw()

    def generate(self):
        self.stop()
        self.arr = random.sample(range(1, 100), 14)
        if self.algo.get() == "Binary Search":
            self.arr.sort()
        self.colors = {}
        self.msg.set("New array generated. Enter a target and press Search.")
        self.redraw()

    def pick_target(self):
        self.entry.delete(0, "end")
        self.entry.insert(0, str(random.choice(self.arr)))

    def start(self):
        try:
            t = int(self.entry.get())
        except ValueError:
            messagebox.showinfo("Target", "Please enter a whole number as target.")
            return
        if self.algo.get() == "Binary Search":
            self.arr.sort()
        self.colors = {}
        self.play(SEARCH_ALGOS[self.algo.get()](self.arr, t))

    def on_frame(self, item):
        self.colors, text = item
        self.msg.set(text)
        self.redraw()

    def redraw(self):
        cv = self.canvas
        cv.delete("all")
        w, h, n = cv.winfo_width(), cv.winfo_height(), len(self.arr)
        if n == 0:
            return
        bw = min(72, (w - 60) / n)
        x0 = (w - bw * n) / 2
        y = h / 2 - 30
        for i, v in enumerate(self.arr):
            x = x0 + i * bw
            fill = self.colors.get(i, PANEL2)
            cv.create_rectangle(x + 3, y, x + bw - 3, y + 60, fill=fill, outline=ACCENT, width=2)
            cv.create_text(x + bw / 2, y + 30, text=str(v), fill="white" if fill == PANEL2 else "#111",
                           font=(FONT, 12, "bold"))
            cv.create_text(x + bw / 2, y + 78, text=str(i), fill=MUTED, font=(FONT, 9))
        cv.create_text(w / 2, 30, fill=MUTED, font=(FONT, 10),
                       text="Yellow = checking   Blue = current range   Green = found")


class StackPage(BasePage):
    CAP = 8

    def __init__(self, app):
        super().__init__(app, "Stack  (LIFO)",
                         "Last In, First Out - the element pushed last is popped first.")
        self.items, self.hl = [], None
        c = self.controls
        make_label(c, "Value")
        self.entry = make_entry(c)
        make_button(c, "Push", self.push, "#12805c")
        make_button(c, "Pop", self.pop, "#c4561f")
        make_button(c, "Peek", self.peek, "#3b5bdb")
        make_button(c, "Clear", self.clear, "#a8791a")
        self.cx.set("Push: O(1)    Pop: O(1)    Peek: O(1)    Search: O(n)    |    Space: O(n)")
        self.desc.config(text="A stack only allows access to its top element.")
        self.msg.set("Stack is empty. Push a value to begin.")

    def value(self):
        s = self.entry.get().strip()
        self.entry.delete(0, "end")
        return s[:6] if s else str(random.randint(1, 99))

    def flash(self, idx):
        self.hl = idx
        self.redraw()
        self.after(800, self.unflash)

    def unflash(self):
        self.hl = None
        self.redraw()

    def push(self):
        if len(self.items) >= self.CAP:
            self.msg.set(f"Stack Overflow! Capacity is {self.CAP}.")
            return
        v = self.value()
        self.items.append(v)
        self.msg.set(f"push({v})  ->  O(1)")
        self.flash(len(self.items) - 1)

    def pop(self):
        if not self.items:
            self.msg.set("Stack Underflow! The stack is empty.")
            return
        v = self.items.pop()
        self.msg.set(f"pop()  ->  removed {v}  ->  O(1)")
        self.redraw()

    def peek(self):
        if not self.items:
            self.msg.set("Stack is empty - nothing to peek.")
            return
        self.msg.set(f"peek()  ->  top element is {self.items[-1]}  ->  O(1)")
        self.flash(len(self.items) - 1)

    def clear(self):
        self.items = []
        self.msg.set("Stack cleared.")
        self.redraw()

    def redraw(self):
        cv = self.canvas
        cv.delete("all")
        w, h = cv.winfo_width(), cv.winfo_height()
        bw = 180
        bh = min(40, (h - 70) / self.CAP)
        x1, base = (w - bw) / 2, h - 30
        top = base - self.CAP * bh - 8
        cv.create_line(x1 - 10, top, x1 - 10, base + 6, x1 + bw + 10, base + 6,
                       x1 + bw + 10, top, fill=MUTED, width=3)
        for i, v in enumerate(self.items):
            y2 = base - i * bh
            cv.create_rectangle(x1, y2 - bh + 4, x1 + bw, y2, outline=BORDER,
                                fill=YELLOW if self.hl == i else ACCENT, width=2)
            cv.create_text(x1 + bw / 2, y2 - bh / 2 + 2, text=v, font=(FONT, 12, "bold"),
                           fill="#111" if self.hl == i else "white")
            if i == len(self.items) - 1:
                cv.create_text(x1 + bw + 40, y2 - bh / 2 + 2, text="◀ TOP", fill=GREEN,
                               font=(FONT, 11, "bold"))
        if not self.items:
            cv.create_text(w / 2, h / 2, text="(empty stack)", fill=MUTED, font=(FONT, 13))


class QueuePage(BasePage):
    CAP = 10

    def __init__(self, app):
        super().__init__(app, "Queue  (FIFO)",
                         "First In, First Out - elements leave in the order they arrived.")
        self.items, self.hl = [], None
        c = self.controls
        make_label(c, "Value")
        self.entry = make_entry(c)
        make_button(c, "Enqueue", self.enqueue, "#12805c")
        make_button(c, "Dequeue", self.dequeue, "#c4561f")
        make_button(c, "Peek Front", self.peek, "#3b5bdb")
        make_button(c, "Clear", self.clear, "#a8791a")
        self.cx.set("Enqueue: O(1)    Dequeue: O(1)    Peek: O(1)    Search: O(n)    |    Space: O(n)")
        self.desc.config(text="Items are added at the rear and removed from the front.")
        self.msg.set("Queue is empty. Enqueue a value to begin.")

    value = StackPage.value
    flash = StackPage.flash
    unflash = StackPage.unflash

    def enqueue(self):
        if len(self.items) >= self.CAP:
            self.msg.set(f"Queue Overflow! Capacity is {self.CAP}.")
            return
        v = self.value()
        self.items.append(v)
        self.msg.set(f"enqueue({v})  ->  added at rear  ->  O(1)")
        self.flash(len(self.items) - 1)

    def dequeue(self):
        if not self.items:
            self.msg.set("Queue Underflow! The queue is empty.")
            return
        v = self.items.pop(0)
        self.msg.set(f"dequeue()  ->  removed {v} from the front  ->  O(1)")
        self.redraw()

    def peek(self):
        if not self.items:
            self.msg.set("Queue is empty - nothing to peek.")
            return
        self.msg.set(f"peek()  ->  front element is {self.items[0]}  ->  O(1)")
        self.flash(0)

    def clear(self):
        self.items = []
        self.msg.set("Queue cleared.")
        self.redraw()

    def redraw(self):
        cv = self.canvas
        cv.delete("all")
        w, h = cv.winfo_width(), cv.winfo_height()
        bw = min(80, (w - 160) / self.CAP)
        x0, y = (w - bw * self.CAP) / 2, h / 2 - 25
        cv.create_rectangle(x0 - 6, y - 8, x0 + bw * self.CAP + 6, y + 58, outline=MUTED, width=2)
        for i, v in enumerate(self.items):
            x = x0 + i * bw
            cv.create_rectangle(x + 3, y, x + bw - 3, y + 50, outline=BORDER, width=2,
                                fill=YELLOW if self.hl == i else ACCENT)
            cv.create_text(x + bw / 2, y + 25, text=v, font=(FONT, 12, "bold"),
                           fill="#111" if self.hl == i else "white")
        if self.items:
            cv.create_text(x0 + bw / 2, y + 85, text="▲ FRONT", fill=GREEN, font=(FONT, 11, "bold"))
            cv.create_text(x0 + (len(self.items) - 0.5) * bw, y + 110, text="▲ REAR", fill=ORANGE,
                           font=(FONT, 11, "bold"))
        else:
            cv.create_text(w / 2, y + 25, text="(empty queue)", fill=MUTED, font=(FONT, 13))
        cv.create_text(x0 - 6, y - 28, text="◀ Dequeue (out)", fill=RED, anchor="w", font=(FONT, 10))
        cv.create_text(x0 + bw * self.CAP + 6, y - 28, text="Enqueue (in) ◀", fill=GREEN,
                       anchor="e", font=(FONT, 10))


class LinkedListPage(BasePage):
    CAP = 7

    def __init__(self, app):
        super().__init__(app, "Singly Linked List",
                         "Nodes connected by pointers - each node stores a value and the next link.")
        self.items, self.colors = [], {}
        c = self.controls
        make_label(c, "Value")
        self.entry = make_entry(c)
        make_button(c, "Insert Head", self.insert_head, "#12805c")
        make_button(c, "Insert Tail", self.insert_tail, "#3b5bdb")
        make_button(c, "Delete Value", self.delete, "#c4561f")
        make_button(c, "Search", self.search, "#7a3cc9")
        make_button(c, "Reverse", self.reverse, "#a8791a")
        make_button(c, "Clear", self.clear, "#555555")
        self.add_speed(self.controls2)
        self.cx.set("Insert head: O(1)    Insert tail: O(n)    Delete: O(n)    Search: O(n)    Reverse: O(n)    |    Space: O(n)")
        self.desc.config(text="No random access: to reach a node you must walk from the head.")
        self.msg.set("List is empty. Insert a value to begin.")

    value = StackPage.value

    def full(self):
        if len(self.items) >= self.CAP:
            self.msg.set(f"List is full for this demo (max {self.CAP} nodes).")
            return True
        return False

    def insert_head(self):
        if self.full():
            return
        v = self.value()
        self.stop()
        self.items.insert(0, v)
        self.colors = {0: GREEN}
        self.msg.set(f"Inserted {v} at the head  ->  O(1)")
        self.redraw()

    def insert_tail(self):
        if self.full():
            return
        v = self.value()
        self.stop()
        self.items.append(v)
        self.colors = {len(self.items) - 1: GREEN}
        self.msg.set(f"Inserted {v} at the tail  ->  O(n) (walk to the end)")
        self.redraw()

    def delete(self):
        s = self.entry.get().strip()
        self.entry.delete(0, "end")
        if s in self.items:
            self.stop()
            self.items.remove(s)
            self.colors = {}
            self.msg.set(f"Deleted the first node with value {s}  ->  O(n)")
        else:
            self.msg.set(f"Value '{s}' not found in the list.")
        self.redraw()

    def search(self):
        s = self.entry.get().strip()
        if not s:
            return

        def gen():
            for i, v in enumerate(self.items):
                yield {i: YELLOW}, f"Visiting node {i} (value {v})"
                if v == s:
                    yield {i: GREEN}, f"Found {s} at node {i}"
                    return
            yield {}, f"{s} not found after visiting {len(self.items)} node(s)"

        self.play(gen())

    def reverse(self):
        self.stop()
        self.items.reverse()
        self.colors = {}
        self.msg.set("List reversed by flipping every pointer  ->  O(n) time, O(1) extra space")
        self.redraw()

    def clear(self):
        self.stop()
        self.items, self.colors = [], {}
        self.msg.set("List cleared.")
        self.redraw()

    def on_frame(self, item):
        self.colors, text = item
        self.msg.set(text)
        self.redraw()

    def redraw(self):
        cv = self.canvas
        cv.delete("all")
        w, h, n = cv.winfo_width(), cv.winfo_height(), len(self.items)
        if n == 0:
            cv.create_text(w / 2, h / 2, text="HEAD -> None", fill=MUTED, font=(FONT, 14))
            return
        slot = min(150, (w - 130) / n)
        nw, nh, x0, y = slot * 0.66, 58, 50, h / 2 - 29
        for i, v in enumerate(self.items):
            x = x0 + i * slot
            fill = self.colors.get(i, ACCENT)
            cv.create_rectangle(x, y, x + nw, y + nh, fill=fill, outline=BORDER, width=2)
            cv.create_line(x + nw * 0.68, y, x + nw * 0.68, y + nh, fill=BORDER, width=2)
            cv.create_text(x + nw * 0.34, y + nh / 2, text=v, font=(FONT, 12, "bold"),
                           fill="#111" if fill in (YELLOW, GREEN) else "white")
            cv.create_oval(x + nw * 0.84 - 4, y + nh / 2 - 4, x + nw * 0.84 + 4, y + nh / 2 + 4,
                           fill="white", outline="")
            cv.create_line(x + nw * 0.84, y + nh / 2, x + slot, y + nh / 2, arrow="last",
                           fill=MUTED, width=2)
            cv.create_text(x + nw / 2, y + nh + 16, text=f"[{i}]", fill=MUTED, font=(FONT, 9))
        cv.create_text(x0 + nw / 2, y - 18, text="HEAD", fill=GREEN, font=(FONT, 10, "bold"))
        cv.create_text(x0 + (n - 1) * slot + nw / 2, y - 18, text="TAIL", fill=ORANGE,
                       font=(FONT, 10, "bold"))
        cv.create_text(x0 + n * slot + 22, y + nh / 2, text="None", fill=RED, font=(FONT, 11, "bold"))


TREE_INFO = {
    T_BST: ("Insert / Search / Delete: O(log n) average, O(n) worst    Traversal: O(n)    |    Space: O(n)",
            "At most 2 children per node. Left subtree < node < right subtree. "
            "The shape depends on the insertion order (sorted input makes a skewed chain)."),
    T_STRICT: ("Search: O(log n)    Insert / Delete: O(n) (tree is rebuilt)    Traversal: O(n)    |    Space: O(n)",
               "Every node has exactly 0 or 2 children, never 1, so the node count is always odd. "
               "Values are added in pairs: the first one waits in the waiting slot."),
    T_AVL: ("Insert / Search / Delete: O(log n) always    Rotation: O(1)    Traversal: O(n)    |    Space: O(n)",
            "Self-balancing BST: the balance factor (left height - right height) of every node is -1, 0 or +1. "
            "Rotations LL, RR, LR, RL restore the balance."),
}


class TreePage(BasePage):
    def __init__(self, app):
        super().__init__(app, "Tree Visualizer",
                         "Pick a tree type, then insert, delete, search and traverse step by step.")
        self.root, self.colors = None, {}
        self.tree_type = tk.StringVar(value=T_BST)
        self.strict_vals, self.pending = [], None
        c = self.controls
        make_label(c, "Tree type")
        cb = ttk.Combobox(c, textvariable=self.tree_type, values=list(TREE_INFO),
                          state="readonly", width=25)
        cb.pack(side="left", padx=4)
        cb.bind("<<ComboboxSelected>>", lambda e: self.type_changed())
        make_label(c, "Value")
        self.entry = make_entry(c, 7)
        make_button(c, "Insert", self.insert, "#12805c")
        make_button(c, "Delete", self.delete, "#c4561f")
        make_button(c, "Search", self.search, "#7a3cc9")
        c2 = self.controls2
        for kind in ("Inorder", "Preorder", "Postorder", "Level-order"):
            make_button(c2, kind, lambda k=kind: self.traverse(k), "#a8791a")
        make_button(c2, "Random Tree", self.random_tree, "#3b5bdb")
        make_button(c2, "Sorted Demo", self.demo, "#0f8f94")
        make_button(c2, "Clear", self.clear, "#555555")
        make_button(c2, "⏯ Pause", self.pause_toggle, "#c4561f")
        self.add_speed(c2)
        self.show_type()
        self.msg.set("Tree is empty. Insert a number, press Random Tree, or try Sorted Demo.")

    @property
    def mode(self):
        return self.tree_type.get()

    def show_type(self):
        cx, desc = TREE_INFO[self.mode]
        self.cx.set(cx)
        self.desc.config(text=desc)

    def type_changed(self):
        self.stop()
        self.root, self.colors = None, {}
        self.strict_vals, self.pending = [], None
        self.show_type()
        self.msg.set(f"Switched to {self.mode}. The tree was cleared - insert a number to begin.")
        self.redraw()

    def stop(self):
        """Finish a running animation instantly so the tree is never left half-changed
        (for example in the middle of an AVL rotation)."""
        gen = self.gen
        super().stop()
        if gen is not None:
            for _ in gen:
                pass

    def number(self):
        try:
            v = int(self.entry.get())
        except ValueError:
            messagebox.showinfo("Value", "Please enter a whole number.")
            return None
        self.entry.delete(0, "end")
        return v

    def insert(self):
        v = self.number()
        if v is None:
            return
        self.stop()
        if self.mode == T_STRICT:
            self.strict_vals, self.pending, text, hl = strict_insert(self.strict_vals, self.pending, v)
            self.root = build_strict(self.strict_vals)
            self.colors = {x: GREEN for x in hl}
            self.msg.set(text)
            self.redraw()
        else:
            self.play(tree_insert_steps(self, v, self.mode == T_AVL))

    def delete(self):
        v = self.number()
        if v is None:
            return
        self.stop()
        if self.mode == T_STRICT:
            self.strict_vals, self.pending, text, hl = strict_delete(self.strict_vals, self.pending, v)
            self.root = build_strict(self.strict_vals)
            self.colors = {x: GREEN for x in hl}
            self.msg.set(text)
            self.redraw()
        else:
            self.play(tree_delete_steps(self, v, self.mode == T_AVL))

    def search(self):
        v = self.number()
        if v is None:
            return
        self.stop()
        if v == self.pending:
            self.msg.set(f"{v} is in the waiting slot - it is not part of the tree yet.")
            return
        self.play(bst_search(self.root, v))

    def traverse(self, kind):
        self.stop()
        if self.root is None:
            self.msg.set("Tree is empty.")
            return
        self.play(bst_traversal(self.root, kind))

    def load(self, vals):
        """Replace the tree with these values, without animation."""
        self.stop()
        self.root, self.colors = None, {}
        self.strict_vals, self.pending = [], None
        if self.mode == T_STRICT:
            self.strict_vals = sorted(vals)
            self.root = build_strict(self.strict_vals)
        else:
            for v in vals:
                for _ in tree_insert_steps(self, v, self.mode == T_AVL):
                    pass
        self.redraw()

    def random_tree(self):
        self.load(random.sample(range(1, 100), 7))
        self.msg.set(f"Random {self.mode} with 7 nodes created.")

    def demo(self):
        self.load([10, 20, 30, 40, 50, 60, 70])
        self.msg.set({
            T_BST: "Sorted input 10..70 makes a skewed BST (height 7, like a linked list). "
                   "Switch to AVL Tree and try again.",
            T_STRICT: "Values 10..70 built into a strictly binary tree: every node has 0 or 2 children.",
            T_AVL: "Same sorted input 10..70, but rotations keep the AVL tree balanced (height 3).",
        }[self.mode])

    def clear(self):
        self.stop()
        self.root, self.colors = None, {}
        self.strict_vals, self.pending = [], None
        self.msg.set("Tree cleared.")
        self.redraw()

    def on_frame(self, item):
        self.colors, text = item
        self.msg.set(text)
        self.redraw()

    def redraw(self):
        cv = self.canvas
        cv.delete("all")
        w, h = cv.winfo_width(), cv.winfo_height()
        if self.pending is not None:
            cv.create_text(w - 14, 14, anchor="ne", fill=ORANGE, font=(FONT, 10, "bold"),
                           text=f"Waiting slot: {self.pending}   (insert one more value to pair it)")
        if self.root is None:
            cv.create_text(w / 2, h / 2, text="(empty tree)", fill=MUTED, font=(FONT, 13))
            return
        order, depth, sub = [], {}, {}

        def walk(n, d):
            if n is None:
                return 0
            lh = walk(n.left, d + 1)
            depth[n] = d
            order.append(n)
            rh = walk(n.right, d + 1)
            sub[n] = (lh, rh)
            return 1 + max(lh, rh)

        height = walk(self.root, 0)
        strict = all((n.left is None) == (n.right is None) for n in order)
        balanced = all(abs(a - b) <= 1 for a, b in sub.values())
        lvl = min(80, (h - 120) / max(height - 1, 1))
        pos = {n: (40 + (w - 80) * (i + 0.5) / len(order), 50 + depth[n] * lvl)
               for i, n in enumerate(order)}
        for n in order:
            for ch in (n.left, n.right):
                if ch:
                    cv.create_line(*pos[n], *pos[ch], fill=BORDER, width=2)
        for n in order:
            x, y = pos[n]
            fill = self.colors.get(n.val, ACCENT)
            cv.create_oval(x - 20, y - 20, x + 20, y + 20, fill=fill, outline=BLUE, width=2)
            cv.create_text(x, y, text=str(n.val), font=(FONT, 11, "bold"),
                           fill="#111" if fill in (YELLOW, GREEN, ORANGE) else "white")
            if self.mode == T_AVL:
                bf = sub[n][0] - sub[n][1]
                cv.create_text(x, y - 31, text=f"bf={bf}", font=(FONT, 8, "bold"),
                               fill=GREEN if abs(bf) <= 1 else RED)
        cv.create_text(14, h - 14, anchor="w", fill=MUTED, font=(FONT, 10),
                       text=f"Nodes: {len(order)}    Height: {height}    "
                            f"Strictly binary: {'Yes' if strict else 'No'}    "
                            f"Balanced (|balance factor| <= 1): {'Yes' if balanced else 'No'}")


class GraphPage(BasePage):
    def __init__(self, app):
        super().__init__(app, "Graph Traversals",
                         "Breadth-First Search (queue) and Depth-First Search (stack).")
        self.colors = {}
        self.algo = tk.StringVar(value="BFS")
        self.start_node = tk.StringVar(value="A")
        c = self.controls
        make_label(c, "Algorithm")
        ttk.Combobox(c, textvariable=self.algo, values=["BFS", "DFS"], state="readonly",
                     width=6).pack(side="left", padx=4)
        make_label(c, "Start node")
        ttk.Combobox(c, textvariable=self.start_node, values=list(GRAPH_NODES), state="readonly",
                     width=4).pack(side="left", padx=4)
        self.add_speed(c)
        make_button(self.controls2, "▶ Start", self.start, "#12805c")
        make_button(self.controls2, "⏯ Pause / Resume", self.pause_toggle, "#c4561f")
        make_button(self.controls2, "↺ Reset", self.reset, "#a8791a")
        self.cx.set("BFS and DFS  ->  Time: O(V + E)    |    Space: O(V)")
        self.desc.config(text="Orange = current node   Blue = waiting in queue/stack   Green = visited")
        self.msg.set("Choose an algorithm and a start node, then press Start.")

    def start(self):
        fn = bfs if self.algo.get() == "BFS" else dfs
        self.play(fn(self.start_node.get()))

    def reset(self):
        self.stop()
        self.colors = {}
        self.msg.set("Graph reset.")
        self.redraw()

    def on_frame(self, item):
        self.colors, text = item
        self.msg.set(text)
        self.redraw()

    def redraw(self):
        cv = self.canvas
        cv.delete("all")
        w, h = cv.winfo_width(), cv.winfo_height()
        pos = {n: (40 + (w - 80) * x, 40 + (h - 80) * y) for n, (x, y) in GRAPH_NODES.items()}
        for u, v in GRAPH_EDGES:
            cv.create_line(*pos[u], *pos[v], fill="#4b4391", width=2)
        for n, (x, y) in pos.items():
            fill = self.colors.get(n, PANEL2)
            cv.create_oval(x - 24, y - 24, x + 24, y + 24, fill=fill, outline=ACCENT, width=2)
            cv.create_text(x, y, text=n, font=(FONT, 13, "bold"),
                           fill="#111" if fill in (YELLOW, GREEN, ORANGE, BLUE) else "white")


class ComplexityPage(StaticPage):
    def __init__(self, app):
        super().__init__(app)
        tk.Label(self, text="Time & Space Complexity", bg=BG, fg=TEXT,
                 font=(FONT, 22, "bold")).pack(anchor="w", padx=24, pady=(16, 0))
        tk.Label(self, text="Quick reference for every algorithm and data structure in this app.",
                 bg=BG, fg=MUTED, font=(FONT, 11)).pack(anchor="w", padx=24, pady=(0, 10))
        cols = ("Category", "Algorithm / Operation", "Best", "Average", "Worst", "Space")
        frame = tk.Frame(self, bg=BG)
        frame.pack(fill="both", expand=True, padx=24, pady=(0, 18))
        tree = ttk.Treeview(frame, columns=cols, show="headings")
        for col, wd in zip(cols, (150, 250, 100, 100, 100, 90)):
            tree.heading(col, text=col)
            tree.column(col, width=wd, anchor="w" if col in cols[:2] else "center")
        rows = []
        rows += [("Sorting", k, *v[:4]) for k, v in SORT_INFO.items()]
        rows += [("Searching", k, *v[:4]) for k, v in SEARCH_INFO.items()]
        rows += [
            ("Stack", "Push / Pop / Peek", "O(1)", "O(1)", "O(1)", "O(n)"),
            ("Stack", "Search", "O(1)", "O(n)", "O(n)", "O(n)"),
            ("Queue", "Enqueue / Dequeue / Peek", "O(1)", "O(1)", "O(1)", "O(n)"),
            ("Linked List", "Insert at head", "O(1)", "O(1)", "O(1)", "O(n)"),
            ("Linked List", "Insert at tail / Delete / Search", "O(1)", "O(n)", "O(n)", "O(n)"),
            ("BST", "Insert / Search / Delete", "O(1)", "O(log n)", "O(n)", "O(n)"),
            ("Strict Binary Tree", "Search", "O(1)", "O(log n)", "O(n)", "O(n)"),
            ("Strict Binary Tree", "Insert / Delete (rebuild)", "O(n)", "O(n)", "O(n)", "O(n)"),
            ("AVL Tree", "Insert / Search / Delete", "O(1)", "O(log n)", "O(log n)", "O(n)"),
            ("AVL Tree", "Rotation (LL, RR, LR, RL)", "O(1)", "O(1)", "O(1)", "O(1)"),
            ("Trees", "Inorder / Preorder / Postorder / Level", "O(n)", "O(n)", "O(n)", "O(h)"),
            ("Graph", "BFS", "O(V + E)", "O(V + E)", "O(V + E)", "O(V)"),
            ("Graph", "DFS", "O(V + E)", "O(V + E)", "O(V + E)", "O(V)"),
        ]
        for r in rows:
            tree.insert("", "end", values=r)
        sb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")


class AboutPage(StaticPage):
    def __init__(self, app):
        super().__init__(app)
        tk.Label(self, text="About DS Visualizer", bg=BG, fg=TEXT,
                 font=(FONT, 22, "bold")).pack(anchor="w", padx=24, pady=(16, 8))
        text = (
            "DS Visualizer is an educational Data Structures & Algorithms project\n"
            "built with Python and Tkinter.\n\n"
            "Included topics:\n"
            "   •  Sorting: Bubble, Selection, Insertion, Merge, Quick\n"
            "   •  Searching: Linear, Binary\n"
            "   •  Data structures: Stack, Queue, Singly Linked List\n"
            "   •  Trees: Binary Search Tree, Strictly Binary Search Tree, AVL Tree\n"
            "   •  Graphs: BFS and DFS\n"
            "   •  Time and space complexity for every operation\n\n"
            "How it works:\n"
            "   Every algorithm is written as a Python generator. Each 'yield' is one\n"
            "   animation frame, so you can read the real algorithm code and see it run\n"
            "   step by step on screen."
        )
        tk.Label(self, text=text, bg=BG, fg=MUTED, font=(FONT, 12), justify="left").pack(
            anchor="w", padx=24)


# ------------------------------------------------------------- DASHBOARD ---
class HeroArt(tk.Canvas):
    def __init__(self, master):
        super().__init__(master, bg=BG, highlightthickness=0, height=190, width=460)
        self.bind("<Configure>", lambda e: self.draw())

    def draw(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        round_rect(self, w * 0.26, 10, w * 0.84, h - 42, 14, fill="#1b1458", outline=ACCENT, width=2)
        round_rect(self, w * 0.19, h - 42, w * 0.91, h - 24, 8, fill="#3a2f8f", outline="")
        nodes = {"r": (0.55, 40), "a": (0.45, 78), "b": (0.65, 78),
                 "c": (0.39, 116), "d": (0.51, 116), "e": (0.59, 116), "f": (0.71, 116)}
        edges = [("r", "a"), ("r", "b"), ("a", "c"), ("a", "d"), ("b", "e"), ("b", "f")]
        for u, v in edges:
            self.create_line(nodes[u][0] * w, nodes[u][1], nodes[v][0] * w, nodes[v][1],
                             fill=BLUE, width=2)
        for x, y in nodes.values():
            self.create_oval(x * w - 9, y - 9, x * w + 9, y + 9, fill="#59c8ff", outline="white")
        for text, x, y in (("Arrays", 0.09, 40), ("Linked List", 0.07, 90), ("Trees", 0.10, 140),
                           ("Graphs", 0.94, 30), ("Sorting", 0.94, 80), ("Searching", 0.92, 130)):
            tw = len(text) * 4 + 22
            round_rect(self, x * w - tw, y - 14, x * w + tw, y + 14, 8, fill=PANEL2, outline=ACCENT)
            self.create_text(x * w, y, text=text, fill="white", font=(FONT, 9, "bold"))


class DashboardPage(StaticPage):
    CATEGORIES = [
        ("Sorting", "Bubble, Selection, Insertion, Merge, Quick", "#2b59d9", "📊", "Sorting"),
        ("Searching", "Linear & Binary Search", "#c4561f", "🔍", "Searching"),
        ("Stack", "LIFO operations: push, pop, peek", "#12805c", "📚", "Stack"),
        ("Queue", "FIFO operations: enqueue, dequeue", "#3b5bdb", "👥", "Queue"),
        ("Linked List", "Insert, delete, search, reverse", "#7a3cc9", "🔗", "Linked List"),
        ("Trees", "BST, Strictly Binary & AVL trees", "#b5307a", "🌳", "Trees"),
        ("Graphs", "BFS and DFS traversals", "#0f8f94", "🕸", "Graphs"),
        ("Complexity", "Time & space cheat sheet", "#a8791a", "⭐", "Complexity"),
    ]

    def __init__(self, app):
        super().__init__(app)
        # ---- hero
        hero = tk.Frame(self, bg=BG)
        hero.pack(fill="x", padx=24, pady=(16, 4))
        left = tk.Frame(hero, bg=BG)
        left.pack(side="left", anchor="n")
        tk.Label(left, text="Data Structures &", bg=BG, fg=TEXT, font=(FONT, 28, "bold")).pack(anchor="w")
        row = tk.Frame(left, bg=BG)
        row.pack(anchor="w")
        tk.Label(row, text="Algorithms ", bg=BG, fg=TEXT, font=(FONT, 28, "bold")).pack(side="left")
        tk.Label(row, text="Visualizer", bg=BG, fg="#a67bff", font=(FONT, 28, "bold")).pack(side="left")
        tk.Label(left, text="Interactive step-by-step visualizations to master\nDSA concepts with ease.",
                 bg=BG, fg=MUTED, font=(FONT, 12), justify="left").pack(anchor="w", pady=(6, 10))
        tk.Button(left, text="▶  Start Exploring  →", bg=ACCENT, fg="white", relief="flat",
                  activebackground=lighten(ACCENT), activeforeground="white", cursor="hand2",
                  font=(FONT, 11, "bold"), padx=18, pady=8,
                  command=lambda: app.show("Sorting")).pack(anchor="w")
        HeroArt(hero).pack(side="right", fill="x", expand=True, padx=(20, 0))

        # ---- stats
        stats = tk.Frame(self, bg=BG)
        stats.pack(fill="x", padx=24, pady=8)
        for i, (label, value, icon, color) in enumerate((
                ("Total Topics", "8", "📖", "#5b3fd1"), ("Data Structures", "4", "🧱", "#12805c"),
                ("Algorithms", "13", "⚙", "#c4561f"), ("Practice Sessions", "∞", "🏆", "#a8791a"))):
            stats.columnconfigure(i, weight=1, uniform="s")

            def content(cv, w, h, label=label, value=value, icon=icon, color=color):
                round_rect(cv, 14, h / 2 - 24, 62, h / 2 + 24, 10, fill=color, outline="")
                cv.create_text(38, h / 2, text=icon, font=("Segoe UI Emoji", 18), fill="white")
                cv.create_text(76, h / 2 - 14, text=label, anchor="w", fill=MUTED, font=(FONT, 10))
                cv.create_text(76, h / 2 + 12, text=value, anchor="w", fill="white", font=(FONT, 22, "bold"))

            RoundCard(stats, PANEL, content, height=76).grid(row=0, column=i, sticky="ew", padx=5)

        # ---- categories
        box = tk.Frame(self, bg=PANEL, highlightthickness=1, highlightbackground=BORDER)
        box.pack(fill="x", padx=24, pady=6)
        head = tk.Frame(box, bg=PANEL)
        head.pack(fill="x", padx=14, pady=(10, 4))
        tk.Label(head, text="▦  DSA Categories", bg=PANEL, fg=TEXT, font=(FONT, 13, "bold")).pack(side="left")
        link = tk.Label(head, text="Explore All →", bg=PANEL, fg="#a67bff", cursor="hand2", font=(FONT, 10))
        link.pack(side="right")
        link.bind("<Button-1>", lambda e: app.show("Sorting"))
        grid = tk.Frame(box, bg=PANEL)
        grid.pack(fill="x", padx=10, pady=(0, 10))
        for i, (title, sub, color, icon, page) in enumerate(self.CATEGORIES):
            grid.columnconfigure(i % 4, weight=1, uniform="c")

            def content(cv, w, h, title=title, sub=sub, icon=icon):
                cv.create_text(16, h / 2, text=icon, anchor="w", font=("Segoe UI Emoji", 20), fill="white")
                cv.create_text(58, h / 2 - 12, text=title, anchor="w", fill="white", font=(FONT, 12, "bold"))
                cv.create_text(58, h / 2 + 10, text=sub, anchor="w", fill="#e6e2ff", font=(FONT, 8),
                               width=max(60, w - 100))
                cv.create_text(w - 14, h / 2, text="➜", anchor="e", fill="white", font=(FONT, 12))

            RoundCard(grid, color, content, command=lambda p=page: app.show(p), parent_bg=PANEL,
                      height=70, outline="").grid(row=i // 4, column=i % 4, sticky="ew", padx=5, pady=5)

        # ---- bottom row
        bottom = tk.Frame(self, bg=BG)
        bottom.pack(fill="both", expand=True, padx=24, pady=(6, 12))
        bottom.columnconfigure(0, weight=3, uniform="b")
        bottom.columnconfigure(1, weight=2, uniform="b")

        def quick(cv, w, h):
            cv.create_text(18, 20, text="⚡ Quick Start Guide", anchor="w", fill="white", font=(FONT, 12, "bold"))
            steps = (("Choose a Topic", "Pick any DSA topic."), ("Explore Steps", "See step-by-step animation."),
                     ("Practice & Learn", "Try your own inputs."))
            for i, (t, s) in enumerate(steps):
                cx = w * (i + 0.5) / 3
                cv.create_oval(cx - 13, 44, cx + 13, 70, fill=ACCENT, outline="")
                cv.create_text(cx, 57, text=str(i + 1), fill="white", font=(FONT, 11, "bold"))
                cv.create_text(cx, 86, text=t, fill="white", font=(FONT, 10, "bold"))
                cv.create_text(cx, 104, text=s, fill=MUTED, font=(FONT, 8))
                if i < 2:
                    cv.create_text(w * (i + 1) / 3, 57, text="→", fill="#a67bff", font=(FONT, 14))

        RoundCard(bottom, PANEL, quick, height=120).grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        def features(cv, w, h):
            cv.create_text(18, 20, text="★ Key Features", anchor="w", fill="white", font=(FONT, 12, "bold"))
            items = ("Interactive Visualizations", "Multiple Algorithms", "Step-by-Step Execution",
                     "Time & Space Complexity", "Modern Dark UI", "Beginner Friendly")
            for i, t in enumerate(items):
                x, y = 20 + (i % 2) * (w / 2 - 6), 48 + (i // 2) * 24
                cv.create_text(x, y, text="✔", anchor="w", fill=GREEN, font=(FONT, 10, "bold"))
                cv.create_text(x + 20, y, text=t, anchor="w", fill="white", font=(FONT, 9))

        RoundCard(bottom, PANEL, features, height=120).grid(row=0, column=1, sticky="nsew", padx=(6, 0))


# ------------------------------------------------------------------- APP ---
class App(tk.Tk):
    NAV = [("Dashboard", "🏠", DashboardPage), ("Sorting", "📊", SortingPage),
           ("Searching", "🔍", SearchingPage), ("Stack", "📚", StackPage),
           ("Queue", "👥", QueuePage), ("Linked List", "🔗", LinkedListPage),
           ("Trees", "🌳", TreePage), ("Graphs", "🕸", GraphPage),
           ("Complexity", "⏱", ComplexityPage), ("About", "ℹ", AboutPage)]

    def __init__(self):
        super().__init__()
        self.title("DS Visualizer - Data Structures & Algorithms Visualizer")
        self.geometry("1280x780")
        self.minsize(1100, 700)
        self.configure(bg=BG)
        self.setup_style()
        self.factories = {n: cls for n, _, cls in self.NAV}
        self.pages, self.current, self.nav_labels = {}, None, {}

        side = tk.Frame(self, bg=SIDEBAR, width=230)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        tk.Label(side, text="DS", bg=SIDEBAR, fg="#a67bff", font=(FONT, 34, "bold italic")).pack(pady=(18, 0))
        tk.Label(side, text="DS Visualizer", bg=SIDEBAR, fg="white", font=(FONT, 15, "bold")).pack()
        tk.Label(side, text="Learn • Visualize • Explore", bg=SIDEBAR, fg=MUTED,
                 font=(FONT, 9)).pack(pady=(0, 16))
        for name, icon, _ in self.NAV:
            lb = tk.Label(side, text=f"  {icon}   {name}", bg=SIDEBAR, fg="white", anchor="w",
                          font=(FONT, 11), padx=12, pady=8, cursor="hand2")
            lb.pack(fill="x", padx=12, pady=2)
            lb.bind("<Button-1>", lambda e, n=name: self.show(n))
            lb.bind("<Enter>", lambda e, l=lb, n=name: l.config(bg=PANEL2) if n != self.active else None)
            lb.bind("<Leave>", lambda e, l=lb, n=name: l.config(bg=SIDEBAR) if n != self.active else None)
            self.nav_labels[name] = lb
        ex = tk.Label(side, text="  ⏻   Exit", bg=SIDEBAR, fg="white", anchor="w", font=(FONT, 11),
                      padx=12, pady=8, cursor="hand2")
        ex.pack(fill="x", padx=12, pady=2)
        ex.bind("<Button-1>", lambda e: self.destroy())
        tk.Label(side, text="🎓  Learn Today...\n     Build Better Tomorrow", bg=PANEL, fg="white",
                 font=(FONT, 9), justify="left", pady=12).pack(side="bottom", fill="x", padx=12, pady=14)

        self.content = tk.Frame(self, bg=BG)
        self.content.pack(side="left", fill="both", expand=True)
        self.active = None
        self.show("Dashboard")

    def setup_style(self):
        st = ttk.Style(self)
        st.theme_use("clam")
        st.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground="white",
                     rowheight=30, borderwidth=0, font=(FONT, 10))
        st.configure("Treeview.Heading", background=PANEL2, foreground="white",
                     font=(FONT, 10, "bold"), relief="flat")
        st.map("Treeview", background=[("selected", ACCENT)])
        st.configure("TCombobox", fieldbackground=CANVAS_BG, background=PANEL2,
                     foreground="white", arrowcolor="white", bordercolor=BORDER)
        st.map("TCombobox", fieldbackground=[("readonly", CANVAS_BG)],
               foreground=[("readonly", "white")])
        self.option_add("*TCombobox*Listbox.background", PANEL)
        self.option_add("*TCombobox*Listbox.foreground", "white")
        self.option_add("*TCombobox*Listbox.selectBackground", ACCENT)

    def show(self, name):
        if self.current is not None:
            self.current.stop()
            self.current.pack_forget()
        if name not in self.pages:
            self.pages[name] = self.factories[name](self)
        self.current = self.pages[name]
        self.current.pack(fill="both", expand=True)
        self.active = name
        for n, lb in self.nav_labels.items():
            lb.config(bg=ACCENT if n == name else SIDEBAR)


if __name__ == "__main__":
    App().mainloop()