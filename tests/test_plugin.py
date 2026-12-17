"""Local unit tests for the Deskfleet Dify plugin (no network, mocked Deskfleet API).

Run with: python tests/test_plugin.py  (requires dify-plugin installed)
"""

import json
import sys

from pathlib import Path

PLUGIN_DIR = str(Path(__file__).resolve().parent.parent)
sys.path.insert(0, PLUGIN_DIR)

from dify_plugin.errors.tool import ToolProviderCredentialValidationError  # noqa: E402

import utils.base as base  # noqa: E402
import utils.deskfleet_client as dc  # noqa: E402
from provider.deskfleet import DeskfleetProvider  # noqa: E402
from tools.deskfleet_create_call import DeskfleetCreateCallTool  # noqa: E402
from tools.deskfleet_end_call import DeskfleetEndCallTool  # noqa: E402
from tools.deskfleet_get_call import DeskfleetGetCallTool  # noqa: E402
from tools.deskfleet_list_bots import DeskfleetListBotsTool  # noqa: E402
from tools.deskfleet_resolve_pull_request import DeskfleetResolvePullRequestTool  # noqa: E402
from tools.deskfleet_send_turn import DeskfleetSendTurnTool  # noqa: E402

TOKEN = "dot_oat_" + "a" * 16 + "_" + "b" * 64
CALL_ID = "call_" + "c" * 32
RUNTIME_1 = "runtime_" + "1" * 32
RUNTIME_2 = "runtime_" + "2" * 32
SHA = "9de60bb81a1f0c0e7d8a6f7e6c5b4a39281706f5"

CALLS = []


def make_transport(status=200, payload=None):
    calls = CALLS

    def transport(method, url, headers, body, timeout):
        calls.append(
            {
                "method": method,
                "url": url,
                "headers": dict(headers),
                "body": json.loads(body.decode("utf-8")) if body else None,
                "timeout": timeout,
            }
        )
        return status, json.dumps(payload if payload is not None else {})

    return transport


def run_tool(tool_cls, params, transport):
    dc._default_transport = transport
    tool = tool_cls.from_credentials({"deskfleet_token": TOKEN})
    return list(tool._invoke(params))


def json_message(messages):
    jsons = [m for m in messages if m.type.value == "json"]
    assert len(jsons) == 1, [m.type for m in messages]
    return jsons[0].message.json_object


def text_message(messages):
    texts = [m for m in messages if m.type.value == "text"]
    assert len(texts) == 1, [m.type for m in messages]
    return texts[0].message.text


def test_list_bots():
    CALLS.clear()
    messages = run_tool(DeskfleetListBotsTool, {}, make_transport(200, {"bots": [{"runtimeId": RUNTIME_1}]}))
    payload = json_message(messages)
    assert payload == {"bots": [{"runtimeId": RUNTIME_1}]}
    assert json.loads(text_message(messages)) == payload
    call = CALLS[0]
    assert call["method"] == "GET"
    assert call["url"] == "https://app.deskfleet.dev/api/automation/bots"
    assert call["headers"]["Authorization"] == f"Bearer {TOKEN}"
    assert call["headers"]["User-Agent"] == "deskfleet-dify-plugin/0.1.0"
    assert call["body"] is None
    print("ok list_bots")


def test_resolve_pull_request():
    CALLS.clear()
    pr = "https://github.com/deskfleet/deskfleet-mcp/pull/7"
    messages = run_tool(
        DeskfleetResolvePullRequestTool,
        {"pullRequestUrl": " " + pr + " "},
        make_transport(200, {"headSha": SHA}),
    )
    assert json_message(messages) == {"headSha": SHA}
    call = CALLS[0]
    assert call["method"] == "POST"
    assert call["url"] == "https://app.deskfleet.dev/api/automation/pull-requests/resolve"
    assert call["body"] == {"pullRequestUrl": pr}
    print("ok resolve_pull_request")


def test_create_call_with_pr_context():
    CALLS.clear()
    params = {
        "title": "Review PR #7",
        "objective": "Review exact commit for correctness",
        "pullRequestUrl": "https://github.com/deskfleet/deskfleet-mcp/pull/7",
        "expectedHeadSha": SHA,
        "runtimeIds": f"{RUNTIME_1}, {RUNTIME_2}",
        "coordinationMode": "coordinated",
        "continuesCallId": CALL_ID,
        "ownerAwayUntil": "2026-12-17T09:00:00+08:00",
        "maxToolRuns": 99,  # ignored by design
    }
    transport = make_transport(200, {"call": {"session": {"id": CALL_ID}}})
    messages = run_tool(DeskfleetCreateCallTool, params, transport)
    payload = json_message(messages)
    assert payload["call"] == {"session": {"id": CALL_ID}}
    assert payload["callUrl"] == f"https://app.deskfleet.dev/?view=calls&type=call&id={CALL_ID}"
    call = CALLS[0]
    assert call["method"] == "POST"
    assert call["url"] == "https://app.deskfleet.dev/api/automation/calls"
    assert call["body"] == {
        "title": "Review PR #7",
        "objective": "Review exact commit for correctness",
        "runtimeIds": [RUNTIME_1, RUNTIME_2],
        "coordinationMode": "coordinated",
        "repositoryContext": {
            "pullRequestUrl": "https://github.com/deskfleet/deskfleet-mcp/pull/7",
            "expectedHeadSha": SHA,
        },
        "continuesCallId": CALL_ID,
        "authorization": {"mode": "owner_away", "ownerAwayUntil": "2026-12-17T09:00:00+08:00"},
    }
    print("ok create_call pr context")


def test_create_call_unbound():
    CALLS.clear()
    messages = run_tool(
        DeskfleetCreateCallTool,
        {"title": "Compare answers", "objective": "Answer independently", "runtimeIds": "[]"},
        make_transport(200, {"call": {"session": {"id": CALL_ID}}}),
    )
    assert "call" in json_message(messages)
    body = CALLS[0]["body"]
    assert "repositoryContext" not in body
    assert "runtimeIds" not in body
    assert body["authorization"] == {"mode": "owner_away"}
    print("ok create_call unbound")


def test_create_call_partial_pr_context():
    CALLS.clear()
    messages = run_tool(
        DeskfleetCreateCallTool,
        {"title": "t", "objective": "o", "pullRequestUrl": "https://github.com/a/b/pull/1"},
        make_transport(200, {}),
    )
    assert not CALLS, "no network call expected"
    err = json.loads(text_message(messages))
    assert err["error"]["code"] == "invalid_call_repository_context"
    assert len(messages) == 1
    print("ok create_call partial pr context rejected")


def test_send_turn():
    CALLS.clear()
    messages = run_tool(
        DeskfleetSendTurnTool,
        {"callId": CALL_ID, "content": "Cross-check the race condition", "kind": "message", "targetRuntimeIds": RUNTIME_2},
        make_transport(200, {"call": {"session": {"id": CALL_ID}}}),
    )
    assert "call" in json_message(messages)
    call = CALLS[0]
    assert call["method"] == "POST"
    assert call["url"] == f"https://app.deskfleet.dev/api/automation/calls/{CALL_ID}/turns"
    assert call["body"] == {
        "kind": "message",
        "content": "Cross-check the race condition",
        "targetRuntimeIds": [RUNTIME_2],
    }
    print("ok send_turn")


def test_send_turn_defaults():
    CALLS.clear()
    run_tool(
        DeskfleetSendTurnTool,
        {"callId": CALL_ID, "content": "Follow up", "kind": None},
        make_transport(200, {"call": {}}),
    )
    assert CALLS[0]["body"] == {"kind": "task", "content": "Follow up"}
    print("ok send_turn defaults")


def test_get_call():
    CALLS.clear()
    messages = run_tool(DeskfleetGetCallTool, {"callId": CALL_ID}, make_transport(200, {"call": {"state": "done"}}))
    assert json_message(messages)["call"] == {"state": "done"}
    call = CALLS[0]
    assert call["method"] == "GET"
    assert call["url"] == f"https://app.deskfleet.dev/api/automation/calls/{CALL_ID}"
    print("ok get_call")


def test_end_call():
    CALLS.clear()
    messages = run_tool(DeskfleetEndCallTool, {"callId": CALL_ID}, make_transport(200, {"call": {"state": "ended"}}))
    assert json_message(messages)["call"] == {"state": "ended"}
    call = CALLS[0]
    assert call["method"] == "POST"
    assert call["url"] == f"https://app.deskfleet.dev/api/automation/calls/{CALL_ID}/end"
    assert call["body"] == {}
    print("ok end_call")


def test_api_error():
    CALLS.clear()
    transport = make_transport(401, {"error": {"code": "authentication_required", "message": "Token rejected."}})
    messages = run_tool(DeskfleetGetCallTool, {"callId": CALL_ID}, transport)
    assert len(messages) == 1
    err = json.loads(text_message(messages))
    assert err == {"error": {"code": "authentication_required", "status": 401, "message": "Token rejected."}}
    print("ok api error")


def test_invalid_input():
    CALLS.clear()
    messages = run_tool(DeskfleetGetCallTool, {"callId": "nope"}, make_transport(200, {}))
    assert not CALLS
    err = json.loads(text_message(messages))
    assert err["error"]["code"] == "invalid_call_id"
    print("ok invalid call id")


def test_bad_token():
    dc._default_transport = make_transport(200, {})
    tool = DeskfleetGetCallTool.from_credentials({"deskfleet_token": "wrong"})
    messages = list(tool._invoke({"callId": CALL_ID}))
    assert len(messages) == 1
    err = json.loads(text_message(messages))
    assert err["error"]["code"] == "configuration_error"
    assert "dot_oat_" in err["error"]["message"]
    print("ok bad token")


def test_provider_validation():
    dc._default_transport = make_transport(200, {"bots": []})
    provider = object.__new__(DeskfleetProvider)
    assert provider.validate_credentials({"deskfleet_token": TOKEN}) is None

    dc._default_transport = make_transport(401, {"error": {"code": "authentication_required", "message": "Token rejected."}})
    try:
        provider.validate_credentials({"deskfleet_token": TOKEN})
        raise AssertionError("expected validation error")
    except ToolProviderCredentialValidationError as error:
        assert "Token rejected." in str(error)

    try:
        provider.validate_credentials({"deskfleet_token": ""})
        raise AssertionError("expected validation error")
    except ToolProviderCredentialValidationError:
        pass
    print("ok provider validation")


def test_parse_id_list():
    assert base.parse_id_list(None) is None
    assert base.parse_id_list("") is None
    assert base.parse_id_list("[]") is None
    assert base.parse_id_list(f"{RUNTIME_1},{RUNTIME_2}") == [RUNTIME_1, RUNTIME_2]
    assert base.parse_id_list(f'["{RUNTIME_1}", "{RUNTIME_2}"]') == [RUNTIME_1, RUNTIME_2]
    assert base.parse_id_list([RUNTIME_1]) == [RUNTIME_1]
    print("ok parse_id_list")


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    print("ALL TESTS PASSED")
