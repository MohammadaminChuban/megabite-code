import csv
from pathlib import Path

from django.conf import settings

from apps.knowledge.models import Condition, Symptom, Speciality, PresentInEdge

CSV_DIR = Path(settings.BASE_DIR) / "data" / "bodhi-s" / "csv"


def _float(v):
    try:
        if v in (None, "", "nan", "NaN"):
            return None
        return float(v)
    except (TypeError, ValueError):
        return None


def _read_csv(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _first(row, names):
    lower = {str(k).lower(): v for k, v in row.items()}
    for n in names:
        val = lower.get(n.lower())
        if val not in (None, ""):
            return val
    return ""


def load_conditions():
    path = CSV_DIR / "nodes_condition.csv"
    rows = _read_csv(path)

    objs = []
    for row in rows:
        snomed = _first(row, ["snomed_id", "id"])
        if not snomed:
            continue

        objs.append(Condition(
            snomed_id=snomed,
            name=_first(row, ["name"]),
            concept_type=_first(row, ["concept_type"]),
            triage_level=_first(row, ["triage_level"]),
            type_condition=_first(row, ["type_condition"]),
            overall_likelihood=_first(row, ["overall_likelihood"]),
            likelihood_male=_float(_first(row, ["likelihood_male"])),
            likelihood_female=_float(_first(row, ["likelihood_female"])),
        ))

    Condition.objects.bulk_create(objs, ignore_conflicts=True)
    return len(objs)


def load_symptoms():
    path = CSV_DIR / "nodes_symptom.csv"
    rows = _read_csv(path)

    objs = []
    for row in rows:
        uuid = _first(row, ["uuid"])
        if not uuid:
            continue

        objs.append(Symptom(
            uuid=uuid,
            snomed_id=_first(row, ["snomed_id"]),
            root_snomed_id=_first(row, ["root_snomed_id"]),
            root_snomed_name=_first(row, ["root_snomed_name"]),
            name=_first(row, ["name"]),
            triage_level=_first(row, ["triage_level"]),
        ))

    Symptom.objects.bulk_create(objs, ignore_conflicts=True)
    return len(objs)


def load_specialities():
    path = CSV_DIR / "nodes_speciality.csv"
    if not path.exists():
        return 0

    rows = _read_csv(path)
    objs = []

    for row in rows:
        sid = _first(row, ["id", "speciality_id"])
        if not sid:
            continue

        objs.append(Speciality(
            speciality_id=sid,
            name=_first(row, ["name"]),
        ))

    Speciality.objects.bulk_create(objs, ignore_conflicts=True)
    return len(objs)


def load_edges():
    edge_rows = _read_csv(CSV_DIR / "edges_present_in.csv")

    symptom_rows = _read_csv(CSV_DIR / "nodes_symptom.csv")
    condition_rows = _read_csv(CSV_DIR / "nodes_condition.csv")

    symptom_alias = {}
    for r in symptom_rows:
        uuid = _first(r, ["uuid"])
        if not uuid:
            continue
        for key in ["id", "node_id", "_id", "uuid", "snomed_id", "root_snomed_id"]:
            val = r.get(key)
            if val:
                symptom_alias.setdefault(str(val), uuid)

    condition_alias = {}
    for r in condition_rows:
        snomed = _first(r, ["snomed_id", "id"])
        if not snomed:
            continue
        for key in ["id", "node_id", "_id", "snomed_id"]:
            val = r.get(key)
            if val:
                condition_alias.setdefault(str(val), snomed)

    symptoms = {s.uuid: s for s in Symptom.objects.all()}
    conditions = {c.snomed_id: c for c in Condition.objects.all()}

    objs = []

    for row in edge_rows:
        sid_raw = _first(row, [
            "symptom_uuid", "symptom_id", "from_id", "source",
            "_start", "start", "symptom", "from"
        ])
        cid_raw = _first(row, [
            "condition_snomed_id", "condition_id", "to_id", "target",
            "_end", "end", "condition", "to"
        ])

        sid = sid_raw if sid_raw in symptoms else symptom_alias.get(str(sid_raw))
        cid = cid_raw if cid_raw in conditions else condition_alias.get(str(cid_raw))

        if not sid or not cid:
            continue
        if sid not in symptoms or cid not in conditions:
            continue

        lcgs = _first(row, [
            "likelihood_condition_given_symptom",
            "lcgs",
        ]) or "low"

        lsgc = _first(row, [
            "likelihood_symptom_given_condition",
            "lsgc",
        ]) or "low"

        objs.append(PresentInEdge(
            symptom=symptoms[sid],
            condition=conditions[cid],
            likelihood_symptom_given_condition=lsgc,
            likelihood_condition_given_symptom=lcgs,
        ))

    PresentInEdge.objects.bulk_create(objs, ignore_conflicts=True)
    return len(objs)