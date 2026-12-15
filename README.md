# Minimum Vertex Cover: Fast Exact Graph Kernel

[![make.fun bounty](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/Leon-6688/vertex-cover-kernel/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/Leon-6688/vertex-cover-kernel/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Exact minimum vertex cover sizes for batches of up to 64 graphs of up to
40 vertices, in pure Python (standard library only). Entry for the
[make.fun bounty](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd).

## How it works

`main.py` reads the batch from the input directory (`MAKEFUN_INPUT_DIR`,
falling back to `/input`) and writes one answer per graph to the output
directory (`MAKEFUN_OUTPUT_DIR`, falling back to `/output`).

Each graph is split into connected components, which are solved apart.
Per component it picks one of two exact bitmask searches:

- **Very sparse components** — branch and bound for a maximum independent
  set (minimum vertex cover = n − α), with isolated-vertex and leaf
  reductions and branching on a highest-degree vertex.
- **Everything else** — branch and bound for a maximum clique of the
  complement graph, bounded by a greedy colouring of the candidates
  (each colour class is a clique of the original graph, so it contributes
  at most one vertex). When degrees vary a lot, vertices are renumbered
  by ascending degree first so the colouring stays tight.

Duplicate edges are absorbed by the adjacency bitmasks, so repeated or
reversed edge lines need no special handling.

## License

MIT — see [LICENSE](LICENSE).
