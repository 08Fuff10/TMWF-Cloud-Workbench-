# Player sessions

`TMWF_PlayerSessionService` is the runtime source of truth for connected players.

It tracks:

- current Reforger player ID
- backend identity ID when available
- display name
- platform kind
- replication identity
- connected/registered state
- currently controlled entity

The service listens only to TMWF typed player lifecycle events. It does not directly patch the game mode.

## Reconnect handling

When the same backend identity appears with a new runtime player ID, the existing session object is rebound instead of creating a second logical player record. This is runtime continuity only. Durable progression belongs to the later Persistence system.

## Security boundary

Backend identity data is read only on the authority (or non-networked local play) from `BackendApi`; clients may hold partial session metadata. Replication identity comes from the player controller. Gameplay RPCs must not accept a client-supplied identity as proof of who sent them.
