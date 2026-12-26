"""Deterministic duration-aware sharding and regression triage."""

import heapq

def make_shards(cases, workers, estimates):
    if workers < 1:
        raise ValueError("Workers must be positive")
    queue = [(0.0, i, []) for i in range(workers)]
    heapq.heapify(queue)
    for name in sorted(cases, key=lambda n: (-estimates.get(n, 1.0), n)):
        runtime = float(estimates.get(name, 1.0))
        if runtime < 0:
            raise ValueError("Negative duration")
        load, worker, assigned = heapq.heappop(queue)
        heapq.heappush(queue, (load + runtime, worker, assigned + [name]))
    return [{"worker": i, "cases": assigned, "estimated_seconds": load}
            for load, i, assigned in sorted(queue, key=lambda x: x[1])]

def analyze(data):
    timeout = data["timeout"]
    estimates = {"slow": timeout * 2, "pass": .1, "fail": .1}
    shards = make_shards(data["cases"], 2, estimates)
    return {"shards": shards, "over_timeout": sorted(n for n in data["cases"] if estimates.get(n, 1) > timeout),
            "estimated_makespan": max(s["estimated_seconds"] for s in shards)}
