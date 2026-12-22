{.push checks:off.}
{.passC:"-O3".}
var
 s=stdin.readAll
 p=0
 o=""
proc b:int64=
 while p<s.len and s[p]<'0':inc p
 if p<s.len:result=49-s[p].ord;inc p
 else:result=2
while true:
 var m=b()
 if m>1:break
 for i in 1..31:m=m*2+b()
 var k,r=0'i64
 for i in 0..15:k=k*2+b()
 for i in 1..k:r=(r*2+b())mod m
 var t=""
 while r>0 or t=="":t=char(49-(r and 1))&t;r=r shr 1
 o.add t&"\n"
stdout.write o
