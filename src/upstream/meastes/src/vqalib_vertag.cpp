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
#include "vqalib/vqaplayp.h"

#ifdef __WATCOMC__
#define DEVNAME "Watcom"
#elif __BORLANDC__
#define DEVNAME "Borland"
#elif _MSC_VER
#define DEVNAME "MSVC"
#else
#define DEVNAME "???????????"
#endif

#if _MSC_VER >= 1200
#undef VQA_DATE
#define VQA_DATE "Jun  6 2001 16:25:28" // RA2: the library's own build time (vqalib_task.cpp's version string)
#endif

char VerTag[] = { "$VER$" VQA_IDSTRING " " DEVNAME " (" VQA_DATE ")" };
char ReqTag[] = { "$REQ$" VQA_REQUIRES };
