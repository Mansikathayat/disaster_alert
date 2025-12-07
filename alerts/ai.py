def compute_risk(magnitude, depth_km, tsunami):
    mag = magnitude or 0
    depth = depth_km or 0
    score = 0.0
    if mag >= 7.5:
        score += 9
    elif mag >= 6.5:
        score += 7.5
    elif mag >= 5.5:
        score += 5
    elif mag >= 4.5:
        score += 3
    else:
        score += 1

    if depth <= 30:
        score += 2
    elif depth <= 70:
        score += 1

    if tsunami and mag >= 6.5:
        score += 1.5

    score = max(0.0, min(score, 10.0))

    if score >= 8:
        severity = 'critical'
    elif score >= 6:
        severity = 'high'
    elif score >= 3:
        severity = 'medium'
    else:
        severity = 'low'
    return score, severity

def compute_ndma_risk(cap_severity, cap_urgency):
    sev = (cap_severity or '').lower()
    urg = (cap_urgency or '').lower()
    base = 0.0

    if sev == 'extreme':
        base = 9
    elif sev == 'severe':
        base = 7
    elif sev == 'moderate':
        base = 5
    elif sev == 'minor':
        base = 3
    else:
        base = 2

    if urg == 'immediate':
        base += 1
    elif urg == 'expected':
        base += 0.5

    score = max(0.0, min(base, 10.0))

    if score >= 8:
        severity = 'critical'
    elif score >= 6:
        severity = 'high'
    elif score >= 3:
        severity = 'medium'
    else:
        severity = 'low'
    return score, severity
