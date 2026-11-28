"""Independent byte-plan verification of both fixed font dictionaries. No producer imports."""
from pathlib import Path
import hashlib
import json
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
SOURCE = "extracted/jam/global_en/global_en.txd"
SOURCE_SHA = "07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194"
NATIVES = {
    "fe_font_simple": "work/simple_expanded_candidate_004/assets/fe_font_simple.native_texture.bin",
    "fe_font_ornate": "work/ornate_expanded_candidate_004/assets/fe_font_ornate.native_texture.bin",
    "fe_font_system": "work/font_expanded_candidates_002/system/fe_font_system.native_texture.bin",
}
ABC = {
    "fe_font_simple": "work/simple_expanded_candidate_004/assets/fe_font_simple.abc",
    "fe_font_ornate": "work/ornate_expanded_candidate_004/assets/fe_font_ornate.abc",
    "fe_font_system": "work/font_expanded_candidates_002/system/fe_font_system.abc",
}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def chunks(data):
    off = 0
    result = []
    while off < len(data):
        assert len(data) - off >= 12, "truncated chunk header"
        kind, size, version = struct.unpack_from("<III", data, off)
        end = off + 12 + size
        assert end <= len(data), "chunk exceeds enclosing bytes"
        result.append((kind, version, data[off:end]))
        off = end
    assert off == len(data)
    return result

def native_info(blob):
    top = chunks(blob)
    assert len(top) == 1 and top[0][0] == 21
    children = chunks(blob[12:])
    assert [x[0] for x in children] == [1, 3]
    payload = children[0][2][12:]
    assert len(payload) >= 92
    platform = struct.unpack_from("<I", payload)[0]
    assert platform == 5
    name = payload[8:40].split(b"\0", 1)[0].decode("ascii")
    width, height = struct.unpack_from("<HH", payload, 80)
    depth, mips, raster_type, compression = payload[84:88]
    size = struct.unpack_from("<I", payload, 88)[0]
    assert mips == 1, "this verifier is restricted to the source single-mip dictionary"
    assert size == len(payload) - 92
    assert size == ((width + 3)//4) * ((height + 3)//4) * 16
    return {"name": name, "width": width, "height": height,
            "depth": depth, "mips": mips, "raster_type": raster_type,
            "compression": compression, "payload_size": size,
            "platform": platform}

def dictionary(blob):
    top = chunks(blob)
    assert len(top) == 1 and top[0][0] == 22
    body = chunks(blob[12:])
    assert len(body) == 75
    assert body[0][0] == 1 and body[-1][0] == 3
    assert all(x[0] == 21 for x in body[1:-1])
    assert struct.unpack_from("<H", body[0][2], 12)[0] == 73
    names = [native_info(x[2])["name"] for x in body[1:-1]]
    assert len(set(names)) == 73
    return top, body, names

def verify_pair(source, candidate, replacements):
    src_top, src_body, src_names = dictionary(source)
    dst_top, dst_body, dst_names = dictionary(candidate)
    assert src_names == dst_names, "texture order or identity changed"
    assert src_top[0][:2] == dst_top[0][:2]
    assert source[:4] == candidate[:4] and source[8:12] == candidate[8:12]
    assert src_body[0][2] == dst_body[0][2]
    assert src_body[-1][2] == dst_body[-1][2]
    expected_parts = [src_body[0][2]]
    changed, unchanged, metadata = [], [], []
    for index, (name, src, dst) in enumerate(zip(src_names, src_body[1:-1], dst_body[1:-1])):
        if name in replacements:
            target = replacements[name]
            assert native_info(target)["name"] == name
            assert dst[2] == target, "replacement bytes differ from verified native"
            assert src[:2] == dst[:2]
            # Only dimension and data length fields may differ in the native header.
            assert src[2][24:104] == dst[2][24:104]
            assert src[2][108:112] == dst[2][108:112]
            changed.append(name)
            metadata.append({"name": name, "index": index, "before": native_info(src[2]),
                             "after": native_info(dst[2]), "native_sha256": sha(target)})
            expected_parts.append(target)
        else:
            assert src[2] == dst[2], "non-target native changed"
            unchanged.append(name)
            expected_parts.append(src[2])
    expected_parts.append(src_body[-1][2])
    payload = b"".join(expected_parts)
    expected = source[:4] + struct.pack("<I", len(payload)) + source[8:12] + payload
    assert expected == candidate, "unexplained final byte difference"
    assert set(changed) == set(replacements)
    return {"texture_count": 73, "changed_names": changed, "unchanged_names": unchanged,
            "unchanged_count": len(unchanged), "replacement_details": metadata,
            "size": len(candidate), "increase": len(candidate)-len(source),
            "sha256": sha(candidate), "exact_source_based_final_byte_plan": True}

def negative_checks(source, candidate, replacements):
    failures = []
    def reject(label, blob, repl=None):
        try:
            verify_pair(source, blob, replacements if repl is None else repl)
        except (AssertionError, UnicodeError, struct.error):
            failures.append(label)
            return
        raise AssertionError("mutation accepted: " + label)
    reject("truncated_last_byte", candidate[:-1])
    reject("unexplained_trailing_byte", candidate + b"\0")
    b=bytearray(candidate); b[4:8]=struct.pack("<I", len(candidate)); reject("root_length", bytes(b))
    b=bytearray(candidate); b[24]^=1; reject("texture_count", bytes(b))
    _, body, names = dictionary(candidate)
    offset = 12 + len(body[0][2])
    for n, part in zip(names, body[1:-1]):
        if n not in replacements:
            b=bytearray(candidate); b[offset+116]^=1; reject("non_target_pixel", bytes(b)); break
        offset += len(part[2])
    altered = dict(replacements)
    k=next(iter(altered)); b=bytearray(altered[k]); b[116]^=1; altered[k]=bytes(b)
    reject("mismatched_native_identity", candidate, altered)
    assert len(failures) == 6
    return failures

def run():
    source=(ROOT/SOURCE).read_bytes()
    assert sha(source)==SOURCE_SHA
    results={}
    inputs={SOURCE:sha(source)}
    for suffix, names in [("two_font", ["fe_font_simple", "fe_font_ornate"]),
                          ("three_font", ["fe_font_simple", "fe_font_ornate", "fe_font_system"])]:
        base=f"work/expanded_font_dictionary_004_{suffix}/assets"
        path=base+"/global_en.txd"
        candidate=(ROOT/path).read_bytes()
        inputs[path]=sha(candidate)
        repl={}
        for n in names:
            repl[n]=(ROOT/NATIVES[n]).read_bytes(); inputs[NATIVES[n]]=sha(repl[n])
            expected=(ROOT/ABC[n]).read_bytes()
            supplied=(ROOT/base/(n+".abc")).read_bytes()
            assert expected==supplied
            inputs[ABC[n]]=sha(expected); inputs[base+"/"+n+".abc"]=sha(supplied)
        result=verify_pair(source,candidate,repl)
        result["negative_checks"]=negative_checks(source,candidate,repl)
        result["matching_ABC_files"]=len(names)
        results[suffix]=result
    assert (ROOT/SOURCE).read_bytes()==source
    return {"schema_version":1, "purpose":"Independent parent byte-plan review without producer imports",
            "status":"PASS_STATIC_DICTIONARY_BYTES_ONLY", "inputs":inputs,
            "verifier_sha256":sha(Path(__file__).read_bytes()), "results":results,
            "limits":["This verifies integration bytes, not translation meaning or complete layout.",
                      "Native glyph correctness is separate independent font evidence.",
                      "No JAM, ISO, emulator, GPU, residency or normal-play verification.",
                      "Two-font candidate excludes the six Korean SYSTEM warning rows.",
                      "Current fonts target catalog013/audit014, not later draft demand."]}

if __name__ == "__main__":
    report=(json.dumps(run(),ensure_ascii=False,indent=2)+"\n").encode("utf-8")
    destination=OUT/"verification.json"
    if "--write" in sys.argv:
        with destination.open("xb") as f:f.write(report)
    elif "--check" in sys.argv:
        assert destination.read_bytes()==report
    else:
        raise SystemExit("Use --write once or --check; no implicit writes.")
    print("PASS",sha(report))
