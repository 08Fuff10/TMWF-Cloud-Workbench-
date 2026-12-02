# Networking/RPC layer

The networking layer is role-oriented and server-authoritative.

## Components

### `TMWF_NetworkService`

Server/runtime service responsible for:

- framework network protocol version checks
- per-replication-identity token-bucket rate limiting
- refreshing rate limits when framework config is reloaded
- clearing transient limiter state on shutdown

The service never trusts a player ID or identity supplied as an RPC argument.

### `TMWF_PlayerNetworkComponent`

Player-owned RPC bridge intended for a replicated player-controller hierarchy.

It requires an `RplComponent` in the same replicated hierarchy. Because the component itself contains RPC methods, the enclosing `RplComponent` can collect it into the replication node when the prefab is built.

Current transport flow:

1. Owner calls `RequestHandshake()`.
2. Owner sends `RpcAsk_Handshake` to the authority using `RplRcver.Server`.
3. Authority derives the sender from the replicated hierarchy owner with `Replication.FindOwner`.
4. The network service applies rate limiting and protocol compatibility checks.
5. Authority returns `RpcDo_HandshakeResult` using `RplRcver.Owner`.
6. Owner publishes the typed `NetworkHandshakeResult` framework event.

## Security rules

- Client-supplied identity values are prohibited for authorization decisions.
- Client-to-authority calls are accepted only from an owner-capable replicated hierarchy.
- Every public request type added later must pass server-side validation before changing authoritative state.
- Reliable RPC is reserved for low-frequency state-changing/control messages.
- High-frequency cosmetic data should use an explicitly reviewed unreliable channel or replicated properties.

## Workbench integration gate

The bridge must be placed on a player-owned replicated hierarchy, such as the player controller setup used by the target scenario. Do not attach this bridge to a globally server-owned entity and expect arbitrary clients to call authority RPCs; non-owner proxies do not have that permission.

No gameplay RPCs are included yet. This layer only proves transport, ownership-derived identity, protocol negotiation and throttling.
