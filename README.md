# CPU Scheduling Simulator

Operating Systems college project. Computes **Start Time (ST)**, **Completion Time (CT)**,
**Turnaround Time (TAT)** and **Waiting Time (WT)** for processes.

## Algorithms
1. FCFS (First Come First Serve)
2. SJF (Shortest Job First, non-preemptive)
3. SRTF (Shortest Remaining Time First, preemptive)
4. Priority (non-preemptive)
5. Priority (preemptive)
6. Round Robin

## Run (GUI)
```bash
python gui.py
```
Tkinter desktop app: choose algorithm, add/remove processes, click "Compute Schedule".
Priority column and Quantum box appear as needed.

## Run (CLI)
```bash
python scheduler.py
```
"""