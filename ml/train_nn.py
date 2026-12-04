"""Train an actual neural network on CelLab generation-to-generation transitions.

Input: 3x3 neighbourhood (9 binary inputs). Label: next value for center cell.
Train/test are split BY SIMULATION, never by neighbouring cell.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import numpy as np
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, confusion_matrix
from automata import patch
import joblib

ROOT=Path(__file__).resolve().parents[1]

def extract(records, max_per_split=120000, seed=42):
    rng=np.random.default_rng(seed)
    # Hold out entire simulations, including all their generations.
    ids=sorted({rec['simulation_id'] for rec in records}); rng.shuffle(ids)
    cut=int(.8*len(ids)); train_ids=set(ids[:cut]); test_ids=set(ids[cut:])
    splits={True:([],[]),False:([],[])}
    for rec in records:
        X,y=splits[rec['simulation_id'] in train_ids]
        g,nxt=rec['grid'],rec['next_grid']
        for r in range(len(g)):
            for c in range(len(g[r])):
                X.append(patch(g,r,c));y.append(nxt[r][c])
    arrays=[]
    for training in (True,False):
        X,y=splits[training];X=np.asarray(X,dtype=np.float32);y=np.asarray(y,dtype=np.int8)
        if len(y)>max_per_split:
            chosen=rng.choice(len(y),max_per_split,replace=False)
            X,y=X[chosen],y[chosen]
        arrays.extend((X,y))
    return (*arrays,train_ids,test_ids)

def main(dataset, output_dir, seed):
    dataset=Path(dataset);output_dir=Path(output_dir);output_dir.mkdir(parents=True,exist_ok=True)
    obj=json.loads(dataset.read_text(encoding='utf-8'))
    if obj['metadata']['automaton']!='life':raise ValueError('This binary NN experiment is for Game of Life; generate --kind life')
    records=obj['records'];Xtr,ytr,Xte,yte,train_ids,test_ids=extract(records,seed=seed)
    if len(set(ytr))<2 or len(set(yte))<2:raise ValueError('Dataset needs both live and dead target cells')
    # Stratified balancing on TRAIN ONLY helps prevent the all-dead trivial classifier.
    rng=np.random.default_rng(seed)
    pos=np.flatnonzero(ytr==1);neg=np.flatnonzero(ytr==0)
    n=min(len(pos),len(neg),45000)
    sample=np.concatenate([rng.choice(pos,n,replace=False),rng.choice(neg,n,replace=False)])
    rng.shuffle(sample)
    model=MLPClassifier(hidden_layer_sizes=(32,16),activation='relu',solver='adam',batch_size=256,max_iter=80,early_stopping=True,n_iter_no_change=9,validation_fraction=.12,random_state=seed)
    model.fit(Xtr[sample],ytr[sample]);yp=model.predict(Xte)
    baseline=np.zeros_like(yte)
    report={'dataset':str(dataset.name),'automaton':'Conway Game of Life','input_shape':[3,3],'task':'Predict next center-cell state from current 3x3 neighborhood','seed':seed,'train_simulations':len(train_ids),'test_simulations':len(test_ids),'train_cells_available':len(ytr),'train_cells_balanced':len(sample),'test_cells':len(yte),'test_live_fraction':float(yte.mean()),'model':'MLP 9-32-16-1','iterations':int(model.n_iter_),'accuracy':float(accuracy_score(yte,yp)),'balanced_accuracy':float(balanced_accuracy_score(yte,yp)),'f1_live':float(f1_score(yte,yp)),'confusion_matrix_0_1':confusion_matrix(yte,yp,labels=[0,1]).tolist(),'baseline_all_dead_accuracy':float(accuracy_score(yte,baseline)),'baseline_all_dead_balanced_accuracy':float(balanced_accuracy_score(yte,baseline)),'baseline_all_dead_f1':float(f1_score(yte,baseline,zero_division=0))}
    # Full-grid exact prediction rate (on held-out sims), independent of sampled cells.
    correct,total=0,0
    for rec in records:
        if rec['simulation_id'] not in test_ids:continue
        g=rec['grid'];Xt=np.asarray([patch(g,r,c) for r in range(len(g)) for c in range(len(g[0]))],dtype=np.float32)
        pred=model.predict(Xt).reshape(len(g),len(g[0]))
        correct+=int(np.array_equal(pred,np.asarray(rec['next_grid'])));total+=1
    report['exact_next_grid_accuracy']=correct/total;report['evaluated_test_grids']=total
    (output_dir/'metrics.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    joblib.dump(model,output_dir/'life_nn.joblib')
    print(json.dumps(report,indent=2))
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dataset',default=str(ROOT/'data'/'life_generations.json'));p.add_argument('--output-dir',default=str(ROOT/'results'));p.add_argument('--seed',type=int,default=42);a=p.parse_args();main(a.dataset,a.output_dir,a.seed)
