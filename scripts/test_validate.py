"""Tests for scripts/validate.py. Standard library only: python3 -m unittest discover -s scripts"""
import json
import os
import shutil
import struct
import sys
import tempfile
import unittest
import zlib

sys.path.insert(0, os.path.dirname(__file__))
import validate as v  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def png(w, h, pad=0):
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + b"\x00\x00\x00" * w for _ in range(h))
    body = chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw))
    if pad:
        body += chunk(b"tEXt", b"x" * pad)
    return v.PNG_SIG + body + chunk(b"IEND", b"")


def bot(i=0, **kw):
    b = {"id": "bot-%d" % i, "name": "Bot %d" % i, "instructions": "Help with text only."}
    b.update(kw)
    return b


def manifest(**kw):
    m = {"schemaVersion": 1, "id": "demo-pack", "name": "Demo", "description": "A demo pack.",
         "version": "1.0.0", "author": "Someone", "license": "MIT", "minAppVersion": "0.2.0",
         "bots": [bot()]}
    m.update(kw)
    return m


class Repo:
    """A throwaway pack repository with a correct index."""

    def __init__(self, m=None, files=None):
        self.root = tempfile.mkdtemp(prefix="packs-test-")
        self.m = m or manifest()
        self.files = files or {}
        self.write()

    def write(self, fix_index=True):
        pid = self.m.get("id", "demo-pack")
        d = os.path.join(self.root, "packs", pid)
        os.makedirs(d, exist_ok=True)
        raw = json.dumps(self.m, indent=2, ensure_ascii=False).encode("utf-8")
        with open(os.path.join(d, "pack.json"), "wb") as f:
            f.write(raw)
        for name, data in self.files.items():
            with open(os.path.join(d, name), "wb") as f:
                f.write(data)
        files = [{"path": "pack.json", "sha256": v.sha256(raw)}]
        for name, data in self.files.items():
            if name.endswith(".png"):
                files.append({"path": name, "sha256": v.sha256(data)})
        entry = {k: self.m.get(k) for k in ("id", "name", "version", "description", "author", "license",
                                             "minAppVersion")}
        entry.update({"path": "packs/%s/" % pid, "sha256": v.sha256(raw), "files": files})
        self.index = {"schemaVersion": 1, "packs": [entry]}
        if fix_index:
            self.save_index()

    def save_index(self):
        with open(os.path.join(self.root, "index.json"), "w", encoding="utf-8") as f:
            json.dump(self.index, f, indent=2)

    def errors(self):
        return v.validate_repo(self.root, v.Report()).errors

    def close(self):
        shutil.rmtree(self.root, ignore_errors=True)


class ValidateTest(unittest.TestCase):
    def check(self, repo, needle):
        try:
            errs = repo.errors()
            self.assertTrue(any(needle in e for e in errs), "expected %r in %r" % (needle, errs))
        finally:
            repo.close()

    def test_this_repository_is_valid(self):
        self.assertEqual([], v.validate_repo(REPO, v.Report()).errors)

    def test_minimal_pack_is_valid(self):
        r = Repo()
        try:
            self.assertEqual([], r.errors())
        finally:
            r.close()

    def test_more_than_eight_bots(self):
        self.check(Repo(manifest(bots=[bot(i) for i in range(9)])), "at most 8")

    def test_eight_bots_is_fine(self):
        r = Repo(manifest(bots=[bot(i) for i in range(8)]))
        try:
            self.assertEqual([], r.errors())
        finally:
            r.close()

    def test_unknown_field(self):
        self.check(Repo(manifest(homepage="x")), "unknown field 'homepage'")

    def test_forbidden_field(self):
        self.check(Repo(manifest(bots=[bot(model="gpt")])), "field 'model' is not allowed")

    def test_unknown_spdx(self):
        self.check(Repo(manifest(license="Proprietary")), "not a known SPDX")

    def test_api_key_in_instructions(self):
        self.check(Repo(manifest(bots=[bot(instructions="use sk-abcdefghijklmnopqrstuvwx")])), "API key")

    def test_github_token(self):
        self.check(Repo(manifest(description="ghp_" + "a" * 36)), "GitHub token")

    def test_private_key(self):
        self.check(Repo(manifest(bots=[bot(instructions="-----BEGIN RSA PRIVATE KEY-----")])), "private key")

    def test_executable_url(self):
        self.check(Repo(manifest(bots=[bot(instructions="Get https://example.com/tool.apk now")])), "executable")

    def test_archive_url(self):
        self.check(Repo(manifest(bots=[bot(instructions="see http://x.org/a.tar.gz")])), "executable or archive")

    def test_plain_url_is_allowed(self):
        r = Repo(manifest(bots=[bot(instructions="Docs: https://developer.android.com/guide")]))
        try:
            self.assertEqual([], r.errors())
        finally:
            r.close()

    def test_bad_pack_digest(self):
        r = Repo()
        r.index["packs"][0]["sha256"] = "0" * 64
        r.save_index()
        self.check(r, "sha256 does not match the bytes of pack.json")

    def test_index_metadata_mismatch(self):
        r = Repo()
        r.index["packs"][0]["version"] = "1.0.1"
        r.save_index()
        self.check(r, "version does not match")

    def test_folder_without_index_entry(self):
        r = Repo()
        r.index["packs"] = []
        r.save_index()
        self.check(r, "has no entry in index.json")

    def test_index_entry_without_folder(self):
        r = Repo()
        e = dict(r.index["packs"][0], id="ghost-pack", path="packs/ghost-pack/")
        r.index["packs"].append(e)
        r.save_index()
        self.check(r, "does not exist")

    def test_duplicate_index_id(self):
        r = Repo()
        r.index["packs"].append(dict(r.index["packs"][0]))
        r.save_index()
        self.check(r, "duplicate pack id")

    def test_id_must_match_folder(self):
        r = Repo()
        os.rename(os.path.join(r.root, "packs", "demo-pack"), os.path.join(r.root, "packs", "other-pack"))
        self.check(r, "must equal the folder name")

    def test_duplicate_bot_ids(self):
        self.check(Repo(manifest(bots=[bot(1), dict(bot(1), name="Other")])), "duplicate bot id")

    def test_duplicate_json_key(self):
        r = Repo()
        p = os.path.join(r.root, "packs", "demo-pack", "pack.json")
        with open(p, "rb") as f:
            raw = f.read()
        raw = raw.replace(b'"name": "Demo"', b'"name": "Demo", "name": "Demo"', 1)
        with open(p, "wb") as f:
            f.write(raw)
        self.check(r, "duplicate key")

    def test_extra_file_type(self):
        self.check(Repo(files={"run.sh": b"echo hi"}), "not allowed")

    def test_bidi_control(self):
        self.check(Repo(manifest(name="Demo\u202e")), "bidirectional")

    def test_weekly_needs_days(self):
        t = {"id": "t-one", "title": "T", "blurb": "B", "target": "PHONE", "instruction": "Do",
             "schedule": {"type": "weekly", "time": "09:00"}}
        self.check(Repo(manifest(routineTemplates=[t])), "needs days")

    def test_style_example_with_code(self):
        s = {"name": "S", "scope": "global", "examples": ["your code is 123456"]}
        self.check(Repo(manifest(styleProfiles=[s])), "not an allowed style example")

    def test_avatar_ok(self):
        data = png(64, 64)
        m = manifest(bots=[bot(avatar={"file": "a.png", "sha256": v.sha256(data)})])
        r = Repo(m, files={"a.png": data})
        try:
            self.assertEqual([], r.errors())
        finally:
            r.close()

    def test_avatar_too_wide(self):
        data = png(513, 2)
        m = manifest(bots=[bot(avatar={"file": "a.png", "sha256": v.sha256(data)})])
        self.check(Repo(m, files={"a.png": data}), "at most 512x512")

    def test_avatar_too_large(self):
        data = png(8, 8, pad=v.MAX_AVATAR_BYTES)
        m = manifest(bots=[bot(avatar={"file": "a.png", "sha256": v.sha256(data)})])
        self.check(Repo(m, files={"a.png": data}), "larger than 256 KB")

    def test_avatar_not_png(self):
        data = b"GIF89a" + b"\x00" * 40
        m = manifest(bots=[bot(avatar={"file": "a.png", "sha256": v.sha256(data)})])
        self.check(Repo(m, files={"a.png": data}), "not a valid PNG")

    def test_avatar_digest_mismatch(self):
        data = png(8, 8)
        m = manifest(bots=[bot(avatar={"file": "a.png", "sha256": "1" * 64})])
        self.check(Repo(m, files={"a.png": data}), "avatar sha256 does not match")

    def test_unreferenced_png(self):
        self.check(Repo(files={"stray.png": png(4, 4)}), "not referenced")

    def test_parent_commit_shape(self):
        p = {"id": "base-pack", "version": "1.0.0", "repository": "o/r", "commit": "abc"}
        self.check(Repo(manifest(parent=p)), "40-character")


if __name__ == "__main__":
    unittest.main()
