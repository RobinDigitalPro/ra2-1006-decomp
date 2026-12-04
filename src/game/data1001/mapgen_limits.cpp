// Retained read-only map generator values. The native optimizer folds these
// definitions into the uses in mapgen.cpp.
#include "mapgen_limits.inc"

extern "C" const int MapBridgeAttemptLimit = MAP_BRIDGE_ATTEMPT_LIMIT;
extern "C" const int MapInitialMaximumBridgeLength = MAP_INITIAL_MAXIMUM_BRIDGE_LENGTH;
extern "C" const int MapConnectionRegionSizeThreshold = MAP_CONNECTION_REGION_SIZE_THRESHOLD;
extern "C" const int MapRegionConnectionAttemptLimit = MAP_REGION_CONNECTION_ATTEMPT_LIMIT;
extern "C" const int MapNeighborPatchWidth = MAP_NEIGHBOR_PATCH_WIDTH;
extern "C" const int MapNeighborPatchHeight = MAP_NEIGHBOR_PATCH_HEIGHT;
extern "C" const int MapStartPointAttemptLimit = MAP_START_POINT_ATTEMPT_LIMIT;
extern "C" const int MapLandType1AttemptLimit = MAP_LAND_TYPE1ATTEMPT_LIMIT;
extern "C" const int MapLandType2AttemptLimit = MAP_LAND_TYPE2ATTEMPT_LIMIT;
extern "C" const int MapRiverSeedThreshold = MAP_RIVER_SEED_THRESHOLD;
extern "C" const int MapWaterfallPreparationDepth = MAP_WATERFALL_PREPARATION_DEPTH;
extern "C" const int MapWaterfallSeedDepth = MAP_WATERFALL_SEED_DEPTH;
extern "C" const int MapWaterfallPatchDepth = MAP_WATERFALL_PATCH_DEPTH;
extern "C" const int MapLargeRegionCellThreshold = MAP_LARGE_REGION_CELL_THRESHOLD;
extern "C" const int MapStartPointSpreadLimit = MAP_START_POINT_SPREAD_LIMIT;
extern "C" const int MapStartingTiberiumBonus = MAP_STARTING_TIBERIUM_BONUS;
extern "C" const int MapUrbanSiteAttemptLimit = MAP_URBAN_SITE_ATTEMPT_LIMIT;
extern "C" const int MapUrbanAttemptLimit = MAP_URBAN_ATTEMPT_LIMIT;
extern "C" const int MapRuralSiteAttemptLimit = MAP_RURAL_SITE_ATTEMPT_LIMIT;
extern "C" const int MapRuralAttemptLimit = MAP_RURAL_ATTEMPT_LIMIT;
extern "C" const int MapRuralRoadQueueCapacity = MAP_RURAL_ROAD_QUEUE_CAPACITY;
extern "C" const int MapWaypointLightRadius = MAP_WAYPOINT_LIGHT_RADIUS;
