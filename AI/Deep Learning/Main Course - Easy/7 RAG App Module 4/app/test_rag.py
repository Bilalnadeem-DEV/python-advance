import os
os.environ["INDEX_FILE"] = "test_index.json"           # use a separate test index

import rag_api
from fastapi.testclient import TestClient

api = TestClient(rag_api.app)

def setup_module():
    if os.path.exists("test_index.json"):
        os.remove("test_index.json")
    rag_api.ingest("The library opens at 8 AM on weekdays.", "rules.txt", "green_valley")
    rag_api.ingest("Fees are due on the 10th.", "rules.txt", "blue_hills")

def test_health():
    assert api.get("/health").json() == {"status": "ok"}

def test_finds_right_chunk():
    found = rag_api.search("When does the library open?", "green_valley")
    assert found[0][1]["id"] == "green_valley:rules.txt:1"

def test_unknown_question_not_found():
    assert rag_api.answer("Is there a swimming pool?", "green_valley") == (rag_api.NOT_FOUND, [])

def test_tenant_isolation():
    assert rag_api.search("fees due", "green_valley") == []

def test_bad_upload_blocked():
    r = api.post("/ingest", data={"tenant": "green_valley"}, files={"file": ("virus.exe", b"MZ")})
    assert r.status_code == 400
