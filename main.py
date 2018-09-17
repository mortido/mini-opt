import random
import os

from solver_mut import Solution, Solver

if __name__ == "__main__":
    random.seed(4218)
    solver = Solver(log_dir="solutions")
    best = solver.solve(restore=True)
    print("\n\nBEST COLUTION ****************************************************\n", best)

