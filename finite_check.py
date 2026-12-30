"""Finite population calculations. One class, hidden Exp(1) work.

For a fixed population, maximize the total speed over all allocations, including
waiting and idling. The count birth-death calculation uses only this special case.
"""
from fractions import Fraction as F
from math import lcm

def best_speed(d, menu):
    scale = lcm(*(s.denominator for s in menu.values()))
    options = [(k,int(scale*s)) for k,s in menu.items()]
    previous = [0]*(d+1)
    rates = [F(0)]
    for count in range(1,d+1):
        previous = [max(previous[c-k]+s for k,s in options if k<=c) for c in range(d+1)]
        rates.append(F(previous[d],scale))
    assert rates[d]==d
    return rates

def gap(rates, load, reference):
    d = len(rates)-1
    lam = load*d
    # Count >= d has constant departure rate d, hence a geometric tail.
    weight, mass, jobs, work = F(1), F(0), F(0), F(0)
    for j in range(d):
        mass+=weight
        jobs+=weight*j
        work+=weight*rates[j]
        weight*=lam/rates[j+1]
    tail=weight/(1-load)
    mass+=tail
    work+=d*tail
    jobs+=tail*(d+load/(1-load))
    assert work==lam*mass
    J=jobs/(lam*mass)
    assert J>reference
    return J, J-reference

def show(x):
    return f'{float(x):.9g}'

def excursion(d, lam):
    # Independent recurrence for the area and time to cross down one level.
    # Tail service rate d gives the initial values at level d.
    time=1/(d-lam)
    area=d*time+lam*time*time
    for n in range(d-1,0,-1):
        widths=[1]*n
        for _ in range(d-n):
            # Rank the next increments by their break-even prices.
            j=max(range(n),key=lambda j: F(1,widths[j]*(widths[j]+1)))
            widths[j]+=1
        mu=sum(F(2*k,k+1) for k in widths)
        area=(n+lam*area)/mu
        time=(1+lam*time)/mu
    return area/(1+lam*time)

def consecutive(d):
    curve={k:F(2*k,k+1) for k in range(d+1)}
    best=best_speed(d,curve)
    for n in range(1,d+1):
        b,r=divmod(d,n)
        # Price order gives n-r jobs at b cores and r at b+1 cores.
        assert best[n]==(n-r)*curve[b]+(r*curve[b+1] if r else 0)
    ans=[]
    for load,reference in ((F(2,3),F(3,4)),(F(4,5),F(7,8))):
        J,g=gap(best,load,reference)
        if d==30:
            assert J==excursion(d,load*d)
            expected=('0.793','0.043') if load==F(2,3) else ('0.900','0.025')
            assert (f'{float(J):.3f}',f'{float(g):.3f}')==expected
        ans.append((J,g))
        print(f'  d={d}, arrivals={d*load}, relaxed={reference}, J={show(J)}, gap={show(g)}, mean jobs={show(J*d*load)}')
    assert ans[0][0]<ans[1][0] and ans[0][1]>ans[1][1]

def skipped(d):
    menu={0:F(0),1:F(1),2:F(4,3),4:F(9,5)}
    best=best_speed(d,menu)
    priority=[F(0)]
    for n in range(1,d+1):
        twos=min(d-n,n)
        fours=min(twos,(d-n-twos)//2)
        val=(n-twos)+menu[2]*(twos-fours)+menu[4]*fours
        priority.append(val)
        extra=F(2,15) if d-n-twos-2*fours==1 and twos-fours>=2 else 0
        assert best[n]==val+extra
    load=F(3,5)
    _,plain=gap(priority,load,F(55,78))
    _,packed=gap(best,load,F(55,78))
    assert (packed<plain) if d%2 else (packed==plain)
    print(f'  d={d}, aggregate excess for price priority={show(plain*d*load)}, for best packing={show(packed*d*load)}, fraction saved={show(1-packed/plain)}')

if __name__=='__main__':
    print('All integer widths, maximizing total speed versus the corresponding relaxation')
    for d in (30,60,120):
        consecutive(d)
    print('Widths 1, 2, 4. The optimal packing here is a hidden-exponential control.')
    for d in (30,31,119,120,301):
        skipped(d)
