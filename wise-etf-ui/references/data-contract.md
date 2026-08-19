# Data Contract

Read this file when defining data structures or connecting external data.

## Instrument record

Use explicit nullable fields rather than magic placeholder strings:

```json
{
  "id": "stable-internal-id",
  "code": "EXAMPLE",
  "name": "Example Fund",
  "category": "nasdaq-passive",
  "currency": "CNY",
  "status": "open",
  "scale": 0,
  "return1y": null,
  "premium": null,
  "fee": null,
  "benchmark": null,
  "source": "demonstration",
  "asOf": "2026-01-01T00:00:00Z",
  "dataMode": "mock"
}
```

Use project-appropriate names, but retain the concepts of stable identity, source, timestamp, and data mode.

## Data modes

- `live`: fetched from an approved live source.
- `delayed`: valid market data with a documented delay.
- `estimated`: calculated value with methodology disclosed.
- `mock`: demonstration data that must be visibly labeled.

## UI states

Represent loading, ready, empty, stale, partial, and error states separately. A failed request must not silently replace the last valid result with fabricated numbers. When retaining cached data, show its original timestamp and stale status.

## API boundary

Keep provider-specific parsing outside presentation components. Normalize records once, validate number and date fields, and make units explicit. Store API credentials on the server or in the deployment provider's secret storage, never in frontend JavaScript or a Skill repository.

## Financial language

Distinguish price return from total return, annualized figures from period figures, fund NAV from exchange price, and premium from percentage performance. State the calculation period and benchmark wherever ambiguity could affect a decision.
