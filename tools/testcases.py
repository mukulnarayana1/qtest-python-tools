from core.qtest_client import QTestClient


def get_testcases(params):
    project_id = str(params["project_id"]).strip()
    if not project_id:
        raise ValueError("project_id cannot be empty")

    # Pass only explicitly supported query parameters supplied by the caller.
    # Confirm parameter names (for example page/size) in your tenant's Swagger.
    query_params = {
        key: value
        for key, value in params.items()
        if key != "project_id" and value is not None
    }

    client = QTestClient()
    return client.get(
        f"/api/v3/projects/{project_id}/test-cases",
        params=query_params or None,
    )
