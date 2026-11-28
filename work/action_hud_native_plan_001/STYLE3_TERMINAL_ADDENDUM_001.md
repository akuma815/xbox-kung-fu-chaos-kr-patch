# Style3 terminal geometry clarification 001

Bound to plan.json SHA256 9e7d24baec573e34d6ec62235cfc3d9cf50de4e3e2221a3e2ce0100349908d55 and its original/actual009 equality checks. No prior bundle file changed.

For the terminal branch t>=approximately0.9, with t=age/duration (style3 duration1.5 engine-time units):

q=(t−c90)*10, where c90 is stored float32 0.8999999761581421 (6666663f).
Stored horizontal scale X=32+64*q^3.
Stored vertical scale Y=32−16*q.
The first/action line uses c80*X and c80*Y, where c80=0.800000011920929 (cdcc4c3f).
Descriptor width=table_width_units*c80*X; descriptor height=table_height_units*c80*Y. Relevant table widths are4 or8 and height1.

The horizontal transition is cubic growth, not linear interpolation or an aspect-preserving scale. Vertical squash and alpha fraction are linear in q. No additional easing appears in this terminal branch.

Ideal-decimal samples (diagnostic rounded values, not bit-exact runtime prediction):
- t=.95: q=.5; stored X=40,Y=24; first-line unit scales32,19.2. width4 descriptor128×19.2; width8 descriptor256×19.2.
- t=.99: q=.9; stored X=78.656,Y=17.6; first-line unit scales62.9248,14.08. width4 descriptor251.6992×14.08; width8 descriptor503.3984×14.08.

Evidence:17DDCC subtracts c90;17DDD2 multiplies10;17DDD8 duplicates q;17DDDA and17DDDC multiply twice to q^3;17DDDE multiplies64;17DDE4 adds32.17DDF2 loads16;17DDFE multiplies remaining q;17DE00 computes32−16q. Results are stored as float32 at object+15C/+160.17E26C..17E29E multiplies both by c80 for the first line;16FCA0 applies table width/height. Native dimensions alone do not prescribe the final aspect ratio.

Alpha:17DE0E..17DE1C computes and stores1−q.17DE44..17DE59 multiplies it by255, calls17A630, takes returned low byte and shifts it to bits24..31. Therefore input to conversion is127.5 at ideal.95 and25.5 at ideal.99. Another varying low byte is ORed with0xFFFF00, so no single constant perceived tint should be invented.17E274/17E289 propagates object+158 to first-line color.

These samples are fading animation/neighbor-overlap diagnostics. They are not unconditional full-readability gates. At.99 the nominal alpha is only10%; the terminal endpoint approaches0 alpha and must not be required to remain readable. Use stable/middle-phase views for primary readability acceptance, then ensure late anisotropic squash/stretch does not create unacceptable new collisions or flashes. At.95 nominal alpha50% can still be visually informative; it is not equivalent to full-opacity review.

Uncertainty: normalized t and intermediate stores are float32 with x87 arithmetic between stores. c90/c80 are not exact decimal0.9/0.8. The exact17A630 conversion/rounding, random low-byte color, final GPU channel convention, blend, sampling, viewport raster coverage and actual frame schedule are not proven by these slices. Rounded sample values above deliberately do not claim bit-identical final pixels. Existing source/actual009 byte-equality checks apply; no new runtime test, UI access, artwork, native or ISO was created.
