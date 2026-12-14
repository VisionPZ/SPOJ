# DEPEND - Dependency (SPOJ)

<https://www.spoj.com/problems/DEPEND/>

## Problem

Each input line describes one available package: its name followed by the names of the packages it depends on, terminated by `0`. A package can be installed only after every package it depends on is installed, and a package that depends on an unavailable package (one without a line) can never be installed. Report how many packages can be installed.

| item | bound |
|---|---|
| package lines | less than 9000 |
| dependencies per line | unbounded, names may repeat |
| package names | non-empty printable strings without spaces, never `0` |

Sample input:

```
a b c b 0
b c 0
c 0
d e f 0
e f 0
f e 0
g h 0
```

Sample output:

```
3
```

## Idea

The installable packages are exactly the least fixed point of "every dependency is installable". Treat each dependency mention as an edge `package -> dependency` and run a topological peel from packages whose dependency list is empty. A package leaves the peel only when all its dependencies have already left, so cycles and anything depending on a missing package never leave.

## Why It Works

1. A package with no unresolved dependencies can be installed immediately, so seeding the queue with them is safe.
2. When a package is installed, every package that depends on it loses one unresolved dependency; the last one to clear becomes installable.
3. A package in a cycle always has at least one dependency inside the cycle unresolved, so it is never queued.
4. A package depending on an unavailable package waits on a node that is never queued, so it is never counted.
5. Every counted package was queued only after all its dependencies were counted, so the count is achievable; the peel is the largest such set, so it is the maximum.

Duplicate dependency mentions are removed per line, so they neither block nor double-count a package.

| term | meaning |
|---|---|
| `pending` | unresolved dependency count per package |
| `dependents` | reverse edges, dependency to packages needing it |
| `available` | package has its own input line |

## Code

```cpp
  std::queue<int> ready;
  for (int package = 0; package < packageCount; package++) {
    if (available[package] && pending[package] == 0) ready.push(package);
  }
```

```cpp
    for (const int dependent : dependents[package]) {
      pending[dependent]--;
      if (pending[dependent] == 0 && available[dependent]) ready.push(dependent);
    }
```

```cpp
    std::sort(listed.begin(), listed.end());
    listed.erase(std::unique(listed.begin(), listed.end()), listed.end());
```

## Complexity

| phase | time | space |
|---|---|---|
| parse and hash names | O(total input bytes) | O(packages + edges) |
| topological peel | O(packages + edges) | O(packages + edges) |

| measure | Big O |
|---|---|
| time | O(V + E) |
| space | O(V + E) |

`V` is the number of distinct package names and `E` the number of distinct dependency mentions.
