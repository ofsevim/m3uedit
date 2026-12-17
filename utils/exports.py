"""Generate only the export format requested by the user."""

import hashlib

from utils.parser import (
    convert_df_to_csv,
    convert_df_to_json,
    convert_df_to_m3u,
    convert_df_to_proxied_m3u,
    convert_df_to_txt,
)
from utils.playlist import CHANNEL_ID


def make_export(frame, format_name, *, proxy_base_url=None):
    if format_name == "VPN Köprüsü M3U":
        if not proxy_base_url:
            raise ValueError("Proxy adresi gerekli.")
        return (
            convert_df_to_proxied_m3u(frame, proxy_base_url),
            "vpn_koprusu.m3u",
            "application/x-mpegurl",
        )
    converters = {
        "M3U": (convert_df_to_m3u, "m3u", "application/x-mpegurl"),
        "M3U8": (convert_df_to_m3u, "m3u8", "application/x-mpegurl"),
        "CSV": (convert_df_to_csv, "csv", "text/csv"),
        "JSON": (convert_df_to_json, "json", "application/json"),
        "TXT": (convert_df_to_txt, "txt", "text/plain"),
    }
    convert, extension, mime = converters[format_name]
    return convert(frame), f"kanallar.{extension}", mime


def export_fingerprint(frame, format_name, revision):
    """Cheap cache key for a prepared export.

    Every playlist mutation bumps the session's edit revision, so the revision plus the
    exported channel IDs identify the content without serializing the whole frame on
    each Streamlit rerun.
    """
    digest = hashlib.sha256(f"{format_name}\0{revision}\0".encode())
    if CHANNEL_ID in frame:
        digest.update("\0".join(map(str, frame[CHANNEL_ID])).encode())
    digest.update(str(len(frame)).encode())
    return digest.hexdigest()
