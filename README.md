# naturali-mcp-netutil

Tiny shared network helpers for the [Naturali](https://github.com/sailingnaturali) MCP fleet.

## `resolve_local_host(base_url)`

Resolves a `.local` (mDNS) host to its IPv4 address at the URL boundary, then
returns the rewritten URL. Non-`.local` hosts, empty input, and resolution
failures pass through unchanged.

**Why:** httpx's async connect hangs on macOS `.local` hostnames — `getaddrinfo`
offers an IPv6 candidate first and Happy-Eyeballs waits out the full connect
timeout before the IPv4 fallback, so every SignalK read times out. Resolving to
IPv4 up front (the system resolver does handle mDNS) sidesteps it. Every MCP
server that reaches a SignalK server over `naturalaspi.local` needs this; this
package is its single home. Decision: planning ADR 0004.

```python
from naturali_mcp_netutil import resolve_local_host

base_url = resolve_local_host(os.environ.get("SIGNALK_URL", "http://naturalaspi.local:3000"))
```

## Consumed via uv git source

```toml
dependencies = ["naturali-mcp-netutil>=0.1.0"]

[tool.uv.sources]
naturali-mcp-netutil = { git = "https://github.com/sailingnaturali/naturali-mcp-netutil", tag = "v0.1.0" }
```

MIT.
