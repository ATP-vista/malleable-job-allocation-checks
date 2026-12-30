"""Exact arithmetic for the opening. No queue simulation or package imports."""
from fractions import Fraction as F
from itertools import product

def line(q, k, speeds):
    return (1 + q*k) / speeds[k]

def crossing(a, b, speeds):
    return (speeds[b]-speeds[a]) / (b*speeds[a]-a*speeds[b])

def check_pool():
    # For s(k)=2k/(k+1), the price for changing k to k+1 is 1/[k(k+1)].
    # It decreases, so checking the two neighbours proves the global minimum.
    speed = {k:F(2*k,k+1) for k in (1,2,3)}
    assert crossing(1,2,speed)==F(1,2) and crossing(2,3,speed)==F(1,6)
    d = 30
    for rate,q,shares,expected in [
        (20,F(1,3),(0,1),(0,15, F(3,4))),
        (24,F(1,2),(F(1,2),F(1,2)),(12,9,F(7,8)))
    ]:
        a,b = [rate*f/speed[k] for k,f in enumerate(shares,1)]
        response=(a+b)/rate
        m=min(line(q,k,speed) for k in speed)
        assert (a,b,response)==expected
        assert a+2*b==d and response==m-q*d/rate
        assert {k for k in speed if line(q,k,speed)==m}=={k for k,f in enumerate(shares,1) if f}
        print(f"d={d}, arrival rate {rate}, demand at 1 and 2 = {rate/speed[1]}, {2*rate/speed[2]}")
        print(f"  q={q}, mean counts = ({a},{b}), mean cores={a+2*b}, J*={response}")
    for jobs in (15,16,20,21,22):
        a,b=2*jobs-d,d-jobs
        assert a+b==jobs and a+2*b==d and min(a,b)>=0
        print(f"  jobs={jobs}, one-core={a}, two-core={b}")
    # The smooth optimum at 24/30 solves rho*(k+1)/2=1.
    k=2*F(d,24)-1
    j=(k+1)/(2*k)
    assert (k,j,F(7,8)-j)==(F(3,2),F(5,6),F(1,24))
    print(f"  rate 24, real width={k}, J*={j}, difference={F(7,8)-j}")

def check_skip(s4):
    rates={1:F(1),2:F(4,3),4:s4}
    rho=F(3,5)
    q=crossing(2,4,rates)
    m=line(q,2,rates)
    assert line(q,4,rates)==m<line(q,1,rates)
    loss={k:1+q*k-m*v for k,v in rates.items()}
    lo,hi=[rho*k/rates[k] for k in (2,4)]
    assert lo<1<hi
    # Two jobs and five cores. Enumerate all possibilities including a wait.
    v={0:F(0),**rates}
    choices=[(a,b) for a,b in product(v,repeat=2) if a<=b and a+b<=5]
    cost=lambda pair: 2+5*q-m*sum(v[k] for k in pair)
    best=min(choices,key=cost)
    assert cost((2,2))==q and cost((1,4))==loss[1]
    print(f"s(4)={s4}, demands={lo},{hi}, q={q}, m={m}, L(1)={loss[1]}, J*={m-q/rho}")
    print(f"  best pair={best}, local saving vs (2,2) = {(q-cost(best))/q}")
    if s4==F(9,5):
        assert (q,m,loss[1],lo,hi)==(F(7,26),F(15,13),F(3,26),F(9,10),F(4,3))
        assert best==(1,4) and (q-loss[1])/q==F(4,7)
        assert v[1]+v[4]-2*v[2]==F(2,15)
        print(f"  speed gain={v[1]+v[4]-2*v[2]}, coefficients per arrival={q/rho},{loss[1]/rho}")
    else:
        assert best==(2,2) and q==F(1,8)<loss[1]==F(3,16)
        print("  control: a downgrade is now strictly worse than idling")

if __name__=='__main__':
    check_pool()
    check_skip(F(9,5))
    check_skip(F(8,5))
