from django.db import models

LIKELIHOOD_VALUES = [
    ("zero", "zero"),
    ("rare", "rare"),
    ("low", "low"),
    ("medium", "medium"),
    ("high", "high"),
    ("very_high", "very_high"),
]

LIKELIHOOD_NO_ZERO = [v for v in LIKELIHOOD_VALUES if v[0] != "zero"]

TRIAGE = [
    ("opd_managed", "opd_managed"),
    ("worrisome", "worrisome"),
    ("emergency", "emergency"),
]

CONCEPT_TYPES = [
    ("Disorder", "Disorder"),
    ("Misc", "Misc"),
    ("FamilyHistory", "FamilyHistory"),
    ("Lifestyle", "Lifestyle"),
    ("Procedure", "Procedure"),
    ("Allergy", "Allergy"),
    ("Symptom", "Symptom"),
]

TYPE_CONDITION = [
    ("acute", "acute"),
    ("chronic", "chronic"),
    ("acute_that_may_turn_chronic", "acute_that_may_turn_chronic"),
    ("chronic_with_acute_aggravation", "chronic_with_acute_aggravation"),
    ("lifestyle", "lifestyle"),
    ("medical_history", "medical_history"),
    ("Event", "Event"),
    ("Injury", "Injury"),
]


class Condition(models.Model):
    snomed_id = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=500)
    concept_type = models.CharField(max_length=32, choices=CONCEPT_TYPES, blank=True)
    triage_level = models.CharField(max_length=16, choices=TRIAGE, blank=True)
    type_condition = models.CharField(max_length=32, choices=TYPE_CONDITION, blank=True)
    overall_likelihood = models.CharField(max_length=16, choices=LIKELIHOOD_NO_ZERO, blank=True)
    likelihood_male = models.FloatField(null=True, blank=True)
    likelihood_female = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Symptom(models.Model):
    uuid = models.CharField(max_length=64, unique=True)
    snomed_id = models.CharField(max_length=64, db_index=True)
    root_snomed_id = models.CharField(max_length=64, blank=True)
    root_snomed_name = models.CharField(max_length=500, blank=True)
    name = models.CharField(max_length=500)
    triage_level = models.CharField(max_length=16, choices=TRIAGE, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Speciality(models.Model):
    speciality_id = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=255)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class PresentInEdge(models.Model):
    symptom = models.ForeignKey(Symptom, on_delete=models.CASCADE, related_name="edges")
    condition = models.ForeignKey(Condition, on_delete=models.CASCADE, related_name="edges")
    likelihood_symptom_given_condition = models.CharField(max_length=16, choices=LIKELIHOOD_VALUES)
    likelihood_condition_given_symptom = models.CharField(max_length=16, choices=LIKELIHOOD_VALUES)

    class Meta:
        unique_together = ("symptom", "condition")

    def __str__(self):
        return f"{self.symptom} -> {self.condition}"