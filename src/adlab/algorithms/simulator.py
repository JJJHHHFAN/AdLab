"""Expected orders under Poisson exposure and geometric click fatigue."""
from math import expm1, isfinite


def forecast(budget, audience, cpm, ctr, cvr, order_value, fatigue):
    if not all(isfinite(x) for x in (budget, audience, cpm, ctr, cvr, order_value, fatigue)):
        raise ValueError("Inputs must be finite")
    if min(budget, order_value) < 0 or min(audience, cpm) <= 0:
        raise ValueError("Invalid scale")
    if not all(0 <= x <= 1 for x in (ctr, cvr, fatigue)):
        raise ValueError("Rates must be probabilities")
    impressions = 1000 * budget / cpm
    frequency = impressions / audience
    reach = -audience * expm1(-frequency)
    clicks = ctr * (impressions if fatigue == 0 else -audience * expm1(-frequency * fatigue) / fatigue)
    orders = clicks * cvr
    revenue = orders * order_value
    return {"预算": budget, "曝光": impressions, "触达人数": reach,
            "人均曝光（已触达）": impressions / reach if reach else 0,
            "点击": clicks, "订单": orders, "收入": revenue,
            "CPA": budget / orders if orders else None, "ROAS": revenue / budget if budget else None}
