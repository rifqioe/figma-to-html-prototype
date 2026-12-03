---
name: figma-to-html-prototype
description: Turn Figma frames (figma.com links or exported PNGs) into an interactive, animated single-file HTML prototype (phone or laptop frame, demo autoplay, tap-through, free mode). Use whenever the user asks for a proto, prototype, demo flow, clickable mockup, or artifact from Figma screens, even without saying prototype.
---

# Figma to HTML prototype

Build a clickable, self-playing prototype of a product flow from Figma frames, delivered as one self-contained HTML file (published as an artifact where the host supports it). Typical asks: "a new artifact for the search app, flow X, UI from this Figma link", "add scenario 2", "a website version in a MacBook".

Bundled files (paths relative to this skill's folder):

- `templates/phone.html`: page shell with phone frame, screens, ripple, toast, cancelable demo runner and step markers.
- `scripts/inline.py`: inlines `{{name.webp}}` placeholders as base64 data URIs.
- `scripts/bbox.py`: prints content rows and element boxes of a 2x frame, in design points.
- `scripts/check.py`: plays the demo in Playwright and screenshots each step marker.

The person cares about three things, in this order:

1. **Faithful to Figma.** Never invent UI that is not in the frames. When something is missing, say so plainly instead of filling the gap quietly. The line:
   - **Allowed, say it in the report:** changing text, names, prices or numbers inside an existing component as example content.
   - **Allowed, say it in the report:** borrowing a component from another frame of the same product.
   - **Not allowed without asking:** a component that exists in no frame at all (a rating row, a checkout page, a "did you mean" banner). Stop the flow at the last real frame (for example, the Buy button shows a toast) and name the missing frame.
2. **Sharp.** Every bitmap at least 2x (750 px wide for a 375 pt phone). A blurry screen is the first thing that gets rejected.
3. **Feels real.** Typing letter by letter, taps with ripples, transitions, loading. Plus a free mode where the viewer can click and type themselves.

## Step 1: Map the flow, then ask once

**Map first.** List the flow as steps and match each step to a frame you have or can get: attached files, an earlier prototype's asset pack (see below), or nodes in the Figma link. Mark every step with no frame. This lets one question cover the gaps.

Screenshots are the last resort. Ask once, in one message (a multiple-choice question tool if the host has one), for:

- **Frames** exported as PNG at 2x or 3x. Tell them how: select the frame, Export, 2x, PNG, Export. One export per screen state.
- **Images and icons** that will be animated or reused separately. Icons as SVG.
- **Font**, if not obvious. If nobody knows, use the closest Google Font and say in the report that redrawn text uses a substitute.
- **Flow**: order, what is tapped, what is typed, end state.
- **Missing steps**: for each step with no frame, offer: send the frame, end at the last real frame, or build it labelled as a proposal.
- **Shell**: phone (iPhone), laptop (MacBook), or bare.
- **Where it goes**: a new prototype or a new scenario in an existing one. Take it from the wording when clear ("a new artifact" means new; "add a scenario" means the same one). Ask only otherwise.
- **Video for a deck**: only when a slide deck is in play.

If they say "get them yourself" or do not answer, take the first rung that works:

1. **Attached files.** Use them as given.
2. **Figma MCP** (if connected). Create a session, read the frame tree, then try download_assets or get_screenshot per frame at scale 2 or more. Not proven reliable: on a View seat it can hit its rate limit before any frame returns. Make one small test call; if it is rate limited, move on and do not retry in a loop.
3. **Browser capture** (see "Last resort" below). Tell the person in one line that you are falling back to screenshots and why.

If frames are only partly available, use what you have and ask for the rest. Do not silently screenshot.

### Asset pack

Cleaned frames are expensive and working folders get wiped. For every cleaned frame, keep:

- `assets/manifest.json`: one entry per file with `file`, `frame` (human name), `figma` (file key and node id), `size` (2x px), `design_pt`, `clean` (what was removed or redrawn), `regions` (named boxes in pt, such as `{"chip1": [14, 461, 182, 35]}`).
- The cleaned `.webp` files and the manifest published next to the page (as supporting files of the artifact, or committed beside the HTML).
- For a new prototype of the same product, look for an earlier pack and reuse it before asking for exports.

## Step 2: Plan the build

Note each screen as `{image, size in pt}` and each moving part as an overlay in design points (1x). Measure from the 2x image with `scripts/bbox.py` (optionally on a crop) instead of guessing.

For each element decide:

- **Static** (headers, unchanging cards, keyboards, nav bars): stays in the bitmap.
- **Dynamic** (typed text, caret, query lines, bubbles, answers, badges, highlights, a card whose content changes): erased from the bitmap and rendered in HTML on top, same font, size, color, position.

Erasing text from a bitmap:

- Flat background: fill each row with the color at its left edge.
- Gradient or pattern: `cv2.inpaint` with a mask from the difference to a median-blurred background (`abs(px - medianBlur(31)) > 5`, dilated 3 times).
- Copying a clean twin element (a sibling card) and inpainting that beats inpainting in place.
- After every erase, crop and look at full size: ghosts, seams, cut borders. Keep crops a few px clear of buttons.

When an element appears later (bubble, answer, button), reveal slices of the full frame with `background-image` + `background-position`, and blank those regions in the base image so nothing shows twice. Size each slice to the element's own box, with its radius.

## Step 3: Build the single-file page

Copy `templates/phone.html` and fill it: screens as `section.scr`, hot areas, overlays, and the `demo()` sequence. Call `mark('<name>')` at each moment worth checking. Convert PNGs to WebP (quality ~86, method 6), then:

```bash
python3 scripts/inline.py prototype.tpl.html assets/ prototype.html
```

Layout the template gives you:

- **Controls** above the device (`▶ Play demo` or one button per scenario, `↺ Reset`); a narrating caption and a note under it saying what is example content. Translate the button labels, caption and note into the person's language when building.
- **Device**: `.stage` sized `375*s × 812*s`, `.phone` fixed 375×812 scaled by `--s` (never under 0.55). A laptop uses the same idea with a MacBook lid and browser bar around a fixed viewport.
- **Hot areas** with `role="button"` and `aria-label`, working in free mode too. Taps with nowhere to go show a toast instead of nothing.
- **Demo runner** cancelable by a run token. Every user interaction calls `stopDemo()` first. Code shared by demo and free mode waits with `pace(ms)` and catches `'x'`.

Reusable pieces:

- **Typing**: a real `<input>` over the field with the bitmap placeholder erased. Demo types at 130 to 230 ms per key. With a keyboard in the frame, map key centers (iOS at 375 pt: row 1 starts at x 22, step 36.8 pt; measure y), highlight pressed keys and show a letter pop.
- **Keyboard slide-up**: crop the keyboard from a frame that has one, clean blurred content behind its top edge by copying a clean key top over the others, slide it in with translateY, and move the input bar up with it.
- **Search to results**: skeleton shimmer ~0.6 s, then results; highlight cards in sequence with a ring and small tag.
- **Chat**: user bubble pops in from the right (no retyping when sent by a button or chip), thinking dots, answer wipes in top to bottom, then buttons and chips rise in. Chips send directly as new bubbles.
- **Typo correction**: Levenshtein against a small vocabulary plus an alias map; show the corrected query in the format Figma uses.
- **Step tracker** for process explainers: pills under the device lighting up per step, outside the phone so the phone UI stays pure Figma.

Copy font, color, radius and spacing from the frame. Sample colors from pixels.

## Step 4: Verify before delivering

```bash
python3 scripts/check.py prototype.html shots/ typed results answer done
```

Make a contact sheet of the shots and look at it, then crop and zoom into every overlay seam: alignment with neighbours, truncation, erase ghosts, cut borders, double slices, arrow leftovers. Fix and re-shoot until clean. Do not leave these for the person to find.

## Step 5: Deliver and report

- Publish as an artifact where the host supports it (republish the same file or URL on changes, so no duplicates); otherwise hand over the HTML file. Include the asset pack.
- Reply in the person's language, short: the flow step by step, what works in free mode, and plainly which parts are not from Figma.
- If it goes into a deck as video: record the demo with Playwright (`record_video_dir`, viewport cropped to the phone), convert to MP4 with ffmpeg, and offer to place it on the slide they name. Do not change the deck unless asked.

## Last resort: capturing from the Figma canvas

Only after asking for exports and trying the MCP. A real Chrome (for example via a browser extension) works far better than an embedded pane.

1. Open the design URL in a new tab, wait 20 to 40 s, close the view-only banner.
2. Click the frame. `ctrl+\` hides the UI, `shift+2` zooms to selection, `shift+0` then `+` gives 200%. Escape.
3. Pan with the hand tool (`h` + drag); the mouse wheel zooms. Move the cursor off the frame before capturing.
4. Save each capture at full resolution (zoom scale 1). Pan in exact steps (for example 600 px) so tiles overlap predictably.
5. Stitch tiles by matching offsets with numpy, detect frame bounds against the canvas gray, resize to exact 2x width.
6. Remove orange prototype arrows (roughly r > 150, r - b > 70, r - g > 20) with small region masks so real orange content survives, inpaint, and redraw in HTML any UI the lines crossed.
7. Close the tab.

## Pitfalls seen before

- An invented state gets rejected. Follow Figma, or ask.
- Low-resolution captures get rejected. Always 2x or more.
- Overlay font size differing from the neighbour card (13.5 vs 12.5 px) is visible. Match the neighbour.
- A long dynamic line overflowing: allow a second line and shift it up rather than ellipsizing key words.
- Blurred content behind the iOS keyboard's top edge looks dirty. Clean it.
- `.parent > img` selectors that miss because of a wrapper render the image at 2x size.
- A highlight ring on a slice wider than the element shows as a rectangle. Size slices with bbox.py.
- Finding a missing frame after the person answered forces a quiet decision. Map the flow first.
