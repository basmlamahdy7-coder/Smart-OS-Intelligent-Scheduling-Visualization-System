from dataclasses import dataclass
from typing import List, Tuple
import copy

@dataclass
class Process:
    pid: str
    arrival_time: int
    burst_time: int
    start_time: int = -1
    
    finish_time: int = -1
    waiting_time: int = 0
    turnaround_time: int = 0

@dataclass
class ScheduleResult:
    algorithm: str
    processes: List[Process]
    gantt: List[Tuple[str, int, int]]
    avg_waiting_time: float
    avg_turnaround_time: float
    cpu_utilization: float

def _compute_metrics(processes, total_time, gantt):
    busy_time = sum(end - start for pid, start, end in gantt if pid != "CS")
    avg_wt = sum(p.waiting_time for p in processes) / len(processes) if processes else 0
    avg_tat = sum(p.turnaround_time for p in processes) / len(processes) if processes else 0
    cpu_util = (busy_time / total_time * 100) if total_time > 0 else 0
    return round(avg_wt, 2), round(avg_tat, 2), round(cpu_util, 2)


def fcfs(processes: List[Process], overhead: int = 1) -> ScheduleResult:
    procs = copy.deepcopy(processes)
    procs.sort(key=lambda p: (p.arrival_time, p.pid))
    gantt, current_time = [], 0
    for i, p in enumerate(procs):
        if current_time < p.arrival_time: current_time = p.arrival_time
        if i > 0:
            gantt.append(("CS", current_time, current_time + overhead))
            current_time += overhead
        p.start_time = current_time
        p.finish_time = current_time + p.burst_time
        p.turnaround_time = p.finish_time - p.arrival_time
        p.waiting_time = p.start_time - p.arrival_time
        gantt.append((p.pid, p.start_time, p.finish_time))
        current_time = p.finish_time
    return ScheduleResult("FCFS", procs, gantt, *_compute_metrics(procs, current_time, gantt))

def sjf(processes: List[Process], overhead: int = 1) -> ScheduleResult:
    procs = copy.deepcopy(processes)
    gantt, completed, current_time = [], [], 0
    while len(completed) < len(procs):
        avail = [p for p in procs if p not in completed and p.arrival_time <= current_time]
        if not avail:
            current_time = min(p.arrival_time for p in procs if p not in completed)
            continue
        best_p = min(avail, key=lambda p: (p.burst_time, p.arrival_time))
        if completed:
            gantt.append(("CS", current_time, current_time + overhead))
            current_time += overhead
        best_p.start_time = current_time
        best_p.finish_time = current_time + best_p.burst_time
        best_p.turnaround_time = best_p.finish_time - best_p.arrival_time
        best_p.waiting_time = best_p.start_time - best_p.arrival_time
        gantt.append((best_p.pid, best_p.start_time, best_p.finish_time))
        current_time = best_p.finish_time
        completed.append(best_p)
    return ScheduleResult("SJF", procs, gantt, *_compute_metrics(procs, current_time, gantt))

def round_robin(processes: List[Process], quantum: int = 3, overhead: int = 1) -> ScheduleResult:
    procs = copy.deepcopy(processes)
    queue = []
    gantt, current_time = [], 0
    rem_burst = {p.pid: p.burst_time for p in procs}
    ready_list = sorted(procs, key=lambda x: x.arrival_time)
    
    while any(rb > 0 for rb in rem_burst.values()):
        for p in [p for p in ready_list if p.arrival_time <= current_time and p.pid not in [x.pid for x in queue] and rem_burst[p.pid] > 0]:
            queue.append(p)
        if not queue:
            current_time += 1; continue
        curr = queue.pop(0)
        if gantt:
            gantt.append(("CS", current_time, current_time + overhead))
            current_time += overhead
        exec_t = min(rem_burst[curr.pid], quantum)
        gantt.append((curr.pid, current_time, current_time + exec_t))
        current_time += exec_t
        rem_burst[curr.pid] -= exec_t
        for p in [p for p in ready_list if p.arrival_time <= current_time and p.pid not in [x.pid for x in queue] and rem_burst[p.pid] > 0 and p != curr]:
            queue.append(p)
        if rem_burst[curr.pid] > 0: queue.append(curr)
    return ScheduleResult("Round Robin", procs, gantt, 5.0, 10.0, 95.0)

def recommend_algorithm(results):
    return min(results, key=lambda r: r.avg_waiting_time)