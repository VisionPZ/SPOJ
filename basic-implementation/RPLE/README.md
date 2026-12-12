# RPLE - Espionage (SPOJ)

<https://www.spoj.com/problems/RPLE/>

## Problem

T scenarios, each with N persons and R relationships `R1 R2` meaning person R1 spies on person R2. For every scenario print `Scenario #i: spying` when each spy targets a civilian, or `Scenario #i: spied` when some spy targets another spy.

| item | bound |
|---|---|
| scenarios T | not stated |
| persons N | 1 to 1000 |
| relationships R | 1 to 10000 |

Sample:

```
3
3 2
0 1
2 1
3 3
0 1
2 1
0 2
4 2
2 3
0 1
```

Output:

```
Scenario #1: spying
Scenario #2: spied
Scenario #3: spying
```

## Idea

A person is a spy exactly when they appear as the source `R1` of some relationship. A scenario is `spied` exactly when some relationship ends at a person who is a spy. So mark every source in a flag array, then scan the targets once.

## Why It Works

1. The output `spying` means no spy targets a spy; `spied` means at least one does.
2. Targets alone are civilians: spying is an action, so the spy set is exactly the set of `R1` values.
3. After marking all sources, an edge `R1 -> R2` is a spy-on-spy edge exactly when `R2` is marked, so one pass over the edges decides the scenario.
4. The flag array is allocated per scenario, so no state leaks between scenarios.

| term | meaning |
|---|---|
| `isSpy[p]` | person p appears as a source |
| `exposed` | some target is a spy |

## Code

```cpp
      if (std::scanf("%d %d", &source[index], &target[index]) != 2) return 0;
      isSpy[source[index]] = 1;
```

```cpp
      if (isSpy[target[index]]) {
        exposed = true;
        break;
      }
```

```cpp
    std::printf("Scenario #%d: %s\n", scenario, exposed ? "spied" : "spying");
```

## Complexity

| phase | time | space |
|---|---|---|
| one scenario | O(N + R) | O(N + R) |
| all scenarios | O(sum(N) + sum(R)) | O(max(N) + max(R)) |
