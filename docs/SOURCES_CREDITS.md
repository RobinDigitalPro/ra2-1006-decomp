# Sources and credits

The C, C++, headers, and assembly in `src/upstream/meastes` are a source export of [meastes/redalert2-decomp](https://github.com/meastes/redalert2-decomp/tree/669d1bcdb89e93c22f0800e9716acfae07bff8b6). Its LICENSE, LICENSE.md and THIRD_PARTY.md cover the upstream contributions and their attribution. UPSTREAM_COMMIT records the revision. Project changes belong in `src/game`.

Upstream attributes 15,109 function texts, covering 71.7% of its catalogued body bytes, directly to [mischa85/RedAlert2](https://github.com/mischa85/RedAlert2/tree/8f715e2685918028a093a57998fb567f11826eec). Consult `metadata/adopted.csv` for file adoption records and `metadata/provenance.csv` for detailed attribution. This percentage describes source provenance and does not measure our build.

The upstream assembly manifest identifies the contributing [OpenTS-Developers/TibSun](https://github.com/OpenTS-Developers/TibSun/tree/dbfbfbfaac40364ce7e1cd8fad7bcade5c6fb0d4) sources. The public catalog metadata under `metadata/upstream` comes from the pinned meastes revision.

The native build port draws on [RobinDigitalPro/ra2-1001-decomp](https://github.com/RobinDigitalPro/ra2-1001-decomp/tree/23ce71aa8e2a8c6aa913d70f0a71a5af4b34f5cb/tools/game_build). Build tools reused from that revision retain their authorship. Original game materials and the Microsoft development tools are supplied separately by the operator. See the upstream notices and the project LICENSE.md for terms.
The five fast-math tables come from the pinned 1.001 project's src/game/asm/fastmathtab.asm (Git blob 60b92ada8f4cf17b81b379c4cae0028014e181fb). All five were separately compared to their 1.006 extents. The SP3 CRT members tzset.obj and strftime.obj are resolved from the operator's licensed LIBCMT.LIB.
The DirectX GUID declarations and the retained data1001 source subset come from RobinDigitalPro/ra2-1001-decomp at 23ce71aa8e2a8c6aa913d70f0a71a5af4b34f5cb. Named SDK/CRT object data is read from the licensed DXGUID, UUID and LIBCMT archives listed by digest in metadata/sdk-data.json. The archives are supplied by the builder.

Three release annotations in upstream C++ refer to metadata/steam_patches.json. The function implementations retain their upstream attribution. The link applies the measured distribution differences after validating the native operands.

## Release-specific data reconstruction

The build and date arrays are declared in globals.cpp. Their field layout is consumed by winstub.cpp. The builder string, build number and UTC date are release metadata. Retail RTTI hierarchy descriptors use freshly compiled records with the checked base count, pointer binding and release ambiguity bit. Some records use independently reconstructed declarations. DirectX identifiers and CRT contributions are derived from named headers, source declarations or pinned archive members as recorded in SDK_CRT.tsv.

The two OwnerDraw asset-name strings come from the earlier reconstruction's LinkGlobals.cpp. Their named uses in 1.006 ownrdraw.cpp identify the pointer slots. The two adjacent unassigned string slots at 0x3ec4a4 and 0x3ec4ac use the same compiled literal as _rtti.cpp's UNKNOWN_RTTI_NAME. They occur between the None label and queue.cpp's DoList diagnostic. Their original symbol identities remain unresolved; the placement is recorded under rule 22.

The bundled src/game/data/retail_residual_data_1001.asm retains 53 selected public declarations and their comments from [RobinDigitalPro/ra2-1001-decomp at 23ce71a](https://github.com/RobinDigitalPro/ra2-1001-decomp/blob/23ce71aa8e2a8c6aa913d70f0a71a5af4b34f5cb/src/game/data/retail_residual_data.asm). metadata/game-residual-brackets.tsv identifies the 53 public assembler labels, their offsets and both named anchors. Two additional bytes after TechnoClass::BodyShape come from sign extension checked against known bytes across eight adjacent slots. These two bytes are reported as inference. The original C++ owner of those slots is unknown.

The six descriptive names in src/game/data/retail_residual_data_1006.asm are local. Their initializers were transcribed from the 1.006 Steam reference under the labelled-data fallback rule. The comments record both neighbors and the limits of the evidence. Neither the original five scalar declarations nor an SDK identifier for the intervening GUID have been established.
