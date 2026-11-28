# Movie-grade font candidates 001

## Result

Ten font candidates complete: two styles, the same five fixed working phrases. All fit the existing envelopes, without shortening, line breaks, enlarged bounds, glyph-width transforms or clipped ink. No production selection or human wording/art approval is implied. Only this new directory was written; no native encoding, BC3, TXD, JAM, ISO, install, emulator, GUI or input action occurred.

Exact phrases, in grade order: 초대박 / 뜻밖의 흥행작 / 본전 / 망작 / 비디오 직행.

## Selection evidence

Inspect comparison_consumer.png first, then comparison_consumer75.png. comparison_native.png is a technical native-resolution comparison. Each sheet shows original, Galmuri, Gamja on dark, gray and light backgrounds at the labeled actual pixel sizes. These are not gameplay captures. All five originals and all three comparison sheets were visually reviewed.

Galmuri is the stronger small-size readability candidate. Its squared, regular syllable construction keeps 뜻밖의 흥행작 more distinct at the half-size baseline and at 75%. Its residual tradeoff is a visibly pixel/arcade appearance, not the original angular brush lettering. Dense blocks and dark outline can still merge small counters after reduction. Colossal uses much less horizontal space than the English original because the literal has three Hangul syllables; it was not stretched to fill the old word silhouette.

Gamja has more lively handwritten rhythm, but is rounded and soft rather than angular. The modest fill stroke, gold gradient and edge highlight give it a rounded/puffy appearance; this is a visible departure from the source's cut-metal brush bevel. Its narrower sleeper line has more spare horizontal margin, but its irregular smaller internal strokes become less distinct in the 75% diagnostic, especially 흥행작. Red 비디오 직행 also has noticeably uneven handwritten character heights. It remains readable in these static sheets, but this is not a gameplay-readability pass.

Both preserve gold top-two / green break-even / red-pink bottom-two distinctions. Shared gold gradient does not reproduce every original top-two bevel difference. Neither reproduces the source's individual angled cuts, asymmetric brush edges or dramatic bevel planes. Short Korean phrases occupy less width, especially 본전 and 망작. These are explicit residual appearance differences for a human choice, not reasons to alter the reviewed wording silently.

## Geometry and recipe

Galmuri font sizes: 48 / 48 / 24 / 24 / 24 native px. No extra fill stroke; 2px outline and shadow offsets for 64px-high textures, 1px for 32px-high textures. Direct native rasterization.

Gamja font sizes: 50 / 48 / 29 / 28 / 29 native px. Fill stroke 2px for the top two and 1px for the other three; outline/shadow as above. Integer 4x rasterization followed by exact isotropic 4:1 BOX downsampling, with canvas dimensions divisible by four. No aspect-ratio or advance changes. Sizes are chosen by a bounded descending fit search, not manual repeated artwork iteration. All rejected larger sizes and their exact effect extents are logged.

New masks provide all new text, outline and edge lighting. Palette stops are manually matched to the source's gold/green/red families, not source-photo repaint. The deterministic clean reference zeros RGBA inside each declared envelope and retains every outside pixel, including hidden RGB. Its raw RGBA hashes exactly match the existing plan. New text is composited only inside that envelope.

Galmuri sleeper is the tightest horizontal fit: margins L/T/R/B = 1/3/1/3 native pixels inside [104,4,416,60]. Gamja sleeper = 30/1/31/1. No alpha is clipped at those edges. At native512x64 to consumer256x32 the full sleeper envelope occupies156x28; 75% diagnostic is a192x24 texture (envelope117x21). Lower three textures use native consumer base sizes256x32,128x32,256x32, then192x24,96x24,192x24 for75%. Bilinear sampling is applied to straight-RGBA images through Pillow's RGBA resize, which uses its own alpha handling; final GPU filtering/blending is unknown. Stored LINEAR/wrap is only supporting evidence. The75% size is a bounded diagnostic, not a proven animation keyframe.

## Verification and provenance

verification.json records literal UTF-8 hashes, exact font paths/hashes, Windows Unicode font metadata, embedded OFL text and URL, cmap coverage for every character, nonempty glyph raster checks, source/plan input hashes, renderer hash, all PNG/output hashes, glyph effect bounds, margins and alpha statistics at native/consumer/75% sizes. Embedded license copies are retained separately. Legacy Mac name-record decoding in Galmuri was not used; Windows Unicode name records were decoded without substitution.

Every candidate was freshly rendered twice and its encoded PNG compared byte-for-byte. Two complete runs also produced identical verification.json manifests and every output hash. verify.py rechecks frozen inputs/fonts/output identities, protected RGBA and all margins. Negative hidden-RGB mutation tests detect changed protected pixels in eight cases. The two straight-to-video candidates correctly have no outside-envelope pixels, so no fictional protected-pixel test is claimed. This does not verify future container/header protection.

Run: python render.py (reproduce only this candidate directory); python verify.py (read-only verification). Deprecation warnings from Pillow getdata do not affect the recorded successful checks.

## Remaining gates

Parent/human chooses which style, if either, meets the desired presentation. Wording remains reviewed working text, human_approval=false. BC3 quality, exact protected native block bytes, source/container checks after encoding, locale residency, GPU tint/blend/sampling, all grade animation states and gameplay-background readability remain untested. No release or artwork adoption claim follows from this static candidate comparison.
