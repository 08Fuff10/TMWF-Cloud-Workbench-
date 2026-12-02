# Core event service

`TMWF_EventService` provides typed lifecycle events using `ScriptInvokerBase` aliases.

Current events:

- Framework state changed
- Module state changed
- Config loaded/reloaded

Invokers are created lazily by their getters. Publishing an event does not allocate an invoker when there are no subscribers.

Subscribers own their subscription lifecycle and must remove callbacks when they are destroyed or no longer need the event.

The framework deliberately does not expose a string-based universal event bus. New stable framework events receive explicit typed signatures so API breakage can be tracked through the framework API version.
