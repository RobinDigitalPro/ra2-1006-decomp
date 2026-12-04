// VC6 folds the private names in fly.cpp. Retain the same definitions in retail data.
#define FLY_CONSTANT(name, value) extern "C" const int FlyRetained_##name = value;
#include "fly_retained_constants.inc"
#undef FLY_CONSTANT
