# Product Workflows

Read this file when implementing behavior. Include only workflows supported by the user's specification or inspected reference.

## Navigation

- Derive top-level views from the product specification or reference. Never add `Home`, `Guide`, or other filler tabs by assumption.
- Keep the active view visible and represent navigation in the URL when the project supports routing.
- Brand links, back buttons, browser history, and mobile menu items should resolve to the same routing model.

## Fund discovery

- Search should match code, name, category, and other explicitly searchable fields.
- Filters should expose current state and provide a reset action.
- Sorting should show the active column and direction.
- Preserve filter and sort state while opening and closing a detail view when practical.
- Empty results should explain the active constraints rather than showing a blank table.

## Watchlist and comparison

- Give immediate feedback when an instrument is selected.
- Define and communicate a comparison limit.
- Keep the selected count and identifiers visible in a compact tray.
- A comparison view should align identical metrics across instruments and explain unavailable values.
- Persistence may use local storage for a prototype or an authenticated backend for a real account; label the behavior accurately.

## Details

Use a modal for quick inspection and a routed page for deep analysis. Typical details include identity, category, fee, scale, status, return periods, premium or discount, benchmark, risk metrics, data source, and update time. Do not show metrics that the data source cannot support.

## Portfolio analytics

Display allocation, annualized return, drawdown, volatility, Sharpe or Sortino ratios, benchmark, period, and methodology together. Historical simulations must be labeled as backtests and must not imply guaranteed returns.

## Export

Export controls must either generate a valid file or clearly say that they are prototypes. For image exports, use a proven capture library or server-rendered image service. Include generation time, data freshness, units, and a compact disclaimer in the exported artifact.

## Interaction verification

Exercise each navigation item, filter, sort control, comparison action, modal, close control, export action, and mobile menu. Confirm that repeated actions do not create duplicate UI, stale overlays, or unexpected files on disk.
