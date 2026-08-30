# LCS Larry Rules 1-4 Model — PrizePicks Esports Hub
import math
from collections import defaultdict

TITLE_CONFIG = {
    "CS2": {"sigma": 4.5, "base_rounds": 24, "ot_rounds": 28, "blowout_thresh": 0.60},
    "LoL": {"sigma": 1.8, "base_rounds": 3.0, "ot_rounds": 3.2, "blowout_thresh": 0.65}, 
    "VAL": {"sigma": 4.0, "base_rounds": 48, "ot_rounds": 55, "blowout_thresh": 0.60},
    "DOTA": {"sigma": 2.1, "base_rounds": 3.0, "ot_rounds": 3.2, "blowout_thresh": 0.65},
    "COD": {"sigma": 8.0, "base_rounds": 5.0, "ot_rounds": 5.5, "blowout_thresh": 0.60},
}

def mu_adjusted(mu_base, title, win_prob, is_star_vs_tier2, expected_maps=None):
    cfg = TITLE_CONFIG[title]

    if 0.48 <= win_prob <= 0.52:
        exp_rounds = cfg["ot_rounds"]
    else:
        exp_rounds = cfg["base_rounds"] * (0.92 if win_prob >= cfg["blowout_thresh"] else 1.0)

    if expected_maps:
        exp_rounds = expected_maps * (cfg["base_rounds"]/2.5)

    mu_adj = mu_base * (exp_rounds / cfg["base_rounds"])

    # Scaled star boost: +3.5 for tactical shooters, +1.2 for MOBA (LoL/Dota) to prevent 99% probability breaks
    if is_star_vs_tier2:
        boost = 3.5 if title in ["CS2", "VAL", "COD"] else 1.2
        mu_adj += boost

    return mu_adj

def calc_prob(line, mu_adj, sigma):
    z = (line - mu_adj) / sigma
    prob_over = 0.5 * (1 - math.erf(z / math.sqrt(2)))
    return prob_over

def evaluate_board(board_lines, sharp_lines):
    keep = []
    for b in board_lines:
        cfg = TITLE_CONFIG[b["title"]]
        mu_adj = mu_adjusted(b["mu"], b["title"], b["win_prob"], b["star_vs_t2"], b.get("exp_maps"))

        prob_over = calc_prob(b["line"], mu_adj, cfg["sigma"])
        prob_under = 1 - prob_over

        lean = "MORE" if prob_over > 0.5 else "LESS"
        prob = prob_over if lean == "MORE" else prob_under

        # Corrected sharp comparison: adjust sharp baseline with the same logic
        if b["player"] in sharp_lines:
            sharp_mu_raw = sharp_lines[b["player"]]
            sharp_mu_adj = mu_adjusted(sharp_mu_raw, b["title"], b["win_prob"], b["star_vs_t2"], b.get("exp_maps"))
            sharp_prob_over = calc_prob(b["line"], sharp_mu_adj, cfg["sigma"])
            discrepancy = abs(prob_over - sharp_prob_over)
        else:
            discrepancy = 0.08

        ev = prob * 0.91 - (1-prob)

        if discrepancy >= 0.06 and prob >= 0.61 and ev >= 0.09:
            b["mu_adj"] = mu_adj
            b["prob"] = prob
            b["lean"] = lean
            b["discrepancy"] = discrepancy
            b["ev"] = ev
            keep.append(b)

    keep.sort(key=lambda x: x["ev"], reverse=True)
    by_match = defaultdict(int)
    by_title = defaultdict(int)
    final = []
    for k in keep:
        if by_match[k["match"]] >= 2: continue
        if k["title"] in ["CS2","LoL","VAL"] and by_title[k["title"]] >= 2: continue
        if len(final) >= 6: break
        final.append(k)
        by_match[k["match"]] += 1
        by_title[k["title"]] += 1

    return final
