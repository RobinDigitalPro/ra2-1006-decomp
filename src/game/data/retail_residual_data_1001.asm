; SPDX-License-Identifier: GPL-3.0-or-later
; Selected declarations and original label comments from RobinDigitalPro/ra2-1001-decomp
; at 23ce71aa8e2a8c6aa913d70f0a71a5af4b34f5cb, src/game/data/retail_residual_data.asm.
; Upstream transcribed these partial scalars from a personal 1.001 GAME.EXE.
; metadata/game-residual-brackets.tsv places each complete label in 1.006 using
; two independently named neighbours. The packed offsets below are not image RVAs.

.386
.model flat
option casemap:none

.data

; level-2 1.001: DATA FALLBACK record 11 0x386f5c-0x386f5e verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_7?$DynamicVectorClass@PAVAlphaShapeClass@@@@6B@ at RVA 0x386f68.
; The 60 x 30 AlphaShape mask ends at RVA 0x386f58, before this run.
PUBLIC _RetailResidual11
_RetailResidual11 db 0FEh, 00h, 00h

; level-2 1.001: DATA FALLBACK record 12 0x386f60-0x386f62 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_7?$DynamicVectorClass@PAVAlphaShapeClass@@@@6B@ at RVA 0x386f68.
; The 60 x 30 AlphaShape mask ends at RVA 0x386f58, before this run.
PUBLIC _RetailResidual12
_RetailResidual12 db 0FEh, 00h, 00h

; level-2 1.001: DATA FALLBACK record 34 0x389860-0x389862 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _?MAPPACK5@?M@??Write_INI@DisplayClass@@QAEXAAVCCINIClass@@@Z@4QBDB at RVA 0x38985c.
PUBLIC _RetailResidual34
_RetailResidual34 db 05h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 82 0x38bbcc-0x38bbce verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _ONE_RAD at RVA 0x38bbc0.
PUBLIC _RetailResidual82
_RetailResidual82 db 08h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 83 0x38bbd0-0x38bbd2 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _ONE_RAD at RVA 0x38bbc0.
PUBLIC _RetailResidual83
_RetailResidual83 db 07h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 84 0x38bbd4-0x38bbd6 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_7DSurface@@6B@ at RVA 0x38bbe4.
PUBLIC _RetailResidual84
_RetailResidual84 db 07h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 85 0x38bbd8-0x38bbda verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_7DSurface@@6B@ at RVA 0x38bbe4.
PUBLIC _RetailResidual85
_RetailResidual85 db 07h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 86 0x38bbdc-0x38bbde verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_7DSurface@@6B@ at RVA 0x38bbe4.
PUBLIC _RetailResidual86
_RetailResidual86 db 07h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 99 0x38dcb8-0x38dcba verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _RetainedNavalMinimumWaterCells at RVA 0x38dcbc.
; Separate from the three identified naval constants at RVAs 0x38dcbc through 0x38dcc7.
PUBLIC _RetailResidual99
_RetailResidual99 db 64h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 103 0x38dcc8-0x38dccc verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _RetainedNavalCandidateLimit at RVA 0x38dcc4.
; Separate from the three identified naval constants at RVAs 0x38dcbc through 0x38dcc7.
PUBLIC _RetailResidual103
_RetailResidual103 db 03h, 00h, 00h, 00h, 06h

; level-2 1.001: DATA FALLBACK record 123 0x390c00-0x390c02 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _?_count_maximum@?1??Build_Neighbor_Region_Mask@MapRegionClass@@QAEIABVCell@@AA_NHM@Z@4NB at RVA 0x390bf8.
; In the map-generation scalar region. Equal folded immediates do not identify a source declaration.
PUBLIC _RetailResidual123
_RetailResidual123 db 02h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 124 0x390c04-0x390c06 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _?_count_maximum@?1??Build_Neighbor_Region_Mask@MapRegionClass@@QAEIABVCell@@AA_NHM@Z@4NB at RVA 0x390bf8.
; In the map-generation scalar region. Equal folded immediates do not identify a source declaration.
PUBLIC _RetailResidual124
_RetailResidual124 db 02h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 125 0x390c08-0x390c0a verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _?_count_maximum@?1??Build_Neighbor_Region_Mask@MapRegionClass@@QAEIABVCell@@AA_NHM@Z@4NB at RVA 0x390bf8.
; In the map-generation scalar region. Equal folded immediates do not identify a source declaration.
PUBLIC _RetailResidual125
_RetailResidual125 db 02h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 126 0x390c0c-0x390c0e verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _MapStartPointAttemptLimit at RVA 0x390c20.
; In the map-generation scalar region. Equal folded immediates do not identify a source declaration.
PUBLIC _RetailResidual126
_RetailResidual126 db 02h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 127 0x390c10-0x390c12 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _MapStartPointAttemptLimit at RVA 0x390c20.
; In the map-generation scalar region. Equal folded immediates do not identify a source declaration.
PUBLIC _RetailResidual127
_RetailResidual127 db 02h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 128 0x390c14-0x390c16 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _MapStartPointAttemptLimit at RVA 0x390c20.
; In the map-generation scalar region. Equal folded immediates do not identify a source declaration.
PUBLIC _RetailResidual128
_RetailResidual128 db 02h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 129 0x390c18-0x390c1a verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _MapStartPointAttemptLimit at RVA 0x390c20.
; In the map-generation scalar region. Equal folded immediates do not identify a source declaration.
PUBLIC _RetailResidual129
_RetailResidual129 db 02h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 130 0x390c1c-0x390c1e verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _MapStartPointAttemptLimit at RVA 0x390c20.
; In the map-generation scalar region. Equal folded immediates do not identify a source declaration.
PUBLIC _RetailResidual130
_RetailResidual130 db 02h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 132 0x390c24-0x390c26 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _MapStartPointAttemptLimit at RVA 0x390c20.
; In the map-generation scalar region. Equal folded immediates do not identify a source declaration.
PUBLIC _RetailResidual132
_RetailResidual132 db 03h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 140 0x390c70-0x390c72 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _?_land_chunk@?1??Seed_Land_Type2@MapGeneratorClass@@QAEXXZ@4NB at RVA 0x390c68.
; In the map-generation scalar region. Equal folded immediates do not identify a source declaration.
PUBLIC _RetailResidual140
_RetailResidual140 db 0Ah, 00h, 00h

; level-2 1.001: DATA FALLBACK record 141 0x390c74-0x390c76 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _?scale@?1??Get_Spread_Score@MapGeneratorClass@@QBENABVCell@@0H@Z@4MB at RVA 0x390c7c.
; In the map-generation scalar region. Equal folded immediates do not identify a source declaration.
PUBLIC _RetailResidual141
_RetailResidual141 db 01h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 142 0x390c78-0x390c7a verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _?scale@?1??Get_Spread_Score@MapGeneratorClass@@QBENABVCell@@0H@Z@4MB at RVA 0x390c7c.
; In the map-generation scalar region. Equal folded immediates do not identify a source declaration.
PUBLIC _RetailResidual142
_RetailResidual142 db 02h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 143 0x390c88-0x390c88 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _?_step_weight@?1??Get_Spread_Score@MapGeneratorClass@@QBENABVCell@@0H@Z@4MB at RVA 0x390c84.
; In the map-generation scalar region. Equal folded immediates do not identify a source declaration.
PUBLIC _RetailResidual143
_RetailResidual143 db 01h

; level-2 1.001: DATA FALLBACK record 153 0x390ce8-0x390cef verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _?rough@?1??Seed_Vegetation@MapGeneratorClass@@QAEXXZ@4NB at RVA 0x390cf0.
; In the map-generation scalar region. Equal folded immediates do not identify a source declaration.
PUBLIC _RetailResidual153
_RetailResidual153 db 0Ah, 00h, 00h, 00h, 00h, 00h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 156 0x390d38-0x390d3a verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _MapRuralSiteAttemptLimit at RVA 0x390d40.
; In the map-generation scalar region. Equal folded immediates do not identify a source declaration.
PUBLIC _RetailResidual156
_RetailResidual156 db 07h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 157 0x390d3c-0x390d3e verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _MapRuralSiteAttemptLimit at RVA 0x390d40.
; In the map-generation scalar region. Equal folded immediates do not identify a source declaration.
PUBLIC _RetailResidual157
_RetailResidual157 db 05h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 168 0x3914a0-0x3914a2 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_C@_07LMLG@Courier?$AA@ at RVA 0x3914a4.
PUBLIC _RetailResidual168
_RetailResidual168 db 20h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 182 0x392cd8-0x392cda verdict UNKNOWN (no direct reference)
; Nearest named neighbour: __real@8@3feb8637bd05af6c6800 at RVA 0x392ce0.
PUBLIC _RetailResidual182
_RetailResidual182 db 32h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 185 0x392f18-0x392f1a verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_7ParticleSystemClass@@6BINoticeSource@@@ at RVA 0x392f20.
PUBLIC _RetailResidual185
_RetailResidual185 db 0Ch, 00h, 00h

; level-2 1.001: DATA FALLBACK record 189 0x393638-0x39363a verdict UNKNOWN (no direct reference)
; Nearest named neighbour: __real@4@c004f000000000000000 at RVA 0x39363c.
PUBLIC _RetailResidual189
_RetailResidual189 db 05h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 206 0x397260-0x397262 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _?_shadow@?1??Cell_Shadow@Tactical@@QAEHABVCell@@_N@Z@4QBDB at RVA 0x397264.
; Precedes the 256-byte Cell_Shadow lookup table at RVA 0x397264.
PUBLIC _RetailResidual206
_RetailResidual206 db 06h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 207 0x397364-0x397366 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_7?$DynamicVectorClass@UDirtyAreaStruct@@@@6B@ at RVA 0x39736c.
; Follows the exclusive end of the 256-byte Cell_Shadow lookup table at RVA 0x397364.
PUBLIC _RetailResidual207
_RetailResidual207 db 03h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 213 0x3979d8-0x3979da verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_7TechnoClass@@6BINoticeSource@@@ at RVA 0x3979fc.
; Within eight unassigned DWORD-sized slots after the 32 BodyShape entries. The vtable locator starts at RVA 0x3979f8.
PUBLIC _RetailResidual213
_RetailResidual213 db 07h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 214 0x3979dc-0x3979de verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_7TechnoClass@@6BINoticeSource@@@ at RVA 0x3979fc.
; Within eight unassigned DWORD-sized slots after the 32 BodyShape entries. The vtable locator starts at RVA 0x3979f8.
PUBLIC _RetailResidual214
_RetailResidual214 db 10h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 215 0x3979e0-0x3979e0 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_7TechnoClass@@6BINoticeSource@@@ at RVA 0x3979fc.
; Within eight unassigned DWORD-sized slots after the 32 BodyShape entries. The vtable locator starts at RVA 0x3979f8.
PUBLIC _RetailResidual215
_RetailResidual215 db 0FEh

; level-2 1.001: DATA FALLBACK record 216 0x3979e2-0x3979e4 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_7TechnoClass@@6BINoticeSource@@@ at RVA 0x3979fc.
; Within eight unassigned DWORD-sized slots after the 32 BodyShape entries. The vtable locator starts at RVA 0x3979f8.
PUBLIC _RetailResidual216
_RetailResidual216 db 0FFh, 0FFh, 0FFh

; level-2 1.001: DATA FALLBACK record 217 0x3979e6-0x3979f2 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_7TechnoClass@@6BINoticeSource@@@ at RVA 0x3979fc.
; Within eight unassigned DWORD-sized slots after the 32 BodyShape entries. The vtable locator starts at RVA 0x3979f8.
PUBLIC _RetailResidual217
_RetailResidual217 db 0FFh, 0FFh, 0FDh, 0FFh, 0FFh, 0FFh, 0F2h, 0FFh, 0FFh, 0FFh, 32h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 218 0x3979f4-0x3979f7 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_7TechnoClass@@6BINoticeSource@@@ at RVA 0x3979fc.
; Within eight unassigned DWORD-sized slots after the 32 BodyShape entries. The vtable locator starts at RVA 0x3979f8.
PUBLIC _RetailResidual218
_RetailResidual218 db 0ECh, 0FFh, 0FFh, 0FFh

; level-2 1.001: DATA FALLBACK record 222 0x398240-0x398242 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_7TerrainClass@@6BIRTTITypeInfo@@@ at RVA 0x398248.
; One of two adjacent DWORD-sized slots. Both match a folded damage constant, leaving the original declaration ambiguous.
PUBLIC _RetailResidual222
_RetailResidual222 db 64h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 229 0x398c54-0x398c56 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ?INI_NAME@UnitClass@@0QBDB at RVA 0x398c50.
PUBLIC _RetailResidual229
_RetailResidual229 db 10h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 230 0x3995b8-0x3995b8 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: __real@8@3ffbccccccccccccd000 at RVA 0x3995b0.
PUBLIC _RetailResidual230
_RetailResidual230 db 05h

; level-2 1.001: DATA FALLBACK record 237 0x39a158-0x39a15e verdict UNKNOWN (no direct reference)
; Nearest named neighbour: _ONE_RAD at RVA 0x39a150.
PUBLIC _RetailResidual237
_RetailResidual237 db 0C0h, 30h, 0Ch, 03h, 1Ch, 00h, 00h

; level-2 1.001: DATA FALLBACK record 238 0x39a160-0x39a162 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_7WDTTerritory@@6B@ at RVA 0x39a168.
PUBLIC _RetailResidual238
_RetailResidual238 db 2Dh, 00h, 00h

; level-2 1.001: DATA FALLBACK record 347 0x3b829c-0x3b829c verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_R0?AV?$VectorClass@USubzoneConnectionStruct@@@@@8 at RVA 0x3b82a0.
; Low byte of the aligned four-byte value 1 preceding the _astar RTTI contribution.
PUBLIC _RetailResidual347
_RetailResidual347 db 01h

; level-2 1.001: DATA FALLBACK record 429 0x3cb66c-0x3cb66c verdict UNKNOWN (no direct reference)
; Nearest named neighbour: __access_max at RVA 0x3cb658.
; Low byte of one of five consecutive DWORDs between __access_max and __urban_max. The owning biome setting remains unknown.
PUBLIC _RetailResidual429
_RetailResidual429 db 64h

; level-2 1.001: DATA FALLBACK record 430 0x3cb670-0x3cb670 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: __urban_max at RVA 0x3cb680.
; Low byte of one of five consecutive DWORDs between __access_max and __urban_max. The owning biome setting remains unknown.
PUBLIC _RetailResidual430
_RetailResidual430 db 64h

; level-2 1.001: DATA FALLBACK record 431 0x3cb674-0x3cb674 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: __urban_max at RVA 0x3cb680.
; Low byte of one of five consecutive DWORDs between __access_max and __urban_max. The owning biome setting remains unknown.
PUBLIC _RetailResidual431
_RetailResidual431 db 64h

; level-2 1.001: DATA FALLBACK record 432 0x3cb678-0x3cb678 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: __urban_max at RVA 0x3cb680.
; Low byte of one of five consecutive DWORDs between __access_max and __urban_max. The owning biome setting remains unknown.
PUBLIC _RetailResidual432
_RetailResidual432 db 64h

; level-2 1.001: DATA FALLBACK record 433 0x3cb67c-0x3cb67c verdict UNKNOWN (no direct reference)
; Nearest named neighbour: __urban_max at RVA 0x3cb680.
; Low byte of one of five consecutive DWORDs between __access_max and __urban_max. The owning biome setting remains unknown.
PUBLIC _RetailResidual433
_RetailResidual433 db 64h

; level-2 1.001: DATA FALLBACK record 532 0x3d2e7f-0x3d2e83 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ?Dialog_Back_Name@@3PBDB at RVA 0x3d2e84.
; Includes the full DWORD at RVA 0x3d2e80, immediately before the Dialog_Back_Name pointer series.
PUBLIC _RetailResidual532
_RetailResidual532 db 00h, 48h, 00h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 579 0x3dd5d8-0x3dd5da verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_R0?AVSBGadgetClass@SidebarClass@@@8 at RVA 0x3dd5e0.
; Part of an aligned four-byte value after the SideClass type descriptor. Ownership by the descriptor is unproved.
PUBLIC _RetailResidual579
_RetailResidual579 db 02h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 680 0x3e6941-0x3e6946 verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_C@_04MOFI@?$CFs?$CFd?$AA@ at RVA 0x3e693c.
; Between the WINFIX and WINSTUB contributions. Aligned scalar slots occur at RVAs 0x3e6944 and 0x3e6948.
PUBLIC _RetailResidual680
_RetailResidual680 db 00h, 00h, 00h, 01h, 00h, 00h

; level-2 1.001: DATA FALLBACK record 681 0x3e6948-0x3e694b verdict UNKNOWN (no direct reference)
; Nearest named neighbour: ??_C@_0CD@PHED@Focus_Loss?$CI?$CJ?3?5_MouseCaptured?5?$DN?5?$CF@ at RVA 0x3e694c.
; Between the WINFIX and WINSTUB contributions. Aligned scalar slots occur at RVAs 0x3e6944 and 0x3e6948.
PUBLIC _RetailResidual681
_RetailResidual681 db 0FFh, 0FFh, 0FFh, 0FFh

END
