# Rebuild decision

Decision: rebuild the framework core rather than continue patching the September prototype.

Reasons:

1. No Workbench-confirmed build existed.
2. No public API consumers need backward compatibility.
3. No persistent saves/configs need migration.
4. The prototype was still small enough to replace cheaply.
5. Reforger 1.9 is now the stable baseline.
6. The new core deliberately minimizes engine touchpoints before the first compile gate.

Retained design decisions:

- `TMWF_` creator tag
- Core -> Modules -> Content Packs -> Scenarios layering
- vanilla-only Core dependencies
- semantic framework/API/network/config/save versioning
- server-authoritative networking as the future network model
- modular services and lifecycle-managed gameplay modules

Discarded as implementation code:

- September bootstrap implementation
- September network bridge/RPC implementation
- September player-session implementation
- September config implementation
- all uncompiled compatibility assumptions
