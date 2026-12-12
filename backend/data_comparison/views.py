
import csv
from io import StringIO
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response


@api_view(["GET"])
def backend_health_check(request):
    return Response({
        "status": "ok",
        "service": "DataDelta AI Pro Backend"
    })


@api_view(["POST"])
@parser_classes([MultiPartParser, FormParser])
def upload_csv_files(request):

    old_file = request.FILES.get("old_file")
    new_file = request.FILES.get("new_file")

    if not old_file or not new_file:
        return Response({
            "error": "Both files are required"
        }, status=400)

    max_size = 20 * 1024 * 1024

    if old_file.size > max_size or new_file.size > max_size:
        return Response({
            "error": "Each file must be 20 MiB or smaller"
        }, status=400)
 
    # Validate file extension and empty files
    for field_name, uploaded_file in [
        ("old_file", old_file),
        ("new_file", new_file)
    ]:
        if not uploaded_file.name.lower().endswith(".csv"):
            return Response({
                "error": f"{field_name} must be a .csv file"
            }, status=400)

        if uploaded_file.size == 0:
            return Response({
                "error": f"{field_name} cannot be empty"
            }, status=400)
    
    # Validate actual CSV content and encoding
    for field_name, uploaded_file in [
        ("old_file", old_file),
        ("new_file", new_file)
    ]:
        try:
            uploaded_file.seek(0)

            csv_text = uploaded_file.read().decode("utf-8-sig")

            csv_rows = csv.reader(
                StringIO(csv_text),
                strict=True
            )

            
            headers = next(csv_rows, None)


            if headers is None or len(headers) < 2:
                return Response({
                    "error": f"{field_name} must have at least 2 columns"
                }, status=400)

            # Clean column headers
            cleaned_headers = [
                header.strip() for header in headers
            ]

            # Check missing column names
            if any(header == "" for header in cleaned_headers):
                return Response({
                    "error": f"{field_name} has empty column names"
                }, status=400)

            # Check duplicate column names
            normalized_headers = [
                header.casefold() for header in cleaned_headers
            ]

            if len(normalized_headers) != len(set(normalized_headers)):
                return Response({
                    "error": f"{field_name} has duplicate column names"
                }, status=400)

            
            # Maximum allowed CSV data rows
            max_data_rows = 10000
            data_row_count = 0

            for row_number, row in enumerate(csv_rows, start=2):

                if len(row) != len(headers):
                    return Response({
                        "error": f"{field_name} has inconsistent columns at row {row_number}"
                    }, status=400)

                data_row_count += 1

                if data_row_count > max_data_rows:
                    return Response({
                        "error": f"{field_name} exceeds the maximum of 10000 data rows"
                    }, status=400)

            if data_row_count == 0:
                return Response({
                    "error": f"{field_name} has no data rows"
                }, status=400)


        except UnicodeDecodeError:
            return Response({
                "error": f"{field_name} must use UTF-8 encoding"
            }, status=400)

        except csv.Error:
            return Response({
                "error": f"{field_name} contains malformed CSV content"
            }, status=400)

        finally:
            uploaded_file.seek(0)



    return Response({
        "message": "Both files received",
        "old_file": old_file.name,
        "new_file": new_file.name
    })
