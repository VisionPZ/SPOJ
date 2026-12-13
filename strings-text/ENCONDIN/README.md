# ENCONDIN - Run Length Encoding (SPOJ)

<https://www.spoj.com/problems/ENCONDIN/>

## Problem

Encode every input line with the statement's run-length scheme. A maximal run of 2 to 9 equal characters becomes the length digit followed by the character; a longer run is cut into 9-character pieces first, then the remainder. Characters that do not repeat are gathered into one literal block: `1`, the characters with every `1` doubled, and a closing `1`. The terminating newline of each line is passed through unchanged.

| item | bound |
|---|---|
| time limit | 0.303s |
| source limit | 50000 bytes |
| memory limit | 1536MB |
| line length | not bounded by the statement |

Sample:

```
AAAAAABCCCC
12344
```

Output:

```
6A1B14C
11123124
```

## Idea

Scan each line once and split it into maximal runs. Keep a pending literal block while runs of length 1 appear. When a run of length at least 2 appears, flush the literal block, emit the run in chunks of at most 9, and if the last chunk is a single character push it back into the literal block. At the end of the line flush whatever literal block remains.

## Why It Works

1. Maximal runs partition the line, and each run is encoded independently, so the concatenation of the pieces is exactly the line's encoding.
2. A run of length `L > 9` must start with `9` and the character, because 9 is the largest legal length digit; repeating that step leaves `L - 9` characters, which is the statement's "then the remaining ones".
3. After the 9-chunks a remainder of 2 through 9 is a legal two-character code, while a remainder of 1 has no length code of its own and must join the literal block that follows.
4. A literal block is maximal: consecutive single characters, including leftovers from long runs, are accumulated until a run of length at least 2 forces a flush, so the output contains exactly one `1 ... 1` wrapper per maximal non-repeating stretch.
5. Inside the wrapper every `1` is written twice, which is exactly the escape the decoder inverts, so the encoding is unambiguous.
6. Reading and writing in fixed 64 KiB buffers keeps the whole program linear in the input size.

## Code

```cpp
      while (count > 9) {
        out.push_back('9');
        out.push_back(value);
        count -= 9;
      }
      if (count >= 2) {
        out.push_back(static_cast<char>('0' + static_cast<int>(count)));
        out.push_back(value);
      } else {
        inLiteral = true;
        literalStart = end - 1;
      }
```

```cpp
    out.push_back('1');
    for (std::size_t position = literalStart; position < index; ++position) {
      if (line[position] == '1') out.push_back('1');
      out.push_back(line[position]);
    }
    out.push_back('1');
```

## Complexity

| phase | time | space |
|---|---|---|
| one line | O(\|s\|) | O(\|s\|) for the encoded output |
| whole input | O(total input length) | O(longest line + output buffer) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | linear in the longest line |
