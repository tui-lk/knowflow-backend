def test_ui_page_loads(raw_client):
    r = raw_client.get("/ui/")
    assert r.status_code == 200
    assert "KnowFlow 企业知识库" in r.text
    assert "style.css" in r.text
    assert "app.js" in r.text


def test_ui_assets_load(raw_client):
    assert raw_client.get("/ui/style.css").status_code == 200
    assert raw_client.get("/ui/app.js").status_code == 200
