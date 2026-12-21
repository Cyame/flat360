# Distribution design

Build local sdist and wheel with `uv build`. A future release manifest must
record product version, source revision, contract versions, channel, platform,
architecture, artifact and checksum. Keep license files in every archive.
The planned Python entry is uv tool install flat360 once published.

The channel owns application updates and removal. A future offline upgrade
dry run must show the running path, evidence, intended command and blockers.
Cross-check uv tool list --show-paths against the actual environment and entry.
For source, temporary, conflicting or unknown ownership, stop with manual
guidance. Never switch channels, bypass pins, elevate automatically or use a
shell string. Verify effective path and version after completion.

Future setup manages explicitly selected external resources, migrations and
versions outside the installation. Detect existing installations without
taking ownership. Doctor remains read-only. Base installation must work
without downloading a large backend. No upgrade or setup commands ship yet.
