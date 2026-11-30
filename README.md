# GSU Smart Campus Scheduler

CS 11 – Discrete Structures 2 · Final Project · A.Y. 2026–2027, First Semester

A Python program that applies logic, relations, counting, graphs and trees to
scheduling and navigation problems at Guimaras State University. It reads the
instructor's data from CSV files, computes every answer itself, and prints its
working steps (formulas, truth tables, algorithm steps) together with the result.

## Group members

| Name | Module(s) |
|------|-----------|
| _(write name)_ | _(e.g. Module 1)_ |
| _(write name)_ | _(e.g. Module 2)_ |
| _(write name)_ | _(...)_ |

## Requirements

- **Python 3.8 or newer** (developed and tested on Python 3.13)
- No extra packages. Only the Python standard library is used, so nothing needs to be installed with `pip`.

Check your version:

```
python --version
```

(On Mac/Linux you may need `python3` instead of `python`.)

## Installation

1. Install Python from https://www.python.org/downloads/ (tick **"Add Python to PATH"** on Windows).
2. Get the project:
   - With Git: `git clone https://github.com/jeyaah/gsu-scheduler.git`
   - Or download the ZIP from GitHub (**Code → Download ZIP**) and unzip it.
3. Open a terminal inside the project folder:
   ```
   cd gsu-scheduler
   ```

## How to run

```
python main.py
```

A menu appears:

```
--- GSU Smart Campus Scheduler ---
1. Prerequisite Checker
2. Logic Rule Validator
3. Exam Scheduler
4. Route Finder
5. Counting Calculator
0. Exit
```

Type a number and press Enter. Each module can also be run on its own:

```
python modules/m1_prereq.py
python modules/m2_logic.py
python modules/m3_exam.py
python modules/m4_route.py
python modules/m5_counting.py
```

Module 5 first solves the Table A6 problems, then asks
`Try your own numbers? (y/n)`. Answer `y` to enter your own values.

## How to run the tests

```
python -m unittest discover tests -v
```

All tests should print `ok`. They check every module against the provided data
(including the circular prerequisite in Table A2) and several edge cases.

## Project structure

```
gsu-scheduler/
├── data/                    CSV files with the instructor's data (Appendix A)
│   ├── A1_prerequisites.csv
│   ├── A2_cycle_test.csv
│   ├── A3_rules.csv
│   ├── A4_enrollments.csv
│   ├── A5_campus_map.csv
│   └── A6_counting.csv
├── modules/
│   ├── m1_prereq.py         Module 1 - Prerequisite Checker
│   ├── m2_logic.py          Module 2 - Logic Rule Validator
│   ├── m3_exam.py           Module 3 - Exam Scheduler
│   ├── m4_route.py          Module 4 - Route Finder
│   └── m5_counting.py       Module 5 - Counting Calculator
├── tests/
│   └── test_all.py          Automated tests for all modules
├── main.py                  Menu that runs the modules
├── utils.py                 Shared CSV-reading helpers
└── README.md
```

The program reads the data from `data/`. Do not change those files; the
answers are computed from them each time the program runs.

## What each module does

| Module | Input | Method | Output |
|--------|-------|--------|--------|
| 1. Prerequisite Checker | A1, A2 | Prerequisites as a relation / directed graph; Kahn's topological sort; depth-first search to find a cycle | A valid course order, or the circular prerequisite (A2: CS201 → CS203 → CS202 → CS201) without crashing |
| 2. Logic Rule Validator | A3 | Parser for the logic symbols; evaluation of all 2⁴ = 16 rows | Truth table with a column for every sub-statement, and the classification (tautology, contradiction or contingency) |
| 3. Exam Scheduler | A4 | Conflict graph; clique lower bound; backtracking graph coloring | Conflicts, minimum number of time slots, and the slot of every subject |
| 4. Route Finder | A5 | Dijkstra (shortest path), Kruskal (minimum spanning tree), BFS and DFS (neighbors in alphabetical order) | Shortest paths and distances, MST edges and total length, traversal orders |
| 5. Counting Calculator | A6 | Permutations, combinations, product rule, circular and restricted arrangements, inclusion-exclusion, binomial theorem, Pascal's triangle | Formula, substituted numbers and answer for each problem; accepts your own numbers |

## Sample output (Module 3)

```
RESULT: minimum number of time slots = 3
  Slot 1: CS101, CS106, ENG101, NSTP1
  Slot 2: CS103, IT101, MATH101
  Slot 3: PE101

Verification: no conflicting pair shares a slot -> True
```

## Troubleshooting

- **`python` is not recognized** — reinstall Python and tick "Add Python to PATH", or use `py main.py` on Windows / `python3 main.py` on Mac and Linux.
- **`FileNotFoundError` for a CSV** — make sure the six CSV files are inside the `data/` folder and have the file names shown above.
- **`ModuleNotFoundError: modules`** — run the program from the project folder (`cd gsu-scheduler`), not from a different directory.
- **Strange symbols in Module 2 output on Windows** — use Windows Terminal or VS Code's terminal, or run `chcp 65001` first so the logic symbols (∧ ∨ → ↔ ¬) display correctly.

## References

_(Add every source your group used, in a consistent format, and match them to the technical paper.)_

1. Rosen, K. H. *Discrete Mathematics and Its Applications.* McGraw-Hill.
2. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. *Introduction to Algorithms.* MIT Press.
3. Python Software Foundation. Python documentation. https://docs.python.org/3/