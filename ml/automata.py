"""Deterministic cellular automata engine; zero external dependencies."""
import random

AUTOMATA = {'life': 2, 'brians_brain': 3, 'forest_fire': 3}

def random_grid(kind='life', size=12, density=.35, rng=None):
    rng = rng or random.Random()
    if kind == 'life':
        return [[int(rng.random() < density) for _ in range(size)] for _ in range(size)]
    if kind == 'brians_brain':
        return [[rng.choices([0, 1, 2], weights=[1-density, density*.5, density*.5])[0] for _ in range(size)] for _ in range(size)]
    if kind == 'forest_fire':
        return [[rng.choices([0, 1, 2], weights=[1-density, density*.95, density*.05])[0] for _ in range(size)] for _ in range(size)]
    raise ValueError(f'Unsupported automaton: {kind}')

def neighbours(g, r, c, target=1, wrap=False):
    h,w=len(g),len(g[0]); n=0
    for dr in (-1,0,1):
        for dc in (-1,0,1):
            if dr==0 and dc==0: continue
            y,x=r+dr,c+dc
            if wrap: y%=h; x%=w
            if 0<=y<h and 0<=x<w and g[y][x]==target:n+=1
    return n

def step(g, kind='life', wrap=False):
    h,w=len(g),len(g[0]); out=[[0]*w for _ in range(h)]
    for r in range(h):
        for c in range(w):
            v=g[r][c]
            if kind=='life':
                k=neighbours(g,r,c,1,wrap)
                out[r][c]=int(k==3 or (v==1 and k==2))
            elif kind=='brians_brain':
                out[r][c]=2 if v==1 else 0 if v==2 else int(neighbours(g,r,c,1,wrap)==2)
            elif kind=='forest_fire':
                out[r][c]=0 if v==2 else 2 if v==1 and neighbours(g,r,c,2,wrap)>0 else v
            else: raise ValueError(kind)
    return out

def patch(g,r,c,wrap=False):
    h,w=len(g),len(g[0]); p=[]
    for dr in (-1,0,1):
        for dc in (-1,0,1):
            y,x=r+dr,c+dc
            if wrap:y%=h;x%=w
            p.append(g[y][x] if 0<=y<h and 0<=x<w else 0)
    return p

if __name__=='__main__':
    print(step([[0,1,0],[0,1,0],[0,1,0]]))
