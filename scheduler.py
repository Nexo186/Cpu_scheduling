"""
CPU Scheduling Simulator (Operating Systems project)

Supports:
  1. FCFS  - First Come First Serve
  2. SJF   - Shortest Job First (non-preemptive)
  3. SRTF  - Shortest Remaining Time First (preemptive SJF)
  4. Priority (non-preemptive)
  5. Priority (preemptive)
  6. Round Robin

Input : process id, arrival time (AT), burst time (BT), priority (for priority algos)
Output: start time (ST), completion time (CT), turnaround time (TAT), waiting time (WT)
"""

from collections import deque


def read_int(prompt):
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("  Please enter a valid integer.")


def read_processes(need_priority=False):
    n = read_int("Enter number of processes: ")
    procs = []
    for i in range(n):
        print(f"\n--- Process {i + 1} ---")
        pid = input("  Process ID (e.g. P1): ").strip() or f"P{i + 1}"
        at = read_int("  Arrival Time (AT): ")
        bt = read_int("  Burst Time (BT): ")
        if bt <= 0:
            print("  Burst time must be > 0, setting to 1.")
            bt = 1
        if need_priority:
            pr = read_int("  Priority (lower = higher): ")
        else:
            pr = 0
        procs.append({"pid": pid, "at": at, "bt": bt, "pr": pr})
    return procs


def make_result(p, st, ct):
    tat = ct - p["at"]
    wt = tat - p["bt"]
    return {"pid": p["pid"], "at": p["at"], "bt": p["bt"],
            "st": st, "ct": ct, "tat": tat, "wt": wt}


def merge_segments(segs):
    out = []
    for pid, s, e in segs:
        if e <= s:
            continue
        if out and out[-1][0] == pid and out[-1][2] == s:
            out[-1] = (pid, out[-1][1], e)
        else:
            out.append((pid, s, e))
    return out


# ---------------- FCFS ----------------
def fcfs(procs):
    procs = sorted(procs, key=lambda p: (p["at"], p["pid"]))
    res = []
    segs = []
    time = 0
    for p in procs:
        if time < p["at"]:
            segs.append(("idle", time, p["at"]))
            time = p["at"]
        st = time
        time += p["bt"]
        ct = time
        res.append(make_result(p, st, ct))
        segs.append((p["pid"], st, ct))
    return res, merge_segments(segs)


# ---------------- SJF (non-preemptive) ----------------
def sjf(procs):
    procs = [dict(p) for p in procs]
    remaining = list(procs)
    res = []
    segs = []
    time = 0
    while remaining:
        available = [p for p in remaining if p["at"] <= time]
        if not available:
            nxt = min(p["at"] for p in remaining)
            segs.append(("idle", time, nxt))
            time = nxt
            continue
        p = min(available, key=lambda x: (x["bt"], x["at"], x["pid"]))
        remaining.remove(p)
        st = time
        time += p["bt"]
        ct = time
        res.append(make_result(p, st, ct))
        segs.append((p["pid"], st, ct))
    return res, merge_segments(segs)


# ---------------- Priority (non-preemptive) ----------------
def priority_np(procs):
    procs = [dict(p) for p in procs]
    remaining = list(procs)
    res = []
    segs = []
    time = 0
    while remaining:
        available = [p for p in remaining if p["at"] <= time]
        if not available:
            nxt = min(p["at"] for p in remaining)
            segs.append(("idle", time, nxt))
            time = nxt
            continue
        p = min(available, key=lambda x: (x["pr"], x["at"], x["pid"]))
        remaining.remove(p)
        st = time
        time += p["bt"]
        ct = time
        res.append(make_result(p, st, ct))
        segs.append((p["pid"], st, ct))
    return res, merge_segments(segs)


# ---------------- Round Robin ----------------
def round_robin(procs, quantum):
    procs = [dict(p) for p in procs]
    order = sorted(procs, key=lambda p: (p["at"], p["pid"]))
    remaining = {p["pid"]: p["bt"] for p in procs}
    completion = {}
    start_times = {}
    q = deque()
    time = 0
    i = 0
    segs = []
    while i < len(order) and order[i]["at"] <= time:
        q.append(order[i]["pid"])
        i += 1
    if not q and i < len(order):
        segs.append(("idle", time, order[i]["at"]))
        time = order[i]["at"]
        while i < len(order) and order[i]["at"] <= time:
            q.append(order[i]["pid"])
            i += 1

    pid_to_proc = {p["pid"]: p for p in procs}

    while q or i < len(order):
        if not q:
            segs.append(("idle", time, order[i]["at"]))
            time = order[i]["at"]
            while i < len(order) and order[i]["at"] <= time:
                q.append(order[i]["pid"])
                i += 1
            continue
        pid = q.popleft()
        if pid not in start_times:
            start_times[pid] = time
        run = min(quantum, remaining[pid])
        t0 = time
        remaining[pid] -= run
        time += run
        segs.append((pid, t0, time))
        while i < len(order) and order[i]["at"] <= time:
            q.append(order[i]["pid"])
            i += 1
        if remaining[pid] > 0:
            q.append(pid)
        else:
            completion[pid] = time

    res = []
    for p in procs:
        res.append(make_result(p, start_times[p["pid"]], completion[p["pid"]]))
    return res, merge_segments(segs)


# ---------------- Preemptive (SRTF / Priority) generic ----------------
def preemptive(procs, key_func):
    procs = [dict(p) for p in procs]
    remaining = {p["pid"]: p["bt"] for p in procs}
    pid_to_proc = {p["pid"]: p for p in procs}
    arrival_sorted = sorted(procs, key=lambda p: (p["at"], p["pid"]))
    start_times = {}
    completion = {}
    time = 0
    ready = []
    i = 0
    segs = []
    while i < len(arrival_sorted) and arrival_sorted[i]["at"] <= time:
        ready.append(arrival_sorted[i]["pid"])
        i += 1
    if not ready and i < len(arrival_sorted):
        segs.append(("idle", time, arrival_sorted[i]["at"]))
        time = arrival_sorted[i]["at"]
        while i < len(arrival_sorted) and arrival_sorted[i]["at"] <= time:
            ready.append(arrival_sorted[i]["pid"])
            i += 1

    while len(completion) < len(procs):
        candidates = [pid for pid in ready if pid not in completion]
        if not candidates:
            if i < len(arrival_sorted):
                segs.append(("idle", time, arrival_sorted[i]["at"]))
                time = arrival_sorted[i]["at"]
                while i < len(arrival_sorted) and arrival_sorted[i]["at"] <= time:
                    ready.append(arrival_sorted[i]["pid"])
                    i += 1
                continue
            else:
                break
        best = min(candidates, key=lambda pid: (key_func(pid_to_proc[pid], remaining[pid]),
                                                pid_to_proc[pid]["at"], pid))
        next_arrival = arrival_sorted[i]["at"] if i < len(arrival_sorted) else None
        run = remaining[best]
        if next_arrival is not None and next_arrival > time:
            run = min(run, next_arrival - time)
        if run <= 0:
            run = 1
        if best not in start_times:
            start_times[best] = time
        t0 = time
        remaining[best] -= run
        time += run
        segs.append((best, t0, time))
        while i < len(arrival_sorted) and arrival_sorted[i]["at"] <= time:
            ready.append(arrival_sorted[i]["pid"])
            i += 1
        if remaining[best] <= 0:
            completion[best] = time

    res = []
    for p in procs:
        res.append(make_result(p, start_times[p["pid"]], completion[p["pid"]]))
    return res, merge_segments(segs)


def srtf(procs):
    return preemptive(procs, lambda p, rem: rem)


def priority_p(procs):
    return preemptive(procs, lambda p, rem: p["pr"])


def print_table(res):
    print("\n" + "=" * 78)
    print(f"{'PID':<6}{'AT':>6}{'BT':>6}{'ST':>6}{'CT':>6}{'TAT':>6}{'WT':>6}")
    print("-" * 78)
    for r in res:
        print(f"{r['pid']:<6}{r['at']:>6}{r['bt']:>6}{r['st']:>6}{r['ct']:>6}{r['tat']:>6}{r['wt']:>6}")
    print("-" * 78)
    n = len(res)
    avg_tat = sum(r["tat"] for r in res) / n
    avg_wt = sum(r["wt"] for r in res) / n
    print(f"Average TAT = {avg_tat:.2f}")
    print(f"Average WT  = {avg_wt:.2f}")
    print("=" * 78)


def print_gantt(segs):
    print("\nGantt Chart:")
    bar = "|"
    for pid, s, e in segs:
        bar += f" {pid}({s}-{e}) |"
    print(bar)


def main():
    print("=== CPU Scheduling Simulator ===")
    print("1. FCFS")
    print("2. SJF (non-preemptive)")
    print("3. SRTF (preemptive SJF)")
    print("4. Priority (non-preemptive)")
    print("5. Priority (preemptive)")
    print("6. Round Robin")
    choice = read_int("Choose algorithm (1-6): ")

    need_pri = choice in (4, 5)
    procs = read_processes(need_priority=need_pri)

    if choice == 1:
        res, segs = fcfs(procs)
    elif choice == 2:
        res, segs = sjf(procs)
    elif choice == 3:
        res, segs = srtf(procs)
    elif choice == 4:
        res, segs = priority_np(procs)
    elif choice == 5:
        res, segs = priority_p(procs)
    elif choice == 6:
        q = read_int("Enter time quantum: ")
        res, segs = round_robin(procs, q)
    else:
        print("Invalid choice.")
        return

    print_table(res)
    print_gantt(segs)


if __name__ == "__main__":
    main()
