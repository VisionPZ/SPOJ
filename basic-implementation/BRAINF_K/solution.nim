{.passC:"-O3".}
var
 f,p,i,t:int
 c=stdin.readAll
 j,s=newSeq[int](c.len)
 m:array[32768,byte]
for k,x in c:
 if x=='%'or f>0:c[k]=' ';f=ord(x!='\n')
 elif x=='[':s[t]=k;inc t
 elif x==']':
  if t<1:t=1;break
  dec t;j[s[t]]=k;j[k]=s[t]
if t>0:echo"COMPILE ERROR";quit()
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
