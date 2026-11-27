---
name: Coastal Pulse
colors:
  surface: '#13121c'
  surface-dim: '#13121c'
  surface-bright: '#393843'
  surface-container-lowest: '#0e0d17'
  surface-container-low: '#1c1a25'
  surface-container: '#201e29'
  surface-container-high: '#2a2934'
  surface-container-highest: '#35333f'
  on-surface: '#e5e0f0'
  on-surface-variant: '#c9c4d2'
  inverse-surface: '#e5e0f0'
  inverse-on-surface: '#312f3a'
  outline: '#938f9c'
  outline-variant: '#484550'
  surface-tint: '#c9bfff'
  primary: '#c9bfff'
  on-primary: '#30236f'
  primary-container: '#ab9ff2'
  on-primary-container: '#3e327e'
  inverse-primary: '#5f54a0'
  secondary: '#44e2cd'
  on-secondary: '#003731'
  secondary-container: '#03c6b2'
  on-secondary-container: '#004d44'
  tertiary: '#7bd0ff'
  on-tertiary: '#00354a'
  tertiary-container: '#2ab5f0'
  on-tertiary-container: '#00435d'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#e5deff'
  primary-fixed-dim: '#c9bfff'
  on-primary-fixed: '#1a075a'
  on-primary-fixed-variant: '#473b87'
  secondary-fixed: '#62fae3'
  secondary-fixed-dim: '#3cddc7'
  on-secondary-fixed: '#00201c'
  on-secondary-fixed-variant: '#005047'
  tertiary-fixed: '#c4e7ff'
  tertiary-fixed-dim: '#7bd0ff'
  on-tertiary-fixed: '#001e2c'
  on-tertiary-fixed-variant: '#004c69'
  background: '#13121c'
  on-background: '#e5e0f0'
  surface-variant: '#35333f'
  electric-violet: '#7C3AED'
  emerald-fast-track: '#10B981'
  amber-discrepancy: '#F59E0B'
  coral-hold: '#F43F5E'
  sky-verified: '#38BDF8'
  indigo-rule: '#6366F1'
  daylight-canvas: '#F4F3FF'
  daylight-violet: '#6D28D9'
typography:
  display-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 44px
    fontWeight: '700'
    lineHeight: 52px
    letterSpacing: -0.025em
  display-lg-mobile:
    fontFamily: Plus Jakarta Sans
    fontSize: 32px
    fontWeight: '700'
    lineHeight: 40px
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 36px
    fontWeight: '700'
    lineHeight: 44px
    letterSpacing: -0.02em
  headline-lg-mobile:
    fontFamily: Plus Jakarta Sans
    fontSize: 26px
    fontWeight: '700'
    lineHeight: 34px
    letterSpacing: -0.015em
  headline-md:
    fontFamily: Plus Jakarta Sans
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
    letterSpacing: -0.015em
  headline-sm:
    fontFamily: Plus Jakarta Sans
    fontSize: 20px
    fontWeight: '600'
    lineHeight: 28px
    letterSpacing: -0.01em
  title-md:
    fontFamily: Plus Jakarta Sans
    fontSize: 16px
    fontWeight: '600'
    lineHeight: 24px
    letterSpacing: -0.005em
  body-lg:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  body-md:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  body-sm:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '400'
    lineHeight: 18px
  label-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 14px
    fontWeight: '600'
    lineHeight: 20px
    letterSpacing: 0.01em
  label-md:
    fontFamily: Plus Jakarta Sans
    fontSize: 12px
    fontWeight: '600'
    lineHeight: 16px
    letterSpacing: 0.02em
  label-sm:
    fontFamily: Plus Jakarta Sans
    fontSize: 11px
    fontWeight: '600'
    lineHeight: 14px
    letterSpacing: 0.03em
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  gutter: 1rem
  margin: 1.5rem
  space-xs: 0.25rem
  space-sm: 0.5rem
  space-md: 1rem
  space-lg: 1.5rem
  space-xl: 2rem
---

## Brand & Style

This design system powers a modern fintech and multi-agent AI workbench built for trade finance operators, compliance checkers, and financial analysts. It evokes a sense of high-craft precision, energetic clarity, and effortless speed—turning complex document verification and multi-agent orchestration into a calm, tactile, and visually rewarding experience.

The visual language blends **Glassmorphism** with **Tactile Modern Bento** design:
- **Atmospheric Depth:** Rich obsidian-violet canvases in dark mode and soft pastel-washed surfaces in light mode, layered with ambient aurora mesh glows.
- **Frosted Bento Surfaces:** Elevated, rounded-24px cards with subtle inner glass borders, top-edge specular highlights, and soft diffused shadows.
- **Vibrant, Purposeful Color:** Generous use of multi-color gradients and pastel/glowing icon badges to distinguish AI agents, verification states, and live telemetry without ever feeling flat, wireframe, brutalist, or monochrome.

## Colors

The design system supports two complete, high-craft themes: **Dark Mode ("Phantom Aurora")** as the default flagship experience, and **Light Mode ("Luminous Fintech Daylight")** for bright, energetic daytime workflows.

### Dark Mode (Default)
- **Base Canvas:** `#0B0A14` layered with ambient radial aurora glows in Electric Violet (`rgba(124, 58, 237, 0.22)`), Cyan-Teal (`rgba(45, 212, 191, 0.12)`), and Periwinkle (`rgba(171, 159, 242, 0.18)`) behind hero and header regions.
- **Text Hierarchy:** Crisp `#FFFFFF` for primary headings and metrics, `#C4B5FD` for secondary labels, and `#94A3B8` for muted metadata.
- **Primary Actions:** Vibrant gradient (`#9B8AFB` to `#7C3AED`) or `#AB9FF2` with a soft purple outer glow (`0 4px 20px rgba(139, 92, 246, 0.45)`).

### Light Mode
- **Base Canvas:** `#F4F3FF` with soft pastel aurora mesh washes (`#E9D5FF` lavender, `#CCFBF1` mint, and `#E0F2FE` sky) in the top corners.
- **Primary Actions & Active Nav:** Royal Violet gradient (`#6D28D9` to `#8B5CF6`) with `#FFFFFF` text.
- **Icon Containers:** Soft pastel fills (`#EDE9FE` violet, `#CCFBF1` teal, `#FEF3C7` amber, `#FFE4E6` rose, `#E0F2FE` sky blue) to maintain warmth and energy.

### Semantic & Multi-Color Accent Mapping
- **AI Copilot & Orchestrator:** `#AB9FF2` / `#8B5CF6` (Phantom Lavender & Electric Violet)
- **Fast-Track Ready (0 Flags):** `#10B981` to `#2DD4BF` (Emerald-Cyan Gradient) — *Never label as "Comply" or "Approved".*
- **Cited Discrepancy Flagged for Checker:** `#F59E0B` to `#FBBF24` (Luminous Amber-Orange)
- **Sanctions Pre-Screen Hold / Locked:** `#F43F5E` to `#FB7185` (Vibrant Coral-Rose)
- **Deterministic UCP 600 Rule Verified:** `#38BDF8` to `#6366F1` (Sky Indigo-Blue)

## Typography

The typographic hierarchy pairs **Plus Jakarta Sans** for geometric, welcoming headlines and UI labels with **Inter** for crisp, legible body copy and dense financial data.

- **Tabular Numerals:** All financial figures, percentages, timestamps, and live telemetry counters must use `font-variant-numeric: tabular-nums` in clean sans-serif. Avoid raw terminal monospace blocks.
- **Responsive Scaling:** Display and large headline roles (`display-lg`, `headline-lg`) step down to dedicated mobile tokens (`display-lg-mobile`, `headline-lg-mobile`) below `768px` to preserve breathing room on compact viewports.

## Layout & Spacing

The layout uses a **fluid 12-column bento grid** housed within a persistent desktop application shell (`1440×900px` reference viewport):
- **Persistent Left Sidebar:** `240px` fixed width, full height, frosted glass panel housing the brand mark, 5 rounded navigation items, and a bottom-pinned system status card.
- **Top Floating Glass Header:** `64px` height, spanning the main content area with live status, audio briefing player, theme switcher, and user profile chip.
- **Main Bento Canvas:** Fluid 12-column grid with `16px` (`1rem`) gutters and `24px` (`1.5rem`) outer margins. Bento cards span 3, 4, 6, 8, or 12 columns depending on data density.

### Responsive Breakpoints
- **Desktop (`>= 1280px`):** Full 240px sidebar + 12-column fluid bento grid.
- **Tablet (`768px – 1279px`):** Collapsible or icon-rail sidebar (`72px`) + 8-column bento grid with `16px` margins.
- **Mobile (`< 768px`):** Bottom navigation drawer or slide-over menu + single-column stacked bento cards with `12px` gutters and `16px` margins.

## Elevation & Depth

Visual hierarchy is achieved through **Glassmorphism**, **Specular Top-Edge Highlights**, and **Soft Ambient Shadows** rather than heavy opaque borders.

- **Dark Mode Bento Surfaces:** Linear gradient fill from `#19162B` to `#131120`, framed by a `1px` inner glass border (`rgba(255, 255, 255, 0.10)`) and a brighter top-edge specular highlight (`rgba(171, 159, 242, 0.28)`). Grounded by a deep, diffused shadow (`0 12px 32px rgba(0, 0, 0, 0.45)`).
- **Light Mode Bento Surfaces:** Pure `#FFFFFF` surface with a crisp glossy border (`#E2DCFF`) and a soft violet-tinted elevation shadow (`0 10px 30px rgba(91, 67, 214, 0.07)`).
- **Interactive Glows:** Primary CTAs and active navigation pills emit a soft colored outer glow (`0 4px 20px rgba(139, 92, 246, 0.45)`) to signal interactivity and focus.

## Shapes

The shape language is **Rounded** (`0.5rem` base), balancing modern friendliness with structured bento precision:
- **Bento Cards & Panels:** `24px` (`1.5rem` / `rounded-xl`) corners for all primary dashboard cards and modal containers.
- **Navigation Items & Inputs:** `12px`–`16px` (`0.75rem`–`1rem` / `rounded-lg`) for sidebar links, form fields, and icon badges.
- **Pill Elements:** Full-pill (`9999px`) radius reserved for primary CTA buttons, status chips, the Audio Briefing Waveform Player, and the Dark/Light theme switcher.

## Components

- **Buttons:** Primary CTAs use full-pill shapes with a vibrant violet gradient (`#9B8AFB` to `#7C3AED` in dark mode; `#6D28D9` to `#8B5CF6` in light mode), `#FFFFFF` label text, and a soft purple outer glow. Secondary buttons use frosted glass fills with `1px` inner borders.
- **Chips & Status Badges:** Full-pill badges with semantic gradient or pastel fills and matching icon accents:
  - *Fast-Track Ready (0 Flags):* Emerald-Cyan (`#10B981` to `#2DD4BF`).
  - *Cited Discrepancy:* Luminous Amber (`#F59E0B` to `#FBBF24`).
  - *Sanctions Pre-Screen Hold:* Coral-Rose (`#F43F5E` to `#FB7185`).
  - *UCP 600 Rule Verified:* Sky Indigo (`#38BDF8` to `#6366F1`).
- **Sidebar Navigation Items:** Rounded vertical items (`12px` radius). The active item features a vibrant gradient pill background paired with a glowing left accent bar.
- **Cards (Bento):** `24px` rounded containers with `20px`–`24px` internal padding, top-edge specular highlight, and optional micro-charts or sparklines.
- **Input Fields:** `12px` rounded frosted surfaces with `1px` subtle borders, transitioning to `#AB9FF2` (dark) or `#6D28D9` (light) focus rings.
- **Checkboxes & Radio Buttons:** `6px` rounded checkboxes and circular radios with violet gradient fills when selected.
- **Workbench-Specific Components:**
  - *Audio Briefing Waveform Player:* Floating glass pill in the top header with animated multi-color waveform bars and play/pause controls.
  - *Theme Switcher Pill:* Compact toggle in the top header smoothly transitioning between Phantom Aurora (dark) and Luminous Fintech Daylight (light).
  - *System Status Card:* Compact bento card pinned to the bottom of the left sidebar displaying live agent health and latency.