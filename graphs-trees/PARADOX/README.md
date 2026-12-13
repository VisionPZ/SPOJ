# PARADOX - Paradox (SPOJ)

<https://www.spoj.com/problems/PARADOX/>

## Problem

N statements are given, statement i saying "Statement X is true" or "Statement X is false" for some 1 ≤ X ≤ N. Decide, for each test case, whether every statement can be classified as true or false; print `PARADOX` when one or more cannot, `NOT PARADOX` otherwise. A final `N = 0` ends the input.

| item | bound |
|---|---|
| statements N | 1 to 100 |
| test cases | at most 10000 |
| referenced statement X | 1 to N |
| claim S | `true` or `false` |

Sample:

```
2
2 false
1 true
2
2 false
1 false
0
```

Output:

```
PARADOX
NOT PARADOX
```

## Idea

Give every statement i a truth value t(i) ∈ {0, 1} and read its line as an edge i → X carrying a parity w: w = 0 for `true`, w = 1 for `false`. The line demands t(i) XOR t(X) = w. A parity DSU joins edges and stores each node's parity relative to its component root; a join inside one component that disagrees with w proves a contradictory cycle, hence a paradox.

## Why It Works

1. Each statement asserts t(i) = t(X) for `true` and t(i) = ¬t(X) for `false`, which is exactly one XOR equation.
2. Every node has one outgoing edge, so each component is a single cycle with trees feeding it; the system is satisfiable iff every cycle XORs to 0.
3. The DSU records t(node) XOR t(root); merging two components fixes the root parity as `p(a) XOR p(b) XOR w`, so all equations stay implied.
4. Repeating an edge inside one component finds `p(a) XOR p(b)`; if it differs from w the equations force both t values at once, so no assignment exists.
5. If no edge disagrees, setting each root to 0 and propagating gives a full satisfying assignment, so every statement is classifiable.

| term | meaning |
|---|---|
| `parity[i]` | t(i) XOR t(root of i) |
| `weight` | 0 for `true`, 1 for `false` |
| `combined` | root parity forced by a merge |

## Code

```cpp
  if (rootFirst == rootSecond) return (parityFirst ^ paritySecond) == weight;
```

```cpp
    parity[node] ^= parity[parent[node]];
```

```cpp
      if (!unite(index, target, weight)) paradox = true;
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N α(N)) | O(N) |

| measure | Big O |
|---|---|
| time | near-linear in the statements, one inverse-Ackermann factor |
| space | O(N) for the three arrays |
