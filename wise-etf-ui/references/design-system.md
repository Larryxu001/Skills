# Design System

Read this file when defining or correcting the interface appearance.

## Visual character

Aim for an understated consumer-finance product: light neutral background, white data surfaces, dark high-contrast text, one clear blue action color, and sparse semantic colors. Avoid loud gradients, glass effects that reduce contrast, oversized titles, and excessive shadows.

## Core tokens

```css
:root {
  --text: #1d1d1f;
  --text-muted: #3d3d42;
  --text-dim: #6e6e73;
  --background: #f5f5f7;
  --surface: #ffffff;
  --border: #e0e0e5;
  --border-light: #ebebf0;
  --accent: #0071e3;
  --positive: #1a7f45;
  --negative: #c9362b;
  --warning: #b45309;
  --info: #2563eb;
  --shadow-small: 0 2px 16px rgba(0, 0, 0, 0.06);
  --shadow-modal: 0 16px 48px rgba(0, 0, 0, 0.14);
}
```

## Typography

Use one disciplined sans-serif system:

```css
font-family: Inter, "SF Pro Text", "SF Pro Display", -apple-system,
  BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
```

Load Inter only from an approved local or web source; otherwise rely on system fonts. Recommended scale: 12 for metadata, 13 to 14 for tables and controls, 16 for body text, 20 to 24 for section titles, and 28 to 36 for a genuine page title. Keep font weight mostly between 400 and 700.

## Layout

- Use one wide application container, normally 1280 to 1440 pixels.
- Keep the header compact and visually stable across views.
- Use 8, 12, 16, 24, 32, and 48 pixel spacing increments.
- Use 8 to 14 pixel corner radii for data surfaces; compact controls may use smaller radii.
- Use cards only for meaningful modules. Do not place cards inside decorative cards.
- Set stable grid tracks and control heights so loading or changing values do not shift the page.

## Tables and charts

- Keep headers visible and labels concise.
- Right-align numeric values and use tabular numerals where supported.
- Provide horizontal scrolling on narrow screens instead of crushing columns.
- Use consistent positive and negative formatting and include an explicit sign where useful.
- Charts should state time range, units, benchmark, and tooltip values. Decorative charts without readable values are insufficient.

## Responsive behavior

- Replace crowded desktop navigation with a functional menu at an intentional breakpoint.
- Stack summary metrics without changing their information order.
- Keep comparison trays within the viewport and dismissible.
- Modals must fit short screens, scroll internally, and retain an accessible close control.
