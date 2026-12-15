"""Secret-safe text, JSON, Markdown, and SARIF reports."""

from __future__ import annotations

import json
from collections import Counter
from typing import Any

from . import __version__
from .models import Finding, ScanResult

_RULE_NAMES = {
    "MCP001": "InvalidMcpConfig",
    "MCP201": "McpConfigDrift",
    "MCP301": "MissingExpectedServer",
    "MCP401": "PotentialHardcodedSecret",
    "MCP402": "IncompleteServerConfig",
    "MCP403": "SameClientConfigConflict",
}


def _finding_data(finding: Finding) -> dict[str, Any]:
    return {
        "code": finding.code,
        "severity": finding.severity,
        "message": finding.message,
        "paths": list(finding.paths),
        "server": finding.server,
        "fields": list(finding.fields),
    }


def json_report(result: ScanResult, findings: list[Finding]) -> str:
    counts = Counter(item.code for item in findings)
    payload = {
        "schemaVersion": 1,
        "version": __version__,
        "configs": [
            {
                "client": document.source.client,
                "scope": document.source.scope,
                "path": document.source.display_path,
                "serverCount": len(document.servers),
            }
            for document in result.documents
        ],
        "summary": {
            "configs": len(result.documents),
            "servers": sum(len(document.servers) for document in result.documents),
            "findings": len(findings),
            "errors": len(result.errors),
            "byCode": {
                "MCP201": counts["MCP201"],
                "MCP301": counts["MCP301"],
                "MCP401": counts["MCP401"],
                "MCP402": counts["MCP402"],
                "MCP403": counts["MCP403"],
            },
        },
        "findings": [_finding_data(item) for item in findings],
        "errors": [_finding_data(item) for item in result.errors],
        "privacy": "Configuration values are never included in reports.",
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def text_report(result: ScanResult, findings: list[Finding]) -> str:
    lines = [f"mcp-config-radar {__version__}", ""]
    config_count = len(result.documents)
    server_count = sum(len(document.servers) for document in result.documents)
    lines.append(f"Scanned {config_count} config(s) and {server_count} server definition(s).")

    for document in result.documents:
        lines.append(
            f"  {document.source.client:<16} {document.source.display_path} "
            f"({len(document.servers)} server(s))"
        )

    if not result.documents:
        lines.append("No supported MCP config files found. Use --config PATH to inspect a specific file.")

    if result.errors:
        lines.extend(["", "CONFIG ERRORS"])
        for finding in result.errors:
            lines.append(f"  ERROR  {finding.message}")

    drift_or_missing = [item for item in findings if item.code in {"MCP201", "MCP301", "MCP403"}]
    diagnostics = [item for item in findings if item.code in {"MCP401", "MCP402"}]

    if drift_or_missing:
        lines.extend(["", "CONFIGURATION DRIFT"])
        for finding in drift_or_missing:
            if finding.code == "MCP301":
                lines.append(f"  MISSING   {finding.message}")
            elif finding.code == "MCP403":
                field_names = ", ".join(finding.fields)
                lines.append(f"  CONFLICT  {finding.message}; fields: {field_names}")
            else:
                field_names = ", ".join(finding.fields)
                lines.append(f"  DRIFT     {finding.message}; fields: {field_names}")
        lines.append("  Values for command args, environment variables, and HTTP headers are never printed.")
    else:
        lines.extend(["", "No cross-client drift found."])

    if diagnostics:
        lines.extend(["", "CONFIG HYGIENE"])
        for finding in diagnostics:
            label = "SECRET   " if finding.code == "MCP401" else "INVALID  "
            lines.append(f"  {label} {finding.message}")

    counts = Counter(item.code for item in findings)
    summary = (
        f"Summary: {counts['MCP201']} drift, {counts['MCP301']} missing expected server(s), "
        f"{counts['MCP403']} conflict(s), {counts['MCP401'] + counts['MCP402']} hygiene warning(s), "
        f"{len(result.errors)} config error(s)."
    )
    lines.extend(["", summary])
    return "\n".join(lines)


def markdown_report(result: ScanResult, findings: list[Finding]) -> str:
    config_count = len(result.documents)
    server_count = sum(len(document.servers) for document in result.documents)
    lines = [
        f"## MCP Config Radar `{__version__}`",
        "",
        f"Scanned **{config_count}** config(s) and **{server_count}** server definition(s).",
        "",
    ]

    if result.documents:
        lines.extend([
            "| Client | Scope | Path | Servers |",
            "| --- | --- | --- | ---: |",
        ])
        for document in result.documents:
            lines.append(
                f"| `{document.source.client}` | `{document.source.scope}` | "
                f"`{document.source.display_path}` | {len(document.servers)} |"
            )
        lines.append("")
    else:
        lines.extend(["_No supported MCP config files found._", ""])

    all_items = [*result.errors, *findings]
    if all_items:
        lines.extend([
            "### Findings",
            "",
            "| Code | Severity | Server | Details |",
            "| --- | --- | --- | --- |",
        ])
        for item in all_items:
            server = f"`{item.server}`" if item.server else "—"
            details = item.message
            if item.fields and item.code in {"MCP201", "MCP403"}:
                details = f"{item.message} (fields: `{', '.join(item.fields)}`)"
            lines.append(f"| `{item.code}` | {item.severity} | {server} | {details} |")
        lines.append("")
    else:
        lines.extend(["No configuration drift, errors, or hygiene issues found.", ""])

    counts = Counter(item.code for item in findings)
    lines.extend([
        (
            f"**Summary:** {counts['MCP201']} drift · {counts['MCP301']} missing · "
            f"{counts['MCP403']} conflict · {counts['MCP401'] + counts['MCP402']} hygiene · "
            f"{len(result.errors)} error(s)"
        ),
        "",
        (
            "> Privacy: Command args, environment values, URL credentials, "
            "and HTTP header values are never included."
        ),
    ])
    return "\n".join(lines)


def sarif_report(result: ScanResult, findings: list[Finding]) -> str:
    all_findings = [*findings, *result.errors]
    rules: dict[str, dict[str, Any]] = {}
    results = []
    for finding in all_findings:
        rules.setdefault(finding.code, {
            "id": finding.code,
            "name": _RULE_NAMES.get(finding.code, finding.code),
            "shortDescription": {"text": finding.code},
        })
        location = finding.paths[0] if finding.paths else "."
        result_item: dict[str, Any] = {
            "ruleId": finding.code,
            "level": "error" if finding.severity == "error" else "warning",
            "message": {"text": finding.message},
            "locations": [{"physicalLocation": {
                "artifactLocation": {"uri": location.replace("\\", "/")},
                "region": {"startLine": 1},
            }}],
        }
        if finding.server:
            result_item["properties"] = {"server": finding.server, "fields": list(finding.fields)}
        results.append(result_item)

    payload = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [{
            "tool": {
                "driver": {
                    "name": "mcp-config-radar",
                    "semanticVersion": __version__,
                    "rules": list(rules.values()),
                },
            },
            "results": results,
            "properties": {"privacy": "Configuration values are never included in reports."},
        }],
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)
