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

def poly_right(inset=''):
    """Torn right edge, flat everywhere else. inset (e.g. ' - 0.5rem') pulls the whole edge left by that much."""
    pts = [f'calc(100% - {d}px{inset}) {y:.1f}%' for y, d in jag()]
    return 'polygon(0 0, ' + ', '.join(pts) + ', 0 100%)'

def poly_all(steps_x=44, steps_y=60):
    """Ripped on all four edges (a sheet torn out of a pad). Fine jag: 44 steps across, 60 down."""
    top = [f'{i / steps_x * 100:.1f}% {random.choice([2, 5, 9, 13, 7, 11, 4, 14])}px' for i in range(steps_x + 1)]
    right = [f'calc(100% - {random.choice([2, 5, 9, 13, 7, 11, 4, 14])}px) {j / steps_y * 100:.1f}%' for j in range(steps_y + 1)]
    bottom = [f'{k / steps_x * 100:.1f}% calc(100% - {random.choice([2, 5, 9, 13, 7, 11, 4, 14])}px)' for k in range(steps_x, -1, -1)]
    left = [f'{random.choice([2, 5, 9, 13, 7, 11, 4, 14])}px {m / steps_y * 100:.1f}%' for m in range(steps_y, -1, -1)]
    return 'polygon(' + ', '.join(top + right + bottom + left) + ')'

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
  --cr-poly-sheet: {poly_all()};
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
/* the numbers band: ink cards on cream dotted paper, so it never reads as more hero. Ink stays an object on paper
   (like the buttons, ticker and footer) rather than a whole black band */
.cr-numbers.cr-band {{ --tear-bg: var(--cr-cream); --tear-tx: var(--cr-dots); }}
.cr-numbers__stat {{ background: var(--cr-ink); box-shadow: 0.5rem 0.5rem 0 var(--cr-red); }}
.cr-numbers__stat:nth-child(even) {{ box-shadow: 0.5rem 0.5rem 0 var(--cr-yellow); }}
.cr-numbers__n {{ color: var(--cr-yellow); }}
.cr-numbers__l {{ color: var(--cr-paper); }}
.cr-numbers__s {{ color: rgba(255, 255, 255, 0.7); }}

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
.cr-footer__brand--row {{ display: none; }} /* phones only, see the ≤749 block */
.cr-depts__cart {{ display: none; }} /* the phone menu's cart, see the ≤749 block */
.cr-section__head .cr-eyebrow {{ margin-right: 0.8rem; }} /* the sticker sits inline before the title; give it a gap */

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

  /* ---- Phone fixes ---- */
  /* header: the base ≤989 rule hides every span in a util, which took the cart mark with it and left an empty pill */
  .cr-header .cr-header__basket .cr-mark {{ display: block; }}
  /* the drawer lists every department, so the pill strip is redundant while it is open */
  .cr-header:has(.menu-drawer-container[open]) .cr-depts {{ display: none; }}
  .cr-header .menu-drawer__menu, .cr-header .menu-drawer__menu li {{ list-style: none; }}

  /* ---- Phone menu: cart clears the shelf, the torn sheet slams on, stickers stamp in; closing is the rewind ----
     OPEN  (t from .menu-opening): cart 0→.6 | pill i flung at .05+i·45ms | strip folds .65 | rip .65 | dim .7 | sheet slams .8 | page shudders 1.0 | sticker i stamped at 1.1+i·45ms | done 1.9
     CLOSE (t from html.cr-menu-closing): sticker i lifts at (13−i)·45ms | shudder .5 | sheet lifts .82 | dim .9 | strip back 1.0 | rip heals 1.13 | cart reverses 1.3→1.9 dropping each pill as it passes | done 1.9
     The JS in the header section lays the stickers out on every open, times each pill's return to the cart, and holds the drawer open long enough for the lift. */
  .section-header.shopify-section-group-header-group {{ position: relative; z-index: 120; }} /* above every band (they carry z-index 1..90 for the layouts) */

  /* the shelf: in flow, folds to nothing once the cart has cleared it; pills fly out over the page, so no clipping while it plays */
  .cr-depts {{ position: relative; max-height: 8rem; overflow: visible; }}
  .cr-header:has(.menu-drawer-container.menu-opening) .cr-depts, html.cr-menu-closing .cr-depts {{ z-index: 3; }}
  .cr-header:has(.menu-drawer-container.menu-opening) .cr-depts {{ max-height: 0; border-top-width: 0; opacity: 0; transition: max-height 0.25s ease 0.65s, border-top-width 0.01s linear 0.65s, opacity 0.18s ease 0.65s; }}
  html.cr-menu-closing .cr-depts {{ transition: max-height 0.25s cubic-bezier(0.75, 0, 0.75, 0.9) 1s, border-top-width 0.01s linear 1s, opacity 0.18s ease 1.07s; }}
  .cr-header:has(.menu-drawer-container.menu-opening) .cr-depts__list, html.cr-menu-closing .cr-depts__list {{ overflow: visible; transform: translateX(var(--cr-sl, 0px)); }}
  .cr-depts__list > li {{ position: relative; }}
  .cr-header:has(.menu-drawer-container.menu-opening) .cr-depts__list > li {{ opacity: 0; transform: translate(var(--sx), var(--sy)) rotate(var(--k)); transition: transform 0.55s cubic-bezier(0.2, 0.8, 0.6, 1) calc(0.05s + var(--p) * 45ms), opacity 0.3s ease calc(0.3s + var(--p) * 45ms); }}
  html.cr-menu-closing .cr-depts__list > li {{ opacity: 0; animation: cr-unload 0.3s cubic-bezier(0.3, 1.5, 0.5, 1) both; animation-delay: var(--cr-unload, 1.3s); z-index: 8; }}
  @keyframes cr-unload {{ 0% {{ opacity: 0; transform: translate(0, -2.6rem) scale(0.45) rotate(-30deg); }} 12% {{ opacity: 1; }} 100% {{ opacity: 1; transform: none; }} }}
  /* each pill's flight, fixed per position */
  .cr-depts__list > li:nth-child(1) {{ --p: 0; --sx: -21rem; --sy: -9rem; --k: -300deg; }}
  .cr-depts__list > li:nth-child(2) {{ --p: 1; --sx: 9rem; --sy: -12.7rem; --k: 353deg; }}
  .cr-depts__list > li:nth-child(3) {{ --p: 2; --sx: 9rem; --sy: -16.4rem; --k: -406deg; }}
  .cr-depts__list > li:nth-child(4) {{ --p: 3; --sx: -6rem; --sy: -11.1rem; --k: 459deg; }}
  .cr-depts__list > li:nth-child(5) {{ --p: 4; --sx: 9rem; --sy: -14.8rem; --k: -512deg; }}
  .cr-depts__list > li:nth-child(6) {{ --p: 5; --sx: 24rem; --sy: -9.5rem; --k: 345deg; }}
  .cr-depts__list > li:nth-child(7) {{ --p: 6; --sx: -21rem; --sy: -13.2rem; --k: -398deg; }}
  .cr-depts__list > li:nth-child(8) {{ --p: 7; --sx: 9rem; --sy: -16.9rem; --k: 451deg; }}
  .cr-depts__list > li:nth-child(9) {{ --p: 8; --sx: 9rem; --sy: -11.6rem; --k: -504deg; }}
  .cr-depts__list > li:nth-child(10) {{ --p: 9; --sx: 24rem; --sy: -15.3rem; --k: 337deg; }}
  .cr-depts__list > li:nth-child(11) {{ --p: 10; --sx: -21rem; --sy: -10rem; --k: -390deg; }}
  .cr-depts__list > li:nth-child(12) {{ --p: 11; --sx: 9rem; --sy: -13.7rem; --k: 443deg; }}
  .cr-depts__list > li:nth-child(13) {{ --p: 12; --sx: 9rem; --sy: -17.4rem; --k: -496deg; }}
  .cr-depts__list > li:nth-child(14) {{ --p: 13; --sx: 24rem; --sy: -12.1rem; --k: 329deg; }}
  /* the cart: the mascot, charging along the shelf on open, reversing along it on close with the pile on its back */
  .cr-depts__cart {{ display: block; position: absolute; left: -6rem; top: 0.2rem; width: 4.8rem; z-index: 7; opacity: 0; color: var(--cr-ink); transform-origin: 50% 90%; pointer-events: none; }}
  .cr-depts__cart .cr-svg {{ width: 100%; height: auto; }}
  .cr-depts__cart .cr-depts__load {{ position: absolute; left: 0.9rem; top: -0.6rem; width: 3.2rem; height: 1.2rem; opacity: 0; }}
  .cr-depts__cart .cr-depts__load i {{ position: absolute; top: 0; height: 0.9rem; border-radius: 999px; background: var(--cr-paper); border: 0.2rem solid var(--cr-ink); box-sizing: border-box; }}
  .cr-depts__cart .cr-depts__load i:nth-child(1) {{ left: 0; width: 1.4rem; rotate: -8deg; }}
  .cr-depts__cart .cr-depts__load i:nth-child(2) {{ left: 1rem; width: 1.6rem; top: -0.5rem; rotate: 6deg; }}
  .cr-depts__cart .cr-depts__load i:nth-child(3) {{ left: 2rem; width: 1.2rem; rotate: -4deg; }}
  .cr-header:has(.menu-drawer-container.menu-opening) .cr-depts__cart {{ animation: cr-charge 0.6s cubic-bezier(0.5, 0, 0.9, 0.6) forwards; }}
  @keyframes cr-charge {{ 0% {{ opacity: 1; translate: 0 0; rotate: 0deg; }} 15% {{ rotate: -12deg; }} 100% {{ opacity: 1; translate: calc(100vw + 8rem) 0; rotate: -14deg; }} }}
  html.cr-menu-closing .cr-depts__cart {{ animation: cr-reverse 0.6s linear 1.3s both; }}
  @keyframes cr-reverse {{ 0% {{ opacity: 1; translate: calc(100vw + 8rem) 0; rotate: 12deg; }} 100% {{ opacity: 1; translate: 0 0; rotate: 0deg; }} }}
  html.cr-menu-closing .cr-depts__cart .cr-depts__load {{ opacity: 1; }}
  html.cr-menu-closing .cr-depts__cart .cr-depts__load i {{ animation: cr-gone 0.15s linear both; }}
  html.cr-menu-closing .cr-depts__cart .cr-depts__load i:nth-child(1) {{ animation-delay: 1.78s; }}
  html.cr-menu-closing .cr-depts__cart .cr-depts__load i:nth-child(2) {{ animation-delay: 1.62s; }}
  html.cr-menu-closing .cr-depts__cart .cr-depts__load i:nth-child(3) {{ animation-delay: 1.46s; }}
  @keyframes cr-gone {{ to {{ opacity: 0; }} }}

  /* the header's bottom edge rips (ink line, dark page below) as the shelf folds; the rip heals late in the rewind */
  .cr-header:has(.menu-drawer-container.menu-opening) .cr-header__row, html.cr-menu-closing .cr-header__row {{ padding-bottom: 2.2rem; }}
  /* both layers always exist (invisible) so they can fade in and out on a timer instead of popping with the state */
  .cr-header::before {{ content: ''; position: absolute; top: calc(100% - 1.8rem); left: 0; width: 100%; height: 2.4rem; background: var(--cr-ink); clip-path: var(--cr-poly-top); z-index: 2; pointer-events: none; opacity: 0; transition: opacity 0.12s ease 1.13s; }}
  .cr-header::after {{ content: ''; position: absolute; top: calc(100% - 1.4rem); left: 0; width: 100%; height: 100vh; background: rgba(17, 17, 17, 0.5); clip-path: var(--cr-poly-top); z-index: 2; pointer-events: none; opacity: 0; transition: opacity 0.3s cubic-bezier(0.75, 0, 0.75, 0.9) 0.9s; }}
  .cr-header:has(.menu-drawer-container.menu-opening)::before {{ opacity: 1; transition: opacity 0.12s ease 0.65s; }}
  .cr-header:has(.menu-drawer-container.menu-opening)::after {{ opacity: 1; pointer-events: auto; transition: opacity 0.3s ease 0.7s; }}
  html:not(.cr-menu-closing) .cr-header:not(:has(.menu-drawer-container.menu-opening))::before, html:not(.cr-menu-closing) .cr-header:not(:has(.menu-drawer-container.menu-opening))::after {{ transition: none; }}
  html:has(.cr-header .menu-drawer-container.menu-opening) main {{ animation: cr-shudder 0.4s ease-out 1s; }}
  html.cr-menu-closing main {{ animation: cr-shudder2 0.4s ease-out 0.5s; }}
  @keyframes cr-shudder {{ 0%, 100% {{ translate: 0 0; }} 25% {{ translate: 0 0.5rem; }} 50% {{ translate: 0 -0.3rem; }} 75% {{ translate: 0 0.2rem; }} }}
  @keyframes cr-shudder2 {{ 0%, 100% {{ translate: 0 0; }} 25% {{ translate: 0 0.5rem; }} 50% {{ translate: 0 -0.3rem; }} 75% {{ translate: 0 0.2rem; }} }}

  /* the sheet: full width, a gap below the header's rip, ripped on all four sides. The drawer carries the ink outline
     (four drop-shadows follow the rip exactly); the inner container is the cream sheet cut with the rip. Slams on, lifts off. */
  .cr-header .menu-drawer {{ width: 100%; top: calc(100% + 1.2rem); height: calc(var(--viewport-height, 100vh) - var(--header-bottom-position, 100%) + 3rem); background: transparent; overflow: visible; clip-path: none;
    filter: drop-shadow(0.3rem 0 0 var(--cr-ink)) drop-shadow(-0.3rem 0 0 var(--cr-ink)) drop-shadow(0 0.3rem 0 var(--cr-ink)) drop-shadow(0 -0.3rem 0 var(--cr-ink));
    transform: scale(1.35); opacity: 0; visibility: hidden; transition: transform 0.28s cubic-bezier(0.7, 0, 0.8, 0.2) 0.82s, opacity 0.14s ease 0.96s, visibility 0s linear 1.25s; }}
  .cr-header .menu-drawer-container.menu-opening .menu-drawer {{ transform: none; opacity: 1; visibility: visible; transition: transform 0.28s cubic-bezier(0.2, 0.8, 0.3, 1) 0.8s, opacity 0.14s ease 0.8s, visibility 0s linear 0.8s; }}
  .cr-header .menu-drawer__inner-container {{ height: 100%; overflow-x: hidden; overflow-y: auto; scrollbar-width: none; background-color: var(--cr-cream); background-image: var(--cr-dots); background-size: 2.2rem 2.2rem; clip-path: var(--cr-poly-sheet); }}
  .cr-header .menu-drawer__navigation-container {{ height: 100%; }}
  .cr-header .menu-drawer__navigation {{ height: 100%; box-sizing: border-box; display: flex; flex-direction: column; padding: 2.2rem 0 1.6rem; }}
  .cr-header .menu-drawer__navigation::before {{ content: 'pick a room'; display: block; flex: none; padding: 0 2.4rem 0.4rem; font-family: var(--cr-hand); font-size: 2.2rem; line-height: 1; color: var(--cr-ink); transform: rotate(-2deg); transform-origin: left; }}
  /* the wall: the JS packs the stickers into rows by their real widths and hands the spare space out at random — never overlapping */
  .cr-header .menu-drawer__navigation > .menu-drawer__menu {{ position: relative; flex: 1; min-height: 0; padding: 0; }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li {{ position: absolute; left: var(--x, 3rem); top: var(--y, 0); margin: 0; width: auto; }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li > details > summary,
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li > a {{
    display: inline-block; width: auto; padding: 0.9rem 1.3rem 0.6rem; margin: 0;
    border: 0.25rem solid var(--cr-ink); border-radius: 999px; background: var(--cr-paper); box-shadow: 0.3rem 0.3rem 0 var(--cr-ink);
    font-family: var(--cr-display); font-size: 1.3rem; letter-spacing: 0.03em; line-height: 1; color: var(--cr-ink); text-decoration: none; white-space: nowrap;
    transform: rotate(var(--r, 0deg)); opacity: 0; scale: 1.7;
  }}
  .cr-header .menu-drawer-container.menu-opening .menu-drawer__navigation > .menu-drawer__menu > li > details > summary,
  .cr-header .menu-drawer-container.menu-opening .menu-drawer__navigation > .menu-drawer__menu > li > a {{ opacity: 1; scale: 1; transition: opacity 0.1s ease calc(1.1s + var(--i, 0) * 45ms), scale 0.22s cubic-bezier(0.2, 0.9, 0.3, 1.25) calc(1.1s + var(--i, 0) * 45ms); }}
  html.cr-menu-closing .menu-drawer__navigation > .menu-drawer__menu > li > details > summary,
  html.cr-menu-closing .menu-drawer__navigation > .menu-drawer__menu > li > a {{ transition: opacity 0.1s ease calc((13 - var(--i, 0)) * 45ms + 0.12s), scale 0.22s cubic-bezier(0.7, -0.25, 0.8, 0.1) calc((13 - var(--i, 0)) * 45ms); }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li > details > summary .svg-wrapper {{ display: none; }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li > details > summary:active,
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li > a:active {{ transform: rotate(var(--r, 0deg)) translate(0.2rem, 0.2rem); box-shadow: 0.1rem 0.1rem 0 var(--cr-ink); }}
  /* tilts and sizes, fixed per menu position: Tech · Home · Garden · Fashion · Beauty · Kids · Pets · Sport · Car · Office · Anime · Deals · Seasonal · All */
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li:nth-child(1) {{ --r: -6deg; }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li:nth-child(2) {{ --r: 4deg; }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li:nth-child(3) {{ --r: 2deg; }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li:nth-child(4) {{ --r: -3deg; }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li:nth-child(5) {{ --r: -2deg; }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li:nth-child(6) {{ --r: 5deg; }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li:nth-child(7) {{ --r: 3deg; }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li:nth-child(8) {{ --r: -4deg; }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li:nth-child(9) {{ --r: -1deg; }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li:nth-child(10) {{ --r: 3deg; }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li:nth-child(11) {{ --r: -5deg; }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li:nth-child(12) {{ --r: 4deg; }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li:nth-child(13) {{ --r: -2deg; }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li:nth-child(14) {{ --r: -2deg; }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li:is(:nth-child(1), :nth-child(4), :nth-child(7), :nth-child(12)) > details > summary {{ font-size: 1.8rem; padding: 1.2rem 1.8rem 0.8rem; }}
  /* colours are dealt by the JS after placement (data-c on the li) so no two neighbours match; Deals is red; All departments is the ink button */
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li[data-c="y"] > details > summary {{ background: var(--cr-yellow); }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li:nth-child(12) > details > summary {{ background: var(--cr-red); color: var(--cr-paper); }}
  .cr-header .menu-drawer__navigation > .menu-drawer__menu > li:nth-child(14) > a {{ background: var(--cr-ink); color: var(--cr-yellow); font-size: 1.5rem; padding: 1.2rem 1.8rem 0.8rem; border-width: 0.3rem; box-shadow: 0.4rem 0.4rem 0 var(--cr-red); }}
  .cr-header .menu-drawer-container.menu-opening .menu-drawer__navigation > .menu-drawer__menu > li:nth-child(14) > a {{ animation: cr-nudge 2.4s ease-in-out 2.2s infinite; }}
  @keyframes cr-nudge {{ 0%, 100% {{ translate: 0 0; }} 50% {{ translate: 0.4rem 0; }} }}
  /* the slide-in sub-panel of one room stays a plain list, on the same cream sheet (it lives inside the clipped container) */
  .cr-header .menu-drawer__submenu {{ background-color: var(--cr-cream); background-image: var(--cr-dots); background-size: 2.2rem 2.2rem; padding-top: 1.6rem; }}
  .cr-header .menu-drawer__utility-links:empty {{ display: none; }}
  @media (prefers-reduced-motion: reduce) {{
    .cr-header .cr-depts, .cr-header .cr-depts__list > li, .cr-header .cr-depts__cart, .cr-header .menu-drawer, .cr-header .menu-drawer__menu > li > details > summary, .cr-header .menu-drawer__menu > li > a, .cr-header::before, .cr-header::after, main {{ transition: none !important; animation: none !important; }}
    .cr-header:has(.menu-drawer-container.menu-opening) .cr-depts {{ display: none; }}
  }}

  /* deal of the day: image beside the words instead of a tall stack; timer and button run full width underneath */
  .cr-deal {{ grid-template-columns: 11rem minmax(0, 1fr); grid-template-areas: 'media title' 'media prices' 'media text' 'timer timer' 'cta cta'; gap: 0.6rem 1.4rem; align-items: start; padding: 1.6rem; }}
  .cr-deal > div:not(.cr-deal__media) {{ display: contents; }} /* the words' wrapper only — the media box is a div too */
  .cr-deal__media {{ grid-area: media; max-width: none; margin: 0; }}
  .cr-deal__title {{ grid-area: title; margin: 0; font-size: 2.2rem; line-height: 1.05; }}
  .cr-deal__prices {{ grid-area: prices; }}
  .cr-deal .rte {{ grid-area: text; font-size: 1.4rem; }}
  .cr-deal .rte p {{ margin: 0; }}
  .cr-timer {{ grid-area: timer; margin: 1rem 0 0; }}
  .cr-deal__actions {{ grid-area: cta; }}

  /* new in: the home page's grid becomes the same peek-scroll row as trending, so four cards cost one row, not two */
  .cr-card__title {{ display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }}
  [id$="__newin"] .cr-cards {{ display: flex; gap: 1.4rem; overflow-x: auto; scroll-snap-type: x mandatory; -webkit-overflow-scrolling: touch; scrollbar-width: none; padding: 2rem 1.2rem 1.6rem; margin: -2rem -1.2rem 0; }}
  [id$="__newin"] .cr-cards::-webkit-scrollbar {{ display: none; }}
  [id$="__newin"] .cr-cards > * {{ flex: 0 0 68vw; scroll-snap-align: start; }}

  /* footer: one column, only what a phone needs — help links (two-up), the newsletter box, the legal line */
  .cr-footer {{ padding: 4.4rem 0 1.6rem; }}
  .cr-footer__grid {{ grid-template-columns: 1fr; gap: 2.4rem; }}
  .cr-footer__depts, .cr-footer__news p, .cr-footer__brand--stacked {{ display: none; }}
  .cr-footer__brand--row {{ display: block; max-width: 20rem; }}
  .cr-footer__tagline {{ margin-top: 1rem; font-size: 1.4rem; }}
  .cr-footer__heading {{ margin-bottom: 1rem; }}
  .cr-footer__menu {{ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.6rem 1.2rem; }}
  .cr-footer__bottom {{ margin-top: 2.4rem; padding-top: 1.2rem; gap: 1rem; }}
}}
"""
open(os.path.join(root, 'theme/assets/cart-room-5.css'), 'w', encoding='utf-8', newline='\n').write(css)
print('css5 written', len(css))
