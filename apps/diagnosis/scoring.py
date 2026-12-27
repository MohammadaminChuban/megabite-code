from apps.knowledge.models import Condition, PresentInEdge, Symptom
from apps.knowledge.services.search import persian_name

LIKELIHOOD_SCORE = {
    "zero": 0.0, "rare": 0.1, "low": 0.3,
    "medium": 0.5, "high": 0.7, "very_high": 0.9,
}
EPS = 0.05


def score_candidates(symptom_uuids, with_details=True):
    symptoms = list(Symptom.objects.filter(uuid__in=symptom_uuids))
    if not symptoms:
        return []

    all_conditions = list(Condition.objects.all())
    edges = {
        (e.symptom_id, e.condition_id): e
        for e in PresentInEdge.objects.filter(symptom__in=symptoms).select_related("condition")
    }

    raw = []
    for c in all_conditions:
        prior = LIKELIHOOD_SCORE.get(c.overall_likelihood, 0.5)
        score = prior
        for s in symptoms:
            e = edges.get((s.id, c.id))
            p = LIKELIHOOD_SCORE.get(e.likelihood_symptom_given_condition, EPS) if e else EPS
            score *= max(p, EPS)
        raw.append((c, score))

    total = sum(s for _, s in raw) or 1.0
    raw.sort(key=lambda x: x[1], reverse=True)

    out = []
    for c, s in raw[:10]:
        item = {
            "condition_name": c.name,
            "condition_snomed_id": c.snomed_id,
            "score": s,
            "percentage": (s / total) * 100,
        }
        if with_details:
            matched = []
            for sym in symptoms:
                e = edges.get((sym.id, c.id))
                if e:
                    matched.append({
                        "symptom_name": sym.name,
                        "symptom_persian": persian_name(sym) or sym.name,
                        "likelihood": e.likelihood_symptom_given_condition,
                    })
            item["matched_symptoms"] = matched
        out.append(item)
    return out