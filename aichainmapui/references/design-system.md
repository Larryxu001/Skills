# Design System

Read this file when creating or revising the visual system.

## Color roles

Start from semantic roles and adjust to the existing brand when needed:

```css
:root {
  --paper: #f2ede2;
  --paper-muted: #e9e2d2;
  --surface: #fbf8f1;
  --ink: #211e19;
  --ink-muted: #4a443a;
  --ink-faint: #81786a;
  --indigo: #1d3a57;
  --rust: #b0431c;
  --gold: #a77d26;
  --moss: #4a6141;
  --rule: #cfc5b0;
  --rule-soft: #ded5c2;
}
```

Paper and ink should dominate. Indigo provides authority; rust marks active states, numbering, or emphasis. Do not let accent colors cover large areas without a content reason.

## Typography

Use three roles, not a collection of unrelated font sizes:

```css
--font-display: "Arial Narrow", "DIN Condensed", sans-serif;
--font-heading: "Noto Sans SC", "Source Han Sans SC", "PingFang SC", "Microsoft YaHei", sans-serif;
--font-body: "Noto Serif CJK SC", "Source Han Serif SC", "Songti SC", Georgia, serif;
```

- Display: section numbers, compact labels, metadata.
- Heading: navigation, page titles, section and card titles.
- Body: long-form research; a readable sans serif is acceptable for dense directories.
- Keep letter spacing at zero unless the chosen display font visibly requires otherwise.
- Use a limited scale such as 12, 14, 16, 20, 28, 40, and 56 pixels. Use the largest sizes only for true page titles.

## Geometry

- Main content width: normally 1180 to 1240 pixels.
- Spacing scale: 8, 12, 18, 24, 34, 48, 64, 96 pixels.
- Cards: 0 to 8 pixel radius; avoid soft SaaS-style pills and nested cards.
- Borders: one-pixel editorial rules, with stronger rules only at section boundaries.
- Shadows: rare and subtle. Prefer contrast, rules, and spacing for hierarchy.

## Texture and detail

Subtle grid lines, figure labels, outlined section numbers, and print-like dividers may reinforce the research tone. They must remain quiet and must not reduce text contrast.

## Responsive behavior

- Preserve the alignment logic rather than merely shrinking desktop dimensions.
- Collapse multi-column report shells to one column before text becomes cramped.
- Make tab rows horizontally scrollable when wrapping would destroy hierarchy.
- Keep cards and figures within the viewport; long terms and URLs must wrap.
