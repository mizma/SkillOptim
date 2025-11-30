#!/usr/bin/env python3
import csv, sys
from collections import defaultdict
from typing import Dict, List, Tuple

# -------------------------------------------------
# 1. DAMAGE FORMULA – edit to match your game
# -------------------------------------------------
def compute_damage(stats: Dict[str, float]) -> float:
    base = 100 + stats.get("ATK", 0)
    cr   = min(stats.get("CR", 0), 1.0)
    cd   = stats.get("CD", 0)
    mult = 1 + stats.get("DMG_MULT", 0)
    return base * (1 + cr * cd) * mult

# -------------------------------------------------
# 2. LOAD SKILLS + VARIABLE MAX LEVEL + COSTS
# -------------------------------------------------
def load_skills(csv_path: str) -> Tuple[
        Dict[str, List[Dict[str, float]]],   # stats per level
        Dict[str, List[int]],                # cumulative cost to reach level L
        Dict[str, int]                       # max level for the skill
    ]:
    skills = defaultdict(list)      # skill -> [stats_lvl0, stats_lvl1, ...]
    raw_costs = defaultdict(list)   # skill -> [upgrade_cost_to_lvl0, ...]
    max_lvl = {}                    # skill -> highest level seen

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not {"skill", "level", "cost"}.issubset(reader.fieldnames):
            raise ValueError("CSV must contain columns: skill, level, cost")

        for row in reader:
            skill = row["skill"]
            level = int(row["level"])
            cost  = int(row["cost"]) if row["cost"].strip() else 0

            # ---- stats -------------------------------------------------
            level_stats = {}
            for k, v in row.items():
                if k in ("skill", "level", "cost"):
                    continue
                try:
                    level_stats[k] = float(v)
                except ValueError:
                    pass
            skills[skill].append(level_stats)
            raw_costs[skill].append(cost)
            max_lvl[skill] = max(max_lvl.get(skill, -1), level)

    # ---- validation -------------------------------------------------
    cum_costs = {}
    for name in skills:
        levels = skills[name]
        costs  = raw_costs[name]
        mx     = max_lvl[name]

        # must be exactly 0 .. mx (consecutive)
        if len(levels) != mx + 1 or len(costs) != mx + 1:
            raise ValueError(f"Skill '{name}' must have rows 0..{mx} (found {len(levels)})")
        if any(i != j for i, j in enumerate(range(mx + 1))):
            raise ValueError(f"Skill '{name}' missing or out-of-order levels")
        if costs[0] != 0:
            raise ValueError(f"Level 0 of '{name}' must have cost 0")

        # cumulative cost to *reach* level L
        cum = [0]                     # cost to reach level 0
        for i in range(1, mx + 1):
            cum.append(cum[-1] + costs[i])
        cum_costs[name] = cum

    return dict(skills), cum_costs, max_lvl

# -------------------------------------------------
# 3. DP SOLVER (variable max level)
# -------------------------------------------------
def solve(skills, cum_costs, max_lvl, budget):
    skill_names = list(skills.keys())
    n = len(skill_names)
    INF = float("-inf")
    dp = [[INF] * (budget + 1) for _ in range(n + 1)]
    dp[0][0] = compute_damage({})
    prev = [[None] * (budget + 1) for _ in range(n + 1)]
    prev[0][0] = (-1, 0, {})                 # (prev_i, lvl, stats)

    for i in range(1, n + 1):
        skill = skill_names[i - 1]
        levels = skills[skill]
        level_cost = cum_costs[skill]        # cost to *reach* level L
        max_l = max_lvl[skill]

        for p in range(budget + 1):
            best_dmg = INF
            best_prev = None

            # ---- skip (stay at level 0) --------------------------------
            if dp[i - 1][p] != INF and dp[i - 1][p] > best_dmg:
                best_dmg = dp[i - 1][p]
                best_prev = (-1, 0, prev[i - 1][p][2])

            # ---- try every reachable level 1 .. max_l ------------------
            for lvl in range(1, max_l + 1):
                cost = level_cost[lvl]
                if p < cost or dp[i - 1][p - cost] == INF:
                    continue

                prev_stats = prev[i - 1][p - cost][2]
                curr_stats = levels[lvl]
                total_stats = {
                    k: prev_stats.get(k, 0) + curr_stats.get(k, 0)
                    for k in set(prev_stats) | set(curr_stats)
                }
                dmg = compute_damage(total_stats)

                if dmg > best_dmg:
                    best_dmg = dmg
                    best_prev = (i - 1, lvl, total_stats)

            if best_dmg != INF:
                dp[i][p] = best_dmg
                prev[i][p] = best_prev

    # ---- best overall ------------------------------------------------
    max_dmg = max(dp[n])
    best_p = dp[n].index(max_dmg)

    # ---- backtrack ---------------------------------------------------
    chosen = {}
    i, p = n, best_p
    while i > 0:
        back_i, lvl, _ = prev[i][p]
        if back_i == -1:
            chosen[skill_names[i - 1]] = 0
        else:
            chosen[skill_names[back_i]] = lvl
            p -= cum_costs[skill_names[back_i]][lvl]
        i -= 1
    for s in skill_names:
        chosen.setdefault(s, 0)

    # ---- final accurate damage ----------------------------------------
    total_stats = defaultdict(float)
    for s, lvl in chosen.items():
        for stat, val in skills[s][lvl].items():
            total_stats[stat] += val
    final_damage = compute_damage(total_stats)

    return final_damage, chosen

# -------------------------------------------------
# 4. CLI
# -------------------------------------------------
def main():
    if len(sys.argv) != 3:
        print("Usage: python skill_optimizer.py <skills.csv> <budget>")
        sys.exit(1)
    csv_path, budget = sys.argv[1], int(sys.argv[2])
    skills, cum_costs, max_lvl = load_skills(csv_path)
    dmg, alloc = solve(skills, cum_costs, max_lvl, budget)

    print(f"\n=== OPTIMAL (budget {budget}) ===")
    total_cost = 0
    for s, lvl in sorted(alloc.items()):
        cost = cum_costs[s][lvl]
        total_cost += cost
        print(f"{s:15} level {lvl:2}  (cost {cost:3})")
    print(f"\nPoints used: {total_cost}")
    print(f"Final damage: {dmg:,.2f}\n")

if __name__ == "__main__":
    main()
