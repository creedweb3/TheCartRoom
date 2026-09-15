import os, sys, random
root = sys.argv[1]
random.seed(11)

def jag(steps=40, depth=14):
    return [(i / steps * 100, random.choice([2, 5, 9, 13, 7, 11, 4, depth])) for i in range(steps + 1)]

def poly(tilt=0.0):
    """Torn top edge, flat (hidden) bottom. tilt in rem: the left end sits lower than the right."""
    if tilt:
        top = [f'{x:.1f}% calc({d}px + {tilt}rem * {1 - x/100:.3f})' for x, d in jag()]
    else:
        top = [f'{x:.1f}% {d}px' for x, d in jag()]
    return 'polygon(' + ', '.join(top + ['100% 100%', '0 100%']) + ')'

def order(v, seq):
    """seq: visual order of the six movable sections; order == z-index so each band lies over the one above it"""
    return ' '.join(f'html[data-cr-variant="{v}"] [id$="__{name}"] {{ order: {i * 10}; z-index: {i * 10}; }}' for i, name in enumerate(seq, start=1))

def tilt(v, seq, sections):
    """tilted bands overlap deeper (3.6rem) to hide the slope, so the band visually above each one pads its bottom by that much"""
    full = ['hero'] + seq
    above = [full[full.index(s) - 1] for s in sections]
    return (', '.join(f'html[data-cr-variant="{v}"] [id$="__{s}"] .cr-band' for s in sections) + ' { --tear-poly: var(--cr-poly-tilt); --cr-lap: 3.6rem; --cr-straddle-top: 1.6rem; --cr-pt: calc(var(--cr-band-pad) + 1.6rem); }' + chr(10)
            + ', '.join(f'html[data-cr-variant="{v}"] [id$="__{s}"] .cr-band' for s in above) + ' { --cr-lap-below: 3.6rem; }')

def straddle(v, sections):
    return ', '.join(f'html[data-cr-variant="{v}"] [id$="__{s}"] .cr-section__head .cr-eyebrow' for s in sections) + ' { position: absolute; top: var(--cr-straddle-top); left: 50%; z-index: 4; transform: translate(-50%, -50%) rotate(-3deg); font-size: 1.7rem; padding: 0.8rem 1.8rem 0.5rem; margin: 0; box-shadow: 0.4rem 0.4rem 0 var(--cr-ink); }'

SEQ1 = ['mosaic', 'numbers', 'trending', 'deal', 'newin', 'reviews']
SEQ2 = ['trending', 'mosaic', 'numbers', 'deal', 'newin', 'reviews']
SEQ3 = ['numbers', 'mosaic', 'trending', 'deal', 'newin', 'reviews']
SEQ4 = ['mosaic', 'trending', 'deal', 'numbers', 'newin', 'reviews']
SEQ5 = ['trending', 'deal', 'mosaic', 'numbers', 'newin', 'reviews']

css = f"""/* The Cart Room — round 5: no straight seams, five rotating home layouts, full-width, wide footer.
   Loaded after cart-room-4.css.

   Seam model: every band is a sheet of paper laid over the one above it. Only its TOP edge is
   torn; its bottom is flat and hidden under the next sheet (--cr-lap of overlap). Nothing climbs
   or hangs across a seam any more — the only things that sit on a rip are the straddle stickers.
   Spacing is one number (--cr-band-pad) for every band. html[data-cr-variant="1..5"] picks the layout. */

:root {{
  --cr-poly-top: {poly()};
  --cr-poly-tilt: {poly(1.6)};
  --cr-poly-rect: inset(0);
  --cr-dots: radial-gradient(rgba(17, 17, 17, 0.16) 1px, transparent 1.3px);
  --cr-band-pad: 7.2rem;      /* inner space above and below every band's content */
  --cr-lap: 2rem;             /* how far a band reaches up under the one above (rip depth 1.4rem + ink) */
  --cr-straddle-top: 0.8rem;  /* centre of a straddle sticker: the middle of the rip */
}}

/* ===== 2. Use the width ================================================== */
:root {{ --page-width: 184rem; }}
.page-width {{ max-width: var(--page-width); }}
@media screen and (min-width: 750px) and (max-width: 989px) {{ .page-width {{ padding-left: 2.4rem; padding-right: 2.4rem; }} }}
@media screen and (min-width: 990px) {{ .page-width {{ padding-left: 3.2rem; padding-right: 3.2rem; }} }}
@media screen and (min-width: 1600px) {{ .page-width {{ padding-left: 4.8rem; padding-right: 4.8rem; }} }}

/* ===== 1. Bands ========================================================== */
/* overflow-x: clip keeps the reviews marquee from widening the page; overflow-y stays visible so rips and stickers can leave the band */
/* .cr-band.cr-band: (0,2,0) so it outranks every earlier `.cr-x {{ padding }}` rule; padding-top goes through --cr-pt so a tilt can add to it */
.cr-band.cr-band {{
  position: relative; isolation: isolate; z-index: 1; overflow-x: clip !important; overflow-y: visible !important;
  background: transparent !important; border: 0 !important;
  margin-top: calc(-1 * var(--cr-lap)); margin-bottom: 0;
  /* the next band overlaps this one by its --cr-lap, so the bottom padding adds that back: content sits --cr-band-pad from the rip on both sides */
  padding: var(--cr-pt, var(--cr-band-pad)) 0 calc(var(--cr-band-pad) + var(--cr-lap-below, 2rem));
}}
.shopify-section:has(.cr-deal-wrap) + .shopify-section .cr-section.cr-band {{ padding-top: var(--cr-pt, var(--cr-band-pad)); }} /* neutralise the round-4 (0,4,0) rule */
.cr-band::before, .cr-band::after {{ content: ''; position: absolute; left: 0; right: 0; bottom: 0; z-index: -1; pointer-events: none; clip-path: var(--tear-poly, var(--cr-poly-top)); }}
/* ink outline only along the torn top edge — never past the flat bottom, or it peeks through the next band's rip as a second line */
.cr-band::before {{ top: -0.4rem; background: var(--cr-ink); }}
.cr-band::after {{ top: 0; background-color: var(--tear-bg, var(--cr-paper)); background-image: var(--tear-tx, none); background-size: var(--tear-sz, 2.2rem 2.2rem); }}
.cr-hero.cr-band {{ --tear-poly: var(--cr-poly-rect); --tear-bg: var(--cr-yellow); --tear-tx: var(--cr-ghost); --tear-sz: 26rem 26rem; margin-top: 0; padding-top: 0; padding-bottom: calc(2.4rem + var(--cr-lap-below, 2rem)); }}
.cr-hero.cr-band::before {{ display: none; }}
/* the cart mascot rolls along the bottom 12rem (11rem tall + bob); the receipt must never dip into that lane */
.cr-join.cr-band {{ padding-bottom: 15.5rem; }}
.cr-mosaic-wrap.cr-band, .cr-section.cr-band, .cr-receipt-wrap.cr-band {{ --tear-bg: var(--cr-paper); --tear-tx: var(--cr-dots); }}
.cr-deal-wrap.cr-band, .cr-reviews.cr-band {{ --tear-bg: var(--cr-cream); --tear-tx: var(--cr-ghost); --tear-sz: 26rem 26rem; }}
.cr-join.cr-band {{ --tear-bg: var(--cr-yellow); }}
/* the numbers band is red: it can sit right under the yellow hero, so it must not read as more hero */
.cr-numbers.cr-band {{ --tear-bg: var(--cr-red); }}
.cr-numbers__stat:nth-child(even) {{ box-shadow: 0.4rem 0.4rem 0 var(--cr-yellow); }} /* a red shadow would vanish into the band */

/* ===== Numbers band treatments (demo switch: ?numbers=ink|receipt|tags|redtill|stamped|inkstrip|inkcards) ===== */
/* 1 — Ink: black band, the same tilted white cards, yellow/red shadows */
html[data-cr-numbers="ink"] .cr-numbers.cr-band {{ --tear-bg: var(--cr-ink); --tear-tx: radial-gradient(rgba(255, 255, 255, 0.14) 1px, transparent 1.3px); }}
html[data-cr-numbers="ink"] .cr-numbers__stat {{ box-shadow: 0.5rem 0.5rem 0 var(--cr-yellow); }}
html[data-cr-numbers="ink"] .cr-numbers__stat:nth-child(even) {{ box-shadow: 0.5rem 0.5rem 0 var(--cr-red); }}
/* 2 — Till receipt: one strip on cream, the stats are tear-off stubs with punched perforations between them.
   The same strip carries the hybrids: redtill (strip on the red band), stamped (cream, one red stub + a rubber stamp),
   inkstrip (the strip itself is ink, on cream) */
html[data-cr-numbers="receipt"] .cr-numbers.cr-band, html[data-cr-numbers="tags"] .cr-numbers.cr-band, html[data-cr-numbers="stamped"] .cr-numbers.cr-band, html[data-cr-numbers="inkstrip"] .cr-numbers.cr-band, html[data-cr-numbers="inkcards"] .cr-numbers.cr-band {{ --tear-bg: var(--cr-cream); --cr-perf: var(--cr-cream); }}
html[data-cr-numbers="redtill"] .cr-numbers.cr-band {{ --cr-perf: var(--cr-red); }}
html[data-cr-numbers="receipt"] .cr-numbers__grid, html[data-cr-numbers="redtill"] .cr-numbers__grid, html[data-cr-numbers="stamped"] .cr-numbers__grid, html[data-cr-numbers="inkstrip"] .cr-numbers__grid {{ position: relative; gap: 0; background: var(--cr-paper); border: var(--cr-line) solid var(--cr-ink); box-shadow: 0.6rem 0.6rem 0 var(--cr-ink); transform: rotate(-0.6deg); padding: 0; }}
html[data-cr-numbers="receipt"] .cr-numbers__stat, html[data-cr-numbers="redtill"] .cr-numbers__stat, html[data-cr-numbers="stamped"] .cr-numbers__stat, html[data-cr-numbers="inkstrip"] .cr-numbers__stat {{ border: 0; border-radius: 0; box-shadow: none; transform: none; padding: 2.4rem 1.2rem 2rem; background: transparent; }}
html[data-cr-numbers="receipt"] .cr-numbers__stat + .cr-numbers__stat, html[data-cr-numbers="redtill"] .cr-numbers__stat + .cr-numbers__stat, html[data-cr-numbers="stamped"] .cr-numbers__stat + .cr-numbers__stat, html[data-cr-numbers="inkstrip"] .cr-numbers__stat + .cr-numbers__stat {{ border-left: var(--cr-line) dashed var(--cr-ink); }}
html[data-cr-numbers="receipt"] .cr-numbers__stat + .cr-numbers__stat::before, html[data-cr-numbers="redtill"] .cr-numbers__stat + .cr-numbers__stat::before, html[data-cr-numbers="stamped"] .cr-numbers__stat + .cr-numbers__stat::before, html[data-cr-numbers="inkstrip"] .cr-numbers__stat + .cr-numbers__stat::before, html[data-cr-numbers="receipt"] .cr-numbers__stat + .cr-numbers__stat::after, html[data-cr-numbers="redtill"] .cr-numbers__stat + .cr-numbers__stat::after, html[data-cr-numbers="stamped"] .cr-numbers__stat + .cr-numbers__stat::after, html[data-cr-numbers="inkstrip"] .cr-numbers__stat + .cr-numbers__stat::after {{ content: ''; position: absolute; left: -1.3rem; width: 2.2rem; height: 2.2rem; box-sizing: border-box; border-radius: 50%; background: var(--cr-perf); border: var(--cr-line) solid var(--cr-ink); z-index: 1; }}
html[data-cr-numbers="receipt"] .cr-numbers__stat + .cr-numbers__stat::before, html[data-cr-numbers="redtill"] .cr-numbers__stat + .cr-numbers__stat::before, html[data-cr-numbers="stamped"] .cr-numbers__stat + .cr-numbers__stat::before, html[data-cr-numbers="inkstrip"] .cr-numbers__stat + .cr-numbers__stat::before {{ top: -1.3rem; }}
html[data-cr-numbers="receipt"] .cr-numbers__stat + .cr-numbers__stat::after, html[data-cr-numbers="redtill"] .cr-numbers__stat + .cr-numbers__stat::after, html[data-cr-numbers="stamped"] .cr-numbers__stat + .cr-numbers__stat::after, html[data-cr-numbers="inkstrip"] .cr-numbers__stat + .cr-numbers__stat::after {{ bottom: -1.3rem; }}
html[data-cr-numbers="receipt"] .cr-numbers__s, html[data-cr-numbers="redtill"] .cr-numbers__s, html[data-cr-numbers="stamped"] .cr-numbers__s, html[data-cr-numbers="inkstrip"] .cr-numbers__s {{ font-family: var(--cr-body); font-size: 1.2rem; letter-spacing: 0.04em; text-transform: uppercase; }}
/* stamped: the "100%" stub is filled red, and a rubber stamp is slapped across the strip's corner */
html[data-cr-numbers="stamped"] .cr-numbers__stat:nth-child(2) {{ background: var(--cr-red); }}
html[data-cr-numbers="stamped"] .cr-numbers__stat:nth-child(2) .cr-numbers__n, html[data-cr-numbers="stamped"] .cr-numbers__stat:nth-child(2) .cr-numbers__l {{ color: var(--cr-paper); }}
html[data-cr-numbers="stamped"] .cr-numbers__stat:nth-child(2) .cr-numbers__s {{ color: rgba(255, 255, 255, 0.8); }}
html[data-cr-numbers="stamped"] .cr-numbers__grid {{ overflow: visible; }}
html[data-cr-numbers="stamped"] .cr-numbers__grid::after {{ content: 'no quibbles'; position: absolute; right: -3.2rem; top: -3.6rem; z-index: 2; font-family: var(--cr-display); font-size: 2.6rem; line-height: 1; letter-spacing: 0.06em; text-transform: uppercase; color: var(--cr-red); border: 0.4rem solid var(--cr-red); border-radius: 0.6rem; padding: 0.9rem 1.4rem 0.5rem; transform: rotate(-11deg); opacity: 0.92; mix-blend-mode: multiply; pointer-events: none; }}
/* inkstrip: the object is ink, the band stays cream — ink in a dose, not a wall */
html[data-cr-numbers="inkstrip"] .cr-numbers__grid {{ background: var(--cr-ink); box-shadow: 0.6rem 0.6rem 0 var(--cr-red); }}
html[data-cr-numbers="inkstrip"] .cr-numbers__stat + .cr-numbers__stat {{ border-left-color: rgba(255, 255, 255, 0.55); }}
html[data-cr-numbers="inkstrip"] .cr-numbers__n {{ color: var(--cr-yellow); }}
html[data-cr-numbers="inkstrip"] .cr-numbers__l {{ color: var(--cr-paper); }}
html[data-cr-numbers="inkstrip"] .cr-numbers__s {{ color: rgba(255, 255, 255, 0.7); }}
/* inkcards: option 1 turned inside out — cream band, ink cards, yellow numerals */
html[data-cr-numbers="inkcards"] .cr-numbers.cr-band {{ --tear-tx: var(--cr-dots); }}
html[data-cr-numbers="inkcards"] .cr-numbers__stat {{ background: var(--cr-ink); box-shadow: 0.5rem 0.5rem 0 var(--cr-red); }}
html[data-cr-numbers="inkcards"] .cr-numbers__stat:nth-child(even) {{ box-shadow: 0.5rem 0.5rem 0 var(--cr-yellow); }}
html[data-cr-numbers="inkcards"] .cr-numbers__n {{ color: var(--cr-yellow); }}
html[data-cr-numbers="inkcards"] .cr-numbers__l {{ color: var(--cr-paper); }}
html[data-cr-numbers="inkcards"] .cr-numbers__s {{ color: rgba(255, 255, 255, 0.7); }}
/* 4 — Swing tags: white tags hung on strings over cream; hole punched through to the band */
html[data-cr-numbers="tags"] .cr-numbers__grid {{ align-items: start; padding-top: 3rem; }}
html[data-cr-numbers="tags"] .cr-numbers__stat {{ padding: 3.4rem 1.4rem 2rem; border-radius: 1.4rem 1.4rem 1rem 1rem; box-shadow: 0.5rem 0.5rem 0 var(--cr-ink); transform-origin: 50% -2rem; }}
html[data-cr-numbers="tags"] .cr-numbers__stat::before {{ content: ''; position: absolute; top: 1rem; left: 50%; width: 1.4rem; height: 1.4rem; margin-left: -0.7rem; box-sizing: border-box; border-radius: 50%; background: var(--cr-cream); border: var(--cr-line) solid var(--cr-ink); }}
html[data-cr-numbers="tags"] .cr-numbers__stat::after {{ content: ''; position: absolute; top: -2.4rem; left: 50%; width: 0.3rem; height: 3.2rem; margin-left: -0.15rem; background: var(--cr-ink); transform: rotate(8deg); transform-origin: top; }}
html[data-cr-numbers="tags"] .cr-numbers__stat:nth-child(1) {{ transform: rotate(-4deg); }}
html[data-cr-numbers="tags"] .cr-numbers__stat:nth-child(2) {{ transform: rotate(3deg); }}
html[data-cr-numbers="tags"] .cr-numbers__stat:nth-child(3) {{ transform: rotate(-2deg); }}
html[data-cr-numbers="tags"] .cr-numbers__stat:nth-child(4) {{ transform: rotate(4deg); }}
@media screen and (max-width: 749px) {{
  /* two-up on phones: the third stub starts a new row, so its perforation runs along the top instead */
  html[data-cr-numbers="receipt"] .cr-numbers__stat:nth-child(3), html[data-cr-numbers="redtill"] .cr-numbers__stat:nth-child(3), html[data-cr-numbers="stamped"] .cr-numbers__stat:nth-child(3), html[data-cr-numbers="inkstrip"] .cr-numbers__stat:nth-child(3) {{ border-left: 0; border-top: var(--cr-line) dashed var(--cr-ink); }}
  html[data-cr-numbers="receipt"] .cr-numbers__stat:nth-child(3)::before, html[data-cr-numbers="receipt"] .cr-numbers__stat:nth-child(3)::after, html[data-cr-numbers="redtill"] .cr-numbers__stat:nth-child(3)::before, html[data-cr-numbers="redtill"] .cr-numbers__stat:nth-child(3)::after, html[data-cr-numbers="stamped"] .cr-numbers__stat:nth-child(3)::before, html[data-cr-numbers="stamped"] .cr-numbers__stat:nth-child(3)::after, html[data-cr-numbers="inkstrip"] .cr-numbers__stat:nth-child(3)::before, html[data-cr-numbers="inkstrip"] .cr-numbers__stat:nth-child(3)::after {{ display: none; }}
  html[data-cr-numbers="stamped"] .cr-numbers__grid::after {{ font-size: 1.8rem; right: -0.6rem; top: -2rem; }}
  html[data-cr-numbers="tags"] .cr-numbers__grid {{ row-gap: 3.6rem; }}
}}

/* retire the round-4 mechanics these replace */
.cr-tear::before, .cr-tear::after, .cr-tilt::before, .cr-tilt::after {{ display: none; }}
.cr-tilt {{ margin: 0; }}
.cr-section, .cr-mosaic-wrap, .cr-receipt-wrap, .cr-deal-wrap, .cr-reviews {{ background-image: none; }}
.cr-deal {{ margin-bottom: 0; }}
.cr-receipt-wrap.cr-band .page-width {{ padding-top: 1rem; padding-bottom: 1rem; }}
.cr-section__head, html[data-cr-variant] .cr-section__head {{ position: static; }} /* a straddled eyebrow positions against the band, not the head */

/* the deal sticker: the round-4 wobble keyframes replace the whole transform (losing the -50% centring), so it gets its own */
@keyframes cr-straddle-wobble {{ 0%, 100% {{ transform: translate(-50%, -50%) rotate(-4deg); }} 50% {{ transform: translate(-50%, -50%) rotate(1deg); }} }}
.cr-deal__straddle {{ top: var(--cr-straddle-top); animation: cr-straddle-wobble 4s ease-in-out infinite; font-size: 1.7rem; padding: 0.8rem 1.8rem 0.5rem; }}

/* ===== Five layouts ====================================================== */
main#MainContent {{ display: flex; flex-direction: column; }}
main > .shopify-section {{ position: relative; order: 50; z-index: 50; }}
[id$="__hero"] {{ order: 1 !important; z-index: 1 !important; }}
[id$="__receipt"] {{ order: 80 !important; z-index: 80 !important; }}
[id$="__join"] {{ order: 90 !important; z-index: 90 !important; }}

/* 1 — hero · mosaic(+sticker) · numbers(tilt) · trending · deal · new in · reviews(+sticker) */
{order(1, SEQ1)}
{tilt(1, SEQ1, ['numbers'])}
{straddle(1, ['mosaic', 'reviews'])}

/* 2 — hero · trending · mosaic · numbers(tilt) · deal · new in · reviews(tilt) */
{order(2, SEQ2)}
{tilt(2, SEQ2, ['numbers', 'reviews'])}

/* 3 — hero · numbers(tilt) · mosaic · trending(+sticker) · deal · new in · reviews(+sticker) */
{order(3, SEQ3)}
{tilt(3, SEQ3, ['numbers'])}
{straddle(3, ['trending', 'reviews'])}

/* 4 — hero · mosaic · trending · deal · numbers(tilt) · new in · reviews(+sticker) */
{order(4, SEQ4)}
{tilt(4, SEQ4, ['numbers'])}
{straddle(4, ['reviews'])}

/* 5 — hero · trending(+sticker) · deal · mosaic(tilt) · numbers · new in · reviews */
{order(5, SEQ5)}
{tilt(5, SEQ5, ['mosaic'])}
{straddle(5, ['trending'])}

/* ===== Cards: only ever one red card in a row ============================ */
/* the #1 card wears the red shadow by default; while any other card in the same row is hovered, the red moves to that card */
.cr-carousel__track:has(.cr-card:hover) > :first-child .cr-card:not(:hover),
.cr-cards:has(.cr-card:hover) .cr-card:not(:hover) {{ box-shadow: var(--cr-shadow) !important; }}

/* ===== Join band: newsletter · big number + P.S. · receipt ================ */
.cr-join__grid {{ display: grid; gap: 3.2rem; align-items: center; }}
.cr-join .cr-receipt {{ margin: 0; max-width: 56rem; width: 100%; justify-self: center; }}
.cr-join__mid {{ display: grid; justify-items: center; gap: 1.2rem; text-align: center; }}
/* the offer, outlined: yellow fill on the yellow band so only the ink stroke and the drop shadow show */
.cr-join__big {{ font-family: var(--cr-display); font-size: clamp(9rem, 12vw, 22rem); line-height: 0.8; color: var(--cr-yellow); -webkit-text-stroke: 0.35rem var(--cr-ink); paint-order: stroke fill; text-shadow: 0.8rem 0.8rem 0 var(--cr-ink); transform: rotate(-4deg); }}
.cr-join__big small {{ display: block; font-size: 0.24em; letter-spacing: 0.06em; text-transform: uppercase; color: var(--cr-ink); -webkit-text-stroke: 0; text-shadow: none; transform: rotate(2deg); margin-top: 0.3em; }}
.cr-join__ps {{ position: relative; margin: 0; max-width: 34ch; font-family: var(--cr-hand); font-size: 2.6rem; line-height: 1.15; color: var(--cr-ink); transform: rotate(-2.5deg); }}
/* the arrow spans the fixed gap between the form column and the P.S. (column gap + the mid column's left padding).
   It hangs off the P.S.'s bottom-left: the form is centred in the row like the mid column, so the Join button sits
   a near-constant ~7rem above the P.S.'s bottom edge whatever the viewport — the head is drawn at that height. */
.cr-join__arrow {{ display: none; position: absolute; left: calc(-1 * (var(--cr-join-gap) + 8rem) + 0.4rem); bottom: -0.6rem; width: calc(var(--cr-join-gap) + 8rem - 0.8rem); height: 9rem; color: var(--cr-ink); overflow: visible; }}
.cr-join__arrow path {{ vector-effect: non-scaling-stroke; }}
@media screen and (max-width: 989px) {{
  .cr-join__big {{ font-size: 8rem; }}
  .cr-join__ps {{ font-size: 2.2rem; }}
}}
@media screen and (min-width: 990px) {{
  /* two columns: form + note left, receipt right; the big number tucks under the form */
  .cr-join__grid {{ grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr); grid-template-areas: 'form receipt' 'mid receipt'; gap: 2.4rem 4.8rem; }}
  .cr-join__inner {{ grid-area: form; }}
  .cr-join__mid {{ grid-area: mid; grid-template-columns: auto 1fr; align-items: center; justify-items: start; text-align: left; gap: 2.4rem; }}
  .cr-join__big {{ font-size: 11rem; }}
  .cr-join .cr-receipt {{ grid-area: receipt; justify-self: end; transform: rotate(1.2deg); }}
}}
@media screen and (min-width: 1300px) {{
  /* three columns: the number and the P.S. get the room in the middle, arrow points back at the form */
  /* the form column never exceeds the form itself (48rem), so the gap the arrow crosses is a known size; leftover width goes to the receipt side */
  .cr-join__grid {{ --cr-join-gap: 4.8rem; grid-template-columns: minmax(0, 48rem) minmax(0, max-content) minmax(30rem, 1fr); grid-template-areas: 'form mid receipt'; gap: var(--cr-join-gap); }}
  .cr-join__mid {{ grid-template-columns: 1fr; justify-items: center; text-align: center; gap: 2rem; padding-left: 8rem; }}
  .cr-join__big {{ font-size: clamp(14rem, 12vw, 22rem); }}
  .cr-join__arrow {{ display: block; }}
}}
@media screen and (min-width: 1600px) {{ .cr-join__grid {{ --cr-join-gap: 6.4rem; }} }}
@media (prefers-reduced-motion: no-preference) {{ .cr-join__big {{ animation: cr-wobble-soft 6s ease-in-out infinite; }} }}
@keyframes cr-wobble-soft {{ 0%, 100% {{ transform: rotate(-4deg); }} 50% {{ transform: rotate(-2deg); }} }}

/* ===== 3. Footer: wide, not long, torn top ================================ */
.cr-footer {{ position: relative; isolation: isolate; z-index: 100; margin-top: -2rem; padding: 6.4rem 0 2rem; background: transparent; }}
.cr-footer::before {{ content: ''; position: absolute; inset: 0; z-index: -1; background: var(--cr-ink); clip-path: var(--cr-poly-top); }}
.cr-join__roller {{ bottom: 2.2rem; }} /* wheels ride the footer's torn edge instead of hiding under it */
.cr-join__dust {{ bottom: 2.6rem; }}
@media screen and (min-width: 990px) {{
  .cr-footer__grid {{ grid-template-columns: 1.1fr 0.9fr 2.2fr 1.4fr; gap: 3.2rem; align-items: start; }}
  .cr-footer__depts .cr-footer__menu {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0.7rem 1.6rem; }}
}}
@media screen and (min-width: 750px) and (max-width: 989px) {{
  .cr-footer__grid {{ grid-template-columns: 1fr 1fr; }}
  .cr-footer__depts .cr-footer__menu {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.6rem 1.4rem; }}
}}
.cr-footer__bottom {{ margin-top: 3.2rem; padding-top: 1.6rem; }}

/* ===== Responsive ======================================================== */
@media screen and (max-width: 989px) {{
  :root {{ --cr-band-pad: 5.6rem; }}
  .cr-hero.cr-band {{ padding-bottom: 1.6rem; }}
  .cr-join.cr-band {{ padding-bottom: 13.5rem; }}
}}
/* tablet header: one row must actually fit — the search pill shrinks instead of pushing the basket off-screen */
@media screen and (min-width: 750px) and (max-width: 989px) {{
  .cr-header__row {{ gap: 1rem; }}
  .cr-search {{ flex: 1 1 10rem; min-width: 0; padding-left: 1.2rem; }}
  .cr-search input[type='search'] {{ width: 100%; }}
  .cr-header__utils {{ gap: 0.8rem; flex: none; }}
  .cr-header .cr-loc__cur {{ display: none; }}
}}
@media screen and (max-width: 749px) {{
  :root {{ --cr-band-pad: 4.8rem; }}
  .cr-hero.cr-band {{ padding-bottom: 1.2rem; }}
  .cr-join.cr-band {{ padding-bottom: 13.5rem; }}
  /* a tilt reads as a slope on a narrow screen: every rip is level on phones */
  html[data-cr-variant] .cr-band:not(.cr-hero) {{ --tear-poly: var(--cr-poly-top); --cr-lap: 2rem; --cr-straddle-top: 0.8rem; --cr-pt: var(--cr-band-pad); }}
  html[data-cr-variant] .cr-band {{ --cr-lap-below: 2rem; }}
  html[data-cr-variant] .cr-section__head .cr-eyebrow, .cr-deal__straddle {{ font-size: 1.3rem !important; padding: 0.6rem 1.2rem 0.4rem !important; white-space: nowrap; }}
}}
"""
open(os.path.join(root, 'theme/assets/cart-room-5.css'), 'w', encoding='utf-8', newline='\n').write(css)
print('css5 written', len(css))
