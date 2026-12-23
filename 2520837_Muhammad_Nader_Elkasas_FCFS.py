"""
FCFS CPU Scheduling Simulator
Student: Muhammad Nader Elkasas   ID: 2520837
Operating Systems - Assignment 3
"""

import sys


def read_int(prompt, min_value=None):
    """Read a whole number, rejecting invalid input."""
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
    """Ask the user for the processes; return a list of dicts (name, at, bt)."""
    n = read_int("Enter number of processes: ", 1)
    processes = []
    for i in range(n):
        print(f"\n--- Process {i + 1} ---")
        name = input("  Name: ").strip() or f"P{i + 1}"
        at = read_int("  Arrival time (AT, >=0): ", 0)
        bt = read_int("  Burst time (BT, >0): ", 1)
        processes.append({"name": name, "at": at, "bt": bt})
    return processes


def fcfs(processes):
    """Return one result dict per process (ST, CT, TAT, WT, RT)."""
    # sort by arrival time; ties keep input order (stable sort)
    ordered = sorted(processes, key=lambda p: p["at"])
    results = []
    current_time = 0
    for p in ordered:
        if current_time < p["at"]:
            current_time = p["at"]          # idle gap
        st = current_time
        ct = st + p["bt"]
        tat = ct - p["at"]
        wt = tat - p["bt"]
        rt = st - p["at"]
        results.append({
            "name": p["name"], "at": p["at"], "bt": p["bt"],
            "st": st, "ct": ct, "tat": tat, "wt": wt, "rt": rt,
        })
        current_time = ct
    return results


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


def print_gantt(results):
    """Text-based Gantt chart with time marks; idle periods shown as 'Idle'."""
    # rebuild segments including idle gaps
    segs = []
    t = 0
    for r in results:
        if t < r["st"]:
            segs.append(("Idle", t, r["st"]))
        segs.append((r["name"], r["st"], r["ct"]))
        t = r["ct"]
    # header bar
    print("\nGantt Chart:")
    bar = "+"
    labels = "|"
    marks = ""
    pos = 0
    for name, s, e in segs:
        width = max(6, (e - s) * 2)
        bar += "-" * width + "+"
        labels += f" {name:^{width - 1}}|"
        marks += f"{s:<{width + 1}}"
    marks += f"{segs[-1][2]}"
    print(bar)
    print(labels)
    print(bar)
    print(marks)
    print()


def run_test(processes):
    res = fcfs(processes)
    print_table(res)
    print_gantt(res)


def main():
    # Run all four required test cases first.
    tests = [
        ("Test 1 - Worked example", [("P1", 0, 24), ("P2", 1, 3), ("P3", 3, 3)]),
        ("Test 2 - Out of arrival order", [("P1", 2, 6), ("P2", 0, 4), ("P3", 4, 3), ("P4", 5, 5)]),
        ("Test 3 - Idle gap", [("P1", 0, 3), ("P2", 10, 4), ("P3", 11, 2)]),
        ("Test 4 - Equal arrival times", [("P1", 0, 5), ("P2", 0, 2), ("P3", 0, 4)]),
    ]
    for title, data in tests:
        print("\n" + "#" * 62)
        print(title)
        print("#" * 62)
        procs = [{"name": n, "at": a, "bt": b} for n, a, b in data]
        run_test(procs)

    # Optional interactive mode
    if "--interactive" in sys.argv or "-i" in sys.argv:
        print("\n" + "#" * 62)
        print("Interactive mode")
        print("#" * 62)
        procs = read_processes()
        res = fcfs(procs)
        print_table(res)
        print_gantt(res)


if __name__ == "__main__":
    main()
