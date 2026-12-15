# GENETIC - Genetic (SPOJ)

<https://www.spoj.com/problems/GENETIC/>

## Problem

Read lengths n until a terminating 0; for each n print a genome of length n over the three bases N, O, P. A genome must be a Thue sequence: no two adjacent subsegments may be equal. The judge accepts any valid genome.

| item | bound |
|---|---|
| n | 1 to 5000 |
| cases | terminated by 0 |
| time limit | 1 s |
| memory limit | 1536 MB |
| source limit | 50000 B |

Sample:

```
1
2
10
20
0
```

One accepted output, the statement's:

```
N
NO
NONPNOPNPO
NONPNOPNPONOPNONPNOP
```

## Idea

A Thue sequence is exactly a squarefree word: no block XX may appear. Squarefree words over three letters are infinite, and every prefix of a squarefree word is squarefree, so one fixed infinite word serves every n. Build the ternary Thue word as the fixed point of the morphism 0 -> 012, 1 -> 02, 2 -> 1, grow it past the largest requested n, and print the first n symbols of each length with 0, 1, 2 renamed to N, O, P.

## Why It Works

1. Adjacent equal subsegments are precisely the square factors XX, so a genome is a squarefree word.
2. Every factor of a squarefree word is squarefree, hence every prefix is a legal genome.
3. The fixed point of the morphism is the ternary Thue word, which Thue proved squarefree, so length n is available for every n up to 5000.
4. Each round replaces a symbol by one, two or three symbols, so a few rounds pass length 5000 and the total expansion work is linear in the final length.
5. Line n is the first n symbols of the one word, mapped 0 to N, 1 to O, 2 to P.
6. gen.py re-checks the first 5000 symbols with a brute square scan, so the property is tested, not assumed.

| term | meaning |
|---|---|
| `word` | current prefix of the infinite Thue word |
| `maximumLength` | largest requested n |
| `lengths` | every requested n, in input order |

Worked example:

| n | first n symbols | genome |
|---|---|---|
| 1 | 0 | N |
| 2 | 01 | NO |
| 3 | 012 | NOP |
| 5 | 01202 | NOPNP |
| 10 | 0120210121 | NOPNPONOPO |

## Code

Grow the word until it covers the largest request:

```cpp
  std::string word = "0";
  while (static_cast<int>(word.size()) < maximumLength) {
```

One morphism round, symbol by symbol:

```cpp
    for (char symbol : word) {
      if (symbol == '0') expanded += "012";
      else if (symbol == '1') expanded += "02";
      else expanded += '1';
    }
```

Rename the symbols of each prefix while printing:

```cpp
      output += word[index] == '0' ? 'N' : word[index] == '1' ? 'O' : 'P';
```

## Complexity

| phase | time | space |
|---|---|---|
| reading | O(cases) | O(cases) |
| building the word | O(max n) | O(max n) |
| printing | O(sum n) | O(sum n) |

| measure | Big O |
|---|---|
| time | O(max n + sum n) |
| space | O(max n + sum n) |

A backtracking search per length could explore exponentially many words; the morphism builds every answer from one word.
