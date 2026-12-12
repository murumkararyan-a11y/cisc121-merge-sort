"""
Shuttle Stop Crowd Ranking - Merge Sort visual simulation (CISC 121 project)

Problem : rank campus shuttle stops by crowd_count (most crowded first) so we know
          where to send an extra shuttle.
Algorithm: Merge Sort, implemented by hand (no sorted(), list.sort(), etc.).
Data    : a Python list of tuples (stop_name: str, crowd_count: int).
UI      : Gradio. The sort records a "frame" (snapshot) at every meaningful step,
          and the UI replays those frames so the user can step through them.
"""

import html
import os
import random
import time

import gradio as gr

MAX_STOPS = 20  # keeps the animation readable on a normal screen
MAX_COUNT = 100000

SAMPLE_TEXT = """Stauffer Library, 120
Goodes Hall, 85
ARC (Athletics Centre), 210
Kingston Hall, 85
Union Station, 45
Jock Harty Arena, 160
West Campus, 30
Mac-Corry, 95"""

STOP_NAMES = [
    "Stauffer Library", "Goodes Hall", "ARC", "Kingston Hall", "Union Station",
    "Jock Harty Arena", "West Campus", "Mac-Corry", "Beamish-Munro", "Dupuis Hall",
    "Duncan McArthur", "Victoria Hall", "Leonard Hall", "Chernoff Hall",
    "Richardson Stadium", "Ban Righ", "Botterell Hall", "Biosciences", "Policy Studies",
    "Walter Light Hall",
]


# --------------------------------------------------------------------------
# 1. Input handling and validation
# --------------------------------------------------------------------------
def parse_input(text):
    """Turn lines like 'Stop name, 120' into [(name, count), ...].

    Returns (records, errors). If errors is non-empty, records must not be used.
    """
    records, errors = [], []
    lines = [ln.strip() for ln in (text or "").splitlines() if ln.strip()]
    if not lines:
        return [], ["Please enter at least one stop (one per line, e.g. `Library, 120`)."]
    if len(lines) > MAX_STOPS:
        return [], [f"Too many stops ({len(lines)}). Please use at most {MAX_STOPS} so the animation stays readable."]
    for number, line in enumerate(lines, start=1):
        if "," not in line:
            errors.append(f"Line {number} (`{line}`): expected `name, crowd_count` separated by a comma.")
            continue
        name, count_text = line.rsplit(",", 1)  # rsplit so names may contain commas
        name, count_text = name.strip(), count_text.strip()
        if not name:
            errors.append(f"Line {number}: the stop name is empty.")
            continue
        try:
            count = int(count_text)
        except ValueError:
            errors.append(f"Line {number} (`{name}`): crowd count `{count_text}` is not a whole number.")
            continue
        if count < 0 or count > MAX_COUNT:
            errors.append(f"Line {number} (`{name}`): crowd count must be between 0 and {MAX_COUNT}.")
            continue
        records.append((name, count))
    return records, errors


def generate_random_text(n, seed):
    """Create random sample data (counts may repeat, which shows off stability)."""
    n = max(1, min(int(n or 8), MAX_STOPS))
    rng = random.Random(None if seed in (None, "") else int(seed))
    names = STOP_NAMES[:]
    rng.shuffle(names)
    return "\n".join(f"{names[i]}, {rng.randint(0, 25) * 10}" for i in range(n))


# --------------------------------------------------------------------------
# 2. Merge Sort (hand-written) that records a frame for each step
# --------------------------------------------------------------------------
def merge_sort_with_frames(records):
    """Sort records by crowd_count, DESCENDING (most crowded first).

    Returns (sorted_list, frames). Each frame is a dict describing what the
    array looks like and what to highlight. Ties keep their original order
    (stable) because the left run wins when counts are equal.
    """
    arr = list(records)  # work on a copy; the user's data is untouched
    frames = []

    def snap(text, lo=None, hi=None, placed_to=None, just=None, left=(), right=()):
        frames.append({
            "arr": list(arr), "lo": lo, "hi": hi, "placed_to": placed_to,
            "just": just, "left": list(left), "right": list(right), "text": text,
        })

    def merge(lo, mid, hi):
        """Merge the sorted runs arr[lo:mid] and arr[mid:hi] back into arr[lo:hi]."""
        left, right = arr[lo:mid], arr[mid:hi]  # copies of the two runs
        i = j = 0
        k = lo  # next slot to fill in arr
        snap(f"Merge the two sorted runs (positions {lo + 1}-{mid} and {mid + 1}-{hi}).",
             lo, hi, lo, None, left, right)
        while i < len(left) and j < len(right):
            a, b = left[i], right[j]
            # '>=' (not '>') so equal counts take the LEFT item first -> stable
            if a[1] >= b[1]:
                arr[k] = a
                i += 1
                msg = f"Compare {a[0]} ({a[1]}) with {b[0]} ({b[1]}): {a[1]} >= {b[1]}, so {a[0]} goes first."
            else:
                arr[k] = b
                j += 1
                msg = f"Compare {a[0]} ({a[1]}) with {b[0]} ({b[1]}): {b[1]} > {a[1]}, so {b[0]} goes first."
            snap(msg, lo, hi, k + 1, k, left[i:], right[j:])
            k += 1
        # One run is empty: copy whatever is left of the other run (already in order)
        while i < len(left):
            arr[k] = left[i]
            i += 1
            snap(f"Right run is empty, so copy {arr[k][0]} ({arr[k][1]}) from the left run.",
                 lo, hi, k + 1, k, left[i:], right[j:])
            k += 1
        while j < len(right):
            arr[k] = right[j]
            j += 1
            snap(f"Left run is empty, so copy {arr[k][0]} ({arr[k][1]}) from the right run.",
                 lo, hi, k + 1, k, left[i:], right[j:])
            k += 1

    def sort(lo, hi):
        """Recursively sort arr[lo:hi] (hi is exclusive)."""
        if hi - lo <= 1:  # base case: 0 or 1 item is already sorted
            return
        mid = (lo + hi) // 2
        snap(f"Split positions {lo + 1}-{hi} into {lo + 1}-{mid} and {mid + 1}-{hi}.", lo, hi, lo)
        sort(lo, mid)
        sort(mid, hi)
        merge(lo, mid, hi)

    snap("Start: the unsorted list.")
    sort(0, len(arr))
    snap("Done! The list is sorted from most to least crowded.", placed_to=len(arr))
    return arr, frames


# --------------------------------------------------------------------------
# 3. Rendering (HTML) helpers
# --------------------------------------------------------------------------
LEGEND = """
<div style="font-size:13px;margin:6px 0;display:flex;gap:14px;flex-wrap:wrap">
  <span><span style="background:#cbd5e1;padding:0 8px">&nbsp;</span> outside current step</span>
  <span><span style="background:#93c5fd;padding:0 8px">&nbsp;</span> segment being worked on</span>
  <span><span style="background:#86efac;padding:0 8px">&nbsp;</span> already merged in place</span>
  <span><span style="background:#fb923c;padding:0 8px">&nbsp;</span> item just placed</span>
  <span><span style="background:#fde047;padding:0 8px">&nbsp;</span> next candidate in a run</span>
</div>"""


def render_frame(frame, step_no, total):
    """Draw one frame as bars (height = crowd count) plus the two runs being merged."""
    arr = frame["arr"]
    biggest = max([c for _, c in arr] + [1])
    bars = []
    for pos, (name, count) in enumerate(arr):
        colour = "#cbd5e1"
        lo, hi = frame["lo"], frame["hi"]
        if lo is not None and lo <= pos < hi:
            colour = "#93c5fd"  # inside the segment being split/merged
            if frame["placed_to"] is not None and pos < frame["placed_to"]:
                colour = "#86efac"  # already written back during this merge
        if lo is None and frame["placed_to"] is not None:  # final frame
            colour = "#86efac"
        if frame["just"] == pos:
            colour = "#fb923c"
        height = 20 + int(130 * count / biggest)
        bars.append(
            f'<div style="display:flex;flex-direction:column;justify-content:flex-end;align-items:center;'
            f'width:64px;margin:0 2px">'
            f'<div style="font-size:12px;font-weight:bold">{count}</div>'
            f'<div style="background:{colour};height:{height}px;width:100%;border-radius:4px 4px 0 0"></div>'
            f'<div style="font-size:10px;text-align:center;height:34px;overflow:hidden;color:#334155">'
            f'{html.escape(name)}</div></div>'
        )

    def chips(items, title):
        if not items:
            return f'<div style="margin:2px 0"><b>{title}:</b> <i>(empty)</i></div>'
        parts = []
        for idx, (name, count) in enumerate(items):
            bg = "#fde047" if idx == 0 else "#e2e8f0"  # first = next candidate
            parts.append(f'<span style="background:{bg};padding:2px 8px;margin:2px;border-radius:10px;'
                         f'display:inline-block;font-size:12px">{html.escape(name)} ({count})</span>')
        return f'<div style="margin:2px 0"><b>{title}:</b> {"".join(parts)}</div>'

    runs = ""
    if frame["lo"] is not None and (frame["left"] or frame["right"] or "Merge the two" in frame["text"]
                                    or frame["just"] is not None):
        runs = chips(frame["left"], "Left run (remaining)") + chips(frame["right"], "Right run (remaining)")

    return (
        f'<div style="font-family:sans-serif">'
        f'<div style="font-size:15px;margin-bottom:6px"><b>Step {step_no} of {total}:</b> '
        f'{html.escape(frame["text"])}</div>'
        f'<div style="display:flex;align-items:flex-end;overflow-x:auto;padding:6px 0">{"".join(bars)}</div>'
        f'{runs}{LEGEND}</div>'
    )


def render_result(sorted_records, top_n):
    """Final ranking table + plain-English explanation."""
    rows = []
    for rank, (name, count) in enumerate(sorted_records, start=1):
        top = rank <= top_n
        style = "background:#16a34a;font-weight:bold" if top else ""
        rows.append(f'<tr style="{style}"><td style="padding:4px 10px">{rank}</td>'
                    f'<td style="padding:4px 10px">{html.escape(name)}</td>'
                    f'<td style="padding:4px 10px">{count}</td></tr>')
    best_name, best_count = sorted_records[0]
    ties = [n for n, c in sorted_records if c == best_count]
    note = f"**Recommendation:** send the extra shuttle to **{best_name}** ({best_count} people waiting)."
    if len(ties) > 1:
        note += f" It is tied with {', '.join(ties[1:])}; ties keep the order you entered them (Merge Sort is stable)."
    table = ('<table style="border-collapse:collapse;font-family:sans-serif">'
             '<tr style="background:#cbd5e1"><th style="padding:4px 10px">Rank</th>'
             '<th style="padding:4px 10px">Stop</th><th style="padding:4px 10px">Crowd</th></tr>'
             + "".join(rows) + "</table>")
    return table, note + f"\n\nThe top {top_n} stop(s) are highlighted in green."


# --------------------------------------------------------------------------
# 4. Gradio callbacks
# --------------------------------------------------------------------------
def run_sort(text, top_n):
    """Validate input, run Merge Sort, and return everything the UI needs."""
    records, errors = parse_input(text)
    try:
        top_n = int(top_n)
    except (TypeError, ValueError):
        errors.append("Top N must be a whole number.")
        top_n = 1
    if not errors and not 1 <= top_n <= len(records):
        errors.append(f"Top N must be between 1 and the number of stops ({len(records)}).")
    if errors:
        msg = "**Please fix the following:**\n\n" + "\n".join(f"- {e}" for e in errors)
        return [], "", gr.update(minimum=1, maximum=2, value=1), msg, "", ""
    sorted_records, frames = merge_sort_with_frames(records)
    table, note = render_result(sorted_records, top_n)
    first = render_frame(frames[0], 1, len(frames))
    return (frames, first, gr.update(minimum=1, maximum=len(frames), value=1, step=1),
            f"Sorted {len(records)} stops in {len(frames)} steps. Use the slider, the buttons, or Play.",
            table, note)


def show_step(frames, step):
    if not frames:
        return ""
    step = max(1, min(int(step), len(frames)))
    return render_frame(frames[step - 1], step, len(frames))


def move(frames, step, delta):
    if not frames:
        return gr.update(), ""
    new = max(1, min(int(step) + delta, len(frames)))
    return new, show_step(frames, new)


def jump(frames, where):
    if not frames:
        return gr.update(), ""
    new = 1 if where == "first" else len(frames)
    return new, show_step(frames, new)


def play(frames, step, speed):
    """Auto-play from the current step to the end."""
    if not frames:
        return
    for s in range(int(step), len(frames) + 1):
        yield s, show_step(frames, s)
        time.sleep(float(speed))


def fill_random(n, seed):
    return generate_random_text(n, seed)


# --------------------------------------------------------------------------
# 5. User interface
# --------------------------------------------------------------------------
with gr.Blocks(title="Shuttle Stop Ranking - Merge Sort") as demo:
    gr.Markdown(
        "# Shuttle Stop Crowd Ranking (Merge Sort)\n"
        "**What this does:** ranks campus shuttle stops from most to least crowded so you know where "
        "to send an extra shuttle, and shows how **Merge Sort** gets there step by step.\n\n"
        "**How to use:** 1) enter one stop per line as `name, crowd_count` (or click *Generate random data*), "
        "2) choose how many top stops to shortlist, 3) click **Sort and visualize**, "
        "4) step through the animation with the slider, buttons or Play."
    )
    frames_state = gr.State([])

    with gr.Row():
        with gr.Column(scale=1):
            data_box = gr.Textbox(label="Stops (one per line: name, crowd_count)", lines=10, value=SAMPLE_TEXT)
            top_n_box = gr.Number(label="Top N stops to shortlist", value=3, precision=0)
            with gr.Row():
                n_box = gr.Number(label="How many random stops", value=8, precision=0)
                seed_box = gr.Number(label="Random seed (optional)", value=None, precision=0)
            random_btn = gr.Button("Generate random data")
            run_btn = gr.Button("Sort and visualize", variant="primary")
            status = gr.Markdown()
        with gr.Column(scale=2):
            viz = gr.HTML(label="Visualization")
            step_slider = gr.Slider(1, 2, value=1, step=1, label="Step")
            with gr.Row():
                first_btn = gr.Button("|< First")
                prev_btn = gr.Button("< Prev")
                next_btn = gr.Button("Next >")
                last_btn = gr.Button("Last >|")
            with gr.Row():
                play_btn = gr.Button("Play from current step")
                speed = gr.Slider(0.1, 2.0, value=0.6, step=0.1, label="Seconds per step")

    gr.Markdown("## Final ranking")
    result_html = gr.HTML()
    result_note = gr.Markdown()

    run_btn.click(run_sort, [data_box, top_n_box],
                  [frames_state, viz, step_slider, status, result_html, result_note])
    random_btn.click(fill_random, [n_box, seed_box], data_box)
    step_slider.release(show_step, [frames_state, step_slider], viz)
    prev_btn.click(lambda f, s: move(f, s, -1), [frames_state, step_slider], [step_slider, viz])
    next_btn.click(lambda f, s: move(f, s, 1), [frames_state, step_slider], [step_slider, viz])
    first_btn.click(lambda f: jump(f, "first"), [frames_state], [step_slider, viz])
    last_btn.click(lambda f: jump(f, "last"), [frames_state], [step_slider, viz])
    play_btn.click(play, [frames_state, step_slider, speed], [step_slider, viz])

if __name__ == "__main__":
    # Render provides the port in $PORT and needs the app to listen on 0.0.0.0
    demo.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 7860)))
