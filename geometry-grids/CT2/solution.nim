{.push checks:off.}
{.passC:"-O3".}
proc scan():int64=
  var ch=stdin.readChar
  while ch<'0':ch=stdin.readChar
  while ch>='0':
    result=result*10+int64(ch)-48
    if stdin.endOfFile:break
    ch=stdin.readChar
var buf=""
for i in 1..scan():
  var x,y=scan()
  if x<y:swap(x,y)
  let over=max(0,2*y-x)
  let span=over*(over+2)
  buf.add $(x*y*(y+1)*(y+2)-(y*(y*(y*(5*y+12)+2)-4)+(y and 1))div 8+(span*(span-2)-3*(over and 1))div 24)
  buf.add '\n'
stdout.write buf
