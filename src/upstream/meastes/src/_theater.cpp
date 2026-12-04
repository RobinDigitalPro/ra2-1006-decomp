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

#include "_theater.h"


/***************************************************************************
**	These are the names of the theaters.
*/
TheaterDataType const Theaters[THEATER_COUNT] = {
	{ "TEMPERATE", "Name:Temperate", "TEMPERAT", "ISOTEMP", "TEM", "MMT", "T", 1.0f, 1.6f, 1.0, -1, 0 },	// RA2: string table name, marble madness extension, letter and the four values after them
	{ "SNOW", "Name:Snow", "SNOW", "ISOSNOW", "SNO", "MMS", "A", 0.8f, 1.1f, 0.75, -1, 0 },
	{ "URBAN", "Name:Urban", "URBAN", "ISOURB", "URB", "MMU", "U", 1.0f, 1.6f, 1.0, 0, 0 }		// RA2
};
