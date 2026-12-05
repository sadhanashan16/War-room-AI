"""Engine C: Reusable Optimisation Engine (NetworkX A* route approx, DAG topo-sort, MCDA, greedy scheduling)."""
from __future__ import annotations

import math
from typing import Any

import networkx as nx


class OptimizationEngine:
    """Reusable deterministic optimisation primitives."""

    @staticmethod
    def weighted_mcda_score(criteria: dict[str, float], weights: dict[str, float]) -> float:
        total = 0.0
        for k, w in weights.items():
            total += float(w) * float(criteria.get(k, 0.0))
        return round(total, 4)

    @staticmethod
    def astar_approximate_route(
        *,
        start: tuple[float, float],
        goal: tuple[float, float],
        threat_zones: list[dict[str, Any]],
        grid_size: int = 11,
    ) -> dict[str, Any]:
        """Approximate strategic route on a normalized [0,1]x[0,1] grid using NetworkX A* search.

        NOTE: Strategic route-planning approximation, NOT an exact Clash of Clans troop pathfinding simulator.
        """
        g = nx.Graph()
        step = 1.0 / (grid_size - 1)

        def to_node(pt: tuple[float, float]) -> tuple[int, int]:
            ix = min(max(int(round(pt[0] / step)), 0), grid_size - 1)
            iy = min(max(int(round(pt[1] / step)), 0), grid_size - 1)
            return (ix, iy)

        def node_xy(n: tuple[int, int]) -> tuple[float, float]:
            return (round(n[0] * step, 3), round(n[1] * step, 3))

        def cell_penalty(xy: tuple[float, float]) -> float:
            pen = 0.0
            for z in threat_zones:
                d = math.hypot(xy[0] - z.get("x", 0.5), xy[1] - z.get("y", 0.5))
                rad = max(float(z.get("radius", 0.12)), 0.05)
                if d <= rad:
                    pen += float(z.get("threat_score", 0.8)) * (1.0 - d / rad) * 2.0
            return pen

        for ix in range(grid_size):
            for iy in range(grid_size):
                g.add_node((ix, iy))

        for ix in range(grid_size):
            for iy in range(grid_size):
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                    nx_, ny_ = ix + dx, iy + dy
                    if 0 <= nx_ < grid_size and 0 <= ny_ < grid_size:
                        dist = math.hypot(dx * step, dy * step)
                        cost = dist + cell_penalty(node_xy((nx_, ny_)))
                        g.add_edge((ix, iy), (nx_, ny_), weight=cost)

        s_node = to_node(start)
        g_node = to_node(goal)
        path = nx.astar_path(
            g, s_node, g_node,
            heuristic=lambda a, b: math.hypot((a[0] - b[0]) * step, (a[1] - b[1]) * step),
            weight="weight",
        )
        waypoints = [{"x": node_xy(n)[0], "y": node_xy(n)[1]} for n in path]
        # Downsample intermediate points for cleaner UI/blueprint consumption
        if len(waypoints) > 5:
            idxs = [0, len(waypoints) // 3, (2 * len(waypoints)) // 3, len(waypoints) - 1]
            waypoints = [waypoints[i] for i in dict.fromkeys(idxs)]

        return {
            "method": "networkx_astar_grid_approximation",
            "is_exact_troop_simulator": False,
            "waypoints": waypoints,
            "grid_resolution": grid_size,
        }

    @staticmethod
    def topological_priority_order(
        items: list[dict[str, Any]],
        dependencies_by_name: dict[str, list[str]],
    ) -> list[dict[str, Any]]:
        """Order upgrade items respecting DAG prerequisites while maximizing priority_score."""
        dag = nx.DiGraph()
        by_name: dict[str, dict[str, Any]] = {}
        for it in items:
            name = it["target_name"]
            # Keep highest-scoring instance if multiple buildings share a name
            if name not in by_name or it["priority_score"] > by_name[name]["priority_score"]:
                by_name[name] = it
            dag.add_node(name)

        for name in by_name:
            for dep in dependencies_by_name.get(name, []):
                if dep in by_name and dep != name:
                    dag.add_edge(dep, name)

        if not nx.is_directed_acyclic_graph(dag):
            return sorted(items, key=lambda x: -x["priority_score"])

        # Priority-aware Kahn topological sort
        in_deg = {n: dag.in_degree(n) for n in dag.nodes}
        ready = [n for n, d in in_deg.items() if d == 0]
        ordered_names: list[str] = []
        while ready:
            ready.sort(key=lambda n: -by_name[n]["priority_score"])
            cur = ready.pop(0)
            ordered_names.append(cur)
            for nxt in dag.successors(cur):
                in_deg[nxt] -= 1
                if in_deg[nxt] == 0:
                    ready.append(nxt)

        rank_map = {n: idx for idx, n in enumerate(ordered_names)}
        return sorted(items, key=lambda x: (rank_map.get(x["target_name"], 999), -x["priority_score"]))

    @staticmethod
    def greedy_builder_schedule(
        recommendations: list[dict[str, Any]],
        *,
        builders_total: int,
        slot_free_hours: dict[int, float] | None = None,
        resources: dict[str, int],
        include_only_affordable: bool = False,
    ) -> list[dict[str, Any]]:
        """Greedy builder & laboratory slot assignment."""
        slots = {s: (slot_free_hours or {}).get(s, 0.0) for s in range(1, max(builders_total, 1) + 1)}
        lab_free = 0.0
        res_pool = dict(resources)
        schedule: list[dict[str, Any]] = []

        for rec in recommendations:
            rtype = rec["resource_type"]
            cost = rec["resource_cost"]
            avail = res_pool.get(rtype, 0)
            sufficient = avail >= cost
            if include_only_affordable and not sufficient:
                continue
            if sufficient:
                res_pool[rtype] = avail - cost

            if rec["target_type"] in ("troop", "spell"):
                slot = 0  # Laboratory
                start_h = lab_free
                lab_free = start_h + float(rec["duration_hours"])
            else:
                slot = min(slots, key=lambda s: slots[s])
                start_h = slots[slot]
                slots[slot] = start_h + float(rec["duration_hours"])

            schedule.append({
                "recommendation": rec,
                "builder_slot": slot,
                "start_hour": round(start_h, 2),
                "end_hour": round(start_h + float(rec["duration_hours"]), 2),
                "resources_sufficient": sufficient,
                "available_resource": avail,
            })
        return schedule
