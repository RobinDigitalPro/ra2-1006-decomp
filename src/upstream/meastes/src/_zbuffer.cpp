/*******************************************************************************
 *                                O P E N  T S
 *******************************************************************************
 * SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright 2025 Electronic Arts Inc.
 * Copyright 2026 OpenTS contributors
 *
 * Contains material derived from Electronic Arts source code.
 * Modified by OpenTS contributors, 2026.
 * EA's GPLv3 Section 7 additional terms and supplemental warranty
 * disclaimers apply; see LICENSE.md.
 ******************************************************************************/

#include "always.h"
#include "_zbuffer.h"

ZGradStruct ZGradients[ZGRAD_COUNT] = {
	{+1, +1, +1, +1, -1, true},	 /// ZGRAD_GROUND
	{+2, +3, +2, +3, -1, true},	 /// ZGRAD_45DEG
	{+1, +3, +1, +3, +1, false}, /// ZGRAD_90DEG
	{+1, +1, -1, -1, -1, true}	 /// ZGRAD_135DEG
};

ZBuffer * DepthBuffer;
