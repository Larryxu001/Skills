---
name: wise-etf-ui
description: Build or refactor polished ETF, QDII, fund, and portfolio research interfaces inspired by the information density and interaction model of Wise ETF. Use for investor-facing data products that need market summaries, responsive product navigation, sortable and filterable fund tables, watchlists, comparisons, portfolio analytics, detail modals, or export workflows.
license: MIT
metadata:
  author: jackiexu001
  version: "1.0.0"
---

# ETF Research Product UI

Create a precise, calm financial research product with dense but legible data. The reference is a product and interaction benchmark, not a source of code, content, trademarks, or assets.

Requires an agent that can inspect and edit frontend files. Live market data requires an external API supplied or approved by the user; browser tooling is recommended for interaction and responsive testing.

## Workflow

1. Inspect the current codebase, routing, components, data sources, and user-requested views. Never invent top-level tabs or product sections.
2. Separate the data model from rendering before building repeated cards, tables, charts, or comparison views.
3. Read [references/design-system.md](references/design-system.md) before implementing the application shell and component styles.
4. Read [references/product-workflows.md](references/product-workflows.md) before implementing navigation, filters, comparisons, details, or exports.
5. Read [references/data-contract.md](references/data-contract.md) when defining mock data, connecting an API, or representing freshness and failure states.
6. Implement the smallest complete set of requested views, then verify every visible control and state.
7. Test keyboard access and representative desktop and mobile widths. Check table overflow, sticky elements, modals, menus, and text wrapping.

## Product Principles

- Put decision-useful information before decoration.
- Keep the page shell stable while views change; navigation and dynamic content must not resize the layout unexpectedly.
- Use compact summary metrics, disciplined tables, restrained charts, and progressive disclosure through details or modals.
- Make positive, negative, warning, and unavailable states distinguishable by text or icon as well as color.
- Show data timestamp, source, and whether values are live, delayed, estimated, or demonstrative.
- Use explicit loading, empty, error, and stale states. Never present mock values as live financial data.
- Preserve paths, filters, and query parameters when navigation or sharing requires them.

## Functional Baseline

Implement only the functions supported by the request or source reference. Common capabilities include:

- Responsive top navigation and mobile menu.
- Market and currency summary metrics.
- Category-specific ETF or fund views.
- Search, status filtering, column sorting, and responsive tables.
- Watchlist or comparison tray with a clear selection limit.
- Fund and portfolio detail views with risk and performance metrics.
- Export flow with a real download implementation or an explicitly labeled prototype state.

## Boundaries

- Do not execute trades, collect brokerage credentials, or imply personalized investment advice.
- Do not fabricate API integrations or silently fall back to mock data.
- Do not copy third-party source code, brand marks, written content, or proprietary datasets.
- Do not add generic homepage or guide tabs merely to fill navigation.
- Do not hide essential data behind decorative cards or use animation that interferes with comparison.

## Completion Standard

All requested views must be reachable, controls must produce observable results, financial states must be labeled honestly, and the interface must remain aligned and readable across desktop and mobile. The finished experience should feel like one coherent product rather than a set of unrelated dashboard panels.
