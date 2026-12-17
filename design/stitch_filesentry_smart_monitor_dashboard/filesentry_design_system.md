---
name: "FileSentry Winter Light"
description: "Crisp, winter-inspired light design system for FileSentry – Smart File Monitor, built for clarity, calm status scanning, and effortless Streamlit implementation."
---

## Overview

FileSentry – Smart File Monitor ("Upload. Validate. Detect. Notify.") uses a **Minimalist Corporate** aesthetic with a cool "winter" feel. High-key icy blue-white surfaces (`#F4F8FC`), crisp pure white elevated cards (`#FFFFFF`), deep navy ink (`#0F2A43`), and a clear primary accent blue (`#2F80ED`) create a calm, trustworthy workspace for monitoring file ingestion and validation.

The interface is intentionally spacious and restrained: no charts, no login chrome, and no decorative clutter. Semantic status colors—green (`#27AE60`) for Valid, red (`#EB5757`) for Rejected, and amber (`#F2C94C`) for Processing—are reserved strictly for validation states and always paired with icons and clear text labels.

## Colors

The palette preserves the exact FileSentry brand and status hexes while pairing them with high-contrast text and soft tinted container tones derived from the same hues.

- **Icy Background (`icy-bg` / `surface`):** `#F4F8FC` establishes the cool winter canvas behind all cards.
- **Deep Navy (`deep-navy` / `on-surface`):** `#0F2A43` provides crisp, authoritative legibility for headings, metrics, and body copy.
- **Primary Accent Blue (`accent-blue`):** `#2F80ED` highlights active navigation, drag-and-drop focus states, and primary interactive accents, supported by `primary` (`#005CBA`) for high-contrast filled buttons with white text.
- **Semantic Status Colors:** `valid` (`#27AE60`), `rejected` (`#EB5757`), and `processing` (`#F2C94C`) communicate validation outcomes, paired with soft tinted containers and deep accessible foregrounds.

```yaml
colors:
  icy-bg: "#F4F8FC"
  deep-navy: "#0F2A43"
  accent-blue: "#2F80ED"
  accent-blue-soft: "#EAF2FD"
  primary: "#005CBA"
  on-primary: "#FFFFFF"
  primary-container: "#D7E3FF"
  on-primary-container: "#001B3F"
  surface: "#F4F8FC"
  on-surface: "#0F2A43"
  surface-container: "#FFFFFF"
  surface-container-low: "#E9F1FF"
  on-surface-variant: "#48607C"
  outline: "#7A93B1"
  outline-variant: "#D0E4FF"
  valid: "#27AE60"
  valid-container: "#E8F8EF"
  on-valid-container: "#005228"
  rejected: "#EB5757"
  rejected-container: "#FFEDEB"
  on-rejected-container: "#8E101C"
  processing: "#F2C94C"
  processing-container: "#FFEFCD"
  on-processing-container: "#584400"
```

## Typography

**Inter** serves as the unified sans-serif typeface across display metrics, section headings, navigation, and body copy, delivering clean geometric clarity at every scale. **Source Code Pro** is used for filenames, column identifiers, and tabular technical metadata (`tabular-nums`).

```yaml
typography:
  display-md:
    fontFamily: "Inter"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 36px
    letterSpacing: -0.5px
  headline-lg:
    fontFamily: "Inter"
    fontSize: 24px
    fontWeight: 700
    lineHeight: 32px
    letterSpacing: -0.3px
  headline-md:
    fontFamily: "Inter"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 26px
    letterSpacing: -0.2px
  title-md:
    fontFamily: "Inter"
    fontSize: 15px
    fontWeight: 600
    lineHeight: 22px
    letterSpacing: 0px
  body-md:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 22px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Inter"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Inter"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0px
  label-md:
    fontFamily: "Inter"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.2px
  label-sm:
    fontFamily: "Inter"
    fontSize: 11px
    fontWeight: 600
    lineHeight: 14px
    letterSpacing: 0.4px
  mono-sm:
    fontFamily: "Source Code Pro"
    fontSize: 13px
    fontWeight: 500
    lineHeight: 18px
    letterSpacing: 0px
```

## Layout & Spacing

Desktop-first **Fixed-Sidebar + Fluid Main Canvas** layout (`260px` persistent left sidebar + spacious main monitoring workspace with `1200px` max content width). Built on a strict `4px` / `8px` spacing scale so card padding, grid gutters, and vertical section rhythm align cleanly and map directly to Streamlit columns and containers.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 28px
  page-margin: 32px
```

## Elevation & Depth

Cards sit on pure white (`#FFFFFF`) over the icy `#F4F8FC` background, separated by subtle `1px` cool-tinted borders (`outline-variant`) and soft, diffused ambient shadows (`0 4px 20px -2px rgba(15, 42, 67, 0.05)`). No heavy drop shadows, no dark surfaces, and no glassmorphism blur.

## Shapes

Generous, friendly rounded corners reinforce the calm, modern utility feel: `16px` (`lg`) for primary dashboard cards and the drag-and-drop upload zone, `12px` (`md`) for nested info boxes and report checklist rows, `8px` (`DEFAULT`) for buttons and navigation items, and `9999px` (`full`) for status pills and badges.

```yaml
rounded:
  sm: 6px
  DEFAULT: 8px
  md: 12px
  lg: 16px
  xl: 20px
  full: 9999px
```

## Motion & Micro-interaction

Motion is crisp and restrained: `150ms` `ease-out` transitions for button hovers, nav items, and dropzone highlights. Only the active Processing state uses a smooth, continuous rotation on its amber spinner icon; nothing else animates purely for decoration.

```yaml
motion:
  state-change:
    duration: 150ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 220ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
```

## Voice & Content Strategy

- **Tone:** Clear, operational, and reassuring—short diagnostic phrases without technical jargon.
- **Capitalisation:** Sentence case for subtitles, checklist items, and helper notes; Title Case for the product name ("FileSentry"), navigation items ("Upload", "Reports", "History"), and status badges ("Valid", "Rejected", "Processing").
- **Action Labels:** Direct verb-noun or clear utility labels ("Browse", "Refresh").
- **Formatting:** Filenames and required column names appear in `Source Code Pro` (`mono-sm`); file sizes and timestamps use `tabular-nums` (`142 KB`, `2 mins ago`).

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Table** → `@components/table.html` — `table-standard`, `table-interactive`, `table-selectable`
- **Typography** → `@components/typography.html` — `typography-display`, `typography-body`, `typography-label`
