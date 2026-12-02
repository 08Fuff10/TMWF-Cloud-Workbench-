# GameMode bridge

`TMWF_GameModeBridgeService` adapts Reforger game-mode lifecycle callbacks into TMWF events.

Current bridge inputs:

- player connected
- player registered
- player disconnected
- player spawned

The bridge subscribes to the public invokers exposed by `SCR_BaseGameMode`; no `modded class` is required. Existing players are seeded when the bridge initializes so a framework component created after players already exist can reconstruct runtime sessions.

## Current constraint

The alpha bridge requires the active game mode to derive from `SCR_BaseGameMode`. A future compatibility layer can add adapters for other game-mode implementations without changing player-session consumers.
