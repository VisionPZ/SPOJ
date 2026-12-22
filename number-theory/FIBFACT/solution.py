from math import gcd
d=[*map(int,open(0).read().split())]
f=[0,1]
for i in range(2,119):f+=[f[-1]+f[-2]]
p=[0]*119
for n in range(1,119):
 v=f[n]
 for k in range(1,n):
  if n%k<1:v//=p[k]
 p[n]=v
def L(n):
 if n<2:return n
 if pow(2,n-1,n)==1:return n
 c=1
 while c<9:
  x=y=2;q=1
  for _ in range(10**5):
   x=(x*x+c)%n;y=(y*y+c)%n;y=(y*y+c)%n;q=gcd(x-y,n)
   if q>1:break
  if 1<q<n:return min(L(q),L(n//q))
  c+=1
 return n
o=[]
for n in d[1:d[0]+1]:
 r=p[n]
 if n==5:o+=["5"];continue
 for k in range(2,n+1):
  while n%k<1 and r%k<1:r//=k
 o+=[str(L(r))if r>1 else"IMPOSSIBLE"]
print("\n".join(o))
