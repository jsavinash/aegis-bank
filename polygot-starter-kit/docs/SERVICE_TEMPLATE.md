# Service Template (for the 27 domain microservices)

Reference implementation: `apps/micro-services/payments`.

## Layers
- `domain/` — entities (records), value objects (`Money`), enums, state machine.
- `command/` — input DTOs (validated).
- `web/` — REST controller (thin) + view models.
- `error/` — typed errors + `GlobalExceptionHandler` (error envelope).
- `events/` — `EventBus` port + `InMemoryEventBus` (swap Kafka).
- `<Service>` — application service: idempotency, per-aggregate locks, transitions, publishes events.

## Rules
1. **Idempotency:** every write takes an `idempotencyKey`; repeat returns original.
2. **Concurrency:** per-aggregate `ReentrantLock`.
3. **State machine:** transitions validated in the entity; illegal → 409.
4. **Events:** publish `domain.aggregate.action` on every state change.
5. **Errors:** typed exceptions → error envelope; never leak internals.
6. **Persistence:** repository interface; in-memory default, Postgres in prod.

## Rollout
Copy the `payments` layout, replace the domain, keep the cross-cutting parts.