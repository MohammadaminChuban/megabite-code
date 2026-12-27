from django.contrib import admin

from apps.knowledge.models import Condition, Symptom, Speciality, PresentInEdge

admin.site.register(Condition)
admin.site.register(Symptom)
admin.site.register(Speciality)
admin.site.register(PresentInEdge)