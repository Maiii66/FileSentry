---
name: "FileSentry Precision Light"
description: "Calm, high-density light design system for FileSentry inspired by Linear, Stripe, and Vercel—built with hairline borders, neutral cool greys, strict typographic hierarchy, and single-level containment."
---

## Overview

FileSentry – Smart File Monitor ("Upload. Validate. Detect. Notify.") uses a **Calm Precision** aesthetic inspired by developer infrastructure consoles. Neutral cool grey surfaces (`#F7F9FC`), crisp white panels (`#FFFFFF`), `1px` hairline dividers (`#E3EAF3`), and deep navy ink (`#0F2A43`) keep the interface quiet and scannable.

One accent blue (`#2F80ED`) is reserved strictly for the primary upload action, focus rings, and active navigation indicator. Semantic status colors (`#27AE60` Valid, `#EB5757` Rejected, `#F2C94C` Processing) appear only on status elements. At most one level of containment is used—no cards inside cards, no heavy shadows, no colored icon tiles, and no decorative illustrations.

## Colors

- **Page Background (`surface`):** `#F7F9FC` provides a calm, neutral cool grey canvas.
- **Card Surface (`surface-container`):** `#FFFFFF` with `1px` hairline borders (`outline-variant`: `#E3EAF3`).
- **Ink (`on-surface` & `on-surface-variant`):** `#0F2A43` for primary numbers and headings; `#5B6B7C` for muted labels and secondary metadata.
- **Accent & Primary Action:** `accent-blue` (`#2F80ED`) for focus states and active nav indicators; `primary` (`#1C75E1`) for WCAG AA white-text primary buttons.
- **Status Colors:** `valid` (`#27AE60`), `rejected` (`#EB5757`), and `processing` (`#F2C94C`), paired with soft tinted containers only where a filled status badge or inline banner is required.

```yaml
colors:
  icy-bg: "#F7F9FC"
  deep-navy: "#0F2A43"
  accent-blue: "#2F80ED"
  accent-blue-soft: "#EFF6FF"
  primary: "#1565D8"
  on-primary: "#FFFFFF"
  primary-container: "#DBEAFE"
  on-primary-container: "#0F2A43"
  surface: "#F7F9FC"
  on-surface: "#0F2A43"
  surface-container: "#FFFFFF"
  surface-container-low: "#F1F5F9"
  on-surface-variant: "#5B6B7C"
  outline: "#CBD5E1"
  outline-variant: "#E3EAF3"
  valid: "#27AE60"
  valid-container: "#ECFDF5"
  on-valid-container: "#14532D"
  rejected: "#EB5757"
  rejected-container: "#FEF2F2"
  on-rejected-container: "#7F1D1D"
  processing: "#F2C94C"
  processing-container: "#FEFCE8"
  on-processing-container: "#713F12"
```

## Typography

**Inter** is used across all UI text with a strict scale (`12`, `13`, `14`, `16`, `20`, `24`, `32` px) and `tabular-nums` on all metrics, row counts, file sizes, and timestamps. **Source Code Pro** is used for filenames, column names, and row numbers.

```yaml
typography:
  display-lg:
    fontFamily: "Inter"
    fontSize: 32px
    fontWeight: 600
    lineHeight: 40px
    letterSpacing: -0.6px
  display-lg-mobile:
    fontFamily: "Inter"
    fontSize: 24px
    fontWeight: 600
    lineHeight: 32px
    letterSpacing: -0.4px
  headline-lg:
    fontFamily: "Inter"
    fontSize: 24px
    fontWeight: 600
    lineHeight: 32px
    letterSpacing: -0.4px
  headline-md:
    fontFamily: "Inter"
    fontSize: 20px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: -0.2px
  title-lg:
    fontFamily: "Inter"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: -0.1px
  title-md:
    fontFamily: "Inter"
    fontSize: 16px
    fontWeight: 500
    lineHeight: 24px
    letterSpacing: 0px
  body-md:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Inter"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 18px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 500
    lineHeight: 20px
    letterSpacing: 0px
  label-md:
    fontFamily: "Inter"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0.48px
  label-sm:
    fontFamily: "Inter"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0px
  mono-sm:
    fontFamily: "Source Code Pro"
    fontSize: 13px
    fontWeight: 500
    lineHeight: 18px
    letterSpacing: 0px
```

## Layout & Spacing

Desktop-first **12-column grid** (`max-width: 1120px`, `24px` gutters, `8px` spacing scale) paired with a `232px` white sidebar with a `1px` hairline right border.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 24px
  page-margin: 32px
```

## Elevation & Depth

Flat, hairline-first depth: white surfaces sit on `#F7F9FC` with `1px` `#E3EAF3` borders and no heavy shadows. Internal divisions use `1px` horizontal or vertical hairlines rather than nested cards.

## Shapes

Sharp, disciplined geometry: `8px` radius for cards and panels, `6px` for buttons and inputs, `4px` for small code/status indicators, and `9999px` for status dots and the single header status badge.

```yaml
rounded:
  sm: 4px
  DEFAULT: 6px
  md: 6px
  lg: 8px
  xl: 8px
  full: 9999px
```

## Motion & Micro-interaction

Fast, quiet transitions (`120ms` `ease-out`) on hover, focus, and dropdown menus. Only the Processing spinner rotates continuously.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 180ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
```

## Voice & Content Strategy

- **Tone:** Direct, technical, and calm—no filler copy.
- **Capitalisation:** Sentence case for subtitles, check results, and issue descriptions; uppercase `12px` (`+0.04em` tracking) for KPI labels.
- **Formatting:** Filenames, column names, and row numbers use `Source Code Pro`; metrics, file sizes, and timestamps use `tabular-nums`.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Table** → `@components/table.html` — `table-standard`, `table-interactive`, `table-selectable`
- **Typography** → `@components/typography.html` — `typography-display`, `typography-body`, `typography-label`
