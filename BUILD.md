# Setup, build and test

## Local westward beta checkpoint (2026-12-10)

The experimental 71-cell normal Freeroam ZIP is at
`D:\GTAFiveNG-local\master-integration-20261116\generated\real-integration-01\michael-westward-02\los-santos-michael-westward-71-beta.zip`
on the development PC. It includes automatic Lua cell streaming and a
Michael-house road spawn. It passed offline ZIP CRC and reference checks but
has **not** been loaded or driven in BeamNG. Keep the preserved 47-cell beta
as the playable rollback. Because both packages declare the same level ID,
install only one at a time in a BeamNG profile's `mods` folder. No GTA assets,
ZIP, screenshots, or generated reports belong in Git.

Commands below use PowerShell from the repository root. The tested environment was Windows, GTA V Legacy, BeamNG via Steam, .NET SDK 8.0.428, Python 3.12.14 and NumPy 2.3.5. Cloud/Linux execution of the reader and game integration has not been validated. A fresh checkout has neither game assets nor the ignored dependency checkout, SDK, caches, or builds. Network access is required to restore dependencies.

## Dependencies

Install Git, .NET SDK 8 (8.0.428 was tested), and Python 3 with NumPy (2.3.5 was tested). On Windows, create a project-local Python environment, then use it in place of the machine-specific `tools/python.ps1`:

```powershell
py -3.12 -m venv .venv
./.venv/Scripts/python.exe -m pip install numpy==2.3.5
git clone https://github.com/dexyfex/CodeWalker.git vendor/CodeWalker
git -C vendor/CodeWalker checkout 485d56bec00262ed7fa472261cce7bbc6202b96e
dotnet restore src/AssetReader/AssetReader.csproj
dotnet build src/AssetReader/AssetReader.csproj -c Release --no-restore
./.venv/Scripts/python.exe -m unittest discover -s tests
```

The exact clean setup above is a proposed reconstruction, not yet verified on a fresh machine. CodeWalker.Core references NuGet dependencies including SharpDX 4.2.0; restore may require network access. Existing `tools/python.ps1`, `tools/launch_test.ps1` and `config/project.json` contain this machine's paths. `config/project.json` is descriptive; check code arguments rather than assuming it drives the converter. The Python and build paths above avoid modifying those working scripts.

## Layered ground upgrade for a preserved streamed ZIP

Run `src/terrain_package.py SOURCE_ZIP NEW_ZIP --shared-xml ACTIVE_EXTRACTED_XML --cells-root EXISTING_GENERATED_ROOT --report NEW_REPORT.json` with a Python environment containing NumPy. The cells root may contain `tech_*/cell/prepared-000` folders directly or inside expansion folders. Use a new output path. The tool checks YDR source identity and scoped texture bindings before changing any material, retains original geometry and collision, and writes unresolved bindings to the report. The resulting ZIP requires an integrity check and an actual BeamNG visual/physics test before claiming in-game terrain fidelity.

## Local conversion

For bounds-aware neighborhood expansion from a completed catalog, see
[bounded local corridor execution](docs/CORRIDOR_EXECUTION.md). It reuses the
existing reader, checkpoints and mesh cache in a detached local process.

For a completed catalog blocked by archive ambiguity, see
[CodeWalker selection diagnostics](docs/SELECTION_EVIDENCE.md). This uses a
separate read-only probe and preserves the existing reader receipts and catalog.

Requires a legally obtained local GTA V Legacy installation, sufficient free storage, and .NET/CodeWalker. Replace the example path and choose **new**, empty output directories. Reader's output must be outside the GTA installation. The following recreates the documented small-region workflow, not neighborhood03 exactly:

```powershell
$gta = 'D:/SteamLibrary/steamapps/common/Grand Theft Auto V'
$reader = 'src/AssetReader/bin/Release/net8.0/AssetReader.dll'
$source = 'generated/source-new'
foreach ($filter in @('sc1_01','sc1_rd','cityeastrd','globalroads','sc1block01','sc1struc','sc1tram')) {
  dotnet $reader $gta $source $filter
  if ($LASTEXITCODE -ne 0) { throw "Reader failed for $filter" }
}
./.venv/Scripts/python.exe src/convert.py --source $source --output generated/new-build
dotnet $reader $gta $source '@generated/new-build/conversion_report.json'
./.venv/Scripts/python.exe src/convert.py --source $source --output generated/new-build-resolved
./.venv/Scripts/python.exe src/validate_surfaces.py generated/new-build-resolved
./.venv/Scripts/python.exe src/package.py generated/new-build-resolved builds/new-checkpoint/los_santos_fazes.zip
```

Review `errors.log`, conversion report and missing assets; reader can log individual extraction failures without failing the entire run. Extraction filters are incomplete and cache invalidation is not fully proven. Packaging refuses an existing ZIP; do not overwrite checkpoints. Reproduction depends on game version and resource availability and is not a promise of byte-identical results.

BeamNG validation requires a local installation and Steam; inspect `tools/launch_test.ps1` and adapt its hard-coded Steam path for the machine before use. It can stop a matching isolated project test instance and overwrite its profile's copied mod; choose a fresh profile. The ZIP and accompanying `.manifest.json` are required. Never target a normal user profile.

## Git and cloud

Review `git status`, `git diff` and `git diff --cached` before committing. `.gitignore` excludes the known large/proprietary paths and common secret types, but cannot detect every asset or secret. Review all staged files and history before creating a **private** GitHub repository; configure a remote only with user approval and never push without it. A cloud environment can develop and run source-only tests after dependencies are installed; conversion or BeamNG validation additionally requires supported runtime, licensed assets and separately configured access. Do not upload game assets, generated builds or credentials to the repository or cloud by default. Back up ignored checkpoints separately where authorized; a Git clone alone cannot restore them.

## Verified Linux cloud setup — 2026-11-16

Python 3.12.14 and .NET SDK 8.0.428 were used on a fresh Linux checkout.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-cloud.txt
MPLCONFIGDIR=/tmp/los-santos-mpl .venv/bin/python -m unittest discover -s tests -v
git clone https://github.com/dexyfex/CodeWalker.git vendor/CodeWalker
git -C vendor/CodeWalker checkout 485d56bec00262ed7fa472261cce7bbc6202b96e
dotnet build src/AssetReader/AssetReader.csproj -c Release
```

Install SDK 8.0.428 first if absent (the official dotnet-install script supports a
user-selected directory). Clean reader restore/build succeeded with zero warnings
and errors. This proves compilation, not Linux archive extraction or key handling.
The pinned Python requirements include transitive dependencies. Tests use stdlib
unittest. CI runs Python tests and a separate reader compilation job; neither
requires game files. The PowerShell Python helper prefers `.venv`, then PATH.

With **local authorized exports**, the new incremental wrapper is:

```bash
.venv/bin/python src/region.py --source generated/source-new --workspace generated/regions-new --center -370 -1330 --radius 220
```

The source and workspace must be separate directories. Outputs are keyed by region
selection, all exported source bytes, all pipeline Python modules and map settings.
Each contains `build/`, `region.zip`, its package manifest, optional progress maps,
and `region-manifest.json`. Cache reuse hashes every output and structurally
validates the level. Tampered or incomplete outputs are preserved and rejected;
use a new workspace to recover. Changed inputs produce a new directory. This is
conservative whole-region rebuilding, not shared extraction or chunk caching.
Do not upload real exports to cloud. Keep using existing local conversion commands
when reproducing old builds. The wrapper does not invoke AssetReader, resolve all
missing resources, choose archive precedence, or provide bounding box selection.

Issue #2 dependency policy: optional `dependency-policy.json` beside exports accepts
`priorities: {"export.ydr.xml": 10}` (larger wins), `overrides: {"asset":
"pack.ydd.xml#member"}`, `txd_parents: {"child": "parent"}`, and
`textures: {"parent": {"texture": "relative-file.dds"}}`. Equal priorities remain
conflicts. `dependencies.texture_lookup` is a scoped lookup API with parent-cycle
and source-escape checks; conversion still uses its legacy flat DDS lookup. Do not
assume this policy is automatically generated from installed DLC metadata.

Read-only extraction planning from exported XML (exclusive output creation):

```bash
.venv/bin/python src/planning.py --source generated/source-new --bbox -500 -1500 -200 -1200 --chunk-size 256 --output generated/plan-new.json
```

Alternatively use `--center X Y --radius R`. The planner returns selected placement
asset names, chunk memberships, resolved export filenames and unresolved names.
`planning.reconcile(plan, source, previous)` verifies task bytes; pending tasks may
be retried by a future archive extraction adapter. It never writes source files.

Compare two existing conversion reports without overwriting earlier evidence:

```bash
.venv/bin/python src/reporting.py generated/build-before generated/build-after generated/comparison-new
.venv/bin/python tools/run_tests.py --output ci-synthetic/test-summary.json
```

Comparisons count resources/triangles, not geographic or gameplay completion.
Source fingerprints appear in the JSON. Progress maps additionally emit
`asset_density.png` (converted placements per bin, with unresolved placements).
CI uploads only original synthetic comparison PNG/JSON and a test-result summary.

Scoped texture conversion is opt-in: set `"scoped_textures": true` in the export
policy, map `asset_txds` from archetype names to dictionary names (or supply YTYP
`textureDictionary` fields), and provide the `textures` and `txd_parents` maps above.
Child dictionaries override parents. Output texture filenames are derived from
source-relative paths so identically named textures in different dictionaries do
not overwrite each other. Missing dictionary metadata stays unresolved; scoped
mode never silently falls back to an unrelated flat DDS. Default mode preserves
existing flat exports. Actual game dictionary metadata extraction remains deferred.

Bounding-box conversion (original GTA metres, inclusive placement coordinates):

```bash
.venv/bin/python src/region.py --source generated/source-new --workspace generated/regions-box --bbox -500 -1500 -200 -1200
```

Use either `--bbox xmin ymin xmax ymax` or `--center X Y --radius R`. Bounds must
have positive width/height. The converter, planner and progress maps share the
same predicate. This selects whole placed assets, not clipped triangles; collision
remains selected against converted visual extents. The level origin is the box
midpoint; its size records box dimensions. The legacy report `radius` is the box's
circumscribed radius for compatibility; `selection.bbox` is authoritative.
Old radius commands and reports remain supported. No archive extraction is added.

Opt-in persistent drawable conversion reuse across neighboring regions:

```bash
.venv/bin/python src/region.py --source generated/source-new --workspace generated/regions-shared --center -370 -1330 --radius 220 --shared-cache
```

The workspace `_shared_drawables/` stores immutable JSON geometry/effect entries,
keyed by source XML/member, archetype, texture bindings, pipeline hashes and NumPy
version. Cache hits replay materials, texture usage and conversion diagnostics.
Changed inputs create new entries; corrupt/conflicting entries fail without being
overwritten. Use a fresh workspace to recover while preserving evidence. Cache
stats appear in region manifests. Real cached geometry is proprietary and must
remain local/ignored. This reduces drawable parsing/conversion, not collision or
texture conversion, and is not a bounded-memory mesh pipeline. Entries load fully.

## Exact extraction task bridge (cloud-tested protocol, real game unverified)

Start with exported YMAP/YTYP seed metadata and `inventory.jsonl` from AssetReader.
The planner cannot locate a world region before placement metadata exists.
Optional `archive_priorities` in seed `dependency-policy.json` maps archive path
prefixes to numeric priority (larger wins); ties stay ambiguous. Parent TXDs require
supplied `txd_parents` evidence. Inventory collision `bounds_xy` permits conservative
bbox overlap; native inventory currently lacks those bounds and reports them unknown.

```bash
.venv/bin/python src/extraction.py --source generated/metadata-seed --inventory generated/inventory.jsonl --bbox -500 -1500 -200 -1200 --plan generated/tasks-new.json
# Only on a PC with authorized game files:
.venv/bin/python src/extraction.py --source generated/metadata-seed --inventory generated/inventory.jsonl --bbox -500 -1500 -200 -1200 --plan generated/tasks-new.json --reader src/AssetReader/bin/Release/net8.0/AssetReader.dll --gta-root YOUR_GTA_ROOT --output generated/extracted-new
```

`--tasks PLAN` makes AssetReader select exact archive paths, recurse installation
archives, scope DDS output per resource, use deterministic XML names and write
SHA-256 output receipts. Resume validates outer archive bytes, reader assembly and
all recorded exports. Outer archive hashes stream once per archive per batch.
Changed/corrupt/incomplete task output is preserved and rejected: select a fresh
output directory. Individual task failures return nonzero; inspect `errors.log`.
Python verifies returned receipts and writes converter-compatible scoped texture
policy. Embedded textures inherit the known external TXD. Existing filter/report
reader commands remain available. No GTA extraction success is claimed in cloud.
CI validates native/Python naming and unsafe-path rejection without loading keys.

Shared cache now also covers world-space collision meshes and normalized DDS data.
Texture hits verify and copy binary payloads in blocks; identical normalized outputs
share a binary payload. `--shared-cache --repair-cache` quarantines corrupt entries
under the cache's `quarantine/` directory before regeneration. Default behavior still
fails on corruption. Repair mode uses a distinct region build signature, preserving
any earlier failed build. Existing converted packages are never repaired in place.

```bash
.venv/bin/python tools/benchmark_cache.py --output generated/cache-benchmark-new.json
```

This small original synthetic DDS benchmark reports cold/warm wall time and traced
Python allocations, not RSS, game performance or a representative full-city load.

## Multi-region batches

Create an original region-spec JSON such as:

```json
[{"center":[-370,-1330],"radius":220},{"bbox":[-500,-1500,-200,-1200]}]
```

```bash
.venv/bin/python src/batch.py --source generated/extracted-new --workspace generated/batch-new --regions config/regions-local.json
```

Selections are canonicalized/deduplicated and run with shared caching. Each region
gets validated deterministic packaging and, by default, its own progress maps.
The batch manifest indexes geographic chunks, region package hashes and shared art
content hashes; state.json records completed work for retry. Repeating a completed
batch verifies/reuses region outputs without rewriting its immutable manifest.
Individual failed partial region builds remain preserved and require a fresh
workspace; successfully completed regions survive a later interrupted batch.
**Packages are independent variants with the same level name. Do not install them
together.** The shared index is for build reuse, not external engine asset references.
Packaging now streams file bytes and ZIP hashing; mesh conversion still loads meshes.

## Experimental LOD previews and collision complexity limits

```bash
.venv/bin/python src/region.py --source generated/extracted-new --workspace generated/preview-new --center -370 -1330 --radius 220 --lod-preview-sizes 2 4 --max-collision-triangles 1000000
.venv/bin/python tools/benchmark_lod.py --output generated/lod-benchmark-new.json
```

Optional LOD previews are written under `build/lod_previews/` with conversion-report
statistics. They are excluded from the ZIP and never simplify physics or change
engine detail selection. Vertex clustering preserves boundary and duplicate-position
seam vertices, averages attributes, and falls back on orientation reversal/empty
output. It does not prove topology/UV fidelity or surface error; inspect before any
future engine integration. Cell sizes must be increasing, finite and positive.
Collision limits reject a build before writing an over-budget collision shape/ZIP,
with `collision_budget.json`; they do not truncate physics or bound the memory used
to decode a single collision resource. Default conversion remains unchanged.

## Native metadata bootstrap and collision inventory

```powershell
dotnet src/AssetReader/bin/Release/net8.0/AssetReader.dll $GtaRoot generated/catalog-new --bootstrap
```

No previous XML exports are needed. `bootstrap.json` points to a content-addressed
snapshot containing YMAP/YTYP exports and `inventory.jsonl` for supported resources.
Native YBN bounds conservatively include root/child AABBs under composite transforms.
Archive paths/fingerprints are provenance, not inferred active mount precedence.
Hash-only strings remain diagnostics. Outer archives are hashed once per run; their
content plus reader assembly/resource identity invalidates snapshots. Checkpoints
verify metadata XML before skipping decode. Interrupted runs resume in the same
snapshot; prior snapshots are preserved. Invalid bounds/checkpoints fail rather
than becoming coverage claims. Real installation decoding remains unverified.

Experimental offline single-level composition:

```powershell
.venv/Scripts/python.exe src/compose.py generated/region-a/build generated/region-b/build --output generated/composed-new
```

The composer validates inputs, rebases scene placements/collision vertices to a common
origin, content-deduplicates textures/materials/shapes, gives objects stable identities,
deduplicates matching overlap placements and publishes one `composed.zip`. Geometry
extents populate stable chunk membership, including boundary crossings. Optional
`--origin X Y Z` selects the common origin. Existing composition/source outputs are
never overwritten; changed/incomplete output requires a new destination. Core-output
verification permits later diagnostics/maps. Converter-native identity collision
object transforms are supported; arbitrary scene transforms are rejected. Prior
8-significant-digit mesh exports can retain rounding differences across inputs;
only identical canonical collision shapes deduplicate. No runtime streaming implied.

The exact PC-return setup, one-command dry-run/execution, interruption recovery,
policy diagnostics and isolated launch commands are in `docs/LOCAL_EXECUTION.md`.
The PowerShell entrypoint is `tools/run_local.ps1`; it invokes `local_workflow.py`.

`src/runtime_plan.py` exports a separate experimental prefab/asset tree from a
composed build. See `docs/RUNTIME_EXPERIMENT.md`; no normal package/profile changes.
Pinned Lupa runs source-only Lua adapter mocks in CI, not a BeamNG engine.

The experimental `src/lsf_stream.lua` controller is packaged only by the local,
ignored 47-cell streaming-probe scripts. It reuses an existing composed asset
library, writes cell manifests, and uses a fresh ZIP and isolated BeamNG profile.
Those machine-specific scripts and proprietary ZIPs are not part of this source
repository. The validated probe, CRC receipt, game logs, and limitations are
identified in `PROJECT_STATUS.md`; do not infer streaming success from ZIP CRC
or the older prefab mock tests alone.

The separate 2026-12-10 road-priority/collision-batch ZIP named in
`PROJECT_STATUS.md` is an experimental, locally generated package. Its full ZIP
CRC passed, but its controller has not been exercised in BeamNG. Keep the
preserved beta installed until a focused in-game crossing verifies it.

The local Rockford Hills planner now recognizes original `rdsect` and `rd2sect`
road-section archetype names. Their presence makes the Michael-house cell
eligible for exact extraction planning; it does not by itself verify a drivable
street or permit dropping other unresolved dependencies.
