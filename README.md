# Shuttle Stop Crowd Ranking: Merge Sort Visualizer

## Chosen Problem

**Shuttle Stop Crowd Ranking.** Given campus shuttle stops with crowd estimates `(stop_name, crowd_count)`, rank them from most to least crowded so we know where to send an extra shuttle, and show step by step how the ordering is built.

## Chosen Algorithm

**Merge Sort** (implemented by hand in `app.py`, no `sorted()` / `list.sort()`).

Why it fits:
- **Stable.** Stops with equal crowd counts keep the order they were entered, so ties are predictable and explainable (the left run wins ties because the comparison is `>=`).
- **Guaranteed O(n log n)** in best, average and worst case, so it behaves the same on already-sorted, reversed or random data (Quick Sort can degrade to O(n²) with bad pivots).
- **Easy to teach visually.** Split, then merge two sorted runs, then repeat. Each merge is a clear, small step.
- **Assumptions:** each record is `(name, whole-number count)`; counts are between 0 and 100000; at most 20 stops (to keep the animation readable).
- **Preconditions:** Merge Sort needs no pre-ordered data. The only preconditions are on the *input format*, and the app enforces them with validation (see Testing). The two runs being merged are always already sorted by construction (base case: a run of 1 item).

## Demo

Demo: https://www.youtube.com/watch?v=Lp9NiX7impI

**What the user sees during the simulation**

| Highlight | Meaning |
|---|---|
| Grey bar | Not part of the current step |
| Blue bar | Segment currently being split or merged |
| Green bar | Already written back during the current merge (final ranking row if on the last step) |
| Orange bar | The item that was just placed |
| Yellow chip | Next candidate at the front of the left/right run |

Bar height = crowd count. The sentence above the chart explains each comparison in plain English.

## Problem Breakdown & Computational Thinking

- **Decomposition:** (1) parse and validate the input, (2) split the list in half recursively until runs have 1 item, (3) merge two sorted runs by repeatedly comparing their front items, (4) record a snapshot ("frame") after each split/compare, (5) render frames and the final ranking with the top N highlighted.
- **Pattern recognition:** the same "split, sort each half, merge" pattern repeats at every level; every merge repeats "compare the two front items, take the larger crowd, advance that run".
- **Abstraction:** *shown* are the list, the current segment, the two runs and each comparison. *Hidden* are recursion stack details, index arithmetic and the temporary copies' memory handling.
- **Algorithm design (input, process, output):** a text box (`name, count` per line) and Top N go in; validation and Merge Sort with frame recording run; a step-through animation, the final ranking table and a recommendation come out. Data types: input is a multi-line `str`, parsed into a `list` of `(str, int)` tuples; frames are a `list` of `dict`.

```mermaid
flowchart TD
    A[User enters stops and Top N] --> B{Input valid?}
    B -- No --> C[Show helpful error messages]
    C --> A
    B -- Yes --> D[Merge Sort: split list recursively]
    D --> E[Merge two sorted runs: compare front items, take larger crowd]
    E --> F[Record a frame after each step]
    F --> G{More work?}
    G -- Yes --> D
    G -- No --> H[Sorted list ready]
    H --> I[Show step-through animation: slider / buttons / Play]
    H --> J[Show final ranking, top N highlighted, recommendation]
```

## Steps to Run (local)

```bash
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:7860. Run the tests with `python test_sort.py`.

`requirements.txt` contains `gradio>=4.44`. The app reads the port from the `PORT` environment variable and listens on `0.0.0.0`, which is what Render needs.

**Render settings:** Web Service, build command `pip install -r requirements.txt`, start command `python app.py`.

## Render Link

Deployed Render URL : https://cisc121-merge-sort-eiq3.onrender.com

GitHub repository: https://github.com/murumkararyan-a11y/cisc121-merge-sort

## Testing

Run `python test_sort.py`. Python's built-in `sorted()` is used **only** inside the tests to check the hand-written sort.

| Test | Expected | Actual |
|---|---|---|
| Typical list of 4 stops | Descending by crowd | Pass |
| Single item | Unchanged | Pass |
| Two items | Larger first | Pass |
| Already sorted / reverse sorted | Descending order | Pass |
| All equal counts | Original order kept (stable) | Pass |
| Mixed duplicates | Correct, ties stable | Pass |
| Zeros | Handled | Pass |
| 300 random lists (1-20 stops) | Match reference stable sort | Pass |
| Input list not modified | Original untouched | Pass |
| Empty input | Error message | Pass |
| Missing comma (`Library 120`) | Error with line number | Pass |
| Non-number count (`abc`) | Error with line number | Pass |
| Negative count | Error | Pass |
| Empty stop name | Error | Pass |
| 21 stops | Error (limit 20) | Pass |
| Comma in name (`Hall, East, 40`) | Parsed as name `Hall, East`, 40 | Pass |
| Extra whitespace / blank lines | Parsed correctly | Pass |
| Top N out of range or blank | Error message in the UI | Pass |

[All tests passing](tests_passed.png)

## Author & AI Acknowledgment

- **Author:** *Aryan Murumkar 20615236*
- **Sources:** Gradio documentation; VisuAlgo (sorting visualizations) for ideas on how to present merge steps; CISC 121 course notes on Merge Sort.
- **AI use (Level 4):** I used Claude (Anthropic) to generate the code and documentation for this project. Claude wrote app.py (input validation, the hand-written Merge Sort with step recording, and the Gradio interface), test_sort.py, requirements.txt. I did the computational thinking and made the flowchart. I ran the tests and the app myself, tried the edge cases listed in the Testing section, recorded the demo, and deployed the project to GitHub and Render.  I reviewed the work, I understand how the algorithm works, and I am responsible for the accuracy of everything submitted. I reviewed, ran and tested the code.
