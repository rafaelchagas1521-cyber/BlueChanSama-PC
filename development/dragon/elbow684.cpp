// CPU-only NvCloth contact fixture. Feed from elbow684.py, never from the game process.
// No model exports. Read and return floating-point particles through local pipes.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <io.h>
#include <fcntl.h>
#include <foundation/PxVec4.h>
#include <foundation/PxAllocatorCallback.h>
#include <foundation/PxErrorCallback.h>
#include <NvCloth/Callbacks.h>
#include <NvCloth/Factory.h>
#include <NvCloth/Cloth.h>
#include <NvCloth/Solver.h>
#include <NvCloth/Fabric.h>
#include <NvClothExt/ClothFabricCooker.h>
#include <NvClothExt/ClothMeshQuadifier.h>
using namespace physx;
using namespace nv::cloth;
static void expect(bool test) {
    if (!test) { std::fprintf(stderr,"Invalid local NvCloth fixture\n"); std::exit(3); }
}
struct Hooks : PxAllocatorCallback, PxErrorCallback, PxAssertHandler {
    void* allocate(size_t n, const char*, const char*, int) override { return _aligned_malloc(n,16); }
    void deallocate(void* p) override { _aligned_free(p); }
    void reportError(PxErrorCode::Enum code,const char* text,const char*,int) override {
        std::fprintf(stderr,"NvCloth: %s\n",text);
        expect(code <= PxErrorCode::eDEBUG_WARNING);
    }
    void operator()(const char* text,const char*,int,bool&) override {
        std::fprintf(stderr,"NvCloth: %s\n",text); std::exit(2);
    }
};
template<class T> void load(T* p,size_t n) { expect(fread(p,sizeof(T),n,stdin)==n); }
template<class T> Range<const T> view(std::vector<T>& q) { return {q.data(), q.data()+q.size()}; }
int main() {
    _setmode(_fileno(stdin),_O_BINARY);
    _setmode(_fileno(stdout),_O_BINARY);
    uint32_t spec[4]; float cfg[6]; load(spec,4); load(cfg,6);
    const bool backstop=(spec[0] & 0x10000u)!=0;
    spec[0]&=~0x10000u;
    const auto n=spec[0], nt=spec[1], frames=spec[2], caps=spec[3];
    expect(n>10 && n<=16000 && nt<=20000 && frames<=301 && caps<=16);
    std::vector<PxVec4> rest(n), spheres(2*caps);
    std::vector<uint32_t> tri(nt*3), ends(2*caps);
    load(rest.data(),n); load(tri.data(),tri.size());
    for (auto i : tri) expect(i<n);
    for (size_t i=0;i<ends.size();i++) ends[i]=(uint32_t)i;
    Hooks hooks;
    InitializeNvCloth(&hooks,&hooks,&hooks,nullptr);
    Factory* factory=NvClothCreateFactoryCPU();
    expect(factory!=nullptr);
    ClothMeshDesc mesh;
    mesh.points.data=rest.data(); mesh.points.stride=sizeof(PxVec4); mesh.points.count=n;
    mesh.invMasses.data=&rest[0].w; mesh.invMasses.stride=sizeof(PxVec4); mesh.invMasses.count=n;
    mesh.triangles.data=tri.data(); mesh.triangles.stride=3*sizeof(uint32_t); mesh.triangles.count=nt;
    auto* quad=NvClothCreateMeshQuadifier();
    expect(quad && quad->quadify(mesh));
    nv::cloth::Vector<int32_t>::Type types;
    auto* fabric=NvClothCookFabricFromMesh(factory,quad->getDescriptor(),PxVec3(0,0,-981),&types,true);
    expect(fabric!=nullptr);
    auto* cloth=factory->createCloth(view(rest),*fabric); expect(cloth!=nullptr);
    std::vector<PhaseConfig> phase;
    for (size_t i=0;i<types.size();i++) {
        PhaseConfig setup((uint16_t)i);
        if (types[i]==ClothFabricPhaseType::eSHEARING)
            setup.mStiffness=setup.mStiffnessMultiplier=setup.mStretchLimit=cfg[5];
        phase.push_back(setup);
    }
    cloth->setPhaseConfig(view(phase));
    cloth->setGravity(PxVec3(0,0,-981*cfg[0]));
    cloth->setDamping(PxVec3(1.f-std::pow(1.f-cfg[1],10.f/cfg[3])));
    cloth->setSolverFrequency(cfg[2]);
    cloth->setStiffnessFrequency(cfg[3]);
    cloth->setAcceleationFilterWidth((uint32_t)(2*cfg[2]));
    cloth->setFriction(0.1f);
    auto* solver=factory->createSolver(); expect(solver!=nullptr);
    solver->addCloth(cloth);
    for (uint32_t frame=0;frame<frames;frame++) {
        auto motion=cloth->getMotionConstraints(); load(motion.begin(),n);
        if(backstop) {
            auto constraints=cloth->getSeparationConstraints();
            load(constraints.begin(),n);
        }
        if (caps) {
            load(spheres.data(),spheres.size());
            for(auto& sphere:spheres) sphere.w+=cfg[4];
            cloth->setSpheres(view(spheres),0,cloth->getNumSpheres());
            cloth->setCapsules(view(ends),0,cloth->getNumCapsules());
        }
        expect(solver->beginSimulation(1.f/60.f));
        for(int i=0;i<solver->getSimulationChunkCount();i++) solver->simulateChunk(i);
        solver->endSimulation(); expect(!solver->hasError());
        auto p=cloth->getCurrentParticles();
        expect(fwrite(p.begin(),sizeof(PxVec4),n,stdout)==n);
    }
    solver->removeCloth(cloth);
    delete solver; delete cloth; fabric->decRefCount(); delete quad;
    NvClothDestroyFactory(factory);
}
