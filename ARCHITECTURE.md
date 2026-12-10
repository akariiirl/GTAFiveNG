# Architecture

Exterior YBN scope (2026-12-10): `selected_region.py` selects active collision
resources by actual world bounds, while excluding archives with an `interiors`
path segment and `ma@` collision basenames. The current converter transforms
internal YBN composites but has no verified exterior placement transform for
interior archive collision. Unmapped source objects remain diagnostic and are
not removed. This policy has not yet been validated against the user's reported
in-game wall.

The pipeline is a local, read-only prototype for a subset of GTA V Legacy, not a complete island converter. Source and output are separate from installed games.

1. `src/AssetReader` uses the pinned external CodeWalker.Core checkout to read GTA archives and keys from a user's local installation. It inventories resources and exports selected YMAP/YTYP/YDR/YDD/YFT/YBN/YTD data as XML and DDS into `generated/source`. Filters match resource names; `@report.json` uses missing names. A file fingerprint cache and temporary-file replacement are implemented, but cache completeness still needs validation. Errors are logged locally.
2. `src/convert.py` reads exported resources, selects a region around a GTA XY center, transforms positions and inverse placement quaternions into translated Z-up coordinates, generates Collada visual shapes and separate collision shapes, resolves basic materials/textures, and writes a BeamNG level plus a conversion report. `src/primitives.py` supplies rounded collision geometry. Export coverage, materials, asset resolution and LOD remain incomplete.
3. `src/validate_surfaces.py` samples visual road triangles against collision heights; this is a diagnostic rather than exhaustive coverage or a driving test. Python unit tests cover selected geometry and texture behavior.
4. `src/package.py` validates generated level references, writes a deterministic ZIP to a new path, checks ZIP integrity and emits a manifest. Structural success does not prove appearance or physics. `tools/launch_test.ps1` launches a local Steam BeamNG install with an isolated profile and `src/lsf_validation.lua` telemetry; its paths are machine-specific.

Data boundaries: tracked project source and documents are portable; `vendor/CodeWalker` must be restored separately, while `generated/`, `builds/`, game files and game-derived assets remain local and ignored. Reports inside generated directories also stay local; PROJECT_STATUS.md carries a short non-asset summary. LICENSES.md covers the relevant distribution constraints.

Terrain materials (2026-11-17): original YDR terrain meshes retain GTA vertices,
elevations, UV coordinates and YBN collision. `terrain.py` uses GTA Colour1 green
and blue weights, following the pinned CodeWalker terrain shader's four-layer
selection, to select a source diffuse texture per triangle. `convert.py` uses
this for new cell conversions. `terrain_package.py` applies it to existing
streamed ZIPs using only unambiguous active YDR XML and scoped texture bindings;
it copies all scene placement, collision and cell manifests unchanged. The
ordinary BeamNG material approximates the blend by choosing one dominant layer
per triangle. It does not reproduce four-layer interpolation or masked shader
variants exactly. No TerrainBlock or synthetic height field is introduced.

Terrain update (2026-11-17): dominant-layer choice integrates the bilinear GTA
vertex colour weights across each triangle. Where an archetype has no texture
dictionary, exact four-layer shader/sampler matches in the same prepared source
folder may supply textures only when all matching donor content hashes agree.
Ambiguous or missing bindings remain diagnostic. This improves source-texture
coverage without changing cell membership, terrain geometry or collision.

Cloud additions (2026-11-16): `dependencies.py` indexes flat exported YDR/YFT XML,
resolves basic YTYP `name` → `assetName` aliases, and reports ambiguous names and
unresolved aliases in `dependency_resolution`. It deliberately does not guess
archive precedence. Duplicate standalone drawable names now remain unresolved
instead of silently selecting a filename. The resolver API supports explicit
filename overrides; the converter CLI does not yet expose them. YDD members,
hash-only references and scoped texture inheritance still need implementation.
`region.py` adds immutable content-addressed whole-region builds and verified cache
reuse around the existing converter/package/map functions. No runtime streaming,
LOD generation, geographic chunks or shared-asset packaging is implemented.

Issue #2 additions: `planning.py` emits deterministic exported-source chunk/dependency
plans. `chunks.py` models resource residency by SHA-256, with shared references and
atomic transitions bounded by staged/retained payload size. Loading a new chunk may
require headroom for the previous chunk during staging; callers can unload first.
A loader's own temporary memory is outside this bound. Visibility and LOD policies
are pure functions for later integration; no BeamNG streaming hooks are installed.

`TextureCatalog` now connects opt-in scoped TXD policy to actual material/texture
packaging. Default conversion still uses flat DDS exports. Explicit asset-to-TXD
policy overrides YTYP fields; conflicting equal-priority YTYP dictionary definitions
remain unresolved. Parent dictionary traversal and source-relative texture targets
prevent collisions between same-named textures. Extracting this policy from the
installed game's active mount metadata remains deferred integration work.

`selection.py` centralizes radius/bbox validation, membership and coordinate frame.
`selection` in conversion reports is authoritative; legacy reports fall back to
origin/radius. Box builds select whole placements, translate about the midpoint,
and preserve the prior collision-by-visual-extent policy. Cache IDs distinguish
boxes from circles even with equal centers and circumscribed radii.

`resource_cache.py` adds opt-in persistent drawable conversion reuse under a region
workspace. Hash keys cover source XML/member, name, available texture bindings,
pipeline source and NumPy version. Verified immutable JSON entries hold mesh arrays
and replayable material/texture/diagnostic effects; no pickle is used. Atomic
no-clobber publication protects interrupted/concurrent writes. Packaging stays
self-contained; cached/uncached synthetic packages match byte-for-byte. This is
conversion CPU reuse, not runtime resource sharing or bounded-memory processing.

`extraction.py` bridges exported region metadata and inventory to exact reader tasks.
The native task protocol has source-only validation independent of game keys.
Task-mode exports use SHA-derived path prefixes, per-resource DDS directories and
verified receipts. Archive priorities/parent TXDs require explicit supplied policy;
collision selection requires inventory bounds. Native inventory currently only
provides names/sizes, so collision bounds stay unknown by default. The Python adapter
verifies receipts and builds scoped texture policy; it does not decode archives.

Shared collision entries retain world-space geometry and translate on replay, so
neighboring origins share conversion work. Texture cache metadata references
verified content-addressed binary payloads. Warm texture publication streams rather
than materializing output bytes in Python. Optional repair quarantines corrupt
metadata/payloads; no old build is overwritten. Mesh JSON still loads in full.

`batch.py` coordinates canonical region selections using shared caching, persists
completion state and publishes an immutable batch index of geographic chunks,
package hashes and art hashes shared across regions. Packages retain self-contained
assets and the fixed legacy level ID; simultaneous installation is unsupported.
`package.py` now streams files/hashes with bounded I/O buffers instead of reading
whole files/ZIPs into Python bytes. ZIP format bytes remain regression-tested.

`lod.py` supplies experimental deterministic visual clustering for optional preview
DAEs outside `levels/`. Boundary and duplicate-position vertices stay separate;
orientation reversal/empty output falls back. Normals/UVs average within clusters;
this is not a topology or texture-quality guarantee. Collision limits reject,
never silently decimate/drop physics. Default packages and detail selection are
unchanged. CI publishes only allowlisted maps from original synthetic test fixtures.

Experimental runtime streaming (2026-11-17): a separate local package keeps the
47-cell art library and stores per-256 m-cell object manifests. `src/lsf_stream.lua`
starts with an empty geometry scene, creates nearby `TSStatic` objects under a
frame budget, counts shared-object references, deletes unneeded cells, and
reloads collision. It uses measured player-position changes for lookahead and
pauses before an unready cell. The 20,000-object cap evicts nonrequested cells
before blocking a needed neighbor. BeamNG tests verified a short cross-cell
drive, scene-object deletion, and partial physical-memory recovery. Unloaded
world map imagery, distant LOD, long/high-speed drives, and VRAM recovery remain
unverified; the preserved static package is the rollback. See the dated status
and `docs/BEAMNG_EARTH_AUDIT.md`.

An unverified 2026-12-10 controller candidate queues source road visuals before
other scenery, retains collision-first ordering, and commits collision for two
prefetched cells with one reload. The spawn and any approached cell are committed
immediately so their physics remains gated before vehicle entry. A missing grid
cell remains a deliberate safety stop. The controller logs hold reason and
post-reload frame time; neither a wall fix nor smoother driving is established
until an actual BeamNG crossing test.

Collision composition (2026-11-17): `compose.py` groups a hidden collision object
by its original exported source identifier and non-positional object properties.
It reuses a canonical shape only when the remaining Collada XML, including
triangle indices/winding and material bindings, matches exactly and every
ordered world-space vertex differs by at most 0.00002 m. Nonmatching or
uncertain geometry stays separate. The policy does not infer GTA archive
precedence or remove a divider merely because its name repeats.
