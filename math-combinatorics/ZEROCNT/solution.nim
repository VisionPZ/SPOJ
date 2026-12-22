{.push checks:off.}
{.passC:"-O3".}
proc sc(f:cstring,a,b:ptr int64):cint{.importc:"scanf".}
var s:array[16,array[31,array[16,int64]]]
var n,K,k,a,g,r,z:int64
for k in 1..15:
 s[k][1][0]=1
 for b in 2..30:
  for r in 0..<k:s[k][b][r]=2*s[k][b-1][r]-s[k][b-2][r]+s[k][b-2][(r+1)mod k]+ord(r<1)shl(b-1)
while sc("%lld%lld",addr n,addr K)==2:
 k=min(K,15);a=0;g=0;r=0;z=0
 for i in countdown(30,0):
  if(n shr i and 1)>0:
   if z>0:
    a+=(g+ord(r<1))shl i+s[k][i][r];if i>0:a+=s[k][i-1][(r+1)mod k]-s[k][i-1][r]
   else:
    for p in 0..<i:a+=s[k][p][0]
   if z>1:r=(r+1)mod k
   z=1
  elif z>0:g+=ord(r<1);z=2
 echo a+g
