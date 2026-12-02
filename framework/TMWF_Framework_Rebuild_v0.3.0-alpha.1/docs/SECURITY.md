# Security model

- The server/authority owns mutable gameplay state.
- RPC identity is derived from replication ownership.
- RPC requests are rate limited per replication identity.
- XP, rank, economy, permissions and anti-grief state are not trusted from clients.
- Admin roles are keyed by backend identity, never player display name.
- Content IDs and user-provided strings must be validated before use by an engine adapter.
- Security-sensitive actions should be logged and exposed through an audit adapter.
- Third-party content packs never receive implicit admin authority.

`TMWF_SecurityService` is a common guard layer. Engine-facing adapters must still validate their own resource references, entity ownership and scenario-specific constraints.
