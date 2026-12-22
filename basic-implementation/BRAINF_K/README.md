# BRAINF_K — Brainf_ck (SPOJ)

https://www.spoj.com/problems/BRAINF_K/

## Problem

Given one brainf*ck source program across one or more lines, validate its brackets and execute it on a circular 32768-byte tape.
Ignore every character outside `<>+-.[]`, and ignore everything from `%` through the end of that line.

If any `[` or `]` has no matching partner, print `COMPILE ERROR` without running the program.
Otherwise, write every byte emitted by `.` directly to standard output.

The table below lists the statement bounds and judge limits.

| Item | Value |
| --- | --- |
| Tape size | `32768` bytes, initially `0` |
| Pointer wrap | `32767 -> 0` and `0 -> 32767` |
| Cell wrap | `255 -> 0` and `0 -> 255` |
| Maximum commands | `128000` |
| Time limit | `1735 ms` |
| Source limit | `512 bytes` |
| Memory limit | `1536 MB` |

The comma command `,` is omitted and treated as an ignored character.

Sample input 1:

```
++++++++[>+++++++++ % hello-world.
<-]>.<+++++[>++++++<-]>-.+++++++..
+++.<++++++++[>>++++<<-]>>.<<++++[>
------<-]>.<++++[>++++++<-]>.+++.
------.--------.>+.
```

Sample output 1:

```
Hello World!
```

Sample input 2:

```
[]]
```

Sample output 2:

```
COMPILE ERROR
```

## Idea

Like bookmarking matched quotes before reading a book aloud, the program pairs every `[` and `]` in one pass.
It blanks `%` comments in place, builds a jump table with a stack, and executes each command in `O(1)` time.
Scanning for matching brackets during every loop jump wastes time proportional to nesting depth.

## Why It Works

1. The first pass tracks a comment flag `f` that turns on at `%` and turns off at `\n`.
2. While `f` is on, every byte is replaced by a space so the execution pass skips commented commands automatically.
3. Outside comments, `[` pushes its index onto stack `s`, and `]` pops a partner and records both directions in `j`.
4. If `]` arrives when stack depth `t` is zero, the loop sets `t = 1` and stops immediately.
5. After the pass, any positive `t` catches both unmatched `]` and unclosed `[` and prints `COMPILE ERROR`.
6. Cell array `m` uses unsigned `byte` values, so `inc` and `dec` wrap modulo `256` automatically.
7. Masking `p` with `32767` after every step wraps both `32768` to `0` and `-1` to `32767`.
8. Jumping to `j[i]` and then incrementing `i` skips past `]` on zero and re-enters right after `[` on nonzero.

The table below defines each variable in the program.

| Term | Meaning |
| --- | --- |
| `f` | Comment flag (`1` inside a `%` comment, `0` outside) |
| `c` | Full input buffer with `%` comments blanked to spaces |
| `s` | Stack of indices for unmatched `[` brackets |
| `t` | Current stack depth and shared error flag |
| `j` | Bidirectional jump index table for matched brackets |
| `m` | Circular `32768`-byte memory tape |
| `p` | Current byte pointer masked to `0..32767` |
| `i` | Current instruction index inside `c` |

Blanking comments in place avoids allocating a second filtered command string.

The script-generated trace below lists every output step of sample input 1 after `% hello-world.` is removed.

| Command index | Pointer `p` | Byte `m[p]` | Character | Output so far |
| --- | --- | --- | --- | --- |
| 23 | 1 | 72 | `H` | `H` |
| 43 | 1 | 101 | `e` | `He` |
| 51 | 1 | 108 | `l` | `Hel` |
| 52 | 1 | 108 | `l` | `Hell` |
| 56 | 1 | 111 | `o` | `Hello` |
| 79 | 2 | 32 | ` ` | `Hello ` |
| 98 | 1 | 87 | `W` | `Hello W` |
| 116 | 1 | 111 | `o` | `Hello Wo` |
| 120 | 1 | 114 | `r` | `Hello Wor` |
| 127 | 1 | 108 | `l` | `Hello Worl` |
| 136 | 1 | 100 | `d` | `Hello World` |
| 139 | 2 | 33 | `!` | `Hello World!` |

The interpreter finishes sample input 1 with `Hello World!` and exits cleanly.

## Code

Directive, input buffer, stack, jump table, and tape:

```nim
{.passC:"-O3".}
var
 f,p,i,t:int
 c=stdin.readAll
 j,s=newSeq[int](c.len)
 m:array[32768,byte]
```

Reading all input into `c` handles arbitrary comment sizes and embedded null bytes in `O(L)` time.
Allocating `j` and `s` with length `c.len` guarantees every push stays inside bounds.

Comment blanking and bracket matching pass:

```nim
for k,x in c:
 if x=='%'or f>0:c[k]=' ';f=ord(x!='\n')
 elif x=='[':s[t]=k;inc t
 elif x==']':
  if t<1:t=1;break
  dec t;j[s[t]]=k;j[k]=s[t]
if t>0:echo"COMPILE ERROR";quit()
```

Setting `f` to `ord(x != '\n')` keeps comment mode active until the newline resets it.
Breaking with `t = 1` on an empty stack rejects stray `]` before any command runs.

Instruction dispatch loop:

```nim
while i<c.len:
 case c[i]
 of'>':inc p
 of'<':dec p
 of'+':inc m[p]
 of'-':dec m[p]
 of'.':stdout.write m[p].char
 of'[':(if m[p]==0:i=j[i])
 of']':(if m[p]!=0:i=j[i])
 else:p=p
 p=p and 32767;inc i
```

Every command executes in constant time, and `else:p=p` ignores illegal characters and blanked comments.
Masking `p` with `32767` after each step prevents out-of-bounds tape indexing on both ends.

## Complexity

Let `L` be the raw input length in bytes and `T` be the total executed instructions.
The table below lists time and space for each phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read input | `O(L)` | `O(L)` |
| Comment blanking and bracket matching | `O(L)` | `O(L)` |
| Tape storage | `O(1)` | `O(32768)` |
| Instruction execution | `O(T)` | `O(1)` |
| Total | `O(L + T)` | `O(L + 32768)` |

A naive interpreter that scans for matching brackets on every jump costs `O(T * L)` in nested loops.
