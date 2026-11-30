from core.registry import TOOL_REGISTRY


def execute_tool(operation, params):
    if not isinstance(operation, str) or operation not in TOOL_REGISTRY:
        raise ValueError(f"Unsupported operation: {operation!r}")

    if not isinstance(params, dict):
        raise ValueError("params must be a JSON object")

    config = TOOL_REGISTRY[operation]
    missing = [
        key for key in config["required_params"]
        if key not in params or params[key] is None or str(params[key]).strip() == ""
    ]
    if missing:
        raise ValueError(f"Missing required parameter(s): {', '.join(missing)}")

    result = config["function"](params)
    return {
        "success": True,
        "operation": operation,
        "result": result,
    }
