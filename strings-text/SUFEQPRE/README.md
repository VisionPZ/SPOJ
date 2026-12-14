# SUFEQPRE - Suffix Equal Prefix (SPOJ)

<https://www.spoj.com/problems/SUFEQPRE/>

## Problem

For every string, count how many of its proper suffixes are also prefixes.

Input: `T`, then `T` strings of small letters, one per line. Output: `Case i: k`, where `k` is the number of proper suffixes of the `i`-th string that equal one of its prefixes.

| item | bound |
|---|---|
| test cases T | up to 50 |
| length of S | 1 to 10^6 |
| alphabet | small letters only |
| time limit | 1 s |
| source limit | 50000 bytes |

Sample:

```
3
ababab
aaaa
abcabc 
```

Output:

```
Case 1: 2
Case 2: 3
Case 3: 1
```

## Idea

A proper suffix that is also a prefix is called a border: the word starts and ends with the same piece. The KMP prefix table stores, at each position, the longest border of the prefix ending there. The last entry is the longest border of the whole word, the entry it points to is the next shorter border, and so on. Following that chain down to zero visits every border once, so counting the steps gives the answer.

The table is built in one left-to-right pass, so each string costs one pass over its characters instead of comparing every suffix with the prefix.

## Why It Works

1. `prefix[i]` is the longest proper prefix of `s[0..i]` that is also a suffix of it.
2. Every border of a word is a border of its longest border, because both pieces match the same prefix.
3. Every border of the longest border is a border of the word, because equality chains.
4. So the chain `prefix[n-1]`, `prefix[prefix[n-1]-1]`, ... lists all borders with no repeats.
5. The chain ends at zero, and the number of positive entries is the number of borders.

For `ababab` the table is:

| i | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| s[i] | a | b | a | b | a | b |
| prefix[i] | 0 | 0 | 1 | 2 | 3 | 4 |

The chain is `4 -> 2 -> 0`, so there are 2 borders: `abab` and `ab`.

| term | meaning |
|---|---|
| `prefix` | KMP failure table |
| `borderLength` | current border length in the chain |

## Code

Prefix table construction:

```cpp
    for (size_t index = 1; index < length; index++) {
      int matched = prefix[index - 1];
      while (matched > 0 && text[index] != text[matched]) matched = prefix[matched - 1];
      if (text[index] == text[matched]) matched++;
      prefix[index] = matched;
    }
```

Border chain count:

```cpp
    long borders = 0;
    for (int borderLength = prefix[length - 1]; borderLength > 0;
         borderLength = prefix[borderLength - 1]) {
      borders++;
    }
```

Input is read once with `fread` and parsed by index:

```cpp
  while ((got = std::fread(block, 1, sizeof block, stdin)) > 0) {
    input.insert(input.end(), block, block + got);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one string | O(|S|) | O(|S|) |
| all cases | O(total input) | O(longest string) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | linear in the longest string |

A naive scan compares every suffix with the prefix, which is O(|S|^2) per string; the border chain makes it linear.
