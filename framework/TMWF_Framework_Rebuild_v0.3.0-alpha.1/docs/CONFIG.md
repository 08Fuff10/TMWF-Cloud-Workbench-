# Configuration system

`TMWF_FrameworkConfig` is the root config object for the framework.

## Current properties

- `m_bDebugLogging` - enables TMWF debug logs.
- `m_iRpcRateLimitPerSecond` - networking guardrail reserved for the RPC layer.
- `m_iRpcBurstLimit` - short burst ceiling reserved for the RPC layer.

The config is declared with `BaseContainerProps(configRoot: true)` and container version 1.

`TMWF_ConfigService` loads an optional `.conf` resource through `SCR_ConfigHelperT<TMWF_FrameworkConfig>.GetConfigObject`. If the framework component has no config resource assigned, an in-memory object with the same defaults is used.

Every load/reload is validated before it becomes active. Invalid configuration fails framework startup rather than silently continuing with an unsafe network configuration.

## Workbench creation

Create a Config File in Resource Manager and choose `TMWF_FrameworkConfig` as its root class. Assign that `.conf` to the `TMWF_FrameworkComponent` config field.

Do not hand-author a resource GUID or `.meta` file. Let Workbench register the resource.
