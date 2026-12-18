import pandas as pd
from pathlib import Path

print(Path.cwd())
print(__file__)
print(Path(__file__))
print(Path(__file__).parent)
print(Path(__file__).parent / "students.csv")