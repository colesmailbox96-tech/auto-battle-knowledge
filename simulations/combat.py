#!/usr/bin/env python3
"""Reproducible model of attempts, expected damage and healing. Not game code."""
import json
import math
import random

def prob(x):
    if not isinstance(x,(int,float)) or not math.isfinite(x) or not 0 <= x <= 1:
        raise ValueError("probability must be within [0,1]")
    return float(x)

def finite_nonnegative(*xs):
    if any(not isinstance(x,(int,float)) or not math.isfinite(x) or x < 0 for x in xs):
        raise ValueError("quantities must be finite and nonnegative")

def expected_strike(hit, crit_given_hit, base, multiplier):
    p,c=prob(hit),prob(crit_given_hit)
    finite_nonnegative(base,multiplier)
    return p*base*(1+c*(multiplier-1))

def crit_chain(hit, crit_given_hit, proc=0.75, max_extras=None):
    p,c,s=map(prob,(hit,crit_given_hit,proc))
    q=p*c*s
    if max_extras is None:
        if q==1:
            raise ValueError("uncapped deterministic chain has no finite mean")
        attempts=1/(1-q)
    else:
        if not isinstance(max_extras,int) or max_extras<0:
            raise ValueError("maximum extras must be a nonnegative integer")
        if q==0: attempts=1.0
        elif q==1: attempts=max_extras+1.0
        else: attempts=-math.expm1((max_extras+1)*math.log(q))/(1-q)
    return {"attempts":attempts,"hits":p*attempts,"crit_hits":p*c*attempts,"continuation":q}

def simulated_chain(hit, crit_given_hit, proc=0.75, max_extras=None, trials=100_000, seed=171226):
    p,c,s=map(prob,(hit,crit_given_hit,proc))
    expected=crit_chain(p,c,s,max_extras)
    if not isinstance(trials,int) or not 1 <= trials <= 1_000_000:
        raise ValueError("trials must be an integer within 1..1,000,000")
    # Prevent an accidental near-deterministic unbounded workload.
    if expected["attempts"]*trials > 10_000_000:
        raise ValueError("scenario too large for the demonstration simulation")
    rng=random.Random(seed)
    hits=attempts=0
    for _ in range(trials):
        j=0
        while True:
            attempts+=1
            if rng.random()>=p: break
            hits+=1
            if max_extras is not None and j>=max_extras: break
            if rng.random()>=c or rng.random()>=s: break
            j+=1
    return {"trials":trials,"seed":seed,"attempts":attempts/trials,"hits":hits/trials}

def helper_dagger_atk(strength,dexterity,atk_percent):
    finite_nonnegative(strength,dexterity,atk_percent)
    return math.floor((1.6*strength+0.8*dexterity)*0.45*(1+atk_percent/100)+0.5)

def helper_broken_luck_atk(strength,dexterity):
    finite_nonnegative(strength,dexterity)
    return math.floor((1.6*strength+0.4*dexterity)*2.56+0.5)

def greed_eater(luck,tier):
    finite_nonnegative(luck)
    rates={1:0.0036,2:0.005}
    if tier not in rates: raise ValueError("only T1 and T2 are available")
    return 1+rates[tier]*min(luck,200)

def stat_reset(allocated,highest_zone):
    if not isinstance(allocated,int) or allocated<0 or highest_zone not in range(1,7):
        raise ValueError("allocated must be nonnegative integer, zone 1..6")
    return allocated*20*highest_zone

def vital_breath_break_even(max_hp):
    finite_nonnegative(max_hp)
    return 0.4*max_hp

def chance_of_evade(per_attack,count):
    p=prob(per_attack)
    if not isinstance(count,int) or count<0: raise ValueError("invalid count")
    return 1-(1-p)**count

if __name__=="__main__":
    print(json.dumps({"scope":"independent identical attempts; no verified game cap; damage per strike",
        "expectation":crit_chain(0.75,1),"hypothetical_two_extra_cap":crit_chain(0.75,1,max_extras=2),
        "sample":simulated_chain(0.75,1),"golden_hunger_T2_200_luck":greed_eater(200,2)},indent=2))
