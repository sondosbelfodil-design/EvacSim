"""Original Chapter 4 model definitions in an isolated module."""
import math, json, random, heapq
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
from IPython.display import display

N = 50
DT = 1
MAX_TIME = 600
N_RUNS = 30
STRATEGIES = ['nearest','follow','avoid','adaptive','mixed']
BASE = STRATEGIES[:4]
SHARES = [0.4, 0.3, 0.2, 0.1]
MOBILITY = {'normal':1.0, 'reduced':0.55, 'very_slow':0.30}
# Fixed population mix for the illustration; not empirical prevalence.
PROFILE_COUNTS = {'normal':35, 'reduced':10, 'very_slow':5}
COLORS = {'nearest':'tab:blue','follow':'tab:purple','avoid':'teal','adaptive':'saddlebrown'}
OUTPUT = Path('chapter4_results'); OUTPUT.mkdir(exist_ok=True)

# Display coordinates, in schematic units. Movement costs use their lengths.
NODES = {}
EDGES = []
def node(name, x,y,z): NODES[name] = [x,y,z]
def edge(a,b): EDGES.append((a,b))
for level,z in enumerate([0,4]):
    for j,x in enumerate([-9,0,9]):
        h=f'L{level}_hall{j}'; node(h,x,0,z)
        for side,y in [('A',-6),('B',6)]:
            r=f'L{level}_{side}{j}'; node(r,x,y,z); edge(r,h)
        if j: edge(f'L{level}_hall{j-1}',h)
node('Transfer0',0,3,0); node('Transfer1',0,3,4)
edge('L0_hall1','Transfer0'); edge('Transfer0','Transfer1'); edge('Transfer1','L1_hall1')
EXITS = ['West','East','North']
for e,xyz,h in [('West',[-15,0,0],'L0_hall0'),('East',[15,0,0],'L0_hall2'),('North',[0,10,0],'L0_B1')]:
    node(e,*xyz); edge(e,h)
G=defaultdict(list)
for a,b in EDGES:
    d=math.dist(NODES[a],NODES[b]); G[a].append((b,d)); G[b].append((a,d))
ROOMS=[n for n in NODES if '_A' in n or '_B' in n]
def route(src,dst):
    heap=[(0.,src,[])]; seen=set()
    while heap:
        d,u,p=heapq.heappop(heap)
        if u in seen: continue
        seen.add(u); p=p+[u]
        if u==dst: return d,p
        for v,w in G[u]:
            if v not in seen: heapq.heappush(heap,(d+w,v,p))
    raise ValueError('Disconnected display network')
ROUTES={(n,e):route(n,e) for n in NODES for e in EXITS}

# Illustrative, spatially uniform movement assumptions; not fire physics.
SCENARIO_PACE = {'normal':1.0, 'low':0.90, 'moderate':0.75, 'high':0.60}

def population(seed, n=N):
    rng=random.Random(seed)
    if not isinstance(n, int) or not 10 <= n <= 100:
        raise ValueError('Population must be an integer between 10 and 100.')
    expected = {k: n*v/N for k,v in PROFILE_COUNTS.items()}
    allocation = {k: int(v) for k,v in expected.items()}
    for k in sorted(expected, key=lambda k: expected[k]-allocation[k], reverse=True)[:n-sum(allocation.values())]:
        allocation[k] += 1
    groups=[k for k,v in allocation.items() for _ in range(v)]; rng.shuffle(groups)
    people=[]
    for i,group in enumerate(groups):
        start=rng.choice(ROOMS)
        speed=rng.uniform(.9,1.5); reaction=rng.randint(0,15)
        # Each agent has a stable preference for the labels, independent of any fire.
        caution={e:rng.uniform(0,1) for e in EXITS}
        behavior=rng.choices(BASE,weights=SHARES,k=1)[0]
        d=min(ROUTES[start,e][0] for e in EXITS)
        people.append(dict(id=i,start=start,base_speed=speed,speed=speed*MOBILITY[group],
            mobility=group,reaction=reaction,caution=caution,mixed_behavior=behavior,initial_distance=d))
    return people

def pick_exit(a, counts):
    dist={e:ROUTES[a['node'],e][0] for e in EXITS}; b=a['behavior']
    if b=='follow' and sum(counts.values()):
        return min(EXITS,key=lambda e:(-counts[e],dist[e],e))
    if b=='avoid': return min(EXITS,key=lambda e:dist[e]+12*a['caution'][e])
    if b=='adaptive': return min(EXITS,key=lambda e:dist[e]+1.5*counts[e])
    return min(EXITS,key=lambda e:dist[e])

def simulate(strategy, seed=0, record=False, horizon=MAX_TIME, population_size=N, scenario='normal'):
    if strategy not in STRATEGIES or scenario not in SCENARIO_PACE:
        raise ValueError('Unknown strategy or scenario.')
    agents=population(seed, population_size)
    for a in agents:
        a['speed'] *= SCENARIO_PACE[scenario]
    for a in agents:
        a.update(behavior=a['mixed_behavior'] if strategy=='mixed' else strategy,
                 node=a['start'],target=None,segment=None,progress=0.,state='waiting',finish=None)
    frames=[]
    def sample(t):
        rows=[]
        for a in agents:
            if a['segment']:
                v,L=a['segment']; u=a['node']; f=a['progress']/L
                pos=[x+(y-x)*f for x,y in zip(NODES[u],NODES[v])]
            else: pos=NODES[a['node']]
            rows.append([a['id'],*map(lambda x:round(x,5),pos),a['state']])
        if record: frames.append({'t':t,'people':rows})
    sample(0)
    for t in range(1,horizon+1):
        counts=Counter(a['target'] for a in agents if a['target'] and a['state']!='evacuated')
        for a in agents:
            if a['state']=='evacuated' or t<=a['reaction']: continue
            a['state']='moving'
            if a['target'] is None:
                a['target']=pick_exit(a,counts)
            elif a['behavior']=='adaptive' and a['segment'] is None:
                own=counts.copy(); own[a['target']]-=1
                a['target']=pick_exit(a,own)
            remaining=a['speed']*DT
            while remaining>1e-9 and a['state']=='moving':
                if a['node']==a['target'] and a['segment'] is None:
                    a.update(state='evacuated',finish=t); break
                if a['segment'] is None:
                    path=ROUTES[a['node'],a['target']][1]; v=path[1]
                    a['segment']=(v,math.dist(NODES[a['node']],NODES[v])); a['progress']=0.
                v,L=a['segment']; step=min(remaining,L-a['progress'])
                a['progress']+=step; remaining-=step
                if a['progress']>=L-1e-9:
                    a.update(node=v,segment=None,progress=0.)
                    if v==a['target']: a.update(state='evacuated',finish=t)
        sample(t)
        if all(a['state']=='evacuated' for a in agents): break
    done=[a for a in agents if a['finish'] is not None]
    result=dict(strategy=strategy,seed=seed,evacuated=len(done),remaining=population_size-len(done),
                mean_time=float(np.mean([a['finish'] for a in done])) if done else float('nan'),
                total_time=t,complete=len(done)==population_size, population_size=population_size, scenario=scenario)
    for e in EXITS: result['exit_'+e]=sum(a['target']==e for a in done)
    individuals=[{k:a[k] for k in ['id','start','base_speed','speed','mobility','reaction','behavior','initial_distance','target','finish','state']} for a in agents]
    for row in individuals: row.update(strategy=strategy,seed=seed)
    assert len(individuals)==population_size and result['evacuated']+result['remaining']==population_size
    assert sum(result['exit_'+e] for e in EXITS)==result['evacuated']
    return result, individuals, frames
