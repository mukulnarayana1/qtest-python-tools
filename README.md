# qtest-python-tools

A reusable Python tool runner for qTest, executed by GitHub Actions and invoked by Copilot Studio through GitHub MCP.

## Architecture

Copilot Studio -> GitHub MCP -> GitHub Issues (request/result record) + GitHub Actions workflow dispatch
-> Python tool registry -> qTest REST API -> result comment on the request Issue.

This repository deliberately starts with read-only operations:
- `get_projects`
- `get_project_details`
- `get_testcases`
- `get_test_runs`

Write operations (create/update/delete) should be added only after validating the relevant qTest endpoint and payload in your tenant, and adding an explicit confirmation step in Copilot Studio.

## 1. Configure GitHub

1. Create a **private** GitHub repository named `qtest-python-tools`.
2. Upload the contents of this folder to the repository root (not the parent folder).
3. In **Settings -> Secrets and variables -> Actions**, add:
   - `QTEST_BASE_URL`: your qTest tenant base URL, e.g. `https://yourtenant.qtestnet.com`
   - `QTEST_API_TOKEN`: a qTest API token accepted by your tenant's REST API.
4. Ensure Actions are enabled for the repository.
5. The workflow uses `workflow_dispatch` and needs permission to write comments to Issues. The workflow declares the minimum `issues: write` and `contents: read` permissions.

## 2. Test qTest connectivity from Actions

Before using Copilot Studio, test whether a GitHub-hosted runner can reach your qTest SaaS tenant.

1. In the repository, open **Actions**.
2. Select **Dynamic qTest Tool Executor**.
3. Select **Run workflow**.
4. Set:
   - `request_id`: `manual-test-001`
   - `request_json`: `{"operation":"get_projects","params":{}}`
   - `issue_number`: an existing test Issue number in this repository.
5. Run the workflow.
6. Open the Issue and inspect the comment containing `QTEST_EXECUTION_RESULT`.

If the runner cannot reach qTest because of corporate network restrictions, use an IT-approved self-hosted runner with access to the qTest tenant. Do not expose qTest credentials or internal network access publicly.

## 3. GitHub MCP operations needed in Copilot Studio

Connect the GitHub MCP server to the qTest agent and verify that it exposes equivalents of:

- Create an Issue
- Trigger a workflow (`workflow_dispatch`)
- List workflow runs / get a workflow run
- List Issue comments

Exact tool names and input schemas depend on the GitHub MCP server version and the toolset enabled in your Copilot Studio connection. Do not assume a tool exists just because the repository toolset is connected.

## 4. Request lifecycle

For each user request, Copilot Studio should:

1. Select a registered operation.
2. Build a JSON request, for example:
   `{"operation":"get_testcases","params":{"project_id":"12345","page":1,"size":50}}`
3. Create a GitHub Issue with a unique request ID in its title/body.
4. Capture the Issue number.
5. Trigger `.github/workflows/execute_qtest.yml` on branch `main`, passing:
   - `request_id`
   - `request_json`
   - `issue_number`
6. Check workflow status until completed (or tell the user it is still running).
7. Read comments on the same Issue.
8. Find the comment containing `<!-- QTEST_EXECUTION_RESULT -->` and verify its request ID.
9. Present the result only if `success` is `true`.

Use a new Issue per request. This avoids mixing results from concurrent executions.

## 5. Supported request examples

Get projects:

```json
{"operation":"get_projects","params":{}}
```

Get one project:

```json
{"operation":"get_project_details","params":{"project_id":"12345"}}
```

Get test cases (check the endpoint and supported query parameters in your tenant's qTest API documentation):

```json
{"operation":"get_testcases","params":{"project_id":"12345","page":1,"size":50}}
```

Get test runs:

```json
{"operation":"get_test_runs","params":{"project_id":"12345","page":1,"size":50}}
```

The project ID is supplied at runtime. No project ID is hardcoded in the repository.

## 6. Add another Python tool

1. Add a function to an existing module under `tools/` or create a new module.
2. Register it in `core/registry.py` with:
   - a description
   - required parameters
   - the Python function
3. Add its operation name and parameter guidance to the Copilot Studio agent instructions.
4. Commit the change.

You do **not** need another GitHub Actions workflow.

Never expose arbitrary Python execution. Only operations explicitly listed in `TOOL_REGISTRY` can run.

## 7. Security and operational notes

- Keep the repository private.
- Store qTest credentials only in GitHub Actions secrets.
- Use a least-privilege GitHub connection for MCP, scoped to this repository where possible.
- The GitHub MCP identity must be allowed to create Issues, read Issue comments, and dispatch Actions workflows.
- Issue comments can expose qTest data to repository collaborators. Get client/security approval before using this pattern with real client data.
- The workflow truncates result comments at 45,000 characters. For larger outputs, implement a secure approved storage mechanism rather than putting large datasets in Issues.
- This starter does not implement create/update/delete operations.
- The API paths in `tools/` are common qTest API v3 examples. Confirm the exact endpoint, pagination parameters, and response shape against your tenant's Swagger/API documentation before production use.
- GitHub-hosted runners may not have network access to a corporate-restricted qTest tenant.

## 8. Local smoke test (optional)

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Set environment variables `QTEST_BASE_URL`, `QTEST_API_TOKEN`, and `REQUEST_JSON`, then run:

```bash
python main.py
```

The script writes `result.json`. Do not commit local credentials or result files.
