# Design System Strategy: The Ethereal Darkroom

## 1. Overview & Creative North Star
The Creative North Star for this design system is **"The Ethereal Workspace."** We are moving away from the "flat grid" typical of SaaS products and toward a depth-first, editorial experience. The goal is to make the interface feel like a high-end digital sanctuary—calm, focused, and expensive.

We achieve this through **Atmospheric Depth**. By leveraging a "No-Line" philosophy and prioritizing tonal layering over structural borders, the UI feels less like a series of boxes and more like a fluid, interconnected environment. Intentional asymmetry in layout and large-scale editorial typography (Manrope) create a sense of bespoke craftsmanship, ensuring the workspace feels intentional and premium.

---

## 2. Colors & Tonal Architecture
The palette is built on a foundation of deep indigo and slate, using light and shadow to define space rather than lines.

### The "No-Line" Rule
**Explicit Instruction:** Do not use 1px solid borders to section off content. Sectioning must be achieved through background shifts. For example, a `surface-container-low` section sitting against a `surface` background provides all the separation a user needs without the visual noise of a stroke.

### Surface Hierarchy & Nesting
Treat the interface as physical layers of "frosted obsidian." Use the tiers to imply importance:
*   **Base Layer (`surface` / #060e20):** The primary canvas.
*   **Elevated Containers (`surface-container-low` to `highest`):** Use these to "nest" content. An inner card should be `surface-container-highest` (#192540) placed inside a `surface-container` (#0f1930) region to create a soft, natural lift.

### The "Glass & Gradient" Rule
To inject "soul" into the dark interface:
*   **Glassmorphism:** For floating menus or navigation bars, use `surface-variant` at 60% opacity with a `backdrop-filter: blur(20px)`.
*   **Signature Gradients:** Main CTAs or Hero sections should transition from `primary` (#9fa7ff) to `primary-container` (#8d98ff) at a 135-degree angle to provide a luminous, high-end finish.

---

## 3. Typography: The Editorial Voice
Typography is the primary driver of the brand's authority. We pair the geometric sophistication of **Manrope** for high-level messaging with the legible, modern warmth of **Plus Jakarta Sans** for utility.

*   **Display & Headlines (Manrope):** Use `display-lg` (3.5rem) with tighter letter-spacing (-0.02em) for a high-impact, editorial feel. These are your "artistic" anchors.
*   **Body & Labels (Plus Jakarta Sans):** These must remain highly functional. Use `on-surface` (#dee5ff) for maximum contrast on body text and `on-surface-variant` (#a3aac4) for secondary metadata. 
*   **Hierarchy Note:** High contrast is non-negotiable. Ensure all `title-lg` and `headline-sm` elements utilize the `primary` (#9fa7ff) token occasionally to draw the eye to key information nodes.

---

## 4. Elevation & Depth: Tonal Layering
In this system, depth is a feeling, not a shadow.

*   **The Layering Principle:** Avoid the "pasted-on" look. Stacking `surface-container-lowest` on top of `surface-container-low` creates a recessed or "carved" effect, while the inverse creates a "lifted" effect.
*   **Ambient Shadows:** If an element must float (e.g., a Modal), use an ultra-diffused shadow: `box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4)`. The shadow must be tinted with a hint of indigo to maintain the "Ethereal" atmosphere.
*   **The "Ghost Border" Fallback:** If accessibility requires a container edge, use the `outline-variant` (#40485d) at **15% opacity**. Never use 100% opaque strokes.

---

## 5. Components & Primitive Styling

### Buttons
*   **Primary:** A luminous gradient of `primary` to `primary-container`. Text is `on-primary` (#101b8b). Border-radius: `DEFAULT` (0.5rem).
*   **Secondary:** No fill. Use a `Ghost Border` (outline-variant at 20%) with `primary` text.
*   **Tertiary:** Purely typographic, using `primary` color with a subtle hover state shift to `primary-dim`.

### Cards & Lists
*   **Constraint:** Forbid divider lines. 
*   **Separation:** Use `8` (2rem) or `10` (2.5rem) from the Spacing Scale to create "breathing room" between list items. Use a `surface-container-high` background on hover to indicate interactivity.

### Input Fields
*   **Style:** `surface-container-lowest` background with a `Ghost Border`. On focus, the border transitions to a 1px solid `primary` glow.
*   **Error State:** Use `error` (#ff6e84) for text and a subtle `error_container` glow for the field background.

### Suggested Component: The "Ethereal Glow" Chip
*   A selection chip using `secondary-container` (#44359e) with a subtle `primary` inner shadow to make it look like it's glowing from within.

---

## 6. Do's and Don'ts

### Do
*   **Use Asymmetry:** Place a `display-lg` headline off-center to create a modern, editorial layout.
*   **Embrace Negative Space:** Use the `20` (5rem) spacing token to separate major thematic sections.
*   **Layer Surfaces:** Think of the UI as a 3D space with varying levels of indigo "glass."

### Don't
*   **Don't use pure black:** The darkest value should be `surface` (#060e20), except for `surface-container-lowest` (#000000) used for deep depth.
*   **Don't use high-contrast dividers:** These break the "Ethereal" flow and make the app look like a standard template.
*   **Don't cramp typography:** Give `Manrope` headlines the space they need to breathe; they are the "hero" of the screen.