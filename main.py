import json
import os
import sys
import traceback
from datetime import datetime, timezone

from core.executor import execute_tool


def main():
    raw_request = os.environ.get("REQUEST_JSON", "")
    if not raw_request:
        raise RuntimeError("REQUEST_JSON environment variable is missing.")

    request_id = os.environ.get("REQUEST_ID", "unknown")

    try:
        request = json.loads(raw_request)
        if not isinstance(request, dict):
            raise ValueError("Request must be a JSON object.")

        operation = request.get("operation")
        params = request.get("params", {})

        output = execute_tool(operation, params)
        output["request_id"] = request_id

    except Exception as exc:
        output = {
            "success": False,
            "request_id": request_id,
            "operation": None,
            "error": str(exc),
        }

    output["completed_at_utc"] = datetime.now(timezone.utc).isoformat()

    with open("result.json", "w", encoding="utf-8") as result_file:
        json.dump(output, result_file, indent=2, ensure_ascii=False, default=str)

    print(json.dumps({
        "success": output["success"],
        "request_id": request_id,
        "operation": output.get("operation"),
    }))

    if not output["success"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
