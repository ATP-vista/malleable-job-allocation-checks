"""Rational arithmetic for the numerical examples. Standard library only."""
from fractions import Fraction as F

def speed(k):
    return F(2*k, k+1) if k else F(0)

def cost(k, q):
    return (1+q*k)/speed(k)

def chain(d, a):
    # Independently maximize the total hidden-exponential hazard over n live jobs
    # with at most d cores. Include waiting, idle cores and uneven splittings.
    best = [F(0)]*(d+1)
    mu = [0]
    for n in range(1,d+1):
        best = [max(best[c-k]+speed(k) for k in range(c+1)) for c in range(d+1)]
        k,h = divmod(d,n)
        mu.append((n-h)*speed(k)+h*speed(k+1))
        assert mu[-1] == best[d]
    assert mu[-1] == d
    w = [F(1)]
    for rate in mu[1:]:
        w.append(w[-1]*a/rate)
    z = F(a,d)
    normalizer = sum(w[:-1])+w[-1]/(1-z)
    first = sum(n*p for n,p in enumerate(w[:-1]))+w[-1]*(d/(1-z)+z/(1-z)**2)
    cut = sum(n*p for n,p in enumerate(w))/sum(w)/a
    return first/normalizer, cut, mu

d = 30
assert 1/speed(1)==1 and 1/speed(2)==F(3,4) and 2/speed(2)==F(3,2)
print("duration saving",1-1/speed(2),"extra core time",2/speed(2)-1)
for a in (20,24):
    low,high = a/speed(1), 2*a/speed(2)
    mix = (d-low)/(high-low)
    n1,n2 = a*(1-mix)/speed(1),a*mix/speed(2)
    avg = (n1+n2)/a
    assert cost(1,F(1,2)) == cost(2,F(1,2)) == F(3,2)
    assert cost(2,F(1,3)) < min(cost(1,F(1,3)),cost(3,F(1,3)))
    assert avg == F(3,2)-F(d,2*a)
    k = 2*F(d,a)-1
    print("a",a,"demand interval",low,high,"mix",mix,"counts",n1,n2,
          "integer",avg,"real",k,"price",1/k**2,"time",1/speed(k))
    for n in (int(n1+n2+1),int(n1+n2-1)):
        twos = min(n,d-n)
        print("n",n,"counts at half price",n-twos,twos,"used",n+twos)
    pop,wrong,mu = chain(d,a)
    J = pop/a
    print("hazards 15 16 21",mu[15],mu[16],mu[21])
    print("E N %.10f  J %.10f  gap %.10f  rounded %.3f %.3f" %
          (pop,J,J-avg,J,J-avg))
    print("Truncated calculation, remove tail beyond d",float(wrong))
    if a==24: assert wrong<avg<J
    assert (round(J,3),round(J-avg,3)) == ((F(793,1000),F(43,1000)) if a==20 else (F(9,10),F(25,1000)))
# At 16 jobs the two singles have the only speed shortfalls.
excess = 16*2-30
shortfall = 2*2*(1-speed(1)/speed(2))
remaining = 2*(2*speed(1)/speed(2)-1)
assert excess-shortfall == remaining == 1
print("Test-price example: demand",16*2,"excess",excess,"shortfall",shortfall,"remaining",remaining)
lam=F(3,5)
for four in (F(9,5),F(8,5)):
    s = {0:F(0),1:F(1),2:F(4,3),4:four}
    q = (four-s[2])/(4*s[2]-2*four)
    m = (1+2*q)/s[2]
    assert m == (1+4*q)/four
    L = {k:1+q*k-m*v for k,v in s.items()}
    assert min(L.values())==0
    print("s(4)",four,"slope",(four-s[2])/2,"q",q,"m",m,"J*",m-q/lam,
          "loads",2*lam/s[2],4*lam/four)
    print("charges",L,"idle",q,"gap coefficients",q/lam,L[1]/lam,"saving",1-L[1]/q)
    opt=min((L[j]+L[k]+(5-j-k)*q,(j,k)) for j in s for k in s if j+k<=5)
    print("best two-job fit",opt[0],opt[1])
    if four==F(8,5):
        assert opt[1]==(2,2) and q<L[1]
        continue
    assert 1-L[1]/q==F(4,7) and opt[1]==(1,4)
    eta,theta=F(1,100),F(1,200)
    print("marked mean",theta*lam,"fast marked",theta*lam/four,
          "unmarked lower",2*(1-theta)*lam/s[2],"usage floor fraction",1-2*eta)
    assert theta*lam<eta and 2*(1-theta)*lam/s[2]<1-2*eta
    low = 2*(1-theta)*lam/s[2]
    first,second=F(92,100),F(2,100)
    upper=first+second+2*eta
    assert low<first<upper==F(96,100)<1-2*eta
    assert 4*lam/four>F(6,5) and theta*lam/four==F(1,600)
    print("Margins: lower copy cut",first,"displacement",second,
          "2N/d ceiling",upper,"4N/d floor",F(6,5),"pair count at least d times",
          F(6,5)/2-F(1,2),"plus",F(1,2))
    assert 2*s[1]/s[2]-1 == F(1,2)
    for D in range(1,102,2):
        for n in range(D+2):
            if 2*n<=D<=4*n:
                h=(D-2*n)//2
                assert 2*(n-h)+4*h==D-1
                feasible=any(1+2*(n-1-i)+4*i==D for i in range(n))
                assert feasible==(n-h>=2)
print("Odd fit equivalence checked through 101 cores.")
# A solitary long job at width d, s(d)<2, no further arrivals until it finishes.
# For the deterministic fluid input envelope before that job, F(0) <= X if
# subsequent input stays below the slope. Y <= 1+3X/d cannot cover X/2.
print("Long-job example: d = X, duration / (1+3X/d)")
for d in (10,100,1000):
    print(d, F(d,4)/speed(d))
