# 0001 · Versioned CLI boundary and half-open ranges

Accepted · 2026-12-21

The editor and the spherical processor have different runtimes and release
cycles. Keep the Python API within this project. Exchange JSON through a CLI
and publish versioned schemas with examples. Consumers can test against a
released binary without access to this checkout. Startup cost is acceptable
per shot. Avoid a process per frame. Defer MCP and native plugin ABIs.

Use explicit half-open frame and tick ranges everywhere. Adjacent selections
compose without duplicating the cut frame. Isolate a vendor's inclusive frame
end in its adapter. Rational time and composition frames remain separate.
