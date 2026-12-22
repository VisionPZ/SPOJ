{.push checks:off.}
{.passC:"-O3".}
const M=247383691'i64
var
 s,l,o=""
 p,a,b:int
 c:array[101,array[101,int64]]
 f:array[101,int]
 w:array[101,int64]
for i in 0..100:
 c[i][0]=1
 for j in 1..i:c[i][j]=(c[i-1][j-1]+c[i-1][j])mod M
 if i>1 and f[i]==0:
  var j=i;while j<=100:f[j]=i;j+=i
while readLine(stdin,l):s.add l;s.add ' '
proc ni(v:var int):bool=
 while p<s.len and s[p]<=' ':inc p
 if p>=s.len:return false
 v=0;while p<s.len and s[p]>' ':v=v*10+int(s[p])-48;inc p
 true
while ni(a)and ni(b):
 var r=0'i64
 if a==0:r=int64(b==0)
 elif a>=b and b>0:
  r=if(b and 1)>0:b.int64 else:M-b
  for k in 2..b:
   if f[k]==k:
    var x=1'i64;var u=k.int64;var e=a
    while e>0:
     if(e and 1)>0:x=x*u mod M
     u=u*u mod M;e=e shr 1
    w[k]=x
   else:w[k]=w[f[k]]*w[k div f[k]]mod M
   let t=c[b][k]*w[k]mod M
   if((b-k)and 1)>0:r+=M-t else:r+=t
  r=r mod M
 o.add $r;o.add '\n'
 if o.len>65536:stdout.write o;o.setLen 0
stdout.write o
