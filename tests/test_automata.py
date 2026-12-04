import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ml'))
from automata import step,patch,random_grid
from generate_dataset import generate

def test_blinker():
    x=[[0,0,0,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,1,0,0],[0,0,0,0,0]]
    y=step(x,'life');assert y[2][1:4]==[1,1,1]
    assert step(y,'life')==x

def test_brain():
    assert step([[1]],'brians_brain')==[[2]]
    assert step([[2]],'brians_brain')==[[0]]

def test_fire():
    assert step([[1,2]],'forest_fire')==[[2,0]]

def test_patch():
    assert patch([[1,0],[0,0]],0,0)==[0,0,0,0,1,0,0,0,0]

def test_dataset_reproducibility():
    d=generate(3,3,5,7);assert d==generate(3,3,5,7)
    assert all(step(rec['grid'])==rec['next_grid'] for rec in d['records'])
