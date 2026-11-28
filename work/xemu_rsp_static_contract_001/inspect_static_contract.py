"""Bounded offline inspection. Never launches xemu, opens sockets, or loads game data.

Only the pinned installed executable, local official source snapshots, and frozen
protocol packages are read. Output goes only beside this script. Use --check to
compare evidence without rewriting it. No source is downloaded by this script.
"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import re
import struct
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
WORK = ROOT.parent
EXE = Path(r"H:\xemu-win-release\xemu.exe")
EXE_SHA = "7da537938ea2ac09f894186ba793c9ae51dff37c95903b0002273b8d363818b7"
COMMIT = "fc24584ce88f0915ad7f04775bb7712c2e3f49ee"
CLIENT_SHA = "33a84db0487d69c201edb0c7b5b94bf3c727d28ed32bb93c08d0823d94e26250"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def frozen_snapshot():
    result = {}
    for name in ["ending_diagnostic_plan_001", "ending_diagnostic_client_002"]:
        folder = WORK / name
        freeze_bytes = (folder / "PACKAGE_FREEZE.json").read_bytes()
        freeze = json.loads(freeze_bytes)
        result[name + "/PACKAGE_FREEZE.json"] = sha(freeze_bytes)
        for rel, expected in freeze["files"].items():
            actual = sha((folder / rel).read_bytes())
            assert actual == expected, (name, rel, "frozen hash mismatch")
            result[name + "/" + rel] = actual
    return result


def inspect():
    before = frozen_snapshot()
    assert EXE.stat().st_size == 22258780, "Unrecognized executable size"
    binary = EXE.read_bytes()
    assert sha(binary) == EXE_SHA, "Unrecognized executable hash"
    pe = struct.unpack_from("<I", binary, 0x3C)[0]
    assert binary[pe:pe + 4] == b"PE\0\0"
    machine = struct.unpack_from("<H", binary, pe + 4)[0]

    retrieval = json.loads((ROOT / "source_retrieval.json").read_text())
    sources = {}
    for record in retrieval:
        if record["status"] == "retrieved":
            data = (ROOT / "official_source" / record["local"]).read_bytes()
            assert sha(data) == record["sha256"], record["path"]
            sources[record["path"]] = data
    source_xml = sources["gdb-xml/i386-32bit.xml"]
    offset = binary.find(source_xml)
    assert offset >= 0 and binary.count(source_xml) == 1
    assert binary[offset + len(source_xml)] == 0
    assert len(source_xml) < 32768

    strings = {}
    for token in [COMMIT, "0.8.136", "PacketSize=%x", ";qXfer:features:read+",
                  '<xi:include href="%s"/>', "i386-32bit.xml", "i386-64bit.xml",
                  '<?xml version="1.0"?><!DOCTYPE target SYSTEM "gdb-target.dtd">']:
        strings[token] = [f"0x{m.start():x}" for m in re.finditer(re.escape(token.encode()), binary)]
    assert strings[COMMIT] and strings['<xi:include href="%s"/>']

    # ElementTree does not fetch the SYSTEM DTD. This is a known pinned file,
    # not a general parser for remote descriptions or entity-bearing documents.
    feature = ET.fromstring(source_xml)
    assert feature.tag == "feature"
    registers = []
    cursor = 0
    for index, node in enumerate(feature.findall("reg")):
        number = int(node.get("regnum", str(index)))
        bits = int(node.attrib["bitsize"])
        assert number == index and bits % 8 == 0
        registers.append({"regnum": number, "name": node.attrib["name"],
                          "bitsize": bits, "byte_offset": cursor, "type": node.get("type")})
        cursor += bits // 8
    assert len(registers) == 50 and cursor == 344

    # This is a source-derived illustrative response, NOT a captured response.
    doctype = b'<!DOCTYPE target SYSTEM "gdb-target.dtd">'
    illustrative = (b'<?xml version="1.0"?>' + doctype +
                    b'<target><architecture>i386</architecture>' +
                    b'<xi:include href="i386-32bit.xml"/></target>')
    client_path = WORK / "ending_diagnostic_client_002" / "diagnostic_client.py"
    assert sha(client_path.read_bytes()) == CLIENT_SHA
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("frozen_fixture_client_002", client_path)
    client = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = client
    spec.loader.exec_module(client)
    reference_features = b"PacketSize=20020;qXfer:features:read+;vContSupported+;multiprocess+"

    def rejection(xml, expected):
        transport = client.FixtureTransport([
            b"+", client.frame(reference_features), b"+", client.frame(b"l" + xml)])
        session = client.RSPClient(transport)
        try:
            session.negotiate()
        except client.ProtocolError as error:
            assert str(error) == expected, str(error)
            assert session.poisoned
            return {"expected_rejection": str(error), "poisoned": session.poisoned,
                    "sent_commands": [b.decode() for b in transport.sent if b.startswith(b"$")]}
        raise AssertionError("Frozen fixture client unexpectedly accepted incompatible XML")

    tests = {
        "source_shaped_target": rejection(illustrative, "DTD/declarations forbidden"),
        "synthetic_doctype_removed_only": rejection(illustrative.replace(doctype, b""), "Invalid target XML"),
        "synthetic_namespace_added_and_doctype_removed": rejection(
            illustrative.replace(doctype, b"").replace(
                b"<target>", b'<target xmlns:xi="http://www.w3.org/2001/XInclude">'),
            "External register includes unsupported"),
    }
    assert before == frozen_snapshot(), "Frozen files changed during inspection"
    assert sha(EXE.read_bytes()) == EXE_SHA, "Executable changed during inspection"
    evidence = {
        "scope": "Static bytes, pinned official source, synthetic fixture rejection only; no live response",
        "executable": {"path": str(EXE), "bytes": len(binary), "sha256": EXE_SHA,
                       "pe_machine": hex(machine), "embedded_commit": COMMIT},
        "string_offsets": strings,
        "embedded_feature": {"filename": "i386-32bit.xml", "offset": hex(offset),
                             "bytes": len(source_xml), "sha256": sha(source_xml),
                             "exact_match_with_pinned_official_source": True},
        "source_register_map": {"feature": feature.attrib["name"], "register_count": len(registers),
                                "g_response_bytes_if_this_map_is_selected": cursor,
                                "g_response_hex_characters_if_this_map_is_selected": cursor * 2,
                                "registers": registers},
        "illustrative_target_xml_not_observed": illustrative.decode(),
        "source_max_packet_length": 131104,
        "source_packet_size_hex": "20020",
        "synthetic_compatibility_checks": tests,
        "frozen_input_hashes_verified_before_and_after": before,
        "frozen_hash_count": len(before),
        "official_sources_verified": {r["path"]: r["sha256"] for r in retrieval if r["status"] == "retrieved"},
    }
    return evidence, source_xml


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result, xml = inspect()
    raw = (json.dumps(result, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    if args.check:
        assert (ROOT / "static_evidence.json").read_bytes() == raw
        assert (ROOT / "embedded_i386-32bit.xml").read_bytes() == xml
        print("PASS: offline evidence reproduction, 8 official sources, 22 frozen input hashes, 3 expected fixture rejections; no live xemu test")
    else:
        (ROOT / "static_evidence.json").write_bytes(raw)
        (ROOT / "embedded_i386-32bit.xml").write_bytes(xml)
        print("Wrote static evidence; 50 registers, 344 bytes; 3 expected compatibility rejections. No live xemu test.")


if __name__ == "__main__":
    main()
