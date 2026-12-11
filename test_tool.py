# Created and owned by Shoukhin.
import unittest,tempfile,json
from pathlib import Path
from unittest.mock import patch
from tool import write,read,MAX_BYTES
class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.p=Path(self.temp.name)/"state.json"
    def test_roundtrip(self):
        value={"version":"demo","text":"বাংলা","items":[True,None,4]};r=write(self.p,value);self.assertEqual(read(self.p),value);self.assertEqual(len(r["sha256"]),64)
    def test_replace(self):
        write(self.p,1);write(self.p,2);self.assertEqual(read(self.p),2)
    def test_checksum(self):
        write(self.p,1);env=json.loads(self.p.read_text());env["document"]=2;self.p.write_text(json.dumps(env))
        with self.assertRaises(ValueError):read(self.p)
    def test_preserve_on_invalid(self):
        write(self.p,"old")
        with self.assertRaises(ValueError):write(self.p,float("nan"))
        self.assertEqual(read(self.p),"old")
    def test_limit(self):
        write(self.p,"old")
        with self.assertRaises(ValueError):write(self.p,"x"*MAX_BYTES)
        self.assertEqual(read(self.p),"old")
    def test_replace_failure(self):
        write(self.p,"old")
        with patch("tool.os.replace",side_effect=OSError("synthetic")):
            with self.assertRaises(OSError):write(self.p,"new")
        self.assertEqual(read(self.p),"old");self.assertEqual(list(self.p.parent.iterdir()),[self.p])
    def test_deterministic(self):self.assertEqual(write(self.p,{"a":1,"b":2})["sha256"],write(self.p,{"b":2,"a":1})["sha256"])
    def test_duplicate(self):
        self.p.write_text('{"version":1,"version":1,"sha256":"bad","document":1}')
        with self.assertRaises(ValueError):read(self.p)
    def test_bad_checksum_encoding(self):
        write(self.p,1);env=json.loads(self.p.read_text());env["sha256"]="é"*64;self.p.write_text(json.dumps(env))
        with self.assertRaises(ValueError):read(self.p)
    def test_directory(self):
        with self.assertRaises(ValueError):write(self.p.parent,1)
