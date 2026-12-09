from pathlib import Path
import json, hashlib, gzip, shutil
src=Path("releases/OZ-ROLE-HINTS-001")
root=Path("web-overlay")
origin="https://0pz.me/"
manifest=json.loads((src/"MANIFEST.json").read_bytes())
def digest(data):return hashlib.sha256(data).hexdigest()
def put(path, data):
    p=root/path
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(data)
def write(path,value):
    put(path,(json.dumps(value,ensure_ascii=False,indent=2)+"\n").encode())
bundle={"schema":"oz.catalog.role-hints.bundle-index.v1","release":manifest["release"],"mappingSha256":manifest["mappingSha256"],"catalogs":{}}
hashes={}
for catalog, record in manifest["catalogs"].items():
    sub=catalog.lower()
    target=Path("app/catalog")/sub/("001" if catalog=="MASTER" else "004")
    idx=json.loads((src/sub/"index.json").read_bytes())
    assert set(record["locales"])==set(idx["locales"]) and len(record["locales"])==18
    # Publish a new versioned local data release. Existing runtime indexes are not changed.
    idx["manifestUrl"]=origin+str(target/"MANIFEST.json")
    idx["releaseManifest"]=idx["manifestUrl"]
    idx["productionDistributionNote"]="Role-hint data release; existing pinned runtime catalogs are unchanged."
    new_manifest={"schema":"oz.role-hints.web-release.v1","release":record["release"],"catalogId":record["catalogId"],"payloadSchema":manifest["payloadSchema"],"sourceMasterSha256":manifest["sourceMasterSha256"],"mappingSha256":manifest["mappingSha256"],"locales":{}}
    for loc, info in record["locales"].items():
        raw=(src/info["fullFile"]).read_bytes()
        gz=(src/info["bootstrapFile"]).read_bytes()
        assert len(raw)==info["fullBytes"] and digest(raw)==info["fullSha256"]
        assert len(gz)==info["bootstrapBytes"] and digest(gz)==info["bootstrapSha256"]
        assert gzip.decompress(gz)==raw
        data=json.loads(raw)
        assert len(data["items"])== (8224 if catalog=="MASTER" else 7625)
        hints={i["id"]:i.get("roleHints") for i in data["items"] if "roleHints" in i}
        assert len(hints)==(5261 if catalog=="MASTER" else 4730)
        full=Path("full")/Path(info["fullFile"]).name
        boot=Path("bootstrap")/Path(info["bootstrapFile"]).name
        put(target/full,raw)
        put(target/boot,gz)
        hashes[str(target/full)]=digest(raw)
        hashes[str(target/boot)]=digest(gz)
        idx["locales"][loc].update(url=origin+str(target/full),gzipUrl=origin+str(target/boot))
        new_manifest["locales"][loc]={**info,"fullFile":str(full),"bootstrapFile":str(boot)}
    write(target/"MANIFEST.json",new_manifest)
    write(target/"index.json",idx)
    alias="master-index.json" if catalog=="MASTER" else "hinted-mainstream-index.json"
    write(Path("taxonomy")/alias,idx)
    bundle["catalogs"][catalog]={"release":record["release"],"indexUrl":origin+"taxonomy/"+alias,"manifestUrl":origin+str(target/"MANIFEST.json")}
write(Path("taxonomy/role-hints-index.json"),bundle)
assert len(hashes)==72
for path, sha in hashes.items():assert digest((root/path).read_bytes())==sha
all_files=[p for p in root.rglob("*") if p.is_file()]
assert len(all_files)==79
assert all(p.relative_to(root).parts[0] in ("app","taxonomy") for p in all_files)
assert all(p.stat().st_size<25*1024*1024 for p in all_files)
print("PASS: 36 catalog editions, 72 exact-hash payloads, 79 web-root files, no runtime or website source files")
