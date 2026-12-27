import json
from django.db.models import Count
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render

from apps.diagnosis.services import run_algorithm
from apps.diagnosis.scoring import score_candidates
from apps.knowledge.models import Symptom
from apps.knowledge.services.search import search_symptoms, persian_name


def symptom_search(request):
    q = request.GET.get("q", "")
    return JsonResponse({"results": search_symptoms(q)})


def categories(request):
    qs = (
        Symptom.objects
        .exclude(root_snomed_name="")
        .values("root_snomed_name")
        .annotate(count=Count("uuid"))
        .order_by("-count")[:40]
    )
    return JsonResponse({
        "categories": [
            {"name": c["root_snomed_name"], "count": c["count"]}
            for c in qs
        ]
    })


def category_symptoms(request):
    name = request.GET.get("name", "").strip()
    if not name:
        return JsonResponse({"symptoms": []})
    qs = Symptom.objects.filter(root_snomed_name=name)[:120]
    return JsonResponse({
        "symptoms": [
            {
                "uuid": s.uuid,
                "name": s.name,
                "persian_name": persian_name(s) or s.name,
            }
            for s in qs
        ]
    })


@csrf_exempt
def diagnose(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)
    data = json.loads(request.body.decode("utf-8") or "{}")
    uuid = data.get("symptom_uuid")
    algorithm = data.get("algorithm", "astar")
    try:
        result = run_algorithm(uuid, algorithm)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)
    return JsonResponse(result, safe=False)


def compare(request):
    uuid = request.GET.get("symptom_uuid", "")
    out = {}
    for alg in ["astar", "ucs", "greedy", "idastar"]:
        try:
            out[alg] = run_algorithm(uuid, alg)
        except Exception as e:
            out[alg] = {"error": str(e)}
    return JsonResponse(out)


@csrf_exempt
def score(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)
    data = json.loads(request.body.decode("utf-8") or "{}")
    uuids = data.get("symptom_uuids") or []
    try:
        candidates = score_candidates(uuids, with_details=True)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)
    return JsonResponse({"candidates": candidates})


def diagnose_page(request):
    return render(request, "diagnose.html")