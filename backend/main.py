from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
from fastapi.middleware.cors import CORSMiddleware
from engine.grid import Grid
from storage.state_manager import StateManager

app = FastAPI(title="CelLab API")
state_manager = StateManager()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class SimulatePayload(BaseModel):
    grid: List[List[int]]
    rules: Dict[str, Any]
    steps: int = 1
    store_intermediate: bool = True

class SavePayload(BaseModel):
    history: List[List[List[int]]]
    rules: Dict[str, Any]

class CountCellsPayload(BaseModel):
    grid: List[List[int]]
    rules: Dict[str, Any]
    steps: int
    cell_type: int

@app.post("/simulate")
def run_simulation(payload: SimulatePayload):
    try:
        grid_obj = Grid(payload.grid)
        final_grid, history = grid_obj.simulate(payload.rules, payload.steps, payload.store_intermediate)
        return {"grid": final_grid, "history": history if payload.store_intermediate else [final_grid]}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/count-cells")
def count_cells(payload: CountCellsPayload):
    """Answer 'How many cells of type X exist after N iterations?' exactly."""
    if payload.steps < 0 or payload.steps > 10000:
        raise HTTPException(status_code=400, detail="N must be between 0 and 10000")
    if (not payload.grid or not payload.grid[0] or
        any(len(row) != len(payload.grid[0]) for row in payload.grid)):
        raise HTTPException(status_code=400, detail="Grid must be nonempty and rectangular")
    if payload.cell_type not in payload.rules.get("states", []):
        raise HTTPException(status_code=400, detail="Cell type is not in this automaton's states")
    if any(v not in payload.rules["states"] for row in payload.grid for v in row):
        raise HTTPException(status_code=400, detail="Grid contains unknown cell states")
    try:
        final_grid, _ = Grid([row[:] for row in payload.grid]).simulate(payload.rules, payload.steps, False)
        answer = sum(v == payload.cell_type for row in final_grid for v in row)
        return {"N": payload.steps, "cell_type": payload.cell_type, "count": answer, "grid": final_grid}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/save")
def save_experiment(payload: SavePayload):
    try:
        filename = state_manager.save_history(payload.history, payload.rules)
        return {"status": "success", "file": filename}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/saves")
def get_saves():
    return {"saves": state_manager.list_saves()}

@app.get("/load/{filename}")
def load_experiment(filename: str):
    try:
        return state_manager.load_history(filename)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Fisier negasit.")
