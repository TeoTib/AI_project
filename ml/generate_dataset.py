"""Generate and persist independent simulations and next-state training pairs."""
import argparse
import json
from pathlib import Path
import random
from automata import random_grid, step

ROOT=Path(__file__).resolve().parents[1]

def generate(simulations=300, steps=12, size=12, seed=42, kind='life'):
    rng=random.Random(seed)
    records=[]
    for i in range(simulations):
        density=rng.uniform(.15,.65)
        state=random_grid(kind,size,density,rng)
        for t in range(steps):
            next_state=step(state,kind)
            records.append({'simulation_id':i,'generation':t,'automaton':kind,'grid':state,'next_grid':next_state})
            state=next_state
            # Add more diverse worlds by reseeding an extinct configuration.
            if not any(v==1 for row in state for v in row):
                state=random_grid(kind,size,rng.uniform(.2,.6),rng)
    return {'metadata':{'automaton':kind,'simulations':simulations,'steps_per_simulation':steps,'size':size,'seed':seed,'boundary':'fixed/dead','dataset_pairs':len(records)},'records':records}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--simulations',type=int,default=300);p.add_argument('--steps',type=int,default=12);p.add_argument('--size',type=int,default=12);p.add_argument('--seed',type=int,default=42);p.add_argument('--kind',choices=['life','brians_brain','forest_fire'],default='life');p.add_argument('--output',default=str(ROOT/'data'/'life_generations.json'))
    args=p.parse_args();d=generate(args.simulations,args.steps,args.size,args.seed,args.kind);out=Path(args.output);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(d,separators=(',',':')),encoding='utf-8');print('Saved',len(d['records']),'generation pairs to',out,'size',round(out.stat().st_size/1024/1024,2),'MB')
