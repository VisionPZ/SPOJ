# EMO — Emoticons (SPOJ)
<https://www.spoj.com/problems/EMO/>

## Problem

A chat message contains emoticon pairs: the first of a pair is the correct one, the second is the mistyped one. Replace each pair with its first emoticon and print the cleaned message.

Each line ends with a full stop. An emoticon starts with `:`, `-` or `>`, is 2 to 5 bytes long, and has a separator before and after it. Input ends at a line holding only `#`, which is not processed. Separators are ordinary ASCII whitespace; a non-breaking space is not a separator. Unnecessary spaces are discarded.

| item | bound |
|---|---|
| input size | at most 1,000,000 characters |
| emoticon length | 2 to 5 |
| judge limit | 200 ms, 1536 MB |

Sample input:

```
Always remember: “For every problem there is a fast, easy and wrong solution” :P :[ .
Sometimes a line :O :T may contain only emoticons like the next  one.
 -_- -__ .
 And can be of different lengths too -_- -_ .
Even if both emoticons in a pair are correct, only one remains, Consider this case: :/ :) .
#
```

Sample output (the third line starts with a non-breaking space, which is invisible here):

```
Always remember: “For every problem there is a fast, easy and wrong solution” :P .
Sometimes a line :O may contain only emoticons like the next one.
 -_- -__ .
And can be of different lengths too -_- .
Even if both emoticons in a pair are correct, only one remains, Consider this case: :/ .
```

## Idea

Cross out names on a list: when two emoticons stand side by side, keep the first and erase the second.

The program reads the whole message once, splits every line into words at ASCII whitespace, keeps words in order, and drops a word only when it is an emoticon directly after a kept emoticon. Words are written back with one space between them. A lone full stop glues itself to the previous word unless that word is an emoticon, so `word .` becomes `word.` while `:P .` keeps its space.

The naive way rebuilds and re-scans the line for every pair, which costs a second pass per pair. One left-to-right pass with a single flag is enough.

## Why It Works

1. An emoticon pair is adjacent in the line, so one boolean flag `pendingEmoticon` remembers that the last kept word was an emoticon.
2. When the next word is also an emoticon, it is the typed mistake: it is dropped and the flag resets, so the following emoticon starts a fresh pair.
3. A non-emoticon word clears the flag, so a pair never spans ordinary words.
4. Words are copied in their original byte order, so multi-byte characters such as curly quotes and non-breaking spaces pass through unchanged.
5. The line ends the input only when the whole line is `#`; a `#` inside a line is ordinary text.
6. The first kept word gets a leading space when it is an emoticon, matching the statement's note about the third sample line.

| term | meaning |
|---|---|
| `pendingEmoticon` | last kept word was an emoticon, so the next emoticon is a mistake |
| `keptStarts` | byte offset of each kept word in the input |
| `keptLengths` | byte length of each kept word |
| `contentEnd` | end of the line after stripping the carriage return |
| `lineStart` | first byte of the current line |

The sample's third line, byte by byte: the word `\u00a0-_-` begins with the non-breaking space bytes `C2 A0`, so it is not an emoticon, `-__` is kept, and the full stop is spaced. Nothing is erased on that line.

## Code

**Bulk input.** One read fills the input buffer.

```nim
const flushBlockBytes = 1 shl 17

proc readStreamBytes(): string =
  var res = ""
  var chunk = newString(1 shl 16)
  while true:
    let got = readBuffer(stdin, addr chunk[0], chunk.len)
    if got <= 0:
      break
    let oldLen = res.len
    res.setLen(oldLen + got)
    copyMem(addr res[oldLen], addr chunk[0], got)
  return res
```

**Word rules.** Only ASCII whitespace separates words, and an emoticon is 2 to 5 bytes starting with one of three characters.

```nim
proc isAsciiSpace(value: char): bool =
  value == ' ' or value == '\t' or value == '\v' or value == '\f' or value == '\r'

proc isEmoticon(data: string, start, length: int): bool =
  if length < 2 or length > 5:
    return false
  let first = data[start]
  first == ':' or first == '-' or first == '>'
```

**Line and word scan.** The line is cut at `\n`, a trailing `\r` is removed, and the `#` line stops the loop. Each word is kept unless it is an emoticon that follows one.

```nim
  var keptStarts: seq[int] = @[]
  var keptLengths: seq[int] = @[]
  var lineStart = 0
  while lineStart < inputData.len:
    var lineEnd = lineStart
    while lineEnd < inputData.len and inputData[lineEnd] != '\n':
      inc lineEnd
    var contentEnd = lineEnd
    if contentEnd > lineStart and inputData[contentEnd - 1] == '\r':
      dec contentEnd
    if contentEnd - lineStart == 1 and inputData[lineStart] == '#':
      break
    keptStarts.setLen(0)
    keptLengths.setLen(0)
    var pendingEmoticon = false
    var scanPos = lineStart
    while scanPos < contentEnd:
      while scanPos < contentEnd and isAsciiSpace(inputData[scanPos]):
        inc scanPos
      if scanPos >= contentEnd:
        break
      let wordStart = scanPos
      while scanPos < contentEnd and not isAsciiSpace(inputData[scanPos]):
        inc scanPos
      let wordLength = scanPos - wordStart
      let wordIsEmoticon = isEmoticon(inputData, wordStart, wordLength)
      if wordIsEmoticon and pendingEmoticon:
        pendingEmoticon = false
        continue
      pendingEmoticon = wordIsEmoticon
      keptStarts.add(wordStart)
      keptLengths.add(wordLength)
```

**Spacing and output.** The kept words are joined with single spaces, with the two special cases for a leading emoticon and a trailing full stop.

```nim
    if keptStarts.len > 0:
      if isEmoticon(inputData, keptStarts[0], keptLengths[0]):
        emitByte(' ')
      for index in 0..<keptStarts.len:
        if index > 0:
          let wordIsDot = keptLengths[index] == 1 and inputData[keptStarts[index]] == '.'
          let previousIsEmoticon = isEmoticon(inputData, keptStarts[index - 1], keptLengths[index - 1])
          if not (wordIsDot and not previousIsEmoticon):
            emitByte(' ')
        emitSlice(keptStarts[index], keptLengths[index])
      emitByte('\n')
    lineStart = lineEnd + 1
```

**Buffered writes.** Output leaves in 128 KiB blocks, so the stream layer is called rarely.

```nim
  proc flushOutput() =
    if outputLength > 0:
      discard stdout.writeBuffer(addr outputData[0], outputLength)
      outputLength = 0

  proc emitByte(value: char) =
    outputData[outputLength] = value
    inc outputLength
    if outputLength >= flushBlockBytes:
      flushOutput()

  proc emitSlice(start, length: int) =
    var offset = 0
    while offset < length:
      outputData[outputLength] = inputData[start + offset]
      inc outputLength
      inc offset
      if outputLength >= flushBlockBytes:
        flushOutput()
```

## Complexity

| phase | time | space |
|---|---|---|
| input read | O(characters) | O(characters) |
| line and word scan | O(characters) | O(words per line) |
| output | O(characters) | O(128 KiB) |

| measure | Big O |
|---|---|
| time | O(total characters) |
| space | O(total characters) |

Every byte is visited a constant number of times. The naive form re-scans the rest of a line after each erased pair, which is quadratic on a line full of pairs.
