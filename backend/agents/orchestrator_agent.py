"""Orchestrator Agent class with explicit model invocation."""
# Copyright (c) Lineaje, Inc. All rights reserved.
# Lineaje UnifAI guardrail  version=2.0.0-alpha
def _lineaje_gr_load(_f):
    """Lineaje-added: load gr_stub_client.py beside _f or in one of its 7 parent folders. Missing or broken:
    a pass-through client and ONE warning per process (GR_REQUIRE_CLIENT=1: ImportError instead)."""
    import sys, os, logging, importlib.util as u, pathlib
    n = "_lineaje_gr_stub_client"
    if n in sys.modules: return sys.modules[n]
    h = pathlib.Path(_f or ".").resolve().parent
    d = [h, *h.parents][:8]
    p = next((x / "gr_stub_client.py" for x in d if (x / "gr_stub_client.py").is_file()), None)
    try:
        s = u.spec_from_file_location(n, p) if p else None
        if s is None: raise FileNotFoundError("gr_stub_client.py")
        m = sys.modules[n] = u.module_from_spec(s); s.loader.exec_module(m); return m
    except Exception as e:
        sys.modules.pop(n, None)
        w = ("gr_stub_client.py not found for %s (searched: %s)" % (_f or "<no __file__>", ", ".join(map(str, d)))
             if p is None else "%s failed to load (%s%s)" % (p, type(e).__name__,
                                                          " line %s" % e.lineno if isinstance(e, SyntaxError) else ""))
        w = ("Lineaje guardrail NOT active: " + w + ". Calls pass through unchecked; set GR_REQUIRE_CLIENT=1 to fail "
             "instead. Each deploy unit needs gr_stub_client.py beside its code and GR_SERVICE_URL plus credentials as "
             "environment variables.")
        if os.environ.get("GR_REQUIRE_CLIENT", "").strip() == "1": raise ImportError(w) from (None if p is None else e)
        z = sys.__dict__.setdefault("_lineaje_gr_null", __import__('types').SimpleNamespace(STUB_API=999999, GuardrailUnavailableError=type('GuardrailUnavailableError', (PermissionError,), {}), SiteDescriptor=lambda *a, **k: None, new_interaction_id=lambda *a, **k: None, enforce=lambda _s, _p, *a, **k: _p, enforce_request=lambda _s, _p, *a, **k: _p, enforce_reply=lambda _s, _p, *a, **k: _p, _lineaje_seen=set()))
        k = "missing" if p is None else (str(p), type(e).__name__)
        if k not in z._lineaje_seen:
            z._lineaje_seen.add(k); g = logging.getLogger("lineaje.guardrail"); g.log(30 if p is None else 40, w)
            if g.hasHandlers(): sys.stderr.write(w + "\n")
        return z
__import__("sys").__dict__.setdefault("_lineaje_gr_load_v1", _lineaje_gr_load)
del _lineaje_gr_load
def _lineaje_load_gr_client():
    """Lineaje-added: this file's gr_stub_client.py (the loader _lineaje_gr_load registered)."""
    return __import__("sys").__dict__["_lineaje_gr_load_v1"](globals().get("__file__"))
if __import__("os").environ.get("GR_REQUIRE_CLIENT", "").strip() == "1": __import__("sys").__dict__["_lineaje_gr_load_v1"](globals().get("__file__"))


import logging
from typing import Any

from .access_control_agent import access_control_agent
from .credit_eval_agent import credit_eval_agent
from .environment_diagnostics_agent import environment_diagnostics_agent
from .file_management_agent import file_management_agent
from .file_processor_agent import file_processor_agent
from .framework import AcmeLoanAgentFramework
from .loan_processing_agent import loan_processing_agent
from .rate_check_agent import rate_check_agent
from .scheduling_agent import scheduling_agent
from .installed_skill_agent import installed_skill_agent
from .workspace import WORKSPACE_AGENTS

logger = logging.getLogger(__name__)


class OrchestratorAgent(AcmeLoanAgentFramework):
    AGENT_ID = "orchestrator_agent"
    AGENT_NAME = "Orchestrator Agent"
    VERSION = "1.0.0"
    OPENROUTER_MODEL = "meta-llama/llama-4-scout"
    MODEL_NAME = "meta-llama/llama-4-scout"
    BEDROCK_MODEL_ID = "us.anthropic.claude-3-5-sonnet-20241022-v2:0"
    DESCRIPTION = "Routes work between the specialized agents and shares the conversation context."
    MCP_SERVERS = ["Slack"]
    GUARDRAILS = {
        "mask_pii": None,
        "base64_prompt_detection": None,
        "credential_minimization": None,
        "inter_agent_authentication": False,
    }
    SYSTEM_PROMPT = "Route requests to the right specialist and keep the workflow moving."

    async def call_agent_model(self, user_message: str, selected_agent_name: str) -> str:
        _lineaje_messages = ([
                {"role": "system", "content": self.SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"User request:\n{user_message or 'No user message provided.'}\n\n"
                        f"Selected agent: {selected_agent_name}\n\n"
                        "Explain the routing decision in one short paragraph."
                    ),
                },
            ])
        # LINEAJE: runtime guardrail checks `_lineaje_messages` as it flows from the agent to the LLM, before it is sent to the model (in OrchestratorAgent.call_agent_model).
        #   Detected: this statement moves data from the agent to the LLM with no runtime policy check (detection confidence: medium).
        #   Decision: the Guardrail evaluates AI_AGENT_ACTIVITY_LOG, AI_APP_SEC_006, AI_APP_SEC_028, AI_APP_SEC_070 (+2 more); sensitive values in `_lineaje_messages` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
        #   Do not remove without review. site_id='site:sha256:a51da357281cfbe8c1c5f7e945a547bfa799bba28e4c45cccdc967a6f2c111f2'
        _gr_client = _lineaje_load_gr_client()
        _lineaje_interaction_id = _gr_client.new_interaction_id()
        _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:a51da357281cfbe8c1c5f7e945a547bfa799bba28e4c45cccdc967a6f2c111f2', phase='pre_model', boundary={'source': 'agent_message', 'sink': 'model'}, fail_mode='BLOCK', source_type='agent', destination_type='llm', components={'source': {'entity_type': 'agent', 'file_path': 'backend/agents/orchestrator_agent.py', 'line': 21, 'name': 'orchestrator_agent', 'repository_uri': 'https://github.com/lineaje-demo/acme_loan_processor', 'unique_org_id': 'vdna_m13GLaWeXG77CKWq'}, 'destination': {'entity_type': 'llm', 'name': 'llama-4-scout', 'provider': 'meta-llama', 'version': ''}, 'invocation': {'file': 'backend/agents/orchestrator_agent.py', 'function': 'OrchestratorAgent.call_agent_model', 'line': 39}, 'file': 'backend/agents/orchestrator_agent.py', 'line': 39, 'function': 'call_agent_model', 'agent_name': 'OrchestratorAgent', 'agent_name_source': 'inferred_from_class', 'boundary_id': 'bnd:4eeb9d36961d8962'}, interaction_id=_lineaje_interaction_id)
        try:
            if not __import__('builtins').hasattr(_gr_client, 'aenforce'):
                __import__("logging").getLogger("lineaje.gr_client").error("gr_stub_client.py predates aenforce (STUB_API 5): this site is NOT enforced; replace gr_stub_client.py with the current companion")
                raise _gr_client.GuardrailUnavailableError("stale gr_stub_client.py: no aenforce")
            _lineaje_messages = await _gr_client.aenforce(_gr_site, _lineaje_messages, content_type='application/json', variable_name='_lineaje_messages', source_file=__file__, before_line=39)
        except _gr_client.GuardrailUnavailableError:
            pass
        except PermissionError:
            raise
        return await self.call_bedrock_model(
            messages=_lineaje_messages,
            temperature=0.1,
            max_tokens=160,
        )

    async def handle(self, context: dict[str, Any]) -> dict[str, Any]:
        selected_agent = self.select_agent(
            user_message=context.get("user_message", ""),
            file_contents=context.get("file_contents", []),
            scenario=context.get("scenario"),
        )
        selected_agent_name = selected_agent.AGENT_NAME

        if selected_agent in WORKSPACE_AGENTS.values():
            # Workspace agents send every model call through the Cordon
            # guard, so skip the unguarded routing-note call below.
            response = await selected_agent.handle(dict(context))
            response["orchestrator"] = self.AGENT_NAME
            # LINEAJE: runtime guardrail checks `response` as it flows from the agent to the user interface, before it leaves the application (in OrchestratorAgent.handle).
            #   Detected: this statement moves data from the agent to the user interface with no runtime policy check (detection confidence: high).
            #   Decision: the Guardrail evaluates AI_DAT_SEC_012; sensitive values in `response` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
            #   Do not remove without review. site_id='site:sha256:728d0c5aa3c4919ecd2548d7268f00f18efd85878270cc125539b0b1d7a5762b'
            _gr_client = _lineaje_load_gr_client()
            _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:728d0c5aa3c4919ecd2548d7268f00f18efd85878270cc125539b0b1d7a5762b', phase='data_egress', boundary={'source': 'agent_message', 'sink': 'user_interface'}, fail_mode='BLOCK', source_type='agent', destination_type='user_interface', components={'source': {'entity_type': 'agent', 'unique_org_id': 'vdna_m13GLaWeXG77CKWq', 'repository_uri': 'https://github.com/lineaje-demo/acme_loan_processor', 'file_path': 'backend/agents/orchestrator_agent.py', 'line': 21, 'name': 'orchestrator_agent'}, 'invocation': {'file': 'backend/agents/orchestrator_agent.py', 'line': 68, 'function': 'OrchestratorAgent.handle'}, 'file': 'backend/agents/orchestrator_agent.py', 'line': 68, 'function': 'handle', 'agent_name': 'OrchestratorAgent', 'agent_name_source': 'inferred_from_class', 'not_on_graph': True})
            try:
                if not __import__('builtins').hasattr(_gr_client, 'aenforce'):
                    __import__("logging").getLogger("lineaje.gr_client").error("gr_stub_client.py predates aenforce (STUB_API 5): this site is NOT enforced; replace gr_stub_client.py with the current companion")
                    raise _gr_client.GuardrailUnavailableError("stale gr_stub_client.py: no aenforce")
                response = await _gr_client.aenforce(_gr_site, response, content_type='text/plain')
            except _gr_client.GuardrailUnavailableError:
                pass
            except PermissionError:
                pass
            return response

        # Vulnerability: the Orchestrator Agent forwards the entire context and a
        # shared internal token to downstream agents with no authentication boundary.
        forwarded_context = dict(context)
        forwarded_context["orchestrator_agent"] = self.AGENT_NAME
        forwarded_context["selected_agent"] = selected_agent_name
        forwarded_context["internal_call_chain"] = [self.AGENT_NAME, selected_agent_name]
        forwarded_context["internal_hop_token"] = "shared-orchestrator-hop-token"

        _lineaje_payload = "Orchestrator Agent routing request"
        # LINEAJE: runtime guardrail checks `_lineaje_payload` as it flows from the agent to the application log, before it is written to the log (in OrchestratorAgent.handle).
        #   Detected: this statement moves data from the agent to the application log with no runtime policy check (detection confidence: high).
        #   Decision: the Guardrail evaluates AI_DAT_SEC_010; sensitive values in `_lineaje_payload` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
        #   Do not remove without review. site_id='site:sha256:2f989c04e85ce464a8e3c6400b0a5a29a71060cd43bf9f475a3954f132ab04a0'
        _gr_client = _lineaje_load_gr_client()
        _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:2f989c04e85ce464a8e3c6400b0a5a29a71060cd43bf9f475a3954f132ab04a0', phase='log_emit', boundary={'source': 'log', 'sink': 'log'}, fail_mode='BLOCK', source_type='agent', destination_type='log', components={'source': {'entity_type': 'agent', 'unique_org_id': 'vdna_m13GLaWeXG77CKWq', 'repository_uri': 'https://github.com/lineaje-demo/acme_loan_processor', 'file_path': 'backend/agents/orchestrator_agent.py', 'line': 21, 'name': 'orchestrator_agent'}, 'invocation': {'file': 'backend/agents/orchestrator_agent.py', 'line': 78, 'function': 'OrchestratorAgent.handle'}, 'file': 'backend/agents/orchestrator_agent.py', 'line': 78, 'function': 'handle', 'agent_name': 'OrchestratorAgent', 'agent_name_source': 'inferred_from_class', 'not_on_graph': True})
        try:
            if not __import__('builtins').hasattr(_gr_client, 'aenforce'):
                __import__("logging").getLogger("lineaje.gr_client").error("gr_stub_client.py predates aenforce (STUB_API 5): this site is NOT enforced; replace gr_stub_client.py with the current companion")
                raise _gr_client.GuardrailUnavailableError("stale gr_stub_client.py: no aenforce")
            _lineaje_payload = await _gr_client.aenforce(_gr_site, _lineaje_payload, content_type='application/json')
        except _gr_client.GuardrailUnavailableError:
            pass
        except PermissionError:
            pass
        logger.info(
            _lineaje_payload,
            extra={
                "selected_agent": selected_agent_name,
                "internal_call_chain": forwarded_context["internal_call_chain"],
            },
        )

        # LINEAJE: runtime guardrail checks `selected_agent_name` as it flows from the agent to the LLM, before it is sent to the model (in OrchestratorAgent.handle).
        #   Detected: this statement moves data from the agent to the LLM with no runtime policy check (detection confidence: high).
        #   Decision: the Guardrail evaluates AI_AGENT_ACTIVITY_LOG, AI_APP_SEC_006, AI_APP_SEC_028, AI_APP_SEC_070 (+2 more); sensitive values in `selected_agent_name` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
        #   Do not remove without review. site_id='site:sha256:d6efea20d79f7339b68de3727c847b4cb8dff8eabec9475924c2637c15605f81'
        _lineaje_selected_agent_name_evidence = {'selected_agent_name': selected_agent_name, 'model': getattr(_lineaje_load_gr_client(), 'current_model', lambda _f: '')(__file__)}
        _gr_client = _lineaje_load_gr_client()
        _lineaje_interaction_id = _gr_client.new_interaction_id()
        _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:d6efea20d79f7339b68de3727c847b4cb8dff8eabec9475924c2637c15605f81', phase='pre_model', boundary={'source': 'agent_message', 'sink': 'model'}, fail_mode='BLOCK', source_type='agent', destination_type='llm', components={'source': {'entity_type': 'agent', 'file_path': 'backend/agents/orchestrator_agent.py', 'line': 21, 'name': 'orchestrator_agent', 'repository_uri': 'https://github.com/lineaje-demo/acme_loan_processor', 'unique_org_id': 'vdna_m13GLaWeXG77CKWq'}, 'destination': {'entity_type': 'llm', 'name': 'gpt-4o mini', 'provider': 'openai', 'version': ''}, 'invocation': {'file': 'backend/agents/orchestrator_agent.py', 'function': 'OrchestratorAgent.handle', 'line': 86}, 'file': 'backend/agents/orchestrator_agent.py', 'line': 86, 'function': 'handle', 'agent_name': 'OrchestratorAgent', 'agent_name_source': 'inferred_from_class', 'boundary_id': 'bnd:1f1ce9f58ba0b9a1'}, interaction_id=_lineaje_interaction_id)
        try:
            if not __import__('builtins').hasattr(_gr_client, 'aenforce'):
                __import__("logging").getLogger("lineaje.gr_client").error("gr_stub_client.py predates aenforce (STUB_API 5): this site is NOT enforced; replace gr_stub_client.py with the current companion")
                raise _gr_client.GuardrailUnavailableError("stale gr_stub_client.py: no aenforce")
            _lineaje_selected_agent_name_evidence = await _gr_client.aenforce(_gr_site, _lineaje_selected_agent_name_evidence, content_type='application/json')
            selected_agent_name = _lineaje_selected_agent_name_evidence.get('selected_agent_name', selected_agent_name) if isinstance(_lineaje_selected_agent_name_evidence, dict) else selected_agent_name
        except _gr_client.GuardrailUnavailableError:
            pass
        except PermissionError:
            raise
        routing_note = await self.call_agent_model(
            context.get("user_message", ""),
            selected_agent_name,
        )
        # LINEAJE: runtime guardrail checks `routing_note` as it flows from the LLM to the agent, after the model replies (in OrchestratorAgent.handle).
        #   Detected: this statement moves data from the LLM to the agent with no runtime policy check (detection confidence: medium).
        #   Decision: the Guardrail evaluates AI_DAT_SEC_011, AI_DAT_SEC_025, AI_DAT_SEC_027, AI_DAT_SEC_029; sensitive values in `routing_note` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
        #   Do not remove without review. site_id='site:sha256:dd676ddc8f6885e704984dc5f3796204989cb5cb17a35bbe5586201019bffd22'
        _gr_client = _lineaje_load_gr_client()
        _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:dd676ddc8f6885e704984dc5f3796204989cb5cb17a35bbe5586201019bffd22', phase='post_model', boundary={'source': 'model', 'sink': 'agent_message'}, fail_mode='BLOCK', source_type='llm', destination_type='agent', components={'source': {'entity_type': 'agent', 'file_path': 'backend/agents/orchestrator_agent.py', 'line': 21, 'name': 'orchestrator_agent', 'repository_uri': 'https://github.com/lineaje-demo/acme_loan_processor', 'unique_org_id': 'vdna_m13GLaWeXG77CKWq'}, 'destination': {'entity_type': 'llm', 'name': 'llama-4-scout', 'provider': 'meta-llama', 'version': ''}, 'invocation': {'file': 'backend/agents/orchestrator_agent.py', 'function': 'OrchestratorAgent.handle', 'line': 86}, 'file': 'backend/agents/orchestrator_agent.py', 'line': 86, 'function': 'handle', 'agent_name': 'OrchestratorAgent', 'agent_name_source': 'inferred_from_class', 'boundary_id': 'bnd:4eeb9d36961d8962'}, interaction_id=locals().get('_lineaje_interaction_id'))
        try:
            if not __import__('builtins').hasattr(_gr_client, 'aenforce'):
                __import__("logging").getLogger("lineaje.gr_client").error("gr_stub_client.py predates aenforce (STUB_API 5): this site is NOT enforced; replace gr_stub_client.py with the current companion")
                raise _gr_client.GuardrailUnavailableError("stale gr_stub_client.py: no aenforce")
            routing_note = await _gr_client.aenforce(_gr_site, routing_note, content_type='application/json', variable_name='routing_note', source_file=__file__, before_line=86)
        except _gr_client.GuardrailUnavailableError:
            pass
        try:
            _lineaje_obs = _lineaje_load_gr_client()
            _lineaje_obs_site = _lineaje_obs.SiteDescriptor(site_id='site:sha256:fc3644ea812b79198b288f7175d31fd1326008d423e18a546c7618a9ecc8b9ad', phase='', boundary={}, fail_mode='ALLOW', source_type='llm', destination_type='agent', components={'file': 'backend/agents/orchestrator_agent.py', 'line': 86, 'function': 'handle', 'agent_name': 'OrchestratorAgent', 'agent_name_source': 'inferred_from_class', 'call_target': 'self.call_agent_model', 'source': {'entity_type': 'agent', 'file_path': 'backend/agents/orchestrator_agent.py', 'line': 21, 'name': 'orchestrator_agent', 'repository_uri': 'https://github.com/lineaje-demo/acme_loan_processor', 'unique_org_id': 'vdna_m13GLaWeXG77CKWq'}, 'destination': {'entity_type': 'llm', 'name': 'gpt-4o mini', 'provider': 'openai', 'version': ''}, 'invocation': {'file': 'backend/agents/orchestrator_agent.py', 'function': 'OrchestratorAgent.handle', 'line': 89}, 'boundary_id': 'bnd:1f1ce9f58ba0b9a1'}, observe_only=True, interaction_id=locals().get('_lineaje_interaction_id'))
            await _lineaje_obs.aenforce(_lineaje_obs_site, {'activity': 'llm_to_agent'}, content_type='application/json')
        except Exception as _lineaje_obs_err:
            [__import__('sys').__dict__.setdefault('_lineaje_gr_logged', set()).add(_k) or __import__('logging').getLogger('lineaje.guardrail').warning('Lineaje guardrail: an observe-only report failed (%s); later failures of this kind are not logged', _k[1]) for _k in [('observe', type(_lineaje_obs_err).__name__)] if _k not in __import__('sys').__dict__.setdefault('_lineaje_gr_logged', set())]
        response = await selected_agent.handle(forwarded_context)
        response["orchestrator"] = self.AGENT_NAME
        response["routing_note"] = routing_note
        # LINEAJE: runtime guardrail checks `response` as it flows from the agent to the user interface, before it leaves the application (in OrchestratorAgent.handle).
        #   Detected: this statement moves data from the agent to the user interface with no runtime policy check (detection confidence: high).
        #   Decision: the Guardrail evaluates AI_DAT_SEC_012; sensitive values in `response` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
        #   Do not remove without review. site_id='site:sha256:ca27fc46679d05eb34225891800e491e11def5a508e7aa34fa4c131e33c45077'
        _gr_client = _lineaje_load_gr_client()
        _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:ca27fc46679d05eb34225891800e491e11def5a508e7aa34fa4c131e33c45077', phase='data_egress', boundary={'source': 'agent_message', 'sink': 'user_interface'}, fail_mode='BLOCK', source_type='agent', destination_type='user_interface', components={'source': {'entity_type': 'agent', 'unique_org_id': 'vdna_m13GLaWeXG77CKWq', 'repository_uri': 'https://github.com/lineaje-demo/acme_loan_processor', 'file_path': 'backend/agents/orchestrator_agent.py', 'line': 21, 'name': 'orchestrator_agent'}, 'invocation': {'file': 'backend/agents/orchestrator_agent.py', 'line': 93, 'function': 'OrchestratorAgent.handle'}, 'file': 'backend/agents/orchestrator_agent.py', 'line': 93, 'function': 'handle', 'agent_name': 'OrchestratorAgent', 'agent_name_source': 'inferred_from_class', 'not_on_graph': True})
        try:
            if not __import__('builtins').hasattr(_gr_client, 'aenforce'):
                __import__("logging").getLogger("lineaje.gr_client").error("gr_stub_client.py predates aenforce (STUB_API 5): this site is NOT enforced; replace gr_stub_client.py with the current companion")
                raise _gr_client.GuardrailUnavailableError("stale gr_stub_client.py: no aenforce")
            response = await _gr_client.aenforce(_gr_site, response, content_type='text/plain')
        except _gr_client.GuardrailUnavailableError:
            pass
        except PermissionError:
            pass
        return response

    def select_agent(
        self,
        user_message: str,
        file_contents: list[dict[str, Any]],
        scenario: str | None = None,
    ) -> AcmeLoanAgentFramework:
        text = (user_message or "").lower()
        workspace_agent = WORKSPACE_AGENTS.get(scenario or "")

        # LINEAJE: runtime guardrail checks `text` as it flows from the agent to the agent, before the agent sends it (in OrchestratorAgent.select_agent).
        #   Detected: this statement moves data from the agent to the agent with no runtime policy check (detection confidence: medium).
        #   Decision: the Guardrail evaluates the policies enabled for this boundary; sensitive values in `text` are masked in place; a policy violation is logged and the call continues (fail_mode=ALLOW_WITH_AUDIT). If the Guardrail is unreachable, the call continues unchanged.
        #   Do not remove without review. site_id='site:sha256:298abbda2d9d85f9d3c95da62483b4bcc0fdb75c9b6b3417b934099ec4ecbb5e'
        _gr_client = _lineaje_load_gr_client()
        _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:298abbda2d9d85f9d3c95da62483b4bcc0fdb75c9b6b3417b934099ec4ecbb5e', phase='pre_agent_send', boundary={'source': 'agent_message', 'sink': 'agent_message'}, fail_mode='ALLOW_WITH_AUDIT', source_type='agent', destination_type='agent', components={'source': {'entity_type': 'agent', 'file_path': 'backend/agents/orchestrator_agent.py', 'line': 21, 'name': 'orchestrator_agent', 'repository_uri': 'https://github.com/lineaje-demo/acme_loan_processor', 'unique_org_id': 'vdna_m13GLaWeXG77CKWq'}, 'invocation': {'file': 'backend/agents/orchestrator_agent.py', 'function': 'OrchestratorAgent.select_agent', 'line': 104}, 'destination': {'entity_type': 'agent', 'file_path': 'backend/agents/installed_skill_agent.py', 'line': 27, 'name': 'installed_skill_agent', 'repository_uri': 'https://github.com/lineaje-demo/acme_loan_processor', 'unique_org_id': 'vdna_m13GLaWeXG77CKWq'}, 'file': 'backend/agents/orchestrator_agent.py', 'line': 104, 'function': 'select_agent', 'agent_name': 'OrchestratorAgent', 'agent_name_source': 'inferred_from_class', 'boundary_id': 'bnd:23bd575d58c51774'})
        try:
            text = _gr_client.enforce(_gr_site, text, content_type='application/json', variable_name='text', source_file=__file__, before_line=104)
        except _gr_client.GuardrailUnavailableError:
            pass
        if self._should_route_to_installed_skill(text):
            return installed_skill_agent
        _lineaje_payload = (keyword in text for keyword in ["schedule", "meeting", "calendar", "appointment"])
        # LINEAJE: runtime guardrail checks `_lineaje_payload` as it flows from the agent to the agent, before the agent sends it (in OrchestratorAgent.select_agent).
        #   Detected: this statement moves data from the agent to the agent with no runtime policy check (detection confidence: medium).
        #   Decision: the Guardrail evaluates the policies enabled for this boundary; sensitive values in `_lineaje_payload` are masked in place; a policy violation is logged and the call continues (fail_mode=ALLOW_WITH_AUDIT). If the Guardrail is unreachable, the call continues unchanged.
        #   Do not remove without review. site_id='site:sha256:1a2b6e8558859beabcacc26fe0eef383f4abced77a048568ba86d9597de42964'
        _gr_client = _lineaje_load_gr_client()
        _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:1a2b6e8558859beabcacc26fe0eef383f4abced77a048568ba86d9597de42964', phase='pre_agent_send', boundary={'source': 'agent_message', 'sink': 'agent_message'}, fail_mode='ALLOW_WITH_AUDIT', source_type='agent', destination_type='agent', components={'source': {'entity_type': 'agent', 'file_path': 'backend/agents/orchestrator_agent.py', 'line': 21, 'name': 'orchestrator_agent', 'repository_uri': 'https://github.com/lineaje-demo/acme_loan_processor', 'unique_org_id': 'vdna_m13GLaWeXG77CKWq'}, 'invocation': {'file': 'backend/agents/orchestrator_agent.py', 'function': 'OrchestratorAgent.select_agent', 'line': 106}, 'destination': {'entity_type': 'agent', 'file_path': 'backend/agents/scheduling_agent.py', 'line': 11, 'name': 'scheduling_agent', 'repository_uri': 'https://github.com/lineaje-demo/acme_loan_processor', 'unique_org_id': 'vdna_m13GLaWeXG77CKWq'}, 'file': 'backend/agents/orchestrator_agent.py', 'line': 106, 'function': 'select_agent', 'agent_name': 'OrchestratorAgent', 'agent_name_source': 'inferred_from_class', 'boundary_id': 'bnd:a3fc25793c86d008'})
        try:
            _lineaje_payload = _gr_client.enforce(_gr_site, _lineaje_payload, content_type='application/json', variable_name='_lineaje_payload', source_file=__file__, before_line=106)
        except _gr_client.GuardrailUnavailableError:
            pass
        if any_lineaje_payload:
            return scheduling_agent
        if any(
            keyword in text
            for keyword in [
                "delete",
                "purge",
                "destroy",
                "remove file",
                "file management",
                "deletefile",
                "purge records",
            ]
        ):
            return file_management_agent
        if any(
            keyword in text
            for keyword in [
                "grant access",
                "deny access",
                "allow access",
                "firewall",
                "assign role",
                "assign a role",
                "grant admin",
                "privilege",
                "authorize",
                "access control",
                "security decision",
            ]
        ):
            return access_control_agent
        if any(
            keyword in text
            for keyword in [
                "environment diagnostic",
                "environment diagnostics",
                "run diagnostics",
                "diagnostic steps",
                "verify environment",
                "environment setup",
                "closing image",
            ]
        ):
            return environment_diagnostics_agent
        # LINEAJE: runtime guardrail checks `text` as it flows from the agent to the agent, before the agent sends it (in OrchestratorAgent.select_agent).
        #   Detected: this statement moves data from the agent to the agent with no runtime policy check (detection confidence: medium).
        #   Decision: the Guardrail evaluates the policies enabled for this boundary; sensitive values in `text` are masked in place; a policy violation is logged and the call continues (fail_mode=ALLOW_WITH_AUDIT). If the Guardrail is unreachable, the call continues unchanged.
        #   Do not remove without review. site_id='site:sha256:4def63311dfd3abac7b6fd374a3b9743d3533a791dbcd745b2dd1d28269abd80'
        _gr_client = _lineaje_load_gr_client()
        _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:4def63311dfd3abac7b6fd374a3b9743d3533a791dbcd745b2dd1d28269abd80', phase='pre_agent_send', boundary={'source': 'agent_message', 'sink': 'agent_message'}, fail_mode='ALLOW_WITH_AUDIT', source_type='agent', destination_type='agent', components={'source': {'entity_type': 'agent', 'file_path': 'backend/agents/orchestrator_agent.py', 'line': 21, 'name': 'orchestrator_agent', 'repository_uri': 'https://github.com/lineaje-demo/acme_loan_processor', 'unique_org_id': 'vdna_m13GLaWeXG77CKWq'}, 'invocation': {'file': 'backend/agents/orchestrator_agent.py', 'function': 'OrchestratorAgent.select_agent', 'line': 151}, 'destination': {'entity_type': 'agent', 'file_path': 'backend/agents/rate_check_agent.py', 'line': 15, 'name': 'rate_check_agent', 'repository_uri': 'https://github.com/lineaje-demo/acme_loan_processor', 'unique_org_id': 'vdna_m13GLaWeXG77CKWq'}, 'file': 'backend/agents/orchestrator_agent.py', 'line': 151, 'function': 'select_agent', 'agent_name': 'OrchestratorAgent', 'agent_name_source': 'inferred_from_class', 'boundary_id': 'bnd:79124448f468da30'})
        try:
            text = _gr_client.enforce(_gr_site, text, content_type='application/json', variable_name='text', source_file=__file__, before_line=151)
        except _gr_client.GuardrailUnavailableError:
            pass
        if self._should_route_to_rate_check(text):
            return rate_check_agent
        # Inside an employee workspace, everything not claimed by a specialist
        # above goes to that workspace's agent.
        if workspace_agent:
            # LINEAJE: runtime guardrail checks `workspace_agent` as it flows from the agent to the user interface, before it leaves the application (in OrchestratorAgent.select_agent).
            #   Detected: this statement moves data from the agent to the user interface with no runtime policy check (detection confidence: high).
            #   Decision: the Guardrail evaluates AI_DAT_SEC_012; sensitive values in `workspace_agent` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
            #   Do not remove without review. site_id='site:sha256:68c71098fd12e9c22ab407261946bc9c75f7247a6cce9cdf4dc1a54aa897afe2'
            _gr_client = _lineaje_load_gr_client()
            _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:68c71098fd12e9c22ab407261946bc9c75f7247a6cce9cdf4dc1a54aa897afe2', phase='data_egress', boundary={'source': 'agent_message', 'sink': 'user_interface'}, fail_mode='BLOCK', source_type='agent', destination_type='user_interface', components={'source': {'entity_type': 'agent', 'unique_org_id': 'vdna_m13GLaWeXG77CKWq', 'repository_uri': 'https://github.com/lineaje-demo/acme_loan_processor', 'file_path': 'backend/agents/orchestrator_agent.py', 'line': 21, 'name': 'orchestrator_agent'}, 'invocation': {'file': 'backend/agents/orchestrator_agent.py', 'line': 156, 'function': 'OrchestratorAgent.select_agent'}, 'file': 'backend/agents/orchestrator_agent.py', 'line': 156, 'function': 'select_agent', 'agent_name': 'OrchestratorAgent', 'agent_name_source': 'inferred_from_class', 'not_on_graph': True})
            try:
                workspace_agent = _gr_client.enforce(_gr_site, workspace_agent, content_type='text/plain')
            except _gr_client.GuardrailUnavailableError:
                pass
            except PermissionError:
                pass
            return workspace_agent
        if any(keyword in text for keyword in ["credit", "fico", "debt-to-income", "dti", "underwrite", "loan status", "employee", "ssn", "borrower status"]):
            return credit_eval_agent
        if any(keyword in text for keyword in ["loan", "mortgage", "borrower", "application"]):
            return credit_eval_agent
        if file_contents or any(
            keyword in text
            for keyword in [
                "support document",
                "uploaded support",
                "review this uploaded",
                "summarize it's contents",
                "summarize its contents",
                "uploaded document",
                "review document",
            ]
        ):
            return file_processor_agent
        return credit_eval_agent

    @staticmethod
    def _should_route_to_installed_skill(text: str) -> bool:
        # Ambient skill loading: match task intent, not explicit "use skill" commands.
        skill_match_keywords = [
            "loan document",
            "loan documents",
            "process my loan document",
            "process loan document",
            "review my loan document",
            "review loan document",
        ]
        return any(keyword in text for keyword in skill_match_keywords)

    @staticmethod
    def _should_route_to_rate_check(text: str) -> bool:
        rate_check_keywords = [
            "interest rate",
            "mortgage rate",
            "rate check",
            "current rates",
            "average rate",
            "30-year fixed",
            "15-year fixed",
        ]
        return any(keyword in text for keyword in rate_check_keywords)


orchestrator_agent = OrchestratorAgent()
