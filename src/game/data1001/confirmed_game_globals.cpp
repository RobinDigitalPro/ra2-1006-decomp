// Storage for the extern declarations in globals.h. The game reads the
// difficulty pointers in gamedlg.cpp/init.cpp and the low-mode geometry in ldprgmgr.cpp.
extern char const * const Difficulty_Labels[] = { "TXT_EASY", "TXT_NORMAL", "TXT_HARD" };
int LowResWidth = 640;
int LowResHeight = 480;

// techno.cpp passes this mask to Draw_Masked_Dashed_Line. Its two periods
// each cover five drawn and three skipped pixels.
#define ACTION_DASH_PERIOD true, true, true, true, true, false, false, false
extern bool const ActionLineDash[] = { ACTION_DASH_PERIOD, ACTION_DASH_PERIOD };
#undef ACTION_DASH_PERIOD
