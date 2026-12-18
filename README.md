[![make.fun competition](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![make.fun rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/mattchen1029/futoshiki-blitz-solver-20261218/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![make.fun reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/mattchen1029/futoshiki-blitz-solver-20261218/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

# Futoshiki Blitz: Fastest Inequality Grid Solver

`main.py` (Python 3.13, standard library only) reads a batch of Futoshiki puzzles from `/input/<id>.in` and writes the solved grids to `/output/<id>.out`.

Domains are bitmasks. A work queue propagates every shrinkage: a singleton value leaves its row and column, each inequality `a < b` trims `a` below `b`'s largest remaining value and `b` above `a`'s smallest, hidden singles in rows and columns are assigned, and longest inequality chains give static bounds. Search branches on the open cell with the fewest remaining values (MRV), copying the small domain list.

Run locally with `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` set, or in the grader layout with `/input` and `/output`.

Entry for the [make.fun bounty](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989).
