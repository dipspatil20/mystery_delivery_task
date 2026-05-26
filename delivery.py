import json
import math

# ── Helpers ──────────────────────────────────────────

def euclidean_distance(p1, p2):
    return math.sqrt((p2[0]-p1[0])**2 + (p2[1]-p1[1])**2)

def load_data(base_case):
    with open(base_case, 'r') as f:
        return json.load(f)

# ── Core Logic ───────────────────────────────────────

def assign_packages(packages, agents, warehouses):
    warehouse_map = {w["id"]: w["location"] for w in warehouses}
    agent_map     = {a["id"]: a["location"] for a in agents}
    assignment    = {a["id"]: [] for a in agents}

    for pkg in packages:
        wh_loc   = warehouse_map[pkg["warehouse_id"]]
        best_agent, best_dist = None, float('inf')

        for aid, aloc in agent_map.items():
            d = euclidean_distance(aloc, wh_loc)
            if d < best_dist:
                best_dist, best_agent = d, aid

        assignment[best_agent].append(pkg)
    return assignment

def simulate_delivery(assignment, warehouses, agents):
    warehouse_map = {w["id"]: w["location"] for w in warehouses}
    agent_map     = {a["id"]: a["location"] for a in agents}
    results       = {}

    for aid, packages in assignment.items():
        total_dist = 0
        pos        = agent_map[aid]          # agent starts at home

        for pkg in packages:
            wh  = warehouse_map[pkg["warehouse_id"]]
            dst = pkg["destination"]
            total_dist += euclidean_distance(pos, wh)   # go to warehouse
            total_dist += euclidean_distance(wh, dst)   # deliver package
            pos = dst                                    # now at destination

        n = len(packages)
        results[aid] = {
            "packages_delivered": n,
            "total_distance":     round(total_dist, 2),
            "efficiency":         round(total_dist / n, 2) if n > 0 else 0
        }
    return results

def find_best_agent(results):
    active = {a: r for a, r in results.items() if r["packages_delivered"] > 0}
    return min(active, key=lambda a: active[a]["efficiency"])

def save_report(results, best, filename="report.json"):
    report = {**results, "best_agent": best}
    with open(filename, 'w') as f:
        json.dump(report, f, indent=2)
    print(f"✅ Report saved → {filename}")

# ── Main ─────────────────────────────────────────────

if __name__ == "__main__":
    data       = load_data("base_case.json")
    assignment = assign_packages(
                     data["packages"], data["agents"], data["warehouses"])
    results    = simulate_delivery(
                     assignment, data["warehouses"], data["agents"])
    best       = find_best_agent(results)
    save_report(results, best)

    print("\n📦 Delivery Report:")
    for agent, stats in results.items():
        print(f"  {agent}: {stats}")
    print(f"\n🏆 Best Agent: {best}")