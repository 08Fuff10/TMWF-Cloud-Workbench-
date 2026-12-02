# Persistence

`TMWF_PersistenceService` currently provides the engine-independent persistence model:

- versioned `TMWF_PersistentState`
- per-player records keyed by backend identity when available on authority
- progression/faction/role/loadout snapshot capture
- dirty-domain tracking
- save-schema versioning
- migration primitives

## Engine integration gate

The actual Reforger PersistenceSystem database/serializer registration must be configured and compiled in Workbench. The framework deliberately does not pretend that an in-memory object is a durable database.

When the Workbench gate becomes available:

1. configure the scenario PersistenceSystem/database
2. add a serializer/provider for `TMWF_PersistentState`
3. verify autosave and manual save
4. restart the dedicated server and load state
5. verify identity-based player restore
6. run old-save migration tests
7. corrupt a test save and confirm safe failure/recovery behavior
