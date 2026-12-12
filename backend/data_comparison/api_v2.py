"""Stateless DataDelta MVP endpoints. Existing /api/upload/ is preserved."""

import json

from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView

from .services.mvp_v2 import (
    InputError, json_safe, read_uploaded_csv, run_mvp_comparison,
    schema_info, validate_mvp_plan,
)


class DemoRateThrottle(AnonRateThrottle):
    scope = "datadelta_demo"
    rate = "30/min"


class BaseCsvAPIView(APIView):
    parser_classes = [MultiPartParser, FormParser]
    permission_classes = [AllowAny]
    authentication_classes = []  # Anonymous, stateless teaching demo ONLY.
    throttle_classes = [DemoRateThrottle]

    def parse_files(self, request):
        old_file = request.FILES.get("old_file")
        new_file = request.FILES.get("new_file")
        if old_file is None or new_file is None:
            raise InputError("Upload both old_file and new_file")
        return read_uploaded_csv(old_file), read_uploaded_csv(new_file)

    def read_plan(self, request):
        raw = request.data.get("plan", "")
        if not isinstance(raw, str) or len(raw) > 20_000:
            raise InputError("Plan must be a small JSON string")
        try:
            return json.loads(raw)
        except (ValueError, TypeError, RecursionError) as error:
            raise InputError("Plan is not valid JSON") from error

    @staticmethod
    def bad_request(error):
        return Response({"error": str(error)}, status=status.HTTP_400_BAD_REQUEST)


class SchemaAPIView(BaseCsvAPIView):
    def post(self, request):
        try:
            old, new = self.parse_files(request)
            return Response({
                "old": schema_info(old), "new": schema_info(new)
            })
        except (InputError, ValueError) as error:
            return self.bad_request(error)


class CompareAPIView(BaseCsvAPIView):
    def post(self, request):
        try:
            if request.data.get("approved") != "true":
                raise InputError("Explicit plan approval required")
            old, new = self.parse_files(request)
            plan = self.read_plan(request)
            result = run_mvp_comparison(old, new, plan)
            return Response(json_safe(result))
        except (InputError, ValueError, KeyError) as error:
            return self.bad_request(error)


class SuggestAPIView(BaseCsvAPIView):
    def post(self, request):
        try:
            old, new = self.parse_files(request)
            question = request.data.get("question", "")
            if not isinstance(question, str) or not (1 <= len(question.strip()) <= 1000):
                raise InputError("Enter a question (maximum 1000 characters)")
            # Lazy import: manual mode still runs without google-genai installed.
            from .services.ai_planner_v2 import suggest_plan

            suggestion = suggest_plan(
                question=question.strip(),
                old_columns=list(old.columns),
                new_columns=list(new.columns),
            )
            validated = validate_mvp_plan(old, new, suggestion)
            return Response({
                "status": "suggested",
                "plan": validated,
                "note": "AI suggestion only; edit and explicitly approve before execution.",
            })
        except (InputError, ValueError, KeyError) as error:
            return self.bad_request(error)
        except Exception:
            # Avoid leaking provider keys, prompts, raw content or provider details.
            return Response({
                "status": "manual_fallback",
                "message": "AI unavailable. Configure comparison manually.",
            }, status=status.HTTP_200_OK)
