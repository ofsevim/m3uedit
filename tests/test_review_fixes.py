"""Regressions for issues found during the December 2026 project review."""

import http.client
import json

import pandas as pd
import pytest

from utils.playlist import CHANNEL_ID, apply_statuses, ensure_columns
from utils.proxy_server import LocalProxyServer, ProxyHandler
from utils.visitor_counter import VisitorCounter


def _handler_for(proxy):
    handler = object.__new__(ProxyHandler)
    handler.instance = proxy
    return handler


def test_manifest_rewrite_keeps_non_http_key_uris():
    proxy = LocalProxyServer()
    try:
        manifest = (
            b"#EXTM3U\n"
            b'#EXT-X-KEY:METHOD=SAMPLE-AES,URI="skd://key-id",KEYFORMAT="com.apple.streamingkeydelivery"\n'
            b'#EXT-X-KEY:METHOD=AES-128,URI="data:text/plain;base64,AAAA"\n'
            b'#EXT-X-MAP:URI="init.mp4"\n'
            b"segment.ts\n"
        )
        body = _handler_for(proxy).rewrite_m3u8(manifest, "https://cdn.example/live/index.m3u8")
        text = body.decode("utf-8")
        assert 'URI="skd://key-id"' in text
        assert 'URI="data:text/plain;base64,AAAA"' in text
        assert text.count(f"/proxy?token={proxy.token}&url=") == 2
    finally:
        proxy.stop()


def test_options_with_too_many_query_fields_is_rejected_cleanly():
    proxy = LocalProxyServer()
    proxy.start()
    try:
        query = "&".join(f"f{i}=x" for i in range(20))
        conn = http.client.HTTPConnection("127.0.0.1", proxy.port, timeout=3)
        conn.request("OPTIONS", f"/proxy?token={proxy.token}&{query}")
        response = conn.getresponse()
        assert response.status == 400
        conn.close()
    finally:
        proxy.stop()


def test_visitor_counter_failed_save_keeps_previous_data(tmp_path, monkeypatch):
    counter = VisitorCounter(str(tmp_path / "visits.json"))
    counter.increment_visit("first")

    def broken_dump(data, stream, **kwargs):
        stream.write('{"total_visits": ')
        raise OSError("disk full")

    monkeypatch.setattr(json, "dump", broken_dump)
    counter.increment_visit("second")
    monkeypatch.undo()

    assert counter.get_stats()["total_visits"] == 1
    assert sorted(p.name for p in tmp_path.iterdir()) == ["visits.json"]


def test_apply_statuses_updates_only_matching_channels():
    frame = ensure_columns(
        pd.DataFrame(
            [
                {"Kanal Adı": "A", "URL": "http://a.example/1.ts"},
                {"Kanal Adı": "B", "URL": "http://a.example/2.ts"},
                {"Kanal Adı": "C", "URL": "http://a.example/3.ts"},
            ]
        )
    )
    ids = frame[CHANNEL_ID].tolist()
    updated = apply_statuses(frame, [ids[2], ids[0]], ["❌ Bulunamadı", "✅ Aktif"])
    assert updated["Durum"].tolist() == ["✅ Aktif", "❔ Bekliyor", "❌ Bulunamadı"]
    assert frame["Durum"].tolist() == ["❔ Bekliyor"] * 3


def test_apply_statuses_rejects_length_mismatch():
    frame = ensure_columns(pd.DataFrame([{"Kanal Adı": "A", "URL": "http://a.example/1.ts"}]))
    with pytest.raises(ValueError):
        apply_statuses(frame, frame[CHANNEL_ID].tolist(), [])


def test_player_external_assets_are_pinned_with_subresource_integrity():
    import re

    from utils.player import render_live_player

    html = render_live_player("https://provider.example/live.m3u8")
    tags = re.findall(r"<(?:script|link)\b[^>]*\b(?:src|href)=\"https://[^>]*>", html)
    assert len(tags) == 5
    for tag in tags:
        assert re.search(r'integrity="sha384-[A-Za-z0-9+/=]{64}"', tag), tag
        assert 'crossorigin="anonymous"' in tag, tag


def test_export_fingerprint_tracks_format_revision_and_channels():
    from utils.exports import export_fingerprint

    frame = ensure_columns(
        pd.DataFrame(
            [
                {"Kanal Adı": "A", "URL": "http://a.example/1.ts"},
                {"Kanal Adı": "B", "URL": "http://a.example/2.ts"},
            ]
        )
    )
    base = export_fingerprint(frame, "M3U", 3)
    assert base == export_fingerprint(frame.copy(), "M3U", 3)
    assert base != export_fingerprint(frame, "CSV", 3)
    assert base != export_fingerprint(frame, "M3U", 4)
    assert base != export_fingerprint(frame.head(1), "M3U", 3)
