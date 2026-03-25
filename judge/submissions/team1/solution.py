# sample python solution implementing DP
import sys
lines=sys.stdin.read().strip().split() 
x=int(lines[0])
data=list(map(int,lines[1:]))
rides=[]
for i in range(0,len(data),3): rides.append((data[i],data[i+1],data[i+2]))
rides.sort(key=lambda x:x[1])
import bisect
ends=[r[1] for r in rides]
dp=[0]* (len(rides)+1)
for i,r in enumerate(rides,1):
    s,e,t=r
    earn=(e-s)*100+t
    j=bisect.bisect_right(ends,s)-1
    dp[i]=max(dp[i-1], dp[j+1]+earn)
print(dp[-1])
