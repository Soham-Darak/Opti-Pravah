"""Feasibility checks for candidate routes.

Functions:
- check_mandatory(candidate_route, mandatory_stations)
- route_deviation(original_route, candidate_route)

"""
from __future__ import annotations

from typing import List


def check_mandatory(candidate_route: List[str], mandatory_stations: List[str]) -> bool:
    """Ensure all mandatory stations are present in the candidate route and order preserved.

    Returns True if candidate_route contains all mandatory_stations in the same order (not necessarily contiguous).
    """
    if not mandatory_stations:
        return True
    it = iter(candidate_route)
    for mand in mandatory_stations:
        found = False
        for c in it:
            if c == mand:
                found = True
                break
        if not found:
            return False
    return True


def _lcs_length(a: List[str], b: List[str]) -> int:
    """Compute length of longest common subsequence (LCS) between lists a and b."""
    n, m = len(a), len(b)
    if n == 0 or m == 0:
        return 0
    # dynamic programming O(n*m) memory optimized
    dp = [0] * (m + 1)
    for i in range(1, n + 1):
        prev = 0
        for j in range(1, m + 1):
            temp = dp[j]
            if a[i - 1] == b[j - 1]:
                dp[j] = prev + 1
            else:
                dp[j] = dp[j] if dp[j] >= dp[j - 1] else dp[j - 1]
            prev = temp
    return dp[m]


def route_deviation(original_route: List[str], candidate_route: List[str]) -> float:
    """Compute a deviation cost in [0, 1] comparing candidate to original.

    Cost of 0.0 means identical; 1.0 means completely different.
    Uses LCS (longest common subsequence) normalized by original length.
    """
    if not original_route:
        return 0.0 if not candidate_route else 1.0
    lcs = _lcs_length(original_route, candidate_route)
    score = 1.0 - (lcs / len(original_route))
    # clamp
    if score < 0.0:
        score = 0.0
    if score > 1.0:
        score = 1.0
    return score


__all__ = ["check_mandatory", "route_deviation"]
