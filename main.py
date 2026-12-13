"""Minimum spanning tree weight, solved the fast way in plain Python.

The graph arrives as one text file: a first line ``n m`` and then ``m``
lines of ``u v w``.  The answer is the total weight of a minimum
spanning tree, or -1 when the graph falls apart into pieces.

Speed here is mostly parsing and sorting, so the whole file is read as
bytes and split into tokens by C code, and the tokens become exact
Python ints through ``map(int, ...)`` -- weights run up to 2**62 - 1,
where floats would start rounding neighbours together.  Each edge is
then packed into a single integer, ``w << 32 | u << 16 | v`` (vertex
numbers stay under 50,000, so 16 bits each is plenty), because sorting
a list of plain ints beats sorting tuples and the weight falls back
out with one shift.  Kruskal walks the sorted edges with an inlined
union-find -- path halving plus union by size -- and stops the moment
the tree has its n - 1 edges, leaving the heavy tail untouched.
"""

import os


def solve(data):
    nums = list(map(int, data.split()))
    n, m = nums[0], nums[1]
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    edges = [(w << 32) | (u << 16) | v
             for w, u, v in zip(nums[4::3], nums[2::3], nums[3::3])]
    edges.sort()
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for e in edges:
        u = (e >> 16) & 65535
        v = e & 65535
        while parent[u] != u:
            parent[u] = parent[parent[u]]
            u = parent[u]
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        if u != v:
            if size[u] < size[v]:
                u, v = v, u
            parent[v] = u
            size[u] += size[v]
            total += e >> 32
            taken += 1
            if taken == need:
                return total
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        answer = solve(fh.read())
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
