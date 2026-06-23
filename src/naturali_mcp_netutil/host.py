"""mDNS ``.local`` host resolution.

httpx's async connect hangs on macOS ``.local`` hostnames: ``getaddrinfo`` offers
an IPv6 candidate first and Happy-Eyeballs waits out the full connect timeout
before falling back to IPv4, so every request times out. Resolving the host to
IPv4 via the system resolver (which does handle mDNS) and connecting to the IP
sidesteps the hang. Every Naturali MCP server that reaches a SignalK server over
HTTP needs this.
"""
from __future__ import annotations

import socket
from urllib.parse import urlsplit, urlunsplit


def resolve_local_host(base_url: str) -> str:
    """Resolve a ``.local`` host in ``base_url`` to its IPv4 address.

    Non-``.local`` hosts, empty input, and resolution failures are returned
    unchanged so httpx still gets its normal shot.

    >>> resolve_local_host("http://192.168.1.5:3000")
    'http://192.168.1.5:3000'
    """
    parts = urlsplit(base_url)
    host = parts.hostname
    if not host or not host.endswith(".local"):
        return base_url
    try:
        infos = socket.getaddrinfo(host, parts.port, socket.AF_INET,
                                   socket.SOCK_STREAM)
    except (socket.gaierror, OSError):
        return base_url
    if not infos:
        return base_url
    ip = infos[0][4][0]
    netloc = ip if parts.port is None else f"{ip}:{parts.port}"
    return urlunsplit((parts.scheme, netloc, parts.path, parts.query,
                       parts.fragment))
