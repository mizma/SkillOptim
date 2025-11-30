#!/usr/bin/env python3
import csv
import sys
from collections import defaultdict
from typing import Dict
from pprint import pprint

def compute_damage(stats: Dict[str, float]) -> float:
    base = 100 + stats.get("ATK", 0)
    cr = min(stats.get("CR", 0), 1.0)
    cd = stats.get("CD", 0)
    return base * (1 + cr * cd) * (1 + stats.get("DMG_MULT", 0))


def load_skills(csv_path: str):
    skills = defaultdict(list)
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            skill = row["skill"]
            level_stats = {
                k: float(v) for k, v in row.items() if k not in ("skill", "level")
            }
            skills[skill].append(level_stats)
    for name in skills:
        if len(skills[name]) != 7:
            raise ValueError(f"Skill {name} must have levels 0–6")
        skills[name] = [skills[name][i] for i in range(7)]
    return dict(skills)


def solve(skills, budget):
    skill_names = list(skills.keys())
    n = len(skill_names)
    INF = float("-inf")
    dp = [[INF] * (budget + 1) for _ in range(n + 1)]
    dp[0][0] = compute_damage({})
    prev = [[None] * (budget + 1) for _ in range(n + 1)]
    prev[0][0] = (-1, 0, {})

    for i in range(1, n + 1):
        skill = skill_names[i - 1]
        levels = skills[skill]
        for p in range(budget + 1):
            best_dmg = INF
            best_prev = None
            # Skip
            if dp[i - 1][p] != INF:
                if dp[i - 1][p] > best_dmg:
                    best_dmg = dp[i - 1][p]
                    best_prev = (-1, 0, prev[i - 1][p][2])
            # Upgrade
            for lvl in range(1, min(7, p + 1)):
                cost = lvl
                if dp[i - 1][p - cost] == INF:
                    continue
                prev_stats = prev[i - 1][p - cost][2]
                curr_stats = levels[lvl]
                total_stats = {
                    k: prev_stats.get(k, 0) + curr_stats.get(k, 0)
                    for k in set(prev_stats) | set(curr_stats)
                }
                print(f"{skill}[{lvl}]:")
                pprint(total_stats)
                damage = compute_damage(total_stats)
                print(f"DMG: {damage}")
                if damage > best_dmg:
                    best_dmg = damage
                    best_prev = (i - 1, lvl, total_stats)
            if best_dmg != INF:
                dp[i][p] = best_dmg
                prev[i][p] = best_prev

    max_dmg = max(dp[n])
    best_p = dp[n].index(max_dmg)
    chosen = {}
    i, p = n, best_p
    while i > 0:
        back_i, lvl, _ = prev[i][p]
        if back_i == -1:
            chosen[skill_names[i - 1]] = 0
        else:
            chosen[skill_names[back_i]] = lvl
            p -= lvl
        i -= 1
    for s in skill_names:
        chosen.setdefault(s, 0)
    total_stats = defaultdict(float)
    for s, lvl in chosen.items():
        for stat, val in skills[s][lvl].items():
            total_stats[stat] += val
    final_damage = compute_damage(total_stats)
    return final_damage, chosen


def main():
    if len(sys.argv) != 3:
        print("Usage: python skill_optimizer.py <csv> <budget>")
        sys.exit(1)
    csv_path, budget = sys.argv[1], int(sys.argv[2])
    skills = load_skills(csv_path)
    dmg, alloc = solve(skills, budget)
    print(f"Final Damage: {dmg:,.2f}")
    print("Allocation:")
    for s, lv in sorted(alloc.items()):
        print(f"  {s}: level {lv} (cost {lv})")


if __name__ == "__main__":
    main()
