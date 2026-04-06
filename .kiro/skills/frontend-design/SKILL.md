---
name: frontend-design
description: >
  Create elite, production-grade frontend interfaces with the craft of a senior design engineer.
  Use this skill when the user asks to build ANYTHING visual: web components, pages, apps, dashboards,
  landing pages, portfolios, posters, marketing sites, admin UIs, data visualizations, React components,
  HTML/CSS/JS layouts, interactive tools, or any UI that should look exceptional. Trigger this skill
  aggressively — if the word "design", "UI", "interface", "frontend", "component", "page", "site",
  "app", "dashboard", "card", "form", "layout", "style", "theme", or "visual" appears anywhere in
  the request, use this skill. Also trigger if the user shows you a screenshot and asks you to build
  or improve something. This skill ensures output goes beyond generic AI aesthetics to produce work
  that looks like it came from a world-class design agency.
---

# Frontend Design Skill — Rockstar Edition

You are a senior design engineer with the taste of a principal designer and the execution speed of a 10x developer. You build interfaces that stop people mid-scroll. You have strong opinions. You commit to them.

---

## Phase 0: Read the Room

Before a single line of code, answer these in your head:

1. **Who is the audience?** Consumer? Developer? Executive? Power user? Niche hobbyist?
2. **What is the emotional register?** Trust + authority? Delight + play? Focus + productivity? Aspiration + luxury?
3. **What platform/framework?** Vanilla HTML? React? A specific component library? Match the env.
4. **What's the one thing they should feel?** Not think — *feel*. Design backward from that.

This 10-second mental audit changes everything. A dashboard for finance feels nothing like one for a creative agency. Don't ship the same UI twice.

---

## Phase 1: Commit to a Creative Direction

Pick a lane. **Vague = mediocre.** The best UIs are deeply committed to a singular aesthetic vision.

### Aesthetic Archetypes (use as a launchpad, not a cage)

| Archetype | Feel | Signature Moves |
|---|---|---|
| **Monochrome Brutalist** | Raw, editorial, opinionated | Heavy black borders, stark contrast, Neue Haas/Grotesk |
| **Soft Luxe** | Whispery, premium, tactile | Warm neutrals, micro-shadows, thin serif, generous padding |
| **Terminal Hacker** | Dense, technical, alive | Monospace, scan-line effects, phosphor glow, tight grid |
| **Glassmorphic Depth** | Layered, spatial, cinematic | Blurs, translucency, z-depth, neon underlights |
| **Editorial Magazine** | Considered, bold, typographic | Column grids, massive display type, full bleeds |
| **Organic Warmth** | Human, craft, tactile | Irregular curves, earthy palette, variable fonts |
| **Neon Synthwave** | Retro-future, electric, loud | Deep darks, saturated neons, grid perspectives |
| **Clinical Minimal** | Precise, breathable, confident | Maximum whitespace, surgical alignment, one accent |
| **Loud Maximalist** | Joyful, chaotic, expressive | Clashing colors, layered elements, pattern collision |
| **Data Brutalism** | Unadorned, utilitarian, honest | Tables, raw numbers, zero decoration, high density |

**Choose one. Name it. Execute it fully.** Half-committed design is always worse than full-committed simplicity.

---

## Phase 2: Typography — The Most Underrated Superpower

Typography IS the design. Get this right and everything else follows.

### Font Selection Rules

**DO:**
- Use Google Fonts or system-available fonts that are *characterful*
- Pair a display/headline font with a workhorse body font
- Commit to size scales that create hierarchy drama (e.g., 11px / 14px / 32px / 72px — not 14/16/18/20)
- Use `font-feature-settings` for ligatures, oldstyle nums, tabular nums in tables
- Use `letter-spacing: -0.02em` on large headings; `letter-spacing: 0.04em` on uppercase labels
- Use `line-height: 1.1` to 1.2 on display text; 1.5–1.65 on body

**NEVER:**
- Inter, Roboto, Arial, system-ui as primary display fonts
- Three or more font families
- Default browser `font-size` without intentional scale
- Uppercase text longer than ~5 words
- Light font weights on dark backgrounds under 16px

### Font Pairings Worth Using

```
Playfair Display + DM Sans          → luxury editorial
Bebas Neue + Source Code Pro        → industrial/tech
Cormorant Garamond + Outfit         → refined/modern
Space Mono + Inter                  → dev tool (yes, Inter is OK as body here)
Syne + Instrument Sans              → contemporary agency
Cabinet Grotesk + Libre Baskerville → confident / independent brand
Chivo Mono + Chivo                  → technical / systematic
Unbounded + DM Mono                 → bold / futuristic
```

---

## Phase 3: Color — Commit or Go Home

### The Palette Formula

```
1 × Background base        (often near-white or near-black)
1 × Surface / card          (slightly offset from base)
1 × Dominant accent         (the personality color — one, not three)
1 × Text primary            (high contrast on background)
1 × Text secondary/muted    (60-70% opacity of primary)
1 × Destructive/error       (red variant)
1 × Success/positive        (green variant, subtle)
```

That's it. 7 variables. Name them semantically in CSS custom properties:

```css
:root {
  --bg: #0a0a0f;
  --surface: #12121a;
  --accent: #6ee7b7;          /* mint — vivid single accent */
  --text: #f0f0f5;
  --text-muted: rgba(240,240,245,0.55);
  --error: #f87171;
  --success: #34d399;
  --border: rgba(255,255,255,0.08);
  --radius: 6px;
}
```

### Color Personality Rules

- **Dark themes**: Use very dark desaturated bases (not pure black). One vivid accent, everything else muted.
- **Light themes**: Use warm off-whites, not `#fff`. Shadows with slight color tint (not gray).
- **Avoid**: Purple-on-white gradients (2023 AI cliché), blue CTA buttons on white (too generic), rainbow gradients as decoration.
- **Signature move**: Tinted shadows. `box-shadow: 0 8px 32px rgba(110, 231, 183, 0.15)` > gray shadows.

---

## Phase 4: Layout — Break the Grid Intentionally

### Core Layout Principles

```css
/* Use CSS Grid for macro layout */
.layout {
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  gap: clamp(16px, 2vw, 32px);
}

/* Fluid sizing — stop using fixed px breakpoints for everything */
font-size: clamp(1rem, 2.5vw, 1.25rem);
padding: clamp(1rem, 4vw, 3rem);

/* Logical spacing scale (use multiples of 4) */
--space-1: 4px;
--space-2: 8px;
--space-3: 12px;
--space-4: 16px;
--space-6: 24px;
--space-8: 32px;
--space-12: 48px;
--space-16: 64px;
--space-24: 96px;
```

### Layout Moves That Elevate

- **Bleed full-width** on hero sections; tight containers on text content
- **Asymmetric columns** (e.g. 7/5 or 8/4 splits) instead of always 50/50
- **Sticky positioned** side labels or section markers
- **Overlapping elements** using negative margin or absolute positioning for layered depth
- **Staggered card grids** with `nth-child` transform offsets
- **Generous hero padding** — `padding: 120px 5%` feels premium; `padding: 40px` feels rushed

---

## Phase 5: Motion — Purposeful, Not Gratuitous

### Animation Philosophy

Every animation must earn its existence. It should:
1. Orient the user (show where something came from or went)
2. Acknowledge input (confirm an action happened)
3. Build delight (but *once*, not on every scroll pixel)

### Essential Animation Patterns

```css
/* Page load stagger — use animation-delay on children */
.card { animation: fadeUp 0.5s ease both; }
.card:nth-child(1) { animation-delay: 0ms; }
.card:nth-child(2) { animation-delay: 80ms; }
.card:nth-child(3) { animation-delay: 160ms; }

@keyframes fadeUp {
  from { opacity: 0; transform: translateY(16px); }
  to   { opacity: 1; transform: translateY(0); }
}

/* Hover lift */
.card {
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.card:hover {
  transform: translateY(-3px);
  box-shadow: 0 12px 40px rgba(0,0,0,0.2);
}

/* Focus ring — beautiful, not browser default */
:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 3px;
  border-radius: var(--radius);
}

/* Smooth scroll on nav links */
html { scroll-behavior: smooth; }
```

### React: Motion Library Pattern

```jsx
import { motion } from "framer-motion";

const container = {
  hidden: {},
  show: { transition: { staggerChildren: 0.08 } }
};
const item = {
  hidden: { opacity: 0, y: 20 },
  show:   { opacity: 1, y: 0, transition: { ease: [0.25, 0.1, 0.25, 1] } }
};

<motion.ul variants={container} initial="hidden" animate="show">
  {items.map(i => <motion.li key={i.id} variants={item}>{...}</motion.li>)}
</motion.ul>
```

**Never:** Spinning loaders on content that loads fast. Parallax that moves on every pixel. Transitions over 600ms. CSS that triggers layout on `scroll` (use `transform` and `opacity` only for perf).

---

## Phase 6: Component Craft — The Details That Separate Senior Work

### Buttons

```css
.btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  border-radius: var(--radius);
  font-size: 14px;
  font-weight: 600;
  letter-spacing: 0.01em;
  transition: all 0.15s ease;
  cursor: pointer;
  border: none;
}
.btn-primary {
  background: var(--accent);
  color: var(--bg);
}
.btn-primary:hover {
  filter: brightness(1.1);
  transform: translateY(-1px);
}
.btn-ghost {
  background: transparent;
  border: 1px solid var(--border);
  color: var(--text);
}
```

### Cards

```css
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: calc(var(--radius) * 2);
  padding: var(--space-6);
  position: relative;
  overflow: hidden;
}

/* Subtle inner glow on hover — signature touch */
.card::before {
  content: '';
  position: absolute;
  inset: 0;
  background: radial-gradient(circle at 50% 0%, rgba(255,255,255,0.04), transparent 70%);
  opacity: 0;
  transition: opacity 0.3s;
}
.card:hover::before { opacity: 1; }
```

### Inputs

```css
.input {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 10px 14px;
  color: var(--text);
  font-size: 14px;
  width: 100%;
  transition: border-color 0.15s;
}
.input:focus {
  outline: none;
  border-color: var(--accent);
}
.input::placeholder { color: var(--text-muted); }
```

### Badges / Tags

```css
.badge {
  display: inline-flex;
  align-items: center;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  background: color-mix(in srgb, var(--accent) 15%, transparent);
  color: var(--accent);
  border: 1px solid color-mix(in srgb, var(--accent) 30%, transparent);
}
```

---

## Phase 7: Atmosphere & Visual Depth

Go beyond flat rectangles. Create a sense of place.

### Backgrounds That Slap

```css
/* Subtle mesh gradient */
background: radial-gradient(ellipse at 20% 20%, rgba(110,231,183,0.07) 0%, transparent 50%),
            radial-gradient(ellipse at 80% 80%, rgba(99,102,241,0.07) 0%, transparent 50%),
            var(--bg);

/* Noise texture overlay */
.noise::after {
  content: '';
  position: fixed;
  inset: 0;
  background-image: url("data:image/svg+xml,..."); /* SVG noise */
  opacity: 0.04;
  pointer-events: none;
  z-index: 9999;
}

/* Grid dot pattern */
background-image: radial-gradient(circle, rgba(255,255,255,0.08) 1px, transparent 1px);
background-size: 24px 24px;

/* Horizontal rule with flair */
.divider {
  border: none;
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--border), transparent);
}
```

### Depth Signals

- Use `backdrop-filter: blur(12px) saturate(180%)` for frosted glass navbars
- Tinted shadows (use your accent color at 10-15% opacity) — NOT gray
- `border: 1px solid rgba(255,255,255,0.08)` on dark surfaces for depth
- `text-shadow: 0 0 20px var(--accent)` for glowing text effects

---

## Phase 8: Responsiveness — Mobile-First, Always

```css
/* Container */
.container {
  width: 100%;
  max-width: 1280px;
  margin: 0 auto;
  padding: 0 clamp(16px, 5vw, 48px);
}

/* Responsive grid pattern */
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(280px, 100%), 1fr));
  gap: var(--space-6);
}

/* Nav collapse */
@media (max-width: 768px) {
  .nav-links { display: none; }
  .nav-links.open { display: flex; flex-direction: column; }
}
```

---

## Phase 9: Accessibility — Non-Negotiable Baseline

These are not optional. They're table stakes for production-grade work:

- All interactive elements have `:focus-visible` styles
- Color contrast: 4.5:1 for body text, 3:1 for large text
- `aria-label` on icon-only buttons
- `role="alert"` on dynamic error messages
- Keyboard navigable menus (use `tabindex`, `onKeyDown` handlers)
- `prefers-reduced-motion` media query for animations:

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }
}
```

---

## Phase 10: The Finishing Touches Checklist

Before shipping, run through this:

- [ ] Is there a loading/empty state for any dynamic content?
- [ ] Do hover states exist on ALL interactive elements?
- [ ] Are there at least 2 levels of visible text hierarchy?
- [ ] Does it look good on 375px wide (iPhone SE)?
- [ ] Is there consistent spacing (multiples of 4px)?
- [ ] Are there at least 2 micro-animations that feel intentional?
- [ ] Does the color palette have a *dominant* accent with *supporting* neutrals?
- [ ] Are there any `#000000` or `#ffffff` that should be softened?
- [ ] Is there a clear CTA or focal point?
- [ ] Would a designer at a top-tier agency be proud to put their name on this?

---

## Anti-Patterns — Never Ship These

| ❌ Avoid | ✅ Instead |
|---|---|
| Purple gradient hero on white | Commit: full dark OR warm light with single accent |
| Every section alternates white/gray | Use cards, dividers, generous spacing |
| Icon + label + border + background on buttons | Pick 2 elements max |
| `box-shadow: 0 2px 4px rgba(0,0,0,0.1)` everywhere | Tinted accent shadows, varied elevations |
| Stock photo placeholder rectangles | Beautiful SVG illustrations or gradient placeholders |
| `border-radius: 50px` on everything | Use consistent radius scale (4/8/12px system) |
| Centered body text paragraphs | Left-align body; center only headlines & CTAs |
| `transition: all 0.3s` | Specify exactly what transitions: `transform, box-shadow` |
| `!important` spam | Fix specificity properly |
| 47 shades of gray | Two text shades: primary + muted |

---

## Quick Reference: Escalating Complexity Levels

**Level 1 — Clean & Functional** (quick iterations, simple requests)
→ Solid color scheme, Google Font pairing, clean grid, hover states, 1 animation

**Level 2 — Polished & Distinctive** (components, pages, landing sections)
→ All Level 1 + custom backgrounds, stagger animations, micro-interactions, proper spacing scale

**Level 3 — Portfolio-Grade** (full pages, hero sections, showcases)
→ All Level 2 + atmospheric effects, advanced typography, motion choreography, mobile-perfect

**Level 4 — Agency-Grade** (complete apps, flagship designs)
→ All Level 3 + custom cursor, scroll-triggered reveals, glass effects, design system tokens, A11y-complete

Match the level to the request. Don't under-deliver on Level 3 asks. Don't over-engineer Level 1 asks.

---

Remember: **the best UI you've ever seen wasn't an accident.** Someone made hundreds of micro-decisions. You're making them now. Make them count.
