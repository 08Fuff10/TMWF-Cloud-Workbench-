# Localization

All UI-facing framework text should be referenced by a stable `TMWF_` localization key. The seed catalog is stored in `Localization/TMWF_localization_seed.csv`.

A valid Reforger `.st` StringTable and per-language runtime tables must be created/built in Workbench's String Editor/LocalizationEditor and registered in the game-project String Tables configuration. Runtime tables must be rebuilt whenever strings change.

The initial language source is English. German can be added as the first translation target without changing script APIs.
