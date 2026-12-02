"""Generate docs/API_REFERENCE.md from the live FastAPI OpenAPI spec."""

from __future__ import annotations

import pathlib

from aegis.app import create_app


def main() -> None:
    spec = create_app().openapi()
    lines = ["# API Reference (generated)", "", "> Generated from the live OpenAPI spec. Do not edit by hand.", ""]
    for path in sorted(spec.get("paths", {})):
        methods = spec["paths"][path]
        for method in sorted(methods):
            if method.upper() not in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
                continue
            summary = methods[method].get("summary") or methods[method].get("operationId", "")
            lines.append(f"## `{method.upper()} {path}`")
            lines.append("")
            lines.append(summary)
            lines.append("")
    out = pathlib.Path("docs/API_REFERENCE.md")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    print(f"wrote {out} ({len(spec.get('paths', {}))} paths)")


if __name__ == "__main__":
    main()