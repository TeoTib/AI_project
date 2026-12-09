"""Tests for the exact question endpoint and the generated NN targets."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiment.generate_dataset import RULES, count_after_n
from engine.grid import Grid
from main import CountCellsPayload, count_cells
from fastapi import HTTPException

class Deliverable3Tests(unittest.TestCase):
    def setUp(self):
        self.initial = [[0, 1, 0], [1, 0, 1], [0, 2, 0]]

    def test_n_zero_counts_original(self):
        response = count_cells(CountCellsPayload(grid=self.initial, rules=RULES, steps=0, cell_type=1))
        self.assertEqual(response["count"], 3)

    def test_next_generation_count_matches_grid_engine(self):
        for n in range(1, 5):
            for cell_type in (0, 1, 2):
                response = count_cells(CountCellsPayload(grid=self.initial, rules=RULES, steps=n, cell_type=cell_type))
                self.assertEqual(response["count"], count_after_n(self.initial,n,cell_type))

    def test_three_counts_cover_all_cells(self):
        counts = [count_after_n(self.initial,2,x) for x in (0,1,2)]
        self.assertEqual(sum(counts),9)

    def test_reject_negative_n(self):
        with self.assertRaises(HTTPException):
            count_cells(CountCellsPayload(grid=self.initial,rules=RULES,steps=-1,cell_type=1))

    def test_reject_invalid_cell_type(self):
        with self.assertRaises(HTTPException):
            count_cells(CountCellsPayload(grid=self.initial,rules=RULES,steps=1,cell_type=5))

if __name__ == '__main__':
    unittest.main()
