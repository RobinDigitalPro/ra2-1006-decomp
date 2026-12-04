# Source and dependency provenance

Authored project tools use the repository
GPL-3.0-or-later license; retain LICENSE, LICENSE.md and all dependency notices. Canonical
recovered C/C++ in root `src/` and `include/` is reconstructed from the supplied original target.

**Native ports.** Since the layout move of 2026-11-25 (user decision 2026-11-24/25) the native
ports and the native Yuri's Revenge build live in github.com/meastes/redalert2-modern, which keeps
their provenance (linked libraries, the Win32/DirectX header source, YR glue adoptions) in its own
THIRD_PARTY.md. The entries for the native code removed from this repository are at the tag
`src-final` in this file. This repository keeps the pinned `yr/` copies that redalert2-modern vendors.
This migration makes no new grant of rights in the original game or compiler,
and authorizes no publication. Original executables/assets, instruction-byte
scaffolding, disassembly and proprietary tools remain ignored private inputs.

Provenance for the earlier native reconstruction and ports (OpenRA format readers, YRpp and recomp leads, cnc-ddraw, the RTPatch baseline research) is kept in docs/history/THIRD_PARTY_NATIVE_ERA.md; that code is not in this repository (tag `historical-final`; github.com/meastes/redalert2-modern).

## Public references inspected

Paths under `src/recovered/` in these entries are the earlier tree's, at the tag `src-final`.


- **Electronic Arts Westwood source releases** (read-only shape references,
  see [docs/WESTWOOD_SOURCES.md](docs/WESTWOOD_SOURCES.md)):
  `electronicarts/CnC_Red_Alert` commit `0dc09bb1d6188d1ec79ab4765b22a48b75ffee32`,
  `electronicarts/CnC_Renegade` commit `3e00c3a1b97381bb28be89a35b856375e0629a08`,
  `electronicarts/CnC_Tiberian_Dawn` commit `e0d372dc582c053a699114942b984dad0457f9b3`.
  GPL-3.0 with EA's additional terms (section 7 of each LICENSE.md: no EA trademarks,
  modified versions marked, notice retained), Copyright Electronic Arts Inc. Cloned
  under the ignored `private/reference/`. No header, implementation or data was
  incorporated; they supply naming, member-order and idiom hypotheses that are
  verified on the base executable like every other reference.
  Exception (user decision, 2026-11-09): Renegade text may be adopted into `src/` with
  attribution, like TibSun, ra2-decomp and mischa85: an adopted file keeps the SPDX and
  copyright lines and the EA notice, is marked modified, and the commit subject says
  "from Renegade <file>". First use: the Westwood Online API headers `Code/wolapi/`
  (WOLAPI.h, WOLAPI_i.c, chatdefs.h, netutildefs.h, downloaddefs.h; text files only,
  not the DLLs), fetched into the ignored `private/reference/renegade-wolapi-3e00c3a/`.
  Acceptance is unchanged.

- **electronicarts/CnC_Generals_Zero_Hour** (commit `0a05454d85`, file `GameText.cpp` last changed in
  `3d0ee53a05`, 2025-02-27): GPL-3.0 with EA's section 7 additional terms, Copyright Electronic Arts Inc.
  Exception (user decision, 2026-11-23, given in the owner session): `GameText.cpp` may be adopted with
  attribution on the same terms as Renegade (SPDX and copyright lines and the EA notice kept, marked modified,
  commit subject "from Generals GameText.cpp"). Use: the string-table text reader family (strtable
  `Read_Text_File` and its helpers), whose Westwood code Generals carries forward. Fetched into the ignored
  `private/reference/cnc-generals/` with its LICENSE.md. Acceptance is unchanged.

- **TibSun reconstruction** (`OpenTS-Developers/TibSun` commit `dbfbfbfaac40364ce7e1cd8fad7bcade5c6fb0d4`,
  `code/` only; read-only shape reference, see [docs/WESTWOOD_SOURCES.md](docs/WESTWOOD_SOURCES.md)): a community
  source reconstruction of Tiberian Sun GAME.EXE 2.03, not Westwood text. GPL-3.0-or-later plus EA's section 7 terms
  for the parts derived from the Red Alert release. Cloned under the ignored `private/reference/TibSun`. Since 2026-11-06 (user decision) its text may be adopted into
  `src/` and `include/` (headers and MIDL `_i.c` identifier files, listed in `manifests/adopted.csv`) as candidates, adapted to our shared headers; an adopted file keeps the source's SPDX and copyright lines
  (including the EA line where present) and the commit subject says "from TibSun <file>". Acceptance is unchanged.

- **Pinned Yuri's Revenge sources (`yr/`, lane Y1, user decision 2026-11-15)**: `yr/ra2-decomp` is a pinned copy of
  ra2-decomp at `e6d7bf2bf5739863a9d14d08c6d606805f0934fc` (2026-12-02, upstream complete; moved from `5d9f1c00` by ports lane P91, earlier `cb43f59e` by P90, `ac45ee9e` by P81, `8719494` by P64 and `f8d8d53`) (`src/`, `include/`, `COPYING.md`, `LICENSE`, `README.md`
  and the `data/` function map, manifest, names, library and module tables), GPL-3.0-or-later with Electronic Arts'
  section 7 terms on files carrying an EA or OpenTS copyright line; `data/` and the tooling text are MIT. `yr/tibsun`
  is a pinned copy of the OpenTS TibSun archive's headers (`code/**/*.h`, `LICENSE.md`, `README.md`) at
  `dbfbfbfaac40364ce7e1cd8fad7bcade5c6fb0d4`, GPL-3.0-or-later with EA's section 7 terms. Both are copied unchanged
  with every notice kept (`yr/README.md`); the native YR build (redalert2-modern, `tools/update_yr_vendor.sh`)
  vendors them from here and never edits them.
- **ra2-decomp** (`gibbo101/ra2-decomp` commit `6e6f6a1a3430ae9e2b743fe4fe176da2b5ccf661`, 2026-11-07; earlier pins ca9b8ad, 4453ab030; the rebuild tree's later adoptions, up to commit b95420b, are pinned per file in `manifests/adopted.csv`): a matching
  decompilation of Yuri's Revenge gamemd.exe 1.001 built with the same VC6 SP3. Game source in `src/` and `include/`
  GPL-3.0-or-later, Copyright 2026 ra2-decomp contributors, with Electronic Arts' section 7 terms on files carrying an
  EA copyright line (COPYING.md); tooling and data MIT. The maintainer, Luke Gibson (gibbo101), gave the user explicit
  permission to reuse it and contributed 39 twin leads (pull request 1, 2026-11-06; closed 2026-11-09 with 37 accepted).
  Cloned read-only under the ignored `private/reference/ra2-decomp`. Since 2026-11-06 (user decision) functions whose
  RA2 body matches a YR twin may be adopted into `src/` adapted to our headers (their names follow YRpp and must be
  mapped to ours); an adopted file keeps their SPDX and copyright lines and the commit subject says
  "from ra2-decomp <YR address>". Acceptance is unchanged: strict audit and exact whole-file build.
  Adopted 2026-11-24 (lane O73, user decision in the owner session, AGENTS.md exception "revised, binary-derived
  lines"): `src/ra2asm/detproc.asm`, `isoasm.asm` and `winasm.asm` at commit `f70722414a172d30d124b7271a87d55657d259d8`,
  copied unchanged into `asm/ra2asm/` (the earlier tree's copy, `src/recovered/asm/ra2asm/`, is at `src-final`) with their SPDX line, the ra2-decomp copyright and the Electronic
  Arts (GPL section 7 terms) and OpenTS lines; each file's own header marks it as a modified version of the TibSun
  archive's same-named file ("as Red Alert 2 revised it"). Only six procedures are taken from them
  (`tools/original_target/assembly_tools.py` REVISED_ALLOWLIST): Detect_MMX_Availability, Iso_Blit_Asm1 and the four
  Draw_Voxel_*_Normals_ASM routines; each is a TibSun archive procedure with RA2's revisions derived from the binary,
  credited to Reproduced .text only. Listed in `manifests/adopted.csv`. Acceptance is unchanged: each procedure
  is assembled with the pinned MASM and proved against the original at build time.
  Adopted 2026-11-11 (Scout1266, owner ruling under DECISIONS row 24): the member AbstractClass::Is_Techno from
  include/abstract.h:92 (header inline in src/shared/abstract_class.hpp; its COMDAT 0x006F8A70 is emitted by
  UICmnds.cpp); the body is respelled to the out-of-line bytes.
  Adopted 2026-11-14 (lane T1): Next_Key, PaletteSchemeIterator and FUN_00626DA0 from src/palette.cpp at c10706e
  (GPL-3.0-or-later, Copyright 2026 ra2-decomp contributors), adapted to our names as Unknown_00603D50 in
  src/recovered/palette.cpp (RA2 0x00603D50, YR twin 0x00626DA0).

- **mischa85/RedAlert2** (`github.com/mischa85/RedAlert2` commit `5a79accc`, 2026-11-09): a matching decompilation
  of the same RA2 1.006 game.exe (config/ra2-1.006/game.sha256 equals our target), VC6, built on the TibSun archive
  and ra2-decomp. Source GPL-3.0-or-later with Electronic Arts' section 7 terms on files carrying an EA copyright line
  (LICENSE.md); its files carry ra2-decomp and OpenTS copyright lines. Cloned read-only under the ignored
  `private/reference/mischa85-RedAlert2`. Since 2026-11-09 (user decision) its text may be adopted into `src/` with
  attribution: an adopted file keeps its SPDX and copyright lines plus a provenance line naming the commit, and the
  commit subject says "from mischa85 <address>". Acceptance is unchanged: strict audit and exact whole-file build; an
  `__asm` block still needs the TibSun archive citation under the evidenced-inline-asm rule.
  Adopted 2026-11-14 (lane M1, names and comments only, no shape change): from src/credits.cpp at 392e904 the
  CreditClass member names (Credits, Current, IsToRedraw, IsUp, IsAudible, Countdown, AI, Graphic_Logic),
  TabClass::Credits/Draw_Credits_Tab, SidebarClass::IsToRedrawCredits, the globals SidebarSurface and TooltipColor
  (names.csv) and the Westwood comment blocks, in src/recovered/credits.cpp.
  Adopted 2026-11-14 (lane M1, names and comments only): from src/tracker.cpp at 392e904 the twelve tracker list
  names (ObjectPtrTracker ... NeuronPtrTracker, ObjectsToDelete), Detach_From_Command_List, GasSystem,
  AircraftTracker (and its Detach), TacticalMap (names.csv) and the comment blocks, in src/recovered/tracker.cpp.
  Adopted 2026-11-14 (lane M1, names and comments only): from src/winfix.cpp at 392e904 (Renegade/TibSun
  WinFix.CPP) the function, global and parameter names (TreeView_*, read/write_view(s)_*_ini, On_WM_CONTEXTMENU,
  On_WM_MOVING, Make_Identifier, ComboBox_Find_Item_Data, Capture_Or_Release_Mouse, noop,
  WindowsVersionInfo::Version_String, Center_Window_Within_Window (two-window form), Prefetch_Audio_Buffer,
  item_data, VideoModeWidth/Height) and the comment blocks, in src/recovered/winfix.cpp and src/recovered/winfix/.
  Adopted 2026-11-14 (lane M1): from src/movie.cpp at 392e904 (ra2-decomp and OpenTS copyright lines) the
  function, global, parameter and local names (IngameVQ, Movies, Play_Ingame_Movie, Ingame_Movie_Subtitle,
  Stop_Ingame_Movie, Has_Ingame_Movies, Movie_Audio_Resume/Suspend, MovieAudioSuspended, Movie_Create,
  Play_Movie_Simple, SidebarMovieX/Y, HiddenSurface, AlternateSurface, TacticalActive; names.csv) and
  Stop_Ingame_Movie's call of Movie_Audio_Resume in place of its inline copy, in src/recovered/movie.cpp.
  Adopted 2026-11-14 (lane M1, names and comments only): from src/tag.cpp at 392e904 (OpenTS copyright line) the
  globals LogicTags, MapTags, LogicTriggerID (merging the second spelling of 0x00A35D44), MapTriggerID,
  GameActive and ScenarioActive (names.csv) and the function comment blocks, in src/recovered/tag.cpp.
  Adopted 2026-11-15 (lane M1 batch b12, names only): 80 function and global names for placeholder-named
  identifiers, from ra2-decomp's names of byte-identical twins (build/ra2decomp/twins.json) where they exist and
  agree in scope, otherwise from mischa85 config/ra2-1.006/names.csv at 392e904; list in the commit message.
  Adopted 2026-11-15 (lane CB batch g1, names only): about 350 function, global, member and four struct names for
  placeholder-named identifiers in units m-z, from ra2-decomp's names of byte-identical twins (build/ra2decomp/twins.json)
  where they agree in scope, otherwise from mischa85 config/ra2-1.006/names.csv at ec08666 (namespaced names taken without
  the namespace, C names without the leading underscore); the voxel struct and field names from mischa85 include/voxlib.h
  and include/voxdrsys.h (VoxelRenderStruct also TibSun's), Surface slot 16 from include/surface.h; list in the commit message.
  Adopted 2026-11-15 (lane M1 batch b3, comments only): the function comment blocks of src/<unit>.cpp at 392e904
  for radar, msanim, vein, bfiofile2, tiberium, factory, wspudp, msengine, light, gscreen, overlay, scroll,
  dropship, isotile and ipxconn, each file carrying the mischa85 file's licence block and a provenance line.
  Adopted 2026-11-15 (lane M1 batch b4, comments only): the same for droppod, power, nullmgr, ionblast, trigtype,
  trigger, aitrig, smudge, infatype, smudtype, ipxgconn, ccini, dialog, laser, bounce, wspipx, crate, msfont,
  scheme and ddraw.
  Adopted 2026-11-15 (lane M1 batch b5, names only): HouseClass::Blockage and BorrowedTime from src/tag.cpp at 392e904
  (TibSun house.h), by apply_rename member_renames.
  Adopted 2026-11-15 (lane M1 batch b6, comments only): the same for the remaining 119 mischa85 fully matched units
  whose files carry function comments (list in the batch commit message).
  Adopted 2026-11-15 (lane M1 batch u1, names only): parameter names of functions both files define, for 34
  units (list in the commit message), each file carrying a provenance line.
  Adopted 2026-11-15 (lane M1 batch u2, names only): the same for 76 further units.
  Adopted 2026-11-15 (lane M1 batch l1, names only): local-variable names of functions that declare the same
  sequence of local types in both files, for 56 units (list in the commit message).
  Adopted 2026-11-15 (lane M1 batch l2, names only): the same where the local types differ only in spelling
  (typedef against its base type), for 11 units.
  Adopted 2026-11-15 (lane M1 batch p2, names only): 492 function and global names for address-named placeholders
  across 324 units, from ra2-decomp's names of byte-identical twins (scope agreeing) or else mischa85 names.csv.
  Adopted 2026-11-15 (lane M1 batch p3, names only): 18 function names from ra2-decomp's byte-identical twins in units
  without a TibSun/mischa85 counterpart, each name also present in the TibSun archive or mischa85 (YRpp-only names left out).

## The tree (`src/`, `include/`, `asm/`; the rebuild, on main since 2026-11-19 as `rebuild/`, at the root since 2026-11-25)

The rebuild trial (user decision 2026-11-17) is a fresh tree with one source per original unit. Most of its text
is adopted whole-file from **mischa85/RedAlert2** (`github.com/mischa85/RedAlert2`; commits 32ed14c and 6dee74a, as
recorded per file). That project builds on the **TibSun reconstruction** (OpenTS-Developers/TibSun, Electronic Arts
source code released under the GPL), **ra2-decomp** (gibbo101/ra2-decomp) and, for the Westwood Online headers,
**electronicarts/CnC_Renegade**. The licence is GPL-3.0-or-later. Electronic Arts' GPL section 7 additional terms
apply to the files that carry an Electronic Arts copyright line.

- `manifests/adopted.csv` indexes every adopted file: origin, origin commit, origin path and the SHA-256
  of the file as adopted.
- Each adopted file keeps its own SPDX and copyright lines. A file whose origin had no notice got one line naming
  its origin (`src/mono.cpp`).
- `LICENSE.md` is mischa85's LICENSE.md with its first line rewritten to name this repository's recovered source (user, 2026-12-02): the GPL text plus Electronic Arts' section 7
  terms that the adopted files refer to.
- `manifests/provenance.csv` gives the source of each accepted function's text: a (adopted), b (reshaped
  from this repository's main tree) or c (written fresh from the seed and the class layout).
- Acceptance is the main tree's exact standard: every accepted row is checked against the original bytes, and the
  rebuild tree must pass the whole-file exact build.

- **LZO real-time data compression library**, version 0.20 (11 Aug 1996), Copyright (C) 1996 Markus Franz Xaver
  Johannes Oberhumer (http://www.oberhumer.com/opensource/lzo/), GNU Library General Public License version 2 or any
  later version. `src/lzo1x_c.cpp`, `src/lzo1x_d.cpp`, `include/lzoconf.h`, `include/lzo1x.h` and `include/lzo_conf.h`
  (adopted from mischa85/RedAlert2 commit 32ed14c, manifests/adopted.csv); LZO's own notice and author line stay in
  every file.

## Local tooling only

CMake 4.4.4 (BSD-3-Clause), Unicorn 2.1.4 (GPL-2.0, plus dependency notices),
Capstone 5.0.9 (BSD), pefile 2024.8.26 (MIT) and macOS bsdtar/libarchive (BSD)
are build/import/research tools, not linked into the application. Python and its
virtual environment remain local. The temporary research probe used PyCryptodome
3.24.0; it is not required by the checked-in workflow or native reader.

No game content was downloaded. Network downloads comprise public references, Python build/test packages and, with the user's approval, the RA2 1.002-1.004 patch executables and tools named in the private dossiers; game data and patched executables stay in ignored private folders. The recovered source is published at github.com/meastes/redalert2-decomp.


- **RobinDigitalPro/ra2-1001-decomp** (github.com/RobinDigitalPro/ra2-1001-decomp; adopted text taken from commits `bd7e611`
  (AlphaShapeClass::Draw_All 0x41F5E0) and `b389f3b` (CellClass::Draw_Shroud_Or_Fog_Shape 0x474260), recorded per
  function in manifests/provenance.csv; cloned 2026-11-25 into the ignored `private/reference/robin-ra2-1001-decomp/`): a byte-matching rebuild of Red Alert 2 GAME.EXE 1.001, GPL-3.0-or-later with
  Electronic Arts' section 7 terms. Exception (user decision, 2026-11-25, in the owner session): its text may be adopted
  with attribution like ra2-decomp and mischa85 (SPDX and copyright lines kept, marked modified, provenance recorded).
  Cautions: its baseline is an old repack with no-CD patches, so disc-check functions are patch deltas, not original
  code; part of its text descends from mischa85/RedAlert2 and from this repository, so it is not independent evidence
  where it does; its match counts are its own claims. Acceptance is unchanged. Notes repository
  RobinDigitalPro/ra2-decomp-help (MIT) is read as a reference only.
