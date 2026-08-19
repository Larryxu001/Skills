---
name: aichainmapui
description: Design or refactor editorial research websites, knowledge maps, investment reports, industry-chain explainers, and content libraries using an AIChainMap-inspired visual language. Use when a page needs structured research hierarchy, paper-like surfaces, disciplined typography, dense information cards, or an editorial knowledge-product layout.
license: MIT
metadata:
  author: jackiexu001
  version: "1.0.0"
---

# AIChainMap-Inspired Research UI

Build a refined research product rather than a generic marketing page or SaaS dashboard. Reuse the reference's design grammar, not its content, source code, trademarks, or proprietary assets.

Requires an agent that can inspect and edit frontend files. Browser preview or screenshot tooling is recommended for visual validation.

## Workflow

1. Inspect the existing page structure, design system, assets, navigation, and responsive behavior before editing.
2. Identify the page type from the request: homepage, report, article, directory, or knowledge map. Ask a question only when an unresolved choice would materially change the result.
3. Read [references/design-system.md](references/design-system.md) before defining colors, typography, spacing, borders, or cards.
4. Read [references/page-patterns.md](references/page-patterns.md) for the applicable page type and content state.
5. Establish shared tokens, one alignment container, and the main layout before polishing individual components.
6. Preserve working content, links, application behavior, and deployment conventions unless the user asked to change them.
7. Validate at representative desktop and mobile widths. Check alignment, overflow, text wrapping, empty areas, and the first viewport.

## Required Character

- Treat the page as an editorial research artifact with clear section logic and evidence of information architecture.
- Prefer warm paper surfaces, dark ink, a restrained indigo anchor, and sparse rust accents.
- Use numbered sections, metadata, rules, labels, and compact summaries to make dense material scannable.
- Keep every major edge aligned to a shared container and spacing scale.
- Turn unfinished areas into explicit, useful states such as `Planned`, `In progress`, or `Research queue`; do not leave accidental blank panels.
- Make typography hierarchical and calm. A card title must not compete with the page title.

## Boundaries

- Do not copy third-party text, source code, logos, illustrations, or paid assets.
- Do not add decorative gradients, floating blobs, oversized marketing copy, or random card grids.
- Do not force this visual language onto operational dashboards whose existing design system or audience requires a different treatment.
- Do not invent navigation, categories, or content that the source product or user did not request.

## Completion Standard

The result should feel intentionally authored at the system level. Header, hero, navigation, sections, grids, sidebars, and footer must share consistent geometry; mobile layouts must stack without overlap; placeholders must communicate a real future content plan.
