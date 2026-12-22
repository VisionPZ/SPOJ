{.push checks: off.}
{.passC: "-O3".}
const M = 50
var
  buf: array[16384, char]
  pos, cnt: int
  dp: array[M + 1, int]
  res = newStringOfCap(1024)

proc ch(): char =
  if pos >= cnt:
    cnt = stdin.readBuffer(addr buf[0], 16384)
    pos = 0
    if cnt == 0: return '\0'
  result = buf[pos]
  inc pos

proc nextInt(): int =
  var c = ch()
  while c < '0' or c > '9':
    if c == '\0': return -1
    c = ch()
  while c >= '0' and c <= '9':
    result = result * 10 + ord(c) - 48
    c = ch()

dp[0] = 1
for c in 1..2:
  for p in 1..M:
    for s in p..M: inc dp[s], dp[s - p]

for i in 1..nextInt():
  let n = nextInt()
  if n < 0: break
  res.add(if (n and 1) == 0: $dp[n shr 1] else: "0")
  res.add('\n')
stdout.write(res)
