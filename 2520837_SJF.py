"""
Non-preemptive SJF CPU Scheduling Simulator (Tkinter GUI + console mode)
Student: Muhammad Nader Elkasas   ID: 2520837
Operating Systems - Assignment 2

Run:
    py 2520837_Muhammad_Nader_Elkasas_SJF.py            -> opens the GUI window
    py 2520837_Muhammad_Nader_Elkasas_SJF.py --tests    -> runs the 4 test cases in the console
    py 2520837_Muhammad_Nader_Elkasas_SJF.py --interactive -> enter processes in the console

SJF rule (non-preemptive): when the CPU is free, choose the arrived process
with the smallest burst time; ties go to the earlier arrival. If nothing has
arrived yet, the CPU stays idle until the next arrival.
"""

import sys
import tkinter as tk
from tkinter import ttk, messagebox


# ----------------------------------------------------------------------
# Console input (validates: whole numbers, AT >= 0, BT > 0)
# ----------------------------------------------------------------------
def read_int(prompt, min_value=None):
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print("  Error: please enter a whole number.")
            continue
        if min_value is not None and value < min_value:
            print(f"  Error: value must be >= {min_value}.")
            continue
        return value


def read_processes():
    """Ask the user for the processes; return a list of dicts {name, at, bt}."""
    n = read_int("Enter number of processes: ", 1)
    processes = []
    for i in range(n):
        print(f"\n--- Process {i + 1} ---")
        name = input("  Name: ").strip() or f"P{i + 1}"
        at = read_int("  Arrival time (AT, >=0): ", 0)
        bt = read_int("  Burst time (BT, >0): ", 1)
        processes.append({"name": name, "at": at, "bt": bt})
    return processes


# ----------------------------------------------------------------------
# Non-preemptive SJF
# ----------------------------------------------------------------------
def sjf(processes):
    """Non-preemptive SJF. Return (results, segments).

    results: one dict per process with name, at, bt, st, ct, tat, wt, rt
             (in running order)
    segments: list of (label, start, end) for the Gantt chart, including
              ("Idle", s, e) gaps.
    """
    remaining = [dict(p) for p in processes]
    results = []
    segments = []
    time = 0
    while remaining:
        # processes that have already arrived
        ready = [p for p in remaining if p["at"] <= time]
        if not ready:
            # nobody arrived yet: CPU idle until the next arrival
            nxt = min(p["at"] for p in remaining)
            segments.append(("Idle", time, nxt))
            time = nxt
            continue
        # smallest burst; tie -> earlier arrival (then input order via min stability)
        chosen = min(ready, key=lambda p: (p["bt"], p["at"]))
        remaining.remove(chosen)
        st = time
        ct = st + chosen["bt"]
        tat = ct - chosen["at"]
        wt = tat - chosen["bt"]      # == st - at
        rt = st - chosen["at"]       # == wt in non-preemptive SJF
        results.append({
            "name": chosen["name"], "at": chosen["at"], "bt": chosen["bt"],
            "st": st, "ct": ct, "tat": tat, "wt": wt, "rt": rt,
        })
        segments.append((chosen["name"], st, ct))
        time = ct
    return results, segments


def print_table(results):
    print("\n" + "=" * 62)
    print(f"{'Process':<9}{'AT':>6}{'BT':>6}{'ST':>6}{'CT':>6}{'TAT':>6}{'WT':>6}{'RT':>6}")
    print("-" * 62)
    for r in results:
        print(f"{r['name']:<9}{r['at']:>6}{r['bt']:>6}{r['st']:>6}{r['ct']:>6}"
              f"{r['tat']:>6}{r['wt']:>6}{r['rt']:>6}")
    print("-" * 62)
    n = len(results)
    avg_wt = sum(r["wt"] for r in results) / n
    avg_tat = sum(r["tat"] for r in results) / n
    avg_rt = sum(r["rt"] for r in results) / n
    print(f"Average Waiting Time     = {avg_wt:.2f}")
    print(f"Average Turnaround Time  = {avg_tat:.2f}")
    print(f"Average Response Time    = {avg_rt:.2f}")
    print("=" * 62)
    return avg_wt, avg_tat, avg_rt


def print_gantt(segments):
    """Text-based Gantt chart with time marks; idle periods shown as 'Idle'."""
    print("\nGantt Chart:")
    bar = "+"
    labels = "|"
    marks = ""
    for name, s, e in segments:
        width = max(6, (e - s) * 2)
        bar += "-" * width + "+"
        labels += f" {name:^{width - 1}}|"
        marks += f"{s:<{width + 1}}"
    marks += f"{segments[-1][2]}"
    print(bar)
    print(labels)
    print(bar)
    print(marks)
    print()


def run_console_tests():
    tests = [
        ("Test 1 - Worked example", [("P1", 0, 7), ("P2", 2, 4), ("P3", 4, 1), ("P4", 5, 4)]),
        ("Test 2 - Out-of-order input", [("P1", 1, 5), ("P2", 0, 3), ("P3", 2, 2), ("P4", 3, 6)]),
        ("Test 3 - Idle gap", [("P1", 0, 2), ("P2", 6, 3), ("P3", 7, 1), ("P4", 7, 2)]),
        ("Test 4 - Equal burst times (tie rule)", [("P1", 0, 4), ("P2", 1, 3), ("P3", 2, 3), ("P4", 3, 1)]),
    ]
    for title, data in tests:
        print("\n" + "#" * 62)
        print(title)
        print("#" * 62)
        procs = [{"name": n, "at": a, "bt": b} for n, a, b in data]
        results, segments = sjf(procs)
        print_table(results)
        print_gantt(segments)


# ----------------------------------------------------------------------
# Tkinter GUI (adapted from gui.py, SJF only, with RT)
# ----------------------------------------------------------------------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CPU Scheduling Simulator - SJF (non-preemptive)")
        self.geometry("980x700")
        self.minsize(920, 620)
        self.process_rows = []
        self._build()

    def _build(self):
        top = ttk.Frame(self, padding=10)
        top.pack(fill="x")
        ttk.Label(top, text="Algorithm: SJF - Shortest Job First (non-preemptive)",
                  font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky="w")
        btns = ttk.Frame(top)
        btns.grid(row=0, column=1, padx=12)
        ttk.Button(btns, text="Add Process", command=self.add_row).pack(side="left", padx=2)
        ttk.Button(btns, text="Remove Last", command=self.remove_last).pack(side="left", padx=2)
        ttk.Button(btns, text="Clear", command=self.clear_all).pack(side="left", padx=2)

        proc_frame = ttk.LabelFrame(self, text="Processes", padding=8)
        proc_frame.pack(fill="x", padx=10, pady=4)
        header = ttk.Frame(proc_frame)
        header.pack(fill="x")
        for txt, col in (("PID", 0), ("Arrival (AT)", 1), ("Burst (BT)", 2)):
            ttk.Label(header, text=txt, width=10, anchor="center",
                      font=("Segoe UI", 9, "bold")).grid(row=0, column=col, padx=4)
        self.proc_container = ttk.Frame(proc_frame)
        self.proc_container.pack(fill="x", pady=4)

        ttk.Button(self, text="Compute Schedule", command=self.compute).pack(pady=6)

        res_frame = ttk.LabelFrame(self, text="Results", padding=8)
        res_frame.pack(fill="both", expand=True, padx=10, pady=4)
        cols = ("PID", "AT", "BT", "ST", "CT", "TAT", "WT", "RT")
        self.tree = ttk.Treeview(res_frame, columns=cols, show="headings", height=8)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=90, anchor="center")
        self.tree.pack(fill="x")

        stats = ttk.Frame(res_frame)
        stats.pack(fill="x", pady=6)
        self.avg_wt_var = tk.StringVar(value="Average WT: -")
        self.avg_tat_var = tk.StringVar(value="Average TAT: -")
        self.avg_rt_var = tk.StringVar(value="Average RT: -")
        self.total_var = tk.StringVar(value="Total Time: -")
        ttk.Label(stats, textvariable=self.avg_wt_var).pack(side="left", padx=10)
        ttk.Label(stats, textvariable=self.avg_tat_var).pack(side="left", padx=10)
        ttk.Label(stats, textvariable=self.avg_rt_var).pack(side="left", padx=10)
        ttk.Label(stats, textvariable=self.total_var).pack(side="left", padx=10)

        gantt_frame = ttk.LabelFrame(self, text="Gantt Chart", padding=8)
        gantt_frame.pack(fill="x", padx=10, pady=4)
        self.gantt_canvas = tk.Canvas(gantt_frame, height=60, bg="#ffffff",
                                      highlightthickness=1, highlightbackground="#d1d5db")
        self.gantt_canvas.pack(fill="x")

        self.add_row("P1", 0, 7)
        self.add_row("P2", 2, 4)
        self.add_row("P3", 4, 1)
        self.add_row("P4", 5, 4)

    def add_row(self, pid=None, at=0, bt=5):
        idx = len(self.process_rows)
        frame = ttk.Frame(self.proc_container)
        frame.pack(fill="x", pady=2)
        pid_e = ttk.Entry(frame, width=10); pid_e.insert(0, pid or f"P{idx + 1}")
        at_e = ttk.Entry(frame, width=10); at_e.insert(0, str(at))
        bt_e = ttk.Entry(frame, width=10); bt_e.insert(0, str(bt))
        pid_e.grid(row=0, column=0, padx=4)
        at_e.grid(row=0, column=1, padx=4)
        bt_e.grid(row=0, column=2, padx=4)
        self.process_rows.append({"pid": pid_e, "at": at_e, "bt": bt_e, "frame": frame})

    def remove_last(self):
        if self.process_rows:
            row = self.process_rows.pop()
            row["frame"].destroy()

    def clear_all(self):
        for row in self.process_rows:
            row["frame"].destroy()
        self.process_rows.clear()
        for r in self.tree.get_children():
            self.tree.delete(r)
        self.gantt_canvas.delete("all")
        self.avg_wt_var.set("Average WT: -")
        self.avg_tat_var.set("Average TAT: -")
        self.avg_rt_var.set("Average RT: -")
        self.total_var.set("Total Time: -")

    def _read_processes(self):
        """Validate GUI entries: whole numbers, AT >= 0, BT > 0."""
        procs = []
        for row in self.process_rows:
            pid = row["pid"].get().strip() or "P"
            try:
                at = int(row["at"].get())
                bt = int(row["bt"].get())
            except ValueError:
                raise ValueError("Arrival and burst times must be whole numbers.")
            if at < 0:
                raise ValueError("Arrival time must be >= 0.")
            if bt <= 0:
                raise ValueError("Burst time must be > 0.")
            procs.append({"name": pid, "at": at, "bt": bt})
        return procs

    def compute(self):
        try:
            procs = self._read_processes()
        except ValueError as e:
            messagebox.showerror("Invalid input", str(e))
            return
        if not procs:
            messagebox.showwarning("No processes", "Add at least one process.")
            return
        results, segments = sjf(procs)
        for r in self.tree.get_children():
            self.tree.delete(r)
        for r in results:  # running order
            self.tree.insert("", "end", values=(r["name"], r["at"], r["bt"], r["st"],
                                                r["ct"], r["tat"], r["wt"], r["rt"]))
        n = len(results)
        self.avg_wt_var.set(f"Average WT: {sum(r['wt'] for r in results) / n:.2f}")
        self.avg_tat_var.set(f"Average TAT: {sum(r['tat'] for r in results) / n:.2f}")
        self.avg_rt_var.set(f"Average RT: {sum(r['rt'] for r in results) / n:.2f}")
        self.total_var.set(f"Total Time: {max(r['ct'] for r in results)}")
        self._draw_gantt(segments)

    def _draw_gantt(self, segments):
        c = self.gantt_canvas
        c.delete("all")
        if not segments:
            return
        c.update_idletasks()
        width = c.winfo_width() or 900
        total = max(s[2] for s in segments) - min(s[1] for s in segments)
        if total <= 0:
            total = 1
        x = 4
        y0, y1 = 8, 48
        for name, st, en in segments:
            dur = en - st
            w = max(28, int(width * dur / total) - 4)
            if name == "Idle":
                fill, text_color = "#e5e7eb", "#6b7280"
            else:
                fill, text_color = "#2563eb", "#ffffff"
            c.create_rectangle(x, y0, x + w, y1, fill=fill, outline="#9ca3af")
            c.create_text(x + w // 2, (y0 + y1) // 2, text=f"{name}\n{st}-{en}",
                          fill=text_color, font=("Segoe UI", 8))
            x += w + 2
            if x > width:
                break


def main():
    if "--tests" in sys.argv:
        run_console_tests()
    elif "--interactive" in sys.argv or "-i" in sys.argv:
        procs = read_processes()
        results, segments = sjf(procs)
        print_table(results)
        print_gantt(segments)
    else:
        app = App()
        app.mainloop()


if __name__ == "__main__":
    main()
