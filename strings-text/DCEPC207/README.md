# DCEPC207 - Finally a Treat (SPOJ)

<https://www.spoj.com/problems/DCEPC207/>

## Problem

Each test case is one line listing students' names. A name is special when exactly one character reaches its maximum frequency inside that name. A special name is printed when that single character is also the most frequent character across the whole line.

Input: T (1 to 100), then T lines of space-separated names, each line at most 10000 characters. Output: for each case a line `Case #x:`, then one line per eligible name in input order.

| item | bound |
|---|---|
| cases T | up to 100 |
| line length | up to 10000 characters |
| time limit | 1 s |
| memory limit | 1536 MB |

Sample:

```
2
abcdd abccd cccd
aabb aabcc aaa adaa
```

Output:

```
Case #1:
abccd
cccd
Case #2:
aaa
adaa
```

## Idea

Think of two scoreboards: one for the whole class, one for each student. The class scoreboard picks the winning letter for the line. A name passes only when its own scoreboard has a single leader and that leader is the class winner.

The program keeps a 256-entry count array for the line and a fresh 256-entry array per name. It scans each character once, finds the global leader, then checks every name against the two conditions. The naive way recounts the entire line for every name, which is quadratic per line.

## Why It Works

1. `totalCounts` accumulates every character of every name in the line, so its largest entry names the line's most frequent character.
2. `largestName` is the maximum frequency inside one name, and `holders` counts how many characters reach it.
3. `holders == 1` encodes "a SINGLE character has the maximum frequency": aabb and aabcc tie and fail.
4. `nameLetter == globalLetter` encodes the second condition: abcdd has a unique leader d, but the line leader is c, so it fails.
5. The final test is the conjunction of both conditions, which is exactly the statement's definition of eligible.

| term | meaning |
|---|---|
| `totalCounts[letter]` | occurrences of a letter across the whole line |
| `globalLetter` | letter with the largest `totalCounts` |
| `largestName` | maximum frequency inside one name |
| `holders` | characters tied at `largestName` |
| `nameLetter` | the unique leader when `holders` is 1 |

Worked example: `abcdd abccd cccd` gives totals a2 b2 c6 d4, so `globalLetter` is c. The name abcdd leads with d and is dropped; abccd and cccd lead with c and are printed.

## Code

Reading one line and splitting it on any whitespace run:

```cpp
    while ((symbol = std::getchar()) != '\n' && symbol != EOF) {
      if (std::isspace(static_cast<unsigned char>(symbol))) {
        if (!currentName.empty()) {
          names.push_back(currentName);
          currentName.clear();
        }
      } else {
        currentName.push_back(static_cast<char>(symbol));
      }
    }
```

One pass over the line builds the class scoreboard, and strict `>` keeps a single leader:

```cpp
    int largestTotal = 0;
    int globalLetter = 0;
    for (int index = 0; index < symbolCount; index++) {
      if (totalCounts[index] > largestTotal) {
        largestTotal = totalCounts[index];
        globalLetter = index;
      }
    }
```

The two statement conditions in one test:

```cpp
      if (holders == 1 && nameLetter == globalLetter) {
        std::printf("%s\n", name.c_str());
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(characters in the line) | O(256 + names of the line) |
| all cases | O(total input) | O(longest line) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(256 + longest line) |

Every character is counted a constant number of times. A per-name recount of the whole line would be quadratic in the line length.
