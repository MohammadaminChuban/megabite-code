import json
from pathlib import Path
from django.conf import settings
from apps.knowledge.models import Symptom

_TRANSLATIONS = None


def _translations():
    global _TRANSLATIONS
    if _TRANSLATIONS is None:
        path = Path(settings.BASE_DIR) / "data" / "persian_symptoms.json"
        if path.exists():
            with path.open(encoding="utf-8") as f:
                _TRANSLATIONS = json.load(f)
        else:
            _TRANSLATIONS = {}
    return _TRANSLATIONS


def persian_name(symptom):
    return _translations().get(symptom.name.lower())


def search_symptoms(query, limit=25):
    q = (query or "").strip()
    if not q:
        return []

    ql = q.lower()
    trans = _translations()
    uuids = []
    seen = set()

    for eng, fa in trans.items():
        if ql in fa.lower() or ql in eng.lower():
            for s in Symptom.objects.filter(name__icontains=eng)[:3]:
                if s.uuid not in seen:
                    uuids.append(s.uuid)
                    seen.add(s.uuid)

    for s in Symptom.objects.filter(name__icontains=q)[:limit]:
        if s.uuid not in seen:
            uuids.append(s.uuid)
            seen.add(s.uuid)

    symptoms = Symptom.objects.filter(uuid__in=uuids[:limit])
    return [
        {
            "uuid": s.uuid,
            "name": s.name,
            "persian_name": persian_name(s) or s.name,
            "snomed_id": s.snomed_id,
        }
        for s in symptoms
    ]