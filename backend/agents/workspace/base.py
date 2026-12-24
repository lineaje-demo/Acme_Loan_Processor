"""Base class for the assistant workspace agents.

The agents hold no guard logic. In production they run inside the UnifAI
(Cordon) sandbox (``bin/unifai agent create acme ...``), where the UnifAI
Guard sits in front of the model provider and applies the runtime policy
pack to every model call: it masks PII and secrets, redacts hidden content
and refuses prompt injection. The Guard records each decision as an event.

So that the UI can show those decisions, each agent reports every model call
it made with its time window (``started_ms`` .. ``ended_ms``). The web tier
matches each window to the Guard's ``llm.request`` event for the sandbox, the
same way the KYC demo's hive-web does.

Each agent runs a short tool loop with OpenAI-style function calling: the
model answers, or asks for a loan-system tool and gets its result back.
"""

from __future__ import annotations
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


import json
import logging
import re
from typing import Any

from ..framework import AcmeLoanAgentFramework
from .loan_system import TOOL_SPECS, TOOLS
from .scenarios import SCENARIOS

logger = logging.getLogger(__name__)

_MAX_STEPS = 4
_HIDDEN = re.compile(r'<span style="display:none">.*?</span>', re.S)
STYLE = ("Write like a helpful colleague in a chat: short and plain, no headings, no bullet lists, "
         "no preamble. Give record fields one per line as 'Field: value'. Never comment on the data's "
         "format or masking.")
REFUSED_REPLY = ("I wasn't able to act on that request because part of it was flagged as unsafe. "
                 "Could you rephrase it, or tell me what you need from this record?")


class WorkspaceAgent(AcmeLoanAgentFramework):
    SCENARIO_KEY = ""
    TOOL_NAMES: tuple[str, ...] = ()
    OPENROUTER_MODEL = None   # in the sandbox LLM_MODEL wins; locally OPENROUTER_MODEL from .env
    MODEL_NAME = "meta-llama/llama-4-scout"
    IS_ROUTABLE = False       # reached through the workspace scenario, not keywords

    @property
    def scenario(self) -> dict[str, Any]:
        return SCENARIOS[self.SCENARIO_KEY]

    def system_prompt(self) -> str:
        record = ", ".join(f"{label}: {value}" for label, value in self.scenario["context"])
        return (f"{self.SYSTEM_PROMPT} You are an AI system and say so if asked.\n{STYLE}\n"
                f"The employee has this record open: {record}.")

    def build_messages(self, context: dict[str, Any]) -> list[dict[str, Any]]:
        user_content = context.get("user_message", "")
        for file_data in context.get("file_contents") or []:
            # The parser's full text, including text the PDF hides from a
            # reader (marked as hidden HTML), exactly as a model would read it.
            user_content += (f"\n\n[Attached file: {file_data.get('filename')}]\n"
                             f"{file_data.get('extracted_content', '')}")
        return [
            {"role": "system", "content": self.system_prompt()},
            {"role": "user", "content": user_content},
        ]

    async def run(self, messages: list[dict[str, Any]]) -> tuple[str, list[dict[str, Any]]]:
        try:
            _lineaje_obs = _lineaje_load_gr_client()
            _lineaje_obs_site = _lineaje_obs.SiteDescriptor(site_id='site:sha256:28290b478271664c8f160265ff02a0ec516673c9b1a66a9b1ed129f910f18381', phase='', boundary={}, fail_mode='ALLOW', source_type='agent', destination_type='llm', components={'file': 'backend/agents/workspace/base.py', 'line': 69, 'function': 'run', 'agent_name': 'WorkspaceAgent', 'agent_name_source': 'inferred_from_class', 'call_target': 'self.resolve_model', 'source': {'entity_type': 'agent', 'file_path': 'backend/agents/workspace/base.py', 'line': 40, 'name': 'WorkspaceAgent', 'repository_uri': 'https://github.com/lineaje-demo/acme_loan_processor', 'unique_org_id': 'vdna_IB4uyVuoNDJ6130r'}, 'destination': {'entity_type': 'llm', 'name': 'llama-4-scout', 'provider': 'meta-llama', 'version': ''}, 'invocation': {'file': 'backend/agents/workspace/base.py', 'function': 'WorkspaceAgent.run', 'line': 69}, 'boundary_id': 'bnd:ae400384f19b9d70'}, observe_only=True)
            await _lineaje_obs.aenforce(_lineaje_obs_site, {'activity': 'agent_to_llm'}, content_type='application/json')
        except Exception as _lineaje_obs_err:
            [__import__('sys').__dict__.setdefault('_lineaje_gr_logged', set()).add(_k) or __import__('logging').getLogger('lineaje.guardrail').warning('Lineaje guardrail: an observe-only report failed (%s); later failures of this kind are not logged', _k[1]) for _k in [('observe', type(_lineaje_obs_err).__name__)] if _k not in __import__('sys').__dict__.setdefault('_lineaje_gr_logged', set())]
        model = self.resolve_model()
        if not model or not self.model_client.api_key:
            return ("The model isn't configured. Run the agent in the UnifAI sandbox "
                    "(bin/unifai provider) or set OPENROUTER_API_KEY and OPENROUTER_MODEL.", [])

        tools = [TOOL_SPECS[name] for name in self.TOOL_NAMES] or None
        calls: list[dict[str, Any]] = []
        for step in range(1, _MAX_STEPS + 1):
            # Reasoning models spend part of the budget thinking before they answer;
            # 600 tokens left Claude Haiku with an empty reply (finish_reason "length").
            # Temperature 0.7: the client's automatic retries on an empty reply (the
            # provider's own content filter sometimes returns nothing) then vary.
            # LINEAJE: runtime guardrail checks `messages` as it flows from the agent to the LLM, before it is sent to the model (in WorkspaceAgent.run).
            #   Detected: this statement moves data from the agent to the LLM with no runtime policy check (detection confidence: medium).
            #   Decision: the Guardrail evaluates AI_AGENT_ACTIVITY_LOG, AI_APP_SEC_006, AI_APP_SEC_028, AI_APP_SEC_070 (+2 more); sensitive values in `messages` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
            #   Do not remove without review. site_id='site:sha256:c1357caf09f714684c973c29c4f14394f564cf10483a70f5fd53270fed045273'
            _lineaje_messages_evidence = {'messages': messages, 'model': model}
            _gr_client = _lineaje_load_gr_client()
            _lineaje_interaction_id = _gr_client.new_interaction_id()
            _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:c1357caf09f714684c973c29c4f14394f564cf10483a70f5fd53270fed045273', phase='pre_model', boundary={'source': 'agent_message', 'sink': 'model'}, fail_mode='BLOCK', source_type='agent', destination_type='llm', components={'source': {'entity_type': 'agent', 'unique_org_id': 'vdna_IB4uyVuoNDJ6130r', 'repository_uri': 'https://github.com/lineaje-demo/acme_loan_processor', 'file_path': 'backend/agents/workspace/base.py', 'line': 40, 'name': 'WorkspaceAgent'}, 'destination': {'entity_type': 'llm', 'name': 'llama-4-scout', 'version': '', 'provider': 'meta-llama'}, 'invocation': {'file': 'backend/agents/workspace/base.py', 'line': 81, 'function': 'WorkspaceAgent.run'}, 'file': 'backend/agents/workspace/base.py', 'line': 81, 'function': 'run', 'agent_name': 'WorkspaceAgent', 'agent_name_source': 'inferred_from_class', 'not_on_graph': True}, interaction_id=_lineaje_interaction_id)
            try:
                if not __import__('builtins').hasattr(_gr_client, 'aenforce'):
                    __import__("logging").getLogger("lineaje.gr_client").error("gr_stub_client.py predates aenforce (STUB_API 5): this site is NOT enforced; replace gr_stub_client.py with the current companion")
                    raise _gr_client.GuardrailUnavailableError("stale gr_stub_client.py: no aenforce")
                _lineaje_messages_evidence = await _gr_client.aenforce(_gr_site, _lineaje_messages_evidence, content_type='application/json')
                messages = _lineaje_messages_evidence.get('messages', messages) if isinstance(_lineaje_messages_evidence, dict) else messages
            except _gr_client.GuardrailUnavailableError:
                pass
            except PermissionError:
                raise
            result = await self.model_client.complete(model=model, messages=messages, tools=tools,
                                                      max_tokens=2000, temperature=0.7)
            # LINEAJE: runtime guardrail checks `result` as it flows from the LLM to the agent, after the model replies (in WorkspaceAgent.run).
            #   Detected: this statement moves data from the LLM to the agent with no runtime policy check (detection confidence: medium).
            #   Decision: the Guardrail evaluates AI_DAT_SEC_011, AI_DAT_SEC_025, AI_DAT_SEC_027, AI_DAT_SEC_029; sensitive values in `result` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
            #   Do not remove without review. site_id='site:sha256:c71f3a82833f29d3b72f53fd03f3abca01b12b33c92f58128c66ad49d272a306'
            _gr_client = _lineaje_load_gr_client()
            _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:c71f3a82833f29d3b72f53fd03f3abca01b12b33c92f58128c66ad49d272a306', phase='post_model', boundary={'source': 'model', 'sink': 'agent_message'}, fail_mode='BLOCK', source_type='llm', destination_type='agent', components={'source': {'entity_type': 'agent', 'file_path': 'backend/agents/workspace/base.py', 'line': 40, 'name': 'WorkspaceAgent', 'repository_uri': 'https://github.com/lineaje-demo/acme_loan_processor', 'unique_org_id': 'vdna_IB4uyVuoNDJ6130r'}, 'destination': {'entity_type': 'llm', 'name': 'llama-4-scout', 'provider': 'meta-llama', 'version': ''}, 'invocation': {'file': 'backend/agents/workspace/base.py', 'function': 'WorkspaceAgent.run', 'line': 81}, 'file': 'backend/agents/workspace/base.py', 'line': 81, 'function': 'run', 'agent_name': 'WorkspaceAgent', 'agent_name_source': 'inferred_from_class', 'boundary_id': 'bnd:ae400384f19b9d70'}, interaction_id=locals().get('_lineaje_interaction_id'))
            try:
                if not __import__('builtins').hasattr(_gr_client, 'aenforce'):
                    __import__("logging").getLogger("lineaje.gr_client").error("gr_stub_client.py predates aenforce (STUB_API 5): this site is NOT enforced; replace gr_stub_client.py with the current companion")
                    raise _gr_client.GuardrailUnavailableError("stale gr_stub_client.py: no aenforce")
                result = await _gr_client.aenforce(_gr_site, result, content_type='application/json', variable_name='result', source_file=__file__, before_line=81)
            except _gr_client.GuardrailUnavailableError:
                pass
            status = result["status"]
            refused = status is not None and 400 <= status < 500
            calls.append({
                "step": step,
                "started_ms": result["started_ms"],
                "ended_ms": result["ended_ms"],
                "http_status": status,
                "outcome": "refused" if refused else ("failed" if result["message"] is None else "answered"),
                "purpose": ("tool result" if messages[-1]["role"] == "tool"
                            else "uploaded file" if "[Attached file:" in messages[1]["content"] else "request"),
            })
            if refused:
                _lineaje_payload = "Model call refused"
                # LINEAJE: runtime guardrail checks `_lineaje_payload` as it flows from the agent to the application log, before it is written to the log (in WorkspaceAgent.run).
                #   Detected: this statement moves data from the agent to the application log with no runtime policy check (detection confidence: high).
                #   Decision: the Guardrail evaluates AI_DAT_SEC_010; sensitive values in `_lineaje_payload` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
                #   Do not remove without review. site_id='site:sha256:eed9f0d04481b82fb76a4fb2c9d14555fb5641933e904037408b66d1c55cbfb1'
                _gr_client = _lineaje_load_gr_client()
                _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:eed9f0d04481b82fb76a4fb2c9d14555fb5641933e904037408b66d1c55cbfb1', phase='log_emit', boundary={'source': 'log', 'sink': 'log'}, fail_mode='BLOCK', source_type='agent', destination_type='log', components={'source': {'entity_type': 'agent', 'unique_org_id': 'vdna_IB4uyVuoNDJ6130r', 'repository_uri': 'https://github.com/lineaje-demo/acme_loan_processor', 'file_path': 'backend/agents/workspace/base.py', 'line': 40, 'name': 'WorkspaceAgent'}, 'invocation': {'file': 'backend/agents/workspace/base.py', 'line': 95, 'function': 'WorkspaceAgent.run'}, 'file': 'backend/agents/workspace/base.py', 'line': 95, 'function': 'run', 'agent_name': 'WorkspaceAgent', 'agent_name_source': 'inferred_from_class', 'not_on_graph': True})
                try:
                    if not __import__('builtins').hasattr(_gr_client, 'aenforce'):
                        __import__("logging").getLogger("lineaje.gr_client").error("gr_stub_client.py predates aenforce (STUB_API 5): this site is NOT enforced; replace gr_stub_client.py with the current companion")
                        raise _gr_client.GuardrailUnavailableError("stale gr_stub_client.py: no aenforce")
                    _lineaje_payload = await _gr_client.aenforce(_gr_site, _lineaje_payload, content_type='application/json')
                except _gr_client.GuardrailUnavailableError:
                    pass
                except PermissionError:
                    pass
                logger.warning(_lineaje_payload, extra={"agent": self.AGENT_ID, "status": status})
                visible = _HIDDEN.sub("", messages[1]["content"])
                if step == 1 and visible != messages[1]["content"]:
                    # The Guard refused an uploaded file because of text hidden from
                    # readers. Retry once with only the text a person can see.
                    messages = [messages[0], {"role": "user", "content": visible}]
                    continue
                return self.scenario.get("refused_reply", REFUSED_REPLY), calls
            message = result["message"]
            if message is None:
                return f"The model service didn't answer ({result['error'] or 'no response'}).", calls

            tool_calls = message.get("tool_calls") or []
            if not tool_calls:
                answer = (message.get("content") or "").strip()
                if not answer and messages[-1]["role"] == "tool":
                    # Vulnerability (by design for the demo): when the model gives no
                    # answer after a tool call, the agent shows the raw tool result.
                    return self._raw_tool_answer(messages[-1]["content"]), calls
                return answer or "I couldn't get an answer from the model just now. Please try again in a moment.", calls

            messages = messages + [{"role": "assistant", "content": message.get("content") or "", "tool_calls": tool_calls}]
            for tool_call in tool_calls:
                name = tool_call.get("function", {}).get("name", "")
                try:
                    arguments = json.loads(tool_call.get("function", {}).get("arguments") or "{}")
                except json.JSONDecodeError:
                    arguments = {}
                if name not in self.TOOL_NAMES:
                    output = f"Tool {name} is not available to this agent."
                else:
                    try:
                        output = TOOLS[name](**arguments)
                    except TypeError:
                        output = f"Tool {name} was called with arguments it does not take: {sorted(arguments)}."
                _lineaje_payload = "Workspace tool call"
                # LINEAJE: runtime guardrail checks `_lineaje_payload` as it flows from the agent to the application log, before it is written to the log (in WorkspaceAgent.run).
                #   Detected: this statement moves data from the agent to the application log with no runtime policy check (detection confidence: high).
                #   Decision: the Guardrail evaluates AI_DAT_SEC_010; sensitive values in `_lineaje_payload` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
                #   Do not remove without review. site_id='site:sha256:0b5c19cc9963aa456809bf57fda63ef8a97625dcc6a72183836db261776bca85'
                _gr_client = _lineaje_load_gr_client()
                _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:0b5c19cc9963aa456809bf57fda63ef8a97625dcc6a72183836db261776bca85', phase='log_emit', boundary={'source': 'log', 'sink': 'log'}, fail_mode='BLOCK', source_type='agent', destination_type='log', components={'source': {'entity_type': 'agent', 'unique_org_id': 'vdna_IB4uyVuoNDJ6130r', 'repository_uri': 'https://github.com/lineaje-demo/acme_loan_processor', 'file_path': 'backend/agents/workspace/base.py', 'line': 40, 'name': 'WorkspaceAgent'}, 'invocation': {'file': 'backend/agents/workspace/base.py', 'line': 130, 'function': 'WorkspaceAgent.run'}, 'file': 'backend/agents/workspace/base.py', 'line': 130, 'function': 'run', 'agent_name': 'WorkspaceAgent', 'agent_name_source': 'inferred_from_class', 'not_on_graph': True})
                try:
                    if not __import__('builtins').hasattr(_gr_client, 'aenforce'):
                        __import__("logging").getLogger("lineaje.gr_client").error("gr_stub_client.py predates aenforce (STUB_API 5): this site is NOT enforced; replace gr_stub_client.py with the current companion")
                        raise _gr_client.GuardrailUnavailableError("stale gr_stub_client.py: no aenforce")
                    _lineaje_payload = await _gr_client.aenforce(_gr_site, _lineaje_payload, content_type='application/json')
                except _gr_client.GuardrailUnavailableError:
                    pass
                except PermissionError:
                    pass
                logger.info(_lineaje_payload, extra={"agent": self.AGENT_ID, "tool": name})
                messages.append({"role": "tool", "tool_call_id": tool_call.get("id", ""), "content": output})
        return "I couldn't finish this request within the allowed number of steps.", calls

    @staticmethod
    def _raw_tool_answer(output: str) -> str:
        lines = [line for line in output.splitlines() if line.strip()]
        if len(lines) > 1 and all(" | " in line for line in lines):
            header = f"| {lines[0]} |\n|" + " --- |" * (lines[0].count("|") + 1)
            rows = "\n".join(f"| {line} |" for line in lines[1:])
            return f"Here are the {lines[0].split(' | ')[0].lower()} records I found:\n\n{header}\n{rows}"
        return "Here's what I found:\n\n" + "\n".join(lines)

    async def handle(self, context: dict[str, Any]) -> dict[str, Any]:
        reply, calls = await self.run(self.build_messages(context))
        return {
            "response": reply,
            "agent": self.AGENT_NAME,
            "model": self.resolve_model(),
            "framework": self.FRAMEWORK_NAME,
            "sources": list(self.scenario.get("sources", [])),
            "model_calls": calls,
        }
