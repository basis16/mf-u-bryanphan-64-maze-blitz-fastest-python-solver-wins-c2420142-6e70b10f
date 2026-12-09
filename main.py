#!/usr/bin/env python3
"""Fastest-possible Python 3.13 stdlib-only batch maze solver.

Reads a batch of mazes and writes the shortest-path length (fewest steps)
from 'S' to 'E' for each, or -1 when 'E' is unreachable.

I/O modes
---------
* File mode (grading): when /input contains a ``*.in`` file, that file is
  read and the answers are written to ``/output/<id>.out``.
* Stream mode (sample check): otherwise stdin is read and the answers are
  written to stdout.

Input format: first line T, then per maze a line ``R C`` followed by R lines
of exactly C characters ('.', '#', 'S', 'E'). Output: T lines, one integer
per maze.

Speed design: the grid is flattened into a single bytearray padded with a
one-cell wall border, so neighbour lookups need no bounds checks. The BFS
works on flat integer indices only (no (row, col) tuples, no dicts, no sets
in the hot loop) and expands layer by layer with a plain list used as a
queue plus a head pointer.
"""

import os
import sys

WALL = 35  # ord('#')


def solve_all(data):
    """Solve every maze in the raw input bytes; return a list of ints."""
    tokens = data.split()
    if not tokens:
        return []
    t = int(tokens[0])
    pos = 1
    out = []
    for _ in range(t):
        r = int(tokens[pos])
        c = int(tokens[pos + 1])
        pos += 2
        rows = tokens[pos:pos + r]
        pos += r
        out.append(_solve_one(rows, r, c))
    return out


def _solve_one(rows, r, c):
    w = c + 2  # padded row width
    n = (r + 2) * w
    grid = bytearray(b'#' * n)
    start = -1
    end = -1
    for i in range(r):
        row = rows[i]
        base = (i + 1) * w + 1
        grid[base:base + c] = row
        s = row.find(b'S')
        if s >= 0:
            start = base + s
        e = row.find(b'E')
        if e >= 0:
            end = base + e

    # Visited cells are marked by writing a wall into the grid itself, so the
    # search needs no separate seen array: a neighbour is usable exactly
    # when its byte is not '#'.
    grid[start] = WALL
    q = [start]
    append = q.append
    head = 0
    dist = 0
    while head < len(q):
        dist += 1
        stop = len(q)
        while head < stop:
            cur = q[head]
            head += 1
            nb = cur - 1
            if grid[nb] != WALL:
                if nb == end:
                    return dist
                grid[nb] = WALL
                append(nb)
            nb = cur + 1
            if grid[nb] != WALL:
                if nb == end:
                    return dist
                grid[nb] = WALL
                append(nb)
            nb = cur - w
            if grid[nb] != WALL:
                if nb == end:
                    return dist
                grid[nb] = WALL
                append(nb)
            nb = cur + w
            if grid[nb] != WALL:
                if nb == end:
                    return dist
                grid[nb] = WALL
                append(nb)
    return -1


def main():
    in_dir = '/input'
    out_dir = '/output'
    in_file = None
    if os.path.isdir(in_dir):
        for name in os.listdir(in_dir):
            if name.endswith('.in'):
                in_file = os.path.join(in_dir, name)
                break
    if in_file is not None:
        with open(in_file, 'rb') as f:
            data = f.read()
        answers = solve_all(data)
        stem = os.path.basename(in_file)[:-3]  # strip '.in'
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, stem + '.out'), 'wb') as f:
            f.write(('\n'.join(map(str, answers)) + '\n').encode())
    else:
        data = sys.stdin.buffer.read()
        answers = solve_all(data)
        sys.stdout.write('\n'.join(map(str, answers)))
        if answers:
            sys.stdout.write('\n')


if __name__ == '__main__':
    main()
