from django.urls import path
from .api_v2 import SchemaAPIView, CompareAPIView, SuggestAPIView

urlpatterns = [
    path("schema/", SchemaAPIView.as_view(), name="datadelta-v2-schema"),
    path("compare/", CompareAPIView.as_view(), name="datadelta-v2-compare"),
    path("suggest/", SuggestAPIView.as_view(), name="datadelta-v2-suggest"),
]
