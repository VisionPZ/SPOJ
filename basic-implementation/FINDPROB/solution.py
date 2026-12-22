import re,sys
s=sys.stdin.read();l=s.lower();f=l.find
F=re.compile(r"/status/([A-Z0-9_]+),").findall
e=f("</html>");m={*F(s,0,max(e,0))};c={};x=f("<",e+7)
for _ in range(e>=0 and int(s[e+7:x if x>0 else None])):
 b=e+7;e=f("</html>",b)
 if e<0:e=len(s)
 d=set()
 while 1:
  b=f("of solved",b,e)
  if b<0:break
  z=min(t for t in(e,f("todo list",b,e),f("unsolved ",b,e))if t>0)
  d|={*F(s,b,z)};b=z
 for w in d-m:c[w]=c.get(w,0)+1
for w in sorted(c,key=lambda k:(-c[k],k)):print(w)
