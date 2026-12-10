# DELCOMM2 — DEL Command II (SPOJ)

<https://www.spoj.com/problems/DELCOMM2/>

## Problem

A directory holds files, each marked `+` (delete) or `-` (keep). One `DEL wildcard` command may be executed, where a wildcard is a pattern of at most 8 characters over case-sensitive letters, digits, `?` (exactly one character) and `*` (any sequence, even empty). Find the maximum number of `+` files the command can delete without matching any `-` file.

Input is M datasets separated by blank lines, each a list of `NAME +` or `NAME -` lines. Output the maximum per dataset.

| item | bound |
|---|---|
| files per dataset | 1 to 250 |
| name length | 1 to 8 characters |
| wildcard length | 1 to 8 characters |
| judge limit | 35 s, 1536 MB, 50000 B source |

Sample:

```
1

BP +
BPC +
TURBO -
```

Output:

```
2
```

## Idea

Search the wildcard itself, one token at a time, with the exact set of positions each file can still be at after matching the pattern prefix. For a file of length L the state is a 9-bit mask of consumed lengths: bit p means the prefix can match the first p characters.

- literal c: `next = ((mask & positionsOf(c)) << 1)`
- `?`: `next = (mask << 1) & completeMask`
- `*`: `next = completeMask & ~((1 << lowestSetBit) - 1)`, because a star can consume everything from the earliest reachable position to the end.

A pattern is finished at any point; it is valid when no kept file reaches its end, and it scores the number of deleted files that do. The same `(length, lastClass, masks)` state is memoized, and a branch is cut when the number of still-alive deleted files cannot beat the best score.

Patterns are generated in a canonical form so no pattern is explored twice: a wildcard run is `?`s followed by at most one `*`, and no token follows a `*` except a literal.

## Why It Works

1. The mask is exactly the set of positions reachable by the pattern prefix, by induction on the three token kinds.
2. A file matches the finished pattern exactly when its length bit is set.
3. Every wildcard pattern has a canonical equivalent: `**` collapses to `*`, and a run mixing `?` and `*` matches exactly the strings of length at least the number of `?`s, the same language as the `?`s written first.
4. The search enumerates every canonical pattern of length 1 to 8, so the best valid score is the true optimum.
5. Masks only lose positions as the pattern grows, so the alive deleted count is an upper bound on any extension and the cut is safe.
6. The answer is at least 1, because a single deleted file's exact name matches only itself and all names are distinct.

| term | meaning |
|---|---|
| `mask` | consumed lengths reachable for one file |
| `lastClass` | 0 literal, 1 `?`, 2 `*`, for canonical ordering |
| `memo` | best score achievable from a state |
| `aliveDeletable` | deleted files with a nonempty mask |

## Code

**The memoized search and its bound.** The state is serialized exactly, and the alive count prunes extensions.

```cpp
static int search(int patternLength, int lastClass, const uint16_t *masks) {
  std::string key;
  key.reserve(3 + fileCount * 2);
  key.push_back(static_cast<char>(patternLength));
  key.push_back(static_cast<char>(lastClass));
  for (int index = 0; index < fileCount; index++) {
    key.push_back(static_cast<char>(masks[index] & 0xff));
    key.push_back(static_cast<char>(masks[index] >> 8));
  }
  const auto known = memo.find(key);
  if (known != memo.end()) return known->second;

  int matchedDeletable = 0;
  int matchedKept = 0;
  int aliveDeletable = 0;
  for (int index = 0; index < fileCount; index++) {
    if (masks[index] == 0) continue;
    if (deletable[index]) aliveDeletable++;
    if ((masks[index] >> files[index].length) & 1) {
      if (deletable[index]) matchedDeletable++;
      else matchedKept++;
    }
  }

  int best = 0;
  if (patternLength >= 1 && matchedKept == 0) best = matchedDeletable;

  if (patternLength < 8 && aliveDeletable > best) {
```

**The `?` and `*` transitions.** A star jumps to the suffix starting at the earliest reachable position.

```cpp
      for (int index = 0; index < fileCount; index++) {
        const uint16_t mask = masks[index];
        next[index] = mask
            ? static_cast<uint16_t>((mask << 1) & completeMask[files[index].length])
            : 0;
        if (next[index] && deletable[index]) alive++;
      }
      if (alive > 0) best = std::max(best, search(patternLength + 1, 1, next.data()));

      alive = 0;
      for (int index = 0; index < fileCount; index++) {
        const uint16_t mask = masks[index];
        if (mask) {
          const int start = lowestBit(mask);
          next[index] = static_cast<uint16_t>(completeMask[files[index].length] &
                                             ~((1u << start) - 1));
          if (deletable[index]) alive++;
        } else {
          next[index] = 0;
        }
      }
      if (alive > 0) best = std::max(best, search(patternLength + 1, 2, next.data()));
```

## Complexity

| phase | time | space |
|---|---|---|
| one state | O(n) mask updates | O(n) per depth |
| one dataset | O(states · n · branching) | O(states · n) |

| measure | Big O |
|---|---|
| time | exponential in the pattern length, polynomial in the file count |
| space | O(states · n) |

The pattern length is capped at 8 and the bound on alive deleted files cuts most branches, so the visited state count stays small on the 250-file limit.
