import tkinter as tk
from tkinter import ttk, messagebox

from scheduler import (
    fcfs, sjf, srtf, priority_np, priority_p, round_robin,
)

ALGOS = [
    "FCFS - First Come First Serve",
    "SJF - Shortest Job First (non-preemptive)",
    "SRTF - Shortest Remaining Time First (preemptive)",
    "Priority (non-preemptive)",
    "Priority (preemptive)",
    "Round Robin",
]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CPU Scheduling Simulator")
        self.geometry("980x720")
        self.minsize(900, 640)

        self.process_rows = []  # list of dicts: pid, at, bt, pr entries
        self._build()

    def _build(self):
        # --- top bar ---
        top = ttk.Frame(self, padding=10)
        top.pack(fill="x")

        ttk.Label(top, text="Algorithm:").grid(row=0, column=0, sticky="w")
        self.algo_var = tk.StringVar(value=ALGOS[0])
        self.algo_cb = ttk.Combobox(top, textvariable=self.algo_var, values=ALGOS,
                                    state="readonly", width=42)
        self.algo_cb.grid(row=0, column=1, padx=6)
        self.algo_cb.bind("<<ComboboxSelected>>", lambda e: self._algo_changed())

        ttk.Label(top, text="Quantum:").grid(row=0, column=2, padx=(12, 2))
        self.quantum_var = tk.StringVar(value="2")
        self.quantum_ent = ttk.Entry(top, textvariable=self.quantum_var, width=6)
        self.quantum_ent.grid(row=0, column=3)

        self.prio_label = ttk.Label(top, text="Priority (lower=higher)")
        # priority handled per row

        btns = ttk.Frame(top)
        btns.grid(row=0, column=4, padx=12)
        ttk.Button(btns, text="Add Process", command=self.add_row).pack(side="left", padx=2)
        ttk.Button(btns, text="Remove Last", command=self.remove_last).pack(side="left", padx=2)
        ttk.Button(btns, text="Clear", command=self.clear_all).pack(side="left", padx=2)

        # --- process table ---
        proc_frame = ttk.LabelFrame(self, text="Processes", padding=8)
        proc_frame.pack(fill="x", padx=10, pady=4)

        header = ttk.Frame(proc_frame)
        header.pack(fill="x")
        for txt, col, w in (("PID", 0, 8), ("Arrival (AT)", 1, 8), ("Burst (BT)", 2, 8), ("Priority", 3, 8)):
            ttk.Label(header, text=txt, width=w, anchor="center",
                      font=("Segoe UI", 9, "bold")).grid(row=0, column=col, padx=4)
        self.proc_container = ttk.Frame(proc_frame)
        self.proc_container.pack(fill="x", pady=4)

        # --- compute ---
        ttk.Button(self, text="Compute Schedule", command=self.compute).pack(pady=6)

        # --- results ---
        res_frame = ttk.LabelFrame(self, text="Results", padding=8)
        res_frame.pack(fill="both", expand=True, padx=10, pady=4)

        cols = ("PID", "AT", "BT", "ST", "CT", "TAT", "WT")
        self.tree = ttk.Treeview(res_frame, columns=cols, show="headings", height=8)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=90, anchor="center")
        self.tree.pack(fill="x")

        stats = ttk.Frame(res_frame)
        stats.pack(fill="x", pady=6)
        self.avg_tat_var = tk.StringVar(value="Average TAT: -")
        self.avg_wt_var = tk.StringVar(value="Average WT: -")
        self.total_var = tk.StringVar(value="Total Time: -")
        ttk.Label(stats, textvariable=self.avg_tat_var).pack(side="left", padx=12)
        ttk.Label(stats, textvariable=self.avg_wt_var).pack(side="left", padx=12)
        ttk.Label(stats, textvariable=self.total_var).pack(side="left", padx=12)

        # --- gantt ---
        gantt_frame = ttk.LabelFrame(self, text="Gantt Chart", padding=8)
        gantt_frame.pack(fill="x", padx=10, pady=4)
        self.gantt_canvas = tk.Canvas(gantt_frame, height=60, bg="#ffffff", highlightthickness=1,
                                      highlightbackground="#d1d5db")
        self.gantt_canvas.pack(fill="x")

        # seed rows
        self.add_row("P1", 0, 5, 2)
        self.add_row("P2", 1, 3, 1)
        self.add_row("P3", 2, 4, 3)
        self._algo_changed()

    def _is_prio(self):
        return "Priority" in self.algo_var.get()

    def _is_rr(self):
        return self.algo_var.get().startswith("Round Robin")

    def _algo_changed(self):
        # toggle quantum entry state
        if self._is_rr():
            self.quantum_ent.state(["!disabled"])
        else:
            self.quantum_ent.state(["disabled"])
        # toggle priority column visibility
        for row in self.process_rows:
            if self._is_prio():
                row["pr"].grid()
            else:
                row["pr"].grid_remove()

    def add_row(self, pid=None, at=0, bt=5, pr=1):
        idx = len(self.process_rows)
        frame = ttk.Frame(self.proc_container)
        frame.pack(fill="x", pady=2)
        pid_e = ttk.Entry(frame, width=8); pid_e.insert(0, pid or f"P{idx+1}")
        at_e = ttk.Entry(frame, width=8); at_e.insert(0, str(at))
        bt_e = ttk.Entry(frame, width=8); bt_e.insert(0, str(bt))
        pr_e = ttk.Entry(frame, width=8); pr_e.insert(0, str(pr))
        pid_e.grid(row=0, column=0, padx=4)
        at_e.grid(row=0, column=1, padx=4)
        bt_e.grid(row=0, column=2, padx=4)
        pr_e.grid(row=0, column=3, padx=4)
        if not self._is_prio():
            pr_e.grid_remove()
        self.process_rows.append({"pid": pid_e, "at": at_e, "bt": bt_e, "pr": pr_e, "frame": frame})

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
        self.avg_tat_var.set("Average TAT: -")
        self.avg_wt_var.set("Average WT: -")
        self.total_var.set("Total Time: -")

    def _read_processes(self):
        procs = []
        for row in self.process_rows:
            pid = row["pid"].get().strip() or "P"
            try:
                at = int(row["at"].get())
            except ValueError:
                at = 0
            try:
                bt = int(row["bt"].get())
            except ValueError:
                bt = 1
            if bt <= 0:
                bt = 1
            try:
                pr = int(row["pr"].get())
            except ValueError:
                pr = 0
            procs.append({"pid": pid, "at": at, "bt": bt, "pr": pr})
        return procs

    def compute(self):
        procs = self._read_processes()
        if not procs:
            messagebox.showwarning("No processes", "Add at least one process.")
            return
        algo = self.algo_var.get()
        try:
            if algo.startswith("FCFS"):
                res, segs = fcfs(procs)
            elif algo.startswith("SJF"):
                res, segs = sjf(procs)
            elif algo.startswith("SRTF"):
                res, segs = srtf(procs)
            elif algo.startswith("Priority (non"):
                res, segs = priority_np(procs)
            elif algo.startswith("Priority (pre"):
                res, segs = priority_p(procs)
            elif algo.startswith("Round Robin"):
                q = int(self.quantum_var.get())
                if q <= 0:
                    q = 1
                res, segs = round_robin(procs, q)
            else:
                return
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        # populate table
        for r in self.tree.get_children():
            self.tree.delete(r)
        # sort by ST then pid for display
        for r in sorted(res, key=lambda x: (x["st"], x["pid"])):
            self.tree.insert("", "end", values=(r["pid"], r["at"], r["bt"], r["st"], r["ct"], r["tat"], r["wt"]))
        n = len(res)
        avg_tat = sum(r["tat"] for r in res) / n
        avg_wt = sum(r["wt"] for r in res) / n
        total = max(r["ct"] for r in res)
        self.avg_tat_var.set(f"Average TAT: {avg_tat:.2f}")
        self.avg_wt_var.set(f"Average WT: {avg_wt:.2f}")
        self.total_var.set(f"Total Time: {total}")

        self._draw_gantt(segs)

    def _draw_gantt(self, segs):
        c = self.gantt_canvas
        c.delete("all")
        if not segs:
            return
        c.update_idletasks()
        width = c.winfo_width() or 900
        total = max(s[2] for s in segs) - min(s[1] for s in segs)
        if total <= 0:
            total = 1
        x = 4
        y0, y1 = 8, 48
        for s in segs:
            pid, st, en = s
            dur = en - st
            w = max(24, int(width * dur / total) - 4)
            if pid == "idle":
                fill = "#e5e7eb"
                text_color = "#6b7280"
            else:
                fill = "#2563eb"
                text_color = "#ffffff"
            c.create_rectangle(x, y0, x + w, y1, fill=fill, outline="#9ca3af")
            c.create_text(x + w // 2, (y0 + y1) // 2, text=f"{pid}\n{st}-{en}",
                         fill=text_color, font=("Segoe UI", 8))
            x += w + 2
            if x > width:
                break


if __name__ == "__main__":
    app = App()
    app.mainloop()
