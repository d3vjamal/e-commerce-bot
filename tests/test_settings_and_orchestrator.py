import json
from types import SimpleNamespace

from agents import account_agent, base, browse_agent, cart_agent, orchestrator_agent, order_agent, support_agent
from configs.settings import Settings
from services.knowledge_base_service import KnowledgeBaseService
from utils.logger_config import LoggerConfig


def test_knowledge_base_id_has_no_hardcoded_default(monkeypatch):
    monkeypatch.delenv("KNOWLEDGE_BASE_ID", raising=False)
    monkeypatch.setenv("REGION", "us-east-1")
    monkeypatch.setenv("ORCHESTRATOR_MODEL_ID", "main-model")
    s = Settings()
    assert s.knowledge_base_id is None

    monkeypatch.setattr("services.knowledge_base_service.settings", s)
    kb = KnowledgeBaseService(LoggerConfig())
    assert kb.enabled is False


def test_model_tiering_uses_specialist_model_for_routing_browse_and_support(monkeypatch):
    calls = []

    class FakeModel:
        stateful = False

        def __init__(self, model_id, **kwargs):
            self.model_id = model_id
            self.kwargs = kwargs

    def fake_build(model_id=None, temperature=0.0, **kwargs):
        resolved = model_id or fake_settings.specialist_model_id
        calls.append(resolved)
        return FakeModel(resolved, temperature=temperature, **kwargs)

    fake_settings = SimpleNamespace(
        region="us-east-1",
        orchestrator_model_id="strong-model",
        specialist_model_id="fast-model",
        auth_model_id="fast-model",
        guardrail_id=None,
        guardrail_version=None,
    )
    for mod in (orchestrator_agent, cart_agent, order_agent, account_agent):
        monkeypatch.setattr(mod, "settings", fake_settings)
    monkeypatch.setattr(base, "settings", fake_settings)
    monkeypatch.setattr(base, "build_specialist_model", fake_build)
    monkeypatch.setattr(orchestrator_agent, "build_specialist_model", fake_build)
    monkeypatch.setattr(support_agent, "build_specialist_model", fake_build)
    monkeypatch.setattr(cart_agent, "build_specialist_model", fake_build)
    monkeypatch.setattr(order_agent, "build_specialist_model", fake_build)
    monkeypatch.setattr(account_agent, "build_specialist_model", fake_build)

    lc = LoggerConfig()
    orch = orchestrator_agent.OrchestratorAgent(lc)
    assert orch.model.model_id == "fast-model"
    assert orch.browse_agent.model.model_id == "fast-model"
    assert orch.support_agent.model.model_id == "fast-model"
    assert orch.cart_agent.model.model_id == "strong-model"
    assert orch.order_agent.model.model_id == "strong-model"
    assert orch.account_agent.model.model_id == "strong-model"


def _make_fake_state(initial):
    store = {"data": dict(initial)}

    class S:
        def get(self, key):
            return store.get(key)

        def set(self, key, val):
            store[key] = val

    return S()


def test_direct_reply_bypasses_relay_only_for_single_intent(monkeypatch):
    orch = object.__new__(orchestrator_agent.OrchestratorAgent)
    orch.logger = SimpleNamespace(info=lambda *a: None, exception=lambda *a: None)
    orch.common_util = SimpleNamespace(extract_text=lambda r, m: "PARAPHRASED")
    orch._direct_reply = None
    orch._reset_flow_state = lambda state: state.set("data", {})

    fake_specialist = SimpleNamespace(
        run=lambda msg, state: ("SPECIALIST_TEXT", state),
        reply_text=lambda resp: resp,
    )

    # Single intent -> stops event loop and sets direct reply
    state = _make_fake_state({"pending_intents": ["BROWSE"]})
    req_state = {}
    tc = SimpleNamespace(
        agent=SimpleNamespace(state=state),
        invocation_state={"request_state": req_state},
    )
    out = json.loads(
        orch._run_specialist(
            fake_specialist, "BROWSE", "browse_state", "hi", tc, needs_auth=False
        )
    )
    assert out["status"] == "IN_PROGRESS"
    assert orch._direct_reply == "SPECIALIST_TEXT"
    assert req_state["stop_event_loop"] is True

    # Multiple intents -> does NOT stop event loop
    orch._direct_reply = None
    state_multi = _make_fake_state({"pending_intents": ["BROWSE", "CART"]})
    req_state_multi = {}
    tc_multi = SimpleNamespace(
        agent=SimpleNamespace(state=state_multi),
        invocation_state={"request_state": req_state_multi},
    )
    orch._run_specialist(
        fake_specialist, "BROWSE", "browse_state", "hi", tc_multi, needs_auth=False
    )
    assert orch._direct_reply is None
    assert "stop_event_loop" not in req_state_multi


def test_complete_task_appends_order_id_and_checks_pending_before_reset():
    orch = object.__new__(orchestrator_agent.OrchestratorAgent)
    orch.logger = SimpleNamespace(info=lambda *a: None, exception=lambda *a: None)
    orch._direct_reply = None
    reset_called = []
    orch._reset_flow_state = lambda state: reset_called.append(True)

    done_specialist = SimpleNamespace(
        run=lambda msg, state: (
            "Order placed!",
            {
                "data": {
                    **state["data"],
                    "status": "COMPLETE",
                    "task_summary": "Order placed successfully.",
                    "order_id": "ORD-42",
                }
            },
        ),
        reply_text=lambda resp: resp,
    )

    state = _make_fake_state(
        {"pending_intents": ["CHECKOUT"], "auth_state": {"verification_status": "PASS"}}
    )
    req_state = {}
    tc = SimpleNamespace(
        agent=SimpleNamespace(state=state),
        invocation_state={"request_state": req_state},
    )
    orch._run_specialist(
        done_specialist, "CART", "cart_state", "yes", tc, needs_auth=True
    )
    assert reset_called == [True]
    assert orch._direct_reply == "Order placed successfully. (Order ID: ORD-42)"
    assert req_state["stop_event_loop"] is True

    # Multiple intents pending on COMPLETE should NOT stop the loop
    orch._direct_reply = None
    state_multi = _make_fake_state(
        {
            "pending_intents": ["CHECKOUT", "SUPPORT"],
            "auth_state": {"verification_status": "PASS"},
        }
    )
    req_state_multi = {}
    tc_multi = SimpleNamespace(
        agent=SimpleNamespace(state=state_multi),
        invocation_state={"request_state": req_state_multi},
    )
    orch._run_specialist(
        done_specialist, "CART", "cart_state", "yes", tc_multi, needs_auth=True
    )
    assert orch._direct_reply is None
    assert "stop_event_loop" not in req_state_multi


def test_orchestrator_run_returns_direct_reply_and_records_assistant_message():
    orch = object.__new__(orchestrator_agent.OrchestratorAgent)
    orch.logger = SimpleNamespace(info=lambda *a: None, exception=lambda *a: None)
    orch.common_util = SimpleNamespace(
        extract_text=lambda r, m: (_ for _ in ()).throw(AssertionError("should bypass"))
    )
    orch._direct_reply = None

    class FakeAgent:
        def __init__(self):
            self.state = _make_fake_state({})
            self.messages = [{"role": "user", "content": [{"text": "return policy?"}]}]

        def __call__(self, user_input):
            orch._direct_reply = "30-day returns."
            return "UNUSED"

    orch.agent = FakeAgent()
    reply, _data = orch.run("return policy?", {"channel": "CHAT"})
    assert reply == "30-day returns."
    assert orch.agent.messages[-1] == {
        "role": "assistant",
        "content": [{"text": "30-day returns."}],
    }
