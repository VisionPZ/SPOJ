# EN — Entrapment (SPOJ)

https://www.spoj.com/problems/EN

## Problem

A convoy travels from Kashyyyk (planet 1) to Alderaan (planet n) through a network of interplanetary connections. The connections are one-way paths. General Grievous wants to capture a single planet (other than Kashyyyk) that lies on every possible route from Kashyyyk to Alderaan, so he can intercept the convoy. Among all such planets, pick the one closest to Kashyyyk (the first unavoidable stop). If no such planet exists, output the destination planet (Alderaan).

**Input:** An integer T of test cases. Each case: n m, then m pairs u v describing a directed edge from planet u to v.

**Output:** One integer per test case — the index of the required planet.

| Constraint | Limit |
|---|---|
| Planets | 2 ≤ n ≤ 300 |
| Connections | m ≤ 1000 |
| Time | 6 s |
| Memory | 1536 MB |

## Idea

The planet closest to Kashyyyk that lies on all paths to Alderaan is the **immediate dominator** of Kashyyyk in the reverse graph rooted at Alderaan. It is like finding the first fork in a river where all water must pass through one narrow channel.

Reverse every edge so the graph runs from Alderaan back toward Kashyyyk. Build the **dominator tree** of this reversed graph (Lengauer–Tarjan, O((n + m) α(n))). The immediate dominator of planet 1 is exactly the planet Grievous should capture.

## Why It Works

1. In a flow graph with source s, vertex d **dominates** vertex v if every path from s to v goes through d.
2. Reverse all edges so Alderaan becomes the source. Now a vertex d that dominates Kashyyyk (planet 1) in this reversed graph corresponds to a vertex that lies on **every forward path** from Kashyyyk to Alderaan.
3. The immediate dominator (the one closest to Kashyyyk in the domination order) is the first planet Grievous encounters after departing Kashyyyk that he must cross.

| Term | Meaning |
|---|---|
| Dominator | Vertex on every path from source |
| Immediate dominator | Closest dominator; the first unavoidable stop |
| Reverse graph | Edges flipped; Alderaan becomes the source |
| Result | immediate dominator of planet 1, or planet n if none exists |

## Code

```nim
const maxVertices = 300
const maxEdges = 1000
```
Fixed-size arrays for up to 300 planets and 1000 connections.

```nim
var reverseGraph: Graph
var forwardGraph: Graph
```
Two adjacency lists: `reverseGraph` stores edges v→u (DFS traversal from Alderaan). `forwardGraph` stores edges u→v (original direction, used for predecessor lookup).

```nim
proc eval(vertex: int): int =
  if ancestor[vertex] == 0:
    return label[vertex]
  compress(vertex)
  let anc = ancestor[vertex]
  if anc == 0:
    return label[vertex]
  if semi[label[anc]] >= semi[label[vertex]]:
    return label[vertex]
  return label[anc]
```
Lengauer–Tarjan `eval`: walk the ancestor chain to find the vertex with minimum semi-dominator number on the path to the root.

```nim
  for idx in 2..dfsCounter:
    let w = dfsOrder[idx]
    if idom[w] != 0 and idom[w] != dfsOrder[semi[w]]:
      idom[w] = idom[idom[w]]
```
Second pass of Lengauer–Tarjan: resolve candidate idom values. Skip root and already-resolved vertices.

```nim
  let rootVertex = n
  computeDominators(rootVertex)
  let kashyyykVertex = 1
  var resultVertex = idom[kashyyykVertex]
  if resultVertex == 0:
    resultVertex = n
```
Root the tree at Alderaan (planet n), find idom of planet 1; if none exists (result is 0), output Alderaan itself.

## Complexity

| Phase | Time | Space |
|---|---|---|
| DFS from Alderaan | O(n + m) | O(n + m) |
| Lengauer–Tarjan first pass | O((n + m) α(n)) | O(n) |
| Lengauer–Tarjan second pass | O(n) | O(1) |
| **Total** | **O((n + m) α(n))** | **O(n + m)** |

The naive approach (enumerate all subsets of planets, O(2^n)) is infeasible for n ≤ 300. The dominator tree solves the problem in near-linear time.