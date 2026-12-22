# YOKOH — The Best Name for Your Baby (SPOJ)

<https://www.spoj.com/problems/YOKOH/>

## Problem

A grammar rewrites the start symbol S into lowercase names. Among all names of exactly the required length, print the alphabetically first one, or a hyphen when none exists.

Input holds a sequence of datasets. Each dataset starts with `n` (rule count) and `l` (name length), followed by `n` rules like `S=ASb` or `A=`. A line `0 0` ends the input. Output is one line per dataset: the name, or `-`.

| Item | Bound |
|---|---|
| Rules per dataset `n` | 0 to 50 |
| Name length `l` | 0 to 20 |
| Right-hand side | 0 to 10 letters |
| Datasets | until the `0 0` line |
| Judge limit | 2 s, 1536 MB, 50000 B source |

The sample input:

```
4 3
A=a
A=
S=ASb
S=Ab
2 5
S=aSb
S=
1 5
S=S
1 0
S=S
1 0
A=
2 0
A=
S=AA
4 5
A=aB
A=b
B=SA
S=A
4 20
S=AAAAAAAAAA
A=aA
A=bA
A=
0 0
```

The sample output:

```
abb
-
-
-
-
 
aabbb
aaaaaaaaaaaaaaaaaaaa
```

The sixth dataset prints an empty line, because the empty name has length 0.

## Idea

For every symbol and length keep only the smallest name. A smaller piece always builds a smaller whole.

Two things break the naive length order: rules can delete symbols that derive the empty string, and one-symbol rules can cycle. Both are handled without expanding rules.

First find the nullable symbols, those deriving the empty string. A one-symbol step `A -> X` exists when a rule for A contains X and every other symbol of that rule is nullable: A deletes the rest and continues from X. Close that 26×26 relation transitively (Warshall). This is the only way one part can consume a whole length k, so it is the only same-length cycle.

Then for k = 1 to l:

1. For each rule compute the smallest non-unit name of length k, a derivation where no single nonterminal takes all of k. Every part is then shorter than k and already final. Keep the best candidate per left-hand side.
2. Propagate through the closed one-symbol relation: `best[A][k]` is the smallest candidate among all X reachable from A.
3. Afterwards fill the rule's prefix table: `F[r][k]` is the smallest string from the first r symbols of the rule with total length k. One column costs O(k) per row, because `F[r-1][a]` for a < k is stored and only the last entry is new.

The prefix table removes the cubic factor: a rule is not re-expanded for every split at every length; each split reads stored entries. Per dataset the work is O(R·m·l²) with R rules, m ≤ 10 symbols and l ≤ 20.

## Why It Works

1. A symbol is nullable when one rule needs only nullable symbols. That is the least fixed point over the 26 symbols.
2. A rule `A=...X...` whose other symbols are all nullable lets A become X, and nothing else can pass a whole length k through one step. Closing these edges is exactly the same-length dependency, so after the closure every remaining combination splits k among at least two positive parts or a terminal.
3. In such a split every part has length at most k-1, so `best[.][k-1]` and below are final and no guess is needed.
4. `F[r][a]` is exact by induction: it combines the stored best prefix `F[r-1][a']` with the final value of the r-th symbol at length `a-a'`.
5. Taking the minimum over the closed relation after the candidates gives the best name through any chain of one-symbol steps, including cycles.

| Term | Meaning |
|---|---|
| `nullable` | symbol can derive the empty string |
| `unitReach` | symbol reachable through one-symbol steps, closed |
| `bestValue` | smallest name per symbol and length |
| `ruleValue` | prefix table F per rule, row and length |

A script traces the first sample dataset, `4 3` with `A=a`, `A=`, `S=ASb`, `S=Ab`.

```
nullable: A
one-symbol edges: S -> A, S -> S
length 1: A=a, S=b
length 2: S=ab
length 3: S=abb
answer: abb
```

At length 3 the rule `S=Sb` joins the stored prefix `S=ab` with the letter `b`, giving `abb`.

## Code

**Bulk input.** One read of stdin; lines are split later.

```nim
let inputData = stdin.readAll()
```

**Nullable set.** A symbol is nullable when a rule needs only nullable symbols.

```nim
  var changed = true
  while changed:
    changed = false
    for index in 0 ..< ruleCount:
      let lhs = ruleLeft[index]
      if nullable[lhs]:
        continue
      var allNullable = true
      for symbol in ruleRight[index]:
        if symbol < 'A' or symbol > 'Z' or not nullable[int(symbol) - int('A')]:
          allNullable = false
          break
      if allNullable:
        nullable[lhs] = true
        changed = true
```

**One-symbol relation.** Keep X when every other symbol of the rule is nullable, then close.

```nim
      var onlyThis = true
      for other in 0 ..< rhs.len:
        if other == position:
          continue
        let neighbour = rhs[other]
        if neighbour < 'A' or neighbour > 'Z' or not nullable[int(neighbour) - int('A')]:
          onlyThis = false
          break
      if onlyThis:
        unitReach[ruleLeft[index]][int(symbol) - int('A')] = true
```

**Middle splits.** For one rule and length, every split with both sides positive is folded into `base`, once, and reused by the restricted and the full column.

```nim
    for a in 1 ..< totalLength:
      var left = ""
      var leftKnown = true
      if row == 1:
        leftKnown = false
      else:
        left = ruleValue[index][row - 1][a]
        leftKnown = ruleKnown[index][row - 1][a]
      if not leftKnown:
        continue
      let b = totalLength - a
      ...
      if partKnown:
        consider(value, known, left, partValue)
```

**Chain.** The two ends of the column are a short chain: the prefix at the same length and the last symbol at length zero.

```nim
    if previousKnown:
      if isTerminal:
        discard
      elif nullable[nonterminal]:
        consider(value, known, previous, "")
    if prefixNullable[index][row - 1]:
      ...
      if partKnown:
        consider(value, known, "", partValue)
```

**Closure.** The candidate of any reachable symbol can become the answer for this length.

```nim
      for target in 0 ..< alphabetSize:
        if unitReach[letter][target] and candidateKnown[target]:
          if not known or candidateValue[target] < value:
            value = candidateValue[target]
            known = true
```

**Answer.** An empty name prints as an empty line.

```nim
  if lengthLimit == 0:
    if not nullable[startSymbol]:
      outputBuffer.add '-'
  elif bestKnown[startSymbol][lengthLimit]:
    outputBuffer.add bestValue[startSymbol][lengthLimit]
  else:
    outputBuffer.add '-'
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | O(input bytes) | O(input bytes) |
| Nullable | O(26·R·m) | O(26) |
| One-symbol closure | O(26³ + R·m) | O(26²) |
| Column per rule per length | O(m·k) | O(m·l) |
| Length fill | O(R·m·l²) | O(R·m·l) |
| Output | O(datasets) | O(block) |

| Measure | Big O |
|---|---|
| Time | O(datasets · R·m·l²) |
| Space | O(input bytes + R·m·l) |

The earlier shape expanded every rule into all deletable variants and multiplied each by the one-symbol closure, which can reach a million effective rules for one grammar. Here no rule is expanded, so the cost per grammar stays proportional to the 50 rules as written.
