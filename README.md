# Fastest Python 3.13 Maze Shortest-Path Solver

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/jackrichies/maze-solver-py/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/jackrichies/maze-solver-py/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

A Python 3.13 program (`main.py`, standard library only) that reads the
mazes in `/input/<id>.in` — several grid mazes per file, separated by one
empty line — and writes one answer per maze to `/output/<id>.out`: the
number of moves in a shortest path from `S` to `E`, or `-1` when `E`
cannot be reached. `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` override
the input and output directories.

## Approach

One algorithm does not win every maze shape, so the solver picks per
maze from the wall share and size, with bounded-work fallbacks:

- No walls: the Manhattan distance is the answer.
- Sparse to medium walls: A* with a Manhattan heuristic and a two-bucket
  queue (neighbour `f` values are only `f` or `f + 2`), aborted early
  when the detour or pop count shows the heuristic is being misled.
- Very sparse walls (wall lines, rectangles): breadth-first search over
  the whole grid at once with Python integers as bit sets.
- Dense walls (perfect and looped mazes): bidirectional BFS over a
  padded byte grid, expanding the smaller frontier; a sustained narrow
  frontier means a corridor, so it restarts as a plain level BFS.

Every path is exact; the fallbacks only change which exact search runs.
