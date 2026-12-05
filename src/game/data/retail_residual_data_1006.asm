; SPDX-License-Identifier: GPL-3.0-or-later
; Labelled fallback initializers transcribed from the private Steam 1.006
; reference during reconstruction. Addresses below are RVAs. The scalar
; labels each describe just one byte; surrounding zeroes are layout gaps.
; No declaration here implies recovery of a historical source identifier.

.386
.model flat
.const

; 003A0BC0 dsurface:_ONE_RAD ... 003A0BE4 DSurface vtable.
; Both 1.001 anchors translate by +15000h. DB labels 80 and 81 skip
; byte 003A0BC9 of the slot starting at 003A0BC8.
PUBLIC _DSurfaceBracketByte
_DSurfaceBracketByte db 01h

; 003A3474 InfantryClass::MasterDoControls ... 003A3514 its INoticeSource vtable.
; The 38 four-byte entries end at 003A350C (exclusive). The next slot
; contains this byte; old DB label 112 describes only following bytes.
PUBLIC _AfterInfantryControlsByte
_AfterInfantryControlsByte db 10h

; 003A8D48 revent:_ONE_RAD ... 003A8D58 RadarEventTypes.
; The right shared vtable anchor is at 003A8E6C; the 1.001 anchors
; disagree on translation. RecentRadarEventCells lives separately in BSS.
PUBLIC _BeforeRadarEventTypesByte
_BeforeRadarEventTypesByte db 08h

; 003ADCCC TextLabelClass vtable ... 003ADDA0 strtable:_ISO_TILE_SIZE.
; The txtlabel2.cpp geometry constants end with TabBarHeight at 003ADD84.
; The two shared anchors disagree on the translation from 1.001.
PUBLIC _AfterTabBarHeightByte
_AfterTabBarHeightByte db 0Fh

; 003AFFB0 GUID_D3DCallbacks2 ... 003AFFD0 GUID_D3DCallbacks3 (ddrawi.h).
; GUID 82d4f372-d097-11d0-a9b3-00aa00c0993e. No consumer or public
; SDK symbol has been established. The local name denotes its position.
PUBLIC _BetweenD3DCallbackGuids
_BetweenD3DCallbackGuids db 72h, 0F3h, 0D4h, 82h, 97h, 0D0h, 0D0h, 11h, 0A9h, 0B3h, 00h, 0AAh, 00h, 0C0h, 99h, 3Eh

.data
; 003E632C "Battle" ... 003E6554 "gethostbyname failed! Error code ...".
; The nearby mangler server names and "FirewallDelta" at 003E63DC place
; the byte in the firewall data neighborhood. The two shared string
; anchors produce different translations from 1.001.
PUBLIC _BeforeFirewallDeltaByte
_BeforeFirewallDeltaByte db 05h

END
