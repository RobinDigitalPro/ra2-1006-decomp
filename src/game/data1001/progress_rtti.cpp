// The retail type descriptor spells this class LoadProgressMgr. The source
// class in ldprgmgr.h has one direct INoticeSink base and one override.
// Compile this metadata-only instantiation with /GR. Only its RTTI sections
// and the locator pointer are selected by the placement recipe.
class INoticeSink
{
public:
    virtual bool Unknown_Virtual_0(int, int) = 0;
};

class LoadProgressMgr : public INoticeSink
{
public:
    virtual bool Unknown_Virtual_0(int, int);
};

LoadProgressMgr *CreateLoadProgressRtti()
{
    // An ordinary constructor forces the compiler to emit this vtable and RTTI.
    static LoadProgressMgr progress;
    return &progress;
}

