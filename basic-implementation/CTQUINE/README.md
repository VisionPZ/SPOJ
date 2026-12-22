# CTQUINE — Plant a Christmas Tree (SPOJ)

https://www.spoj.com/problems/CTQUINE/

## Problem

Write a program whose output matches its own source code byte for byte (a quine) and looks like a centered fir tree. Every line adds 1 penalty point, every blank line adds 10, and every shifted edge adds its squared distance from the ideal tree.

The program reads no input and writes its exact source code to standard output. Every line must end with a single ASCII 10 newline byte. Spaces (ASCII 32) and tabs (ASCII 9) count as whitespace; all other ASCII bytes count as relevant characters.

The ideal tree widths follow stacked triangles: 1, then 1, 3, then 1, 3, 5, then 1, 3, 5, 7, and so on. The widest line spans column 0 to column `maxWidth - 1`. Every other line centers symmetrically on the same vertical axis.

The table below lists the problem constraints and judge limits.

| Item | Limit |
| :--- | :--- |
| Input | None (ignored) |
| Output | Exact copy of submitted source |
| Time limit | 17 s |
| Memory limit | 1536 MB |
| Source limit | 30000 B |
| Allowed languages | C, C++, Pascal, Java, C#, Python, Haskell, OCaml, Brainfuck, Intercal |

Lower penalty score wins, and any mismatch with the source code gets Wrong Answer.

```text
Sample input:
(empty)

Sample output:
(exact source code of the submitted program)
```

## Idea

Think of a typesetter that pours one stream of characters into pre-cut triangle stencils. Each line tracks its target width `2 * c - 1` and prints `13 - c` leading spaces when the previous line fills.

This C++17 quine stores its own code tokens in a static array `s[]`. It uses `~` (ASCII 126) for `"` and `@` (ASCII 64) for the array body.

A single emitter function `o(x)` wraps every character onto the exact ideal tree width. That eliminates every blank line and shifted column edge. The score is 91 on 91 lines with zero position error.

Storing raw indented lines with manual padding inside a format string duplicates whitespace and breaks narrow width-1 lines. Computing the triangle widths inside `o(x)` keeps the source at 1638 bytes with zero layout error.

## Why It Works

1. Blocks 1 through 13 form a 91-line tree (`13 * 14 / 2 = 91`). The widest row spans 25 columns.
2. Starting `r`, `c`, and `k` at zero handles line 1 automatically. The first call `o(';')` skips `\n` and prints 12 spaces.
3. Inside `s[]`, every width-1 line holds a comma `,`. That starts a new string element because `""` takes 2 bytes.
4. Inside `s[]`, every wider line opens with `"` and closes with `"`. It holds `w - 2` payload bytes between those quotes.
5. At EOF, `o(10)` triggers the guard `x - 10`. That emits the final newline without starting line 92.
6. Every line starts and ends on its exact ideal column. Zero `//` or `/*` sequences appear anywhere in the file.

The table below defines each term in the scoring formula and layout state.

| Term | Meaning |
| :--- | :--- |
| `r` | Current triangle block height (`1` to `13`) |
| `c` | Current row index within block `r` (`1` to `r`) |
| `2 * c - 1` | Exact character width of the current tree line |
| `13 - c` | Leading space count of the current tree line |
| `k` | Characters already emitted on the current line |
| `(L - idealL)^2 + (R - idealR)^2` | Position penalty for a non-empty line |

Every line of the 91-line tree satisfies `L == idealL` and `R == idealR`, so the position penalty is 0.

The worked example below shows key lines from the 91-line output with zero error on every row.

| Line | Block | Row | Width | Ideal `[L, R]` | Actual `[L, R]` | Line content (trimmed) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 1 | 1 | 1 | `[12, 12]` | `[12, 12]` | `;` |
| 3 | 2 | 2 | 3 | `[11, 13]` | `[11, 13]` | `int` |
| 6 | 3 | 3 | 5 | `[10, 14]` | `[10, 14]` | `c=0,k` |
| 12 | 5 | 2 | 3 | `[11, 13]` | `[11, 13]` | `= {` |
| 13 | 5 | 3 | 5 | `[10, 14]` | `[10, 14]` | `";;i"` |
| 16 | 6 | 1 | 1 | `[12, 12]` | `[12, 12]` | `,` |
| 66 | 11 | 11 | 21 | `[2, 22]` | `[2, 22]` | `"}o(10);}"};extern"C"` |
| 67 | 12 | 1 | 1 | `[12, 12]` | `[12, 12]` | `{` |
| 79 | 13 | 1 | 1 | `[12, 12]` | `[12, 12]` | `;` |
| 91 | 13 | 13 | 25 | `[0, 24]` | `[0, 24]` | `?44:34));}o(34); }o(10);}` |

The penalty is `91` (line count) + `0` (empty lines) + `0` (position differences) = `91`.

## Code

Global state and string-array header (lines 1–12): initializes `r`, `c`, and `k` to zero and opens `const char* s[]`. Starting `r` and `c` at zero lets `o(x)` indent line 1 automatically in `O(1)` time.

```cpp
            ;
            ;
           int
            r
           =0,
          c=0,k
            ;
           ;;;
          const
         char*s[
            ]
           = {
```

Opening payload chunks (lines 13–16): adjacent string literals join across lines in `O(1)` per byte. Line 16 uses `,` because width 1 cannot hold `""`.

```cpp
          ";;i"
         "ntr=0"
        ",c=0,k;"
            ,
```

Array close, C linkage, and emitter `o(int x)` (lines 66–78). It wraps when `k > 2 * c - 2` and prints `13 - c` spaces. Passing `0` wraps without printing; passing `10` skips wrapping at EOF.

```cpp
  "}o(10);}"};extern"C"
            {
           ;;;
          ;;int
         putchar
        (int);};;
       ;void o(int
      x){if(x-10&&k
     >2*c-2) for(r&&
    putchar(10),c<r?c
   ++:(r++,c=1),k= 13-
  c;k>0;k--) putchar(32
 ); x&&putchar(x)&&++k;}
```

Main driver (lines 79–91). It walks `s[]`, expands `@` into quoted chunks with `,` on width-1 lines, and maps `~` to `"`. It ends with `o(10)` in `O(L)` total work.

```cpp
            ;
           int
          main(
         ){ for(
        auto p:s)
       for(;*p;p++
      )if(*p-64)o(*
     p-126? *p :34);
    else{for(auto u:s
   )for(;*u; o(*u++)){
  if(k==2*c-2)o(34);for
 (;!k|k>2*c-2;o( k?0:c<2
?44:34));}o(34); }o(10);}
```

## Complexity

The program reads no input and writes its fixed 1638-byte tree in one linear pass.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Emit prefix code before `@` | `O(L)` | `O(1)` |
| Emit quoted `s[]` payload at `@` | `O(L)` | `O(1)` |
| Emit suffix code after `@` | `O(L)` | `O(1)` |
| Total (for `L = 1638` output bytes) | `O(L)` | `O(L)` static source table, `O(1)` extra |

A naive hand-padded format string also runs in `O(L)` time. It stores extra padding and wastes lines on narrow rows. Here `o(x)` uses zero heap memory and achieves penalty score `91`.
