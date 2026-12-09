# [AI - BEGIN]
import asyncio
import os
from unittest.mock import patch

import pytest

import nicegui_mcp.server as server


def test_imports_without_error():
    assert server.mcp is not None


def test_exposes_expected_tools():
    tools = asyncio.run(server.mcp.list_tools())
    names = {t.name for t in tools}
    assert names == {
        "review_nicegui_code",
        "list_component_kinds",
        "list_topics",
        "get_guidance",
        "search_guidance",
        "analyze_nicegui_code",
        "fix_nicegui_code",
        "generate_nicegui_component",
        "get_pattern",
    }


def test_resources_and_templates_register():
    resources = asyncio.run(server.mcp.list_resources())
    uris = {str(r.uri) for r in resources}
    assert "nicegui-mcp://preflight" in uris
    assert "nicegui://topics/index" in uris

    templates = asyncio.run(server.mcp.list_resource_templates())
    template_uris = {t.uri_template for t in templates}
    assert "nicegui://guidance/{topic}" in template_uris

    out = asyncio.run(server.mcp.read_resource("nicegui://guidance/dialogs"))
    assert out is not None
    assert len(str(out)) > 0


def _run_main_with_env(monkeypatch, env):
    for key in ("NICEGUI_MCP_TRANSPORT", "NICEGUI_MCP_HOST", "NICEGUI_MCP_PORT"):
        monkeypatch.delenv(key, raising=False)
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    with patch.object(server.mcp, "run") as mock_run:
        server.main()
    return mock_run


def test_main_defaults_to_stdio(monkeypatch):
    mock_run = _run_main_with_env(monkeypatch, {})
    mock_run.assert_called_once_with()


def test_main_streamable_http(monkeypatch):
    mock_run = _run_main_with_env(monkeypatch, {
        "NICEGUI_MCP_TRANSPORT": "streamable-http",
        "NICEGUI_MCP_HOST": "0.0.0.0",
        "NICEGUI_MCP_PORT": "9001",
    })
    mock_run.assert_called_once_with(
        "streamable-http", host="0.0.0.0", port=9001,
        stateless_http=True, json_response=True,
    )


def test_main_sse(monkeypatch):
    mock_run = _run_main_with_env(monkeypatch, {
        "NICEGUI_MCP_TRANSPORT": "sse",
        "NICEGUI_MCP_PORT": "8123",
    })
    mock_run.assert_called_once_with("sse", host="127.0.0.1", port=8123)


def test_main_stdio_ignores_malformed_port(monkeypatch):
    mock_run = _run_main_with_env(monkeypatch, {"NICEGUI_MCP_PORT": "auto"})
    mock_run.assert_called_once_with()


def test_main_streamable_http_malformed_port_raises(monkeypatch):
    with pytest.raises(ValueError, match="Invalid NICEGUI_MCP_PORT"):
        _run_main_with_env(monkeypatch, {
            "NICEGUI_MCP_TRANSPORT": "streamable-http",
            "NICEGUI_MCP_PORT": "auto",
        })


def test_main_unknown_transport_raises(monkeypatch):
    with pytest.raises(ValueError, match="Unsupported NICEGUI_MCP_TRANSPORT"):
        _run_main_with_env(monkeypatch, {"NICEGUI_MCP_TRANSPORT": "bogus"})
# [AI - END]
