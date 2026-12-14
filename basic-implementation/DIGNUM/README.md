# DIGNUM - Digital LED Number (SPOJ)

<https://www.spoj.com/problems/DIGNUM/>

## Problem

Each number is drawn as a 3-line LED pattern, one 3x3 cell per digit made of `_` and `|`. Read 3-line blocks until EOF and print the digits each block shows. Every input is valid; a line may end early because trailing blanks are optional.

| item | bound |
|---|---|
| lines per number | 3 |
| columns per digit | 3 |
| number of digits | unbounded in the statement |

Sample:

```
 _  _  _  _  _  _ 
 _| _| _|| ||_||_ 
|_  _||_ |_|  | _|
```

Output:

```
232095
```

## Idea

Split the input into 3-line blocks, pad the three lines to the widest one, then inspect each 3-column cell at five probe points: the top bar, the middle-left stroke, the middle bar, the middle-right stroke and the bottom-left stroke.

## Why It Works

1. No top bar leaves only `1` and `4`, separated by the middle bar.
2. With a top bar and a middle-left stroke, the middle bar separates `0` from the `5/6/8/9` group.
3. Inside that group the middle-right stroke splits `5/6` from `8/9`, and the bottom-left stroke separates each pair.
4. Without a middle-left stroke, the middle bar separates `7` from `2/3`, and the bottom-left stroke separates `2` from `3`.
5. Every digit 0-9 differs on at least one of these five probes, and `9` is accepted with or without its bottom-left stroke.

## Code

```cpp
  if (topBar != '_') return midBar == '_' ? '4' : '1';
  if (midLeft == '|') {
    if (midBar == '_') {
      if (midRight == '|') return botLeft == '|' ? '8' : '9';
      return botLeft == '|' ? '6' : '5';
    }
    return '0';
  }
  if (midBar == '_') return botLeft == '|' ? '2' : '3';
  return '7';
```

```cpp
  while ((got = std::fread(chunk, 1, sizeof chunk, stdin)) > 0) input.append(chunk, got);
```

```cpp
    std::size_t width = 0;
    for (const std::string& row : rows) width = std::max(width, row.size());
    const std::size_t digits = (width + 2) / 3;
```

## Complexity

| phase | time | space |
|---|---|---|
| whole input | O(N) for N input bytes | O(N) for the input buffer and output |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(N) |
