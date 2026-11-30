from core.qtest_client import QTestClient


def get_projects(params):
    """Return projects visible to the configured qTest API identity."""
    client = QTestClient()
    return client.get("/api/v3/projects")


def get_project_details(params):
    project_id = str(params["project_id"]).strip()
    if not project_id:
        raise ValueError("project_id cannot be empty")

    client = QTestClient()
    return client.get(f"/api/v3/projects/{project_id}")
