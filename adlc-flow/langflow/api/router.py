# Router for base api
from fastapi import APIRouter, Depends

from langflow.api.v1 import (
    a2a_router,
    adlc_contracts_router,
    adlc_router,
    api_key_router,
    authz_audit_router,
    authz_me_router,
    authz_role_assignments_router,
    authz_roles_router,
    authz_shares_router,
    authz_teams_router,
    catalog_policy_router,
    chat_router,
    endpoints_router,
    extensions_router,
    files_router,
    flow_events_router,
    flow_version_router,
    flows_router,
    folders_router,
    knowledge_bases_router,
    login_router,
    mcp_projects_router,
    mcp_router,
    memories_router,
    model_options_router,
    model_provider_policy_router,
    models_router,
    monitor_router,
    openai_responses_router,
    policy_bundle_router,
    projects_router,
    starter_projects_router,
    store_router,
    traces_router,
    users_router,
    validate_router,
    variables_router,
)
from langflow.api.v1.adlc_collaboration import router as adlc_collaboration_router
from langflow.api.v1.adlc_collaboration_boundary import legacy_collaboration_boundary
from langflow.api.v1.adlc_cycle_planning import router as adlc_cycle_planning_router
from langflow.api.v1.adlc_delivery import router as adlc_delivery_router
from langflow.api.v1.adlc_harness_demo import router as adlc_harness_demo_router
from langflow.api.v1.adlc_harness_workflow import router as adlc_harness_workflow_router
from langflow.api.v1.adlc_intake import router as adlc_intake_router
from langflow.api.v1.adlc_lark_intake import router as adlc_lark_intake_router
from langflow.api.v1.adlc_project_memory import router as adlc_project_memory_router
from langflow.api.v1.adlc_replay import router as adlc_replay_router
from langflow.api.v1.adlc_requirement_readiness import router as adlc_requirement_readiness_router
from langflow.api.v1.adlc_team_access import router as adlc_team_access_router
from langflow.api.v1.adlc_test_extensions import router as adlc_test_extensions_router
from langflow.api.v1.adlc_verification import router as adlc_verification_router
from langflow.api.v1.adlc_vai_services import router as adlc_vai_services_router
from langflow.api.v1.adlc_product_loop import router as adlc_product_loop_router
from langflow.api.v1.adlc_workloop import router as adlc_workloop_router
from langflow.api.v1.adlc_tnqd_demo import router as adlc_tnqd_demo_router
from langflow.api.v1.adlc_live import router as adlc_live_router
from langflow.api.v1.adlc_workflow_plugins import router as adlc_workflow_plugins_router
from langflow.api.v1.voice_mode import router as voice_mode_router
from langflow.api.v1.pokedev_requests import router as pokedev_requests_router
from langflow.api.v2 import files_router as files_router_v2
from langflow.api.v2 import mcp_router as mcp_router_v2
from langflow.api.v2 import registration_router as registration_router_v2
from langflow.api.v2 import workflow_background_router as workflow_background_router_v2
from langflow.api.v2 import workflow_public_router as workflow_public_router_v2
from langflow.api.v2.workflow_host import LangflowWorkflowHost
from lfx.schema.workflow import WORKFLOW_EXECUTION_RESPONSES
from lfx.services.settings.feature_flags import FEATURE_FLAGS
from lfx.workflow.host import WorkflowHost
from lfx.workflow.router import create_workflow_router

router_v1 = APIRouter(
    prefix="/v1",
    dependencies=[Depends(legacy_collaboration_boundary)],
)

router_v2 = APIRouter(
    prefix="/v2",
)


def include_deployment_router(target_router: APIRouter) -> None:
    """Mount deployment routes only when the deployments feature is enabled."""
    if FEATURE_FLAGS.wxo_deployments:
        from langflow.api.v1.deployments import router as deployment_router

        target_router.include_router(deployment_router)


router_v1.include_router(chat_router)
router_v1.include_router(endpoints_router)
router_v1.include_router(validate_router)
router_v1.include_router(store_router)
router_v1.include_router(flows_router)
router_v1.include_router(flow_events_router)
router_v1.include_router(flow_version_router)
router_v1.include_router(users_router)
router_v1.include_router(api_key_router)
router_v1.include_router(login_router)
router_v1.include_router(variables_router)
router_v1.include_router(files_router)
router_v1.include_router(monitor_router)
router_v1.include_router(traces_router)
router_v1.include_router(folders_router)
router_v1.include_router(projects_router)
router_v1.include_router(starter_projects_router)
router_v1.include_router(knowledge_bases_router)
router_v1.include_router(memories_router)
router_v1.include_router(mcp_router)
router_v1.include_router(voice_mode_router)
router_v1.include_router(mcp_projects_router)
router_v1.include_router(adlc_router)
router_v1.include_router(pokedev_requests_router)
router_v1.include_router(adlc_intake_router)
router_v1.include_router(adlc_lark_intake_router)
router_v1.include_router(adlc_contracts_router)
router_v1.include_router(adlc_verification_router)
router_v1.include_router(adlc_vai_services_router)
router_v1.include_router(adlc_product_loop_router)
router_v1.include_router(adlc_workloop_router)
router_v1.include_router(adlc_tnqd_demo_router)
router_v1.include_router(adlc_live_router)
router_v1.include_router(adlc_replay_router)
router_v1.include_router(adlc_requirement_readiness_router)
router_v1.include_router(adlc_project_memory_router)
router_v1.include_router(adlc_harness_demo_router)
router_v1.include_router(adlc_harness_workflow_router)
router_v1.include_router(adlc_workflow_plugins_router)
router_v1.include_router(adlc_test_extensions_router)
# Always mounted; the per-request guard in langflow.api.v1.a2a returns 404 when
# LANGFLOW_A2A_ENABLED is off, so the route is indistinguishable from "not
# mounted" until the flag is set (mirrors the extensions router below).
router_v1.include_router(a2a_router)
router_v1.include_router(openai_responses_router)
router_v1.include_router(models_router)
router_v1.include_router(model_options_router)
router_v1.include_router(model_provider_policy_router)
router_v1.include_router(policy_bundle_router)
router_v1.include_router(authz_shares_router)
router_v1.include_router(authz_audit_router)
router_v1.include_router(authz_roles_router)
router_v1.include_router(authz_role_assignments_router)
router_v1.include_router(authz_teams_router)
router_v1.include_router(authz_me_router)
router_v1.include_router(adlc_team_access_router)
router_v1.include_router(adlc_collaboration_router)
router_v1.include_router(adlc_delivery_router)
router_v1.include_router(adlc_cycle_planning_router)
router_v1.include_router(catalog_policy_router)


# Mounted unconditionally: this module imports before load_dotenv(env_file), so the
# per-request guard in api.v1.extensions reads the live flag and 404s when it is off.
router_v1.include_router(extensions_router)
include_deployment_router(router_v1)


# Agentic flow execution - lazy import to avoid circular dependency
def _include_agentic_router():
    from langflow.agentic.api.deps import require_agentic_experience
    from langflow.agentic.api.files_router import router as agentic_files_router
    from langflow.agentic.api.router import router as agentic_router
    from langflow.agentic.api.sessions_router import router as agentic_sessions_router
    from langflow.api.v1.agentic_mcp import router as agentic_mcp_router

    # SECURITY (Issue 15): gate the sandbox-management routers on agentic_experience. The
    # code-exec endpoints inside agentic_router (/assist, /assist/stream, /execute) carry the same
    # gate per-route (see agentic/api/router.py) so the read-only /agentic/check-config probe stays
    # reachable for non-agentic deployments.
    agentic_gate = [Depends(require_agentic_experience)]
    router_v1.include_router(agentic_router)
    router_v1.include_router(agentic_files_router, dependencies=agentic_gate)
    router_v1.include_router(agentic_sessions_router, dependencies=agentic_gate)
    router_v1.include_router(agentic_mcp_router)


_include_agentic_router()

router_v2.include_router(files_router_v2)
router_v2.include_router(mcp_router_v2)
router_v2.include_router(registration_router_v2)

# POST /api/v2/workflows runs through the shared lfx router bound to the
# langflow host. ``supports_background=True`` lets the background-submit branch
# dispatch to the host; ``auto_register_job_routes=False`` suppresses the lfx
# generic GET-status/POST-stop routes so the langflow durable router below owns
# them (one handler per method+path). ``developer_api_guard=False`` because the
# authenticated langflow v2 router has never carried a developer-api gate; the
# default-off setting would otherwise 403 every authenticated request.
# One host serves every profile. Warming is selected at request/build time from
# ``settings.warm_registry_enabled`` while authentication and per-flow authorization
# remain identical whether the cache is enabled or not. This module is imported before
# ``load_dotenv`` runs, so keeping the decision out of this path preserves ``--env-file``.
_workflow_host: WorkflowHost = LangflowWorkflowHost()
assert isinstance(_workflow_host, WorkflowHost)  # noqa: S101
router_v2.include_router(
    create_workflow_router(
        _workflow_host,
        developer_api_guard=False,
        auto_register_job_routes=False,
        responses=WORKFLOW_EXECUTION_RESPONSES,
    )
)
# The langflow-owned durable routes: GET status, POST /stop, GET /{job_id}/events.
router_v2.include_router(workflow_background_router_v2)
router_v2.include_router(workflow_public_router_v2)

router = APIRouter(
    prefix="/api",
)
router.include_router(router_v1)
router.include_router(router_v2)
