{.passC:"-O3".}
import parseutils,strutils
var
 s,o,r:string
 p,v:seq[float]
 x:float
 i:int
while stdin.readLine s:
 i=0
 while i<s.len:
  if s[i]<=' ':i.inc
  elif s[i]=='(':
   i.inc
   while s[i]<=' ':i.inc
   if s[i]==')':stdout.write o;quit 0
   i+=parseFloat(s,x,i);p.add 2*x-1
  elif s[i]==')':i.inc;x=v.pop;v[^1]+=p.pop*x
  else:i+=parseFloat(s,x,i);v.add x
 if v.len>0:r=formatFloat(v.pop,ffDecimal,2);o.add (if r=="-0.00":"0.00"else:r)&'\n'
stdout.write o
