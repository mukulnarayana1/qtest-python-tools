from tools import projects, testcases, testruns


# Explicit allowlist: never import or execute a module based on user-supplied paths.
TOOL_REGISTRY = {
    "get_projects": {
        "function": projects.get_projects,
        "description": "List qTest projects available to the configured API identity.",
        "required_params": [],
    },
    "get_project_details": {
        "function": projects.get_project_details,
        "description": "Get details for one qTest project.",
        "required_params": ["project_id"],
    },
    "get_testcases": {
        "function": testcases.get_testcases,
        "description": "List test cases in a qTest project.",
        "required_params": ["project_id"],
    },
    "get_test_runs": {
        "function": testruns.get_test_runs,
        "description": "List test runs in a qTest project.",
        "required_params": ["project_id"],
    },
}


def list_tools():
    return [
        {
            "name": name,
            "description": config["description"],
            "required_params": config["required_params"],
        }
        for name, config in TOOL_REGISTRY.items()
    ]
