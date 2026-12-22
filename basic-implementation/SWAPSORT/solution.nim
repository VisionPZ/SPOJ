import strutils
let a=stdin.readAll.splitWhitespace
for i in 1..a[0].parseInt:
 let n=a[i*2-1].parseInt-1
 echo n-n div a[i*2].parseInt
