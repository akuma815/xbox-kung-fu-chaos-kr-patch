"""Scoped authorization gate around the one-line path-adapted sealed builder."""
import build as b
APP=b.R/'workspace/text/translation/nc_intro_iso016_development_selection_001.json'
SHA='2816f48e3bf658e3d47a8cde414f15b701cd76ae341018ca62807296338a47ab'
b.pin(APP,SHA);approval=b.J(APP)
for path,digest in approval['independent_evidence'].items():b.pin(b.R/path,digest)
b.pin(b.W/'build.py','e4ed327e256d6cedc3578b4eac6e73e0c3eb447faaef99ee32a4ab14da0ec107')
b.pin(b.R/'work/next_video_source_rebuild_001/PACKAGE_FREEZE.json','a4f556734e72d007e523973e6aaba3c92ed9b2c29e2d841092a7baffb01c8e28')
# This wrapper only pins additional independently sealed evidence; it cannot alter construction.
b.main()
retired=b.J(b.W/'RETENTION_POLICY.json')['retired_paths']
b.ck(len(retired)==15 and all(not b.pathlib.Path(p).exists() for p in retired),'retired post-build absence')
