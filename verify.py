from pxr import Plug, Usd, Sdf, Kind
import os
Plug.Registry().RegisterPlugins(os.path.abspath("dst"))

# 1. schema types registered?
reg = Usd.SchemaRegistry()
for n in ["UsdsShot","UsdsSequence","UsdsImageSequence","UsdsGeneration",
          "UsdsElementAPI","UsdsVersionAPI","UsdsFrameRangeAPI",
          "UsdsColorAPI","UsdsControlInputAPI"]:
    assert reg.FindConcretePrimDefinition(n) or reg.FindAppliedAPIPrimDefinition(n), n
print("all 9 schemas registered")

# 2. kinds registered?
print("kinds:", [k for k in Kind.Registry.GetAllKinds() if k in ("show","sequence","shot","element")])

stage = Usd.Stage.Open("example_shot.usda")
assert stage, "stage failed to open"

# 3. built-in API schemas came through the typed schema?
shot = stage.GetPrimAtPath("/SEQ010/SEQ010_0020")
print("shot type:", shot.GetTypeName(), "| applied:", shot.GetAppliedSchemas())
print("  frames:first fallback present:", shot.GetAttribute("usds:frames:first").Get())
print("  stageFirst type:", shot.GetAttribute("usds:frames:stageFirst").GetTypeName())

# 4. fallback values from the schema, never authored in the example
proxy = stage.GetPrimAtPath("/SEQ010/SEQ010_0020/Elements/plate_a/proxy")
print("  proxy missingFramePolicy (unauthored fallback):",
      proxy.GetAttribute("usds:image:missingFramePolicy").Get())

# 5. multiple-apply instances resolved?
gen = stage.GetPrimAtPath("/SEQ010/SEQ010_0020/Elements/gen_sky/generation")
print("generation applied:", gen.GetAppliedSchemas())
for inst in ("depth","style"):
    t = gen.GetAttribute(f"usds:control:{inst}:signal").Get()
    s = gen.GetAttribute(f"usds:control:{inst}:strength").Get()
    src = gen.GetRelationship(f"usds:control:{inst}:source").GetTargets()
    print(f"  control[{inst}] signal={t} strength={s} source={src[0].name}")

# 6. allowedTokens actually enforced in the definition?
d = reg.FindAppliedAPIPrimDefinition("UsdsElementAPI")
print("role allowedTokens:", d.GetPropertyMetadata("usds:element:role","allowedTokens")[:4], "...")

# 7. the agent query the whole thing exists for
print("\n-- what is blocking SEQ010_0020? --")
for t in shot.GetRelationship("usds:shot:requires").GetTargets():
    p = stage.GetPrimAtPath(t)
    st = p.GetAttribute("usds:element:state").Get()
    if st not in ("approved","published"):
        print(f"   {p.GetName():12s} state={st}")

print("\n-- conditioning inventory, queried by INTENT (technique-agnostic) --")
from collections import defaultdict
by_intent = defaultdict(list)
for prim in stage.Traverse():
    for applied in prim.GetAppliedSchemas():
        if not applied.startswith("UsdsControlInputAPI:"):
            continue
        inst = applied.split(":", 1)[1]
        g = lambda p: prim.GetAttribute(f"usds:control:{inst}:{p}").Get()
        by_intent[g("intent")].append(
            (prim.GetParent().GetName(), g("modality"), g("signal"),
             g("polarity"), g("strength"))
        )
for intent in sorted(by_intent):
    print(f"  {intent}:")
    for el, mod, sig, pol, s in by_intent[intent]:
        print(f"      {el:16s} {mod:9s} {sig:22s} {pol:8s} w={s}")
