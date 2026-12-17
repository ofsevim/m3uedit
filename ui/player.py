"""Channel selection and safe playback view."""

import re

import streamlit as st
import streamlit.components.v1 as components

from utils.config import ENABLE_LIVE_PLAYER, PLAYER_CLOUD_PROXY_URL, USER_AGENT, USER_AGENT_PROFILES
from utils.parser import convert_df_to_m3u
from utils.player import render_live_player
from utils.playlist import CHANNEL_ID
from utils.security import validate_url


def _safe_filename(name: str) -> str:
    cleaned = re.sub(r'[\\/:*?"<>|\x00-\x1f]+', "_", str(name)).strip(" .")
    return cleaned or "kanal"


def _stop_player():
    st.session_state.play_channel = None
    st.session_state.player_tab_select_box = "Seçiniz..."


def render_player(df_display, get_proxy_server):
    play_options = []
    play_url_map = {}

    for _idx, row in df_display.iterrows():
        durum = str(row.get("Durum", "❔")).split(" ")[0] if "Durum" in row else "❔"
        base_name = f"{durum} {row['Kanal Adı']}"

        display_name = base_name
        counter = 2
        while display_name in play_url_map:
            display_name = f"{base_name} ({counter})"
            counter += 1

        play_options.append(display_name)
        play_url_map[display_name] = {
            "id": row.get(CHANNEL_ID, ""),
            "name": row["Kanal Adı"],
            "url": row["URL"],
            "logo": row.get("LogoURL", ""),
            "group": row.get("Grup", ""),
            "durum": row.get("Durum", ""),
        }

    current_play = st.session_state.get("play_channel")
    default_index = 0
    if current_play:
        for i, opt in enumerate(play_options):
            info = play_url_map[opt]
            if (current_play.get("id") and info["id"] == current_play.get("id")) or (
                info["name"] == current_play.get("name") and info["url"] == current_play.get("url")
            ):
                default_index = i + 1
                break

    p_left, p_right = st.columns([1.1, 2.9])
    with p_left:
        play_name_display = st.selectbox(
            "Kanal seçin",
            options=["Seçiniz..."] + play_options,
            index=default_index,
            key="player_tab_select_box",
        )
        if play_name_display != "Seçiniz...":
            selected_info = play_url_map.get(play_name_display)
            if selected_info:
                current = st.session_state.get("play_channel")
                if current != selected_info:
                    st.session_state.play_channel = selected_info
                    st.rerun()
        else:
            if st.session_state.play_channel:
                st.session_state.play_channel = None
                st.rerun()

        if st.session_state.play_channel:
            pc = st.session_state.play_channel
            if pc.get("logo"):
                try:
                    validate_url(pc["logo"])
                    st.image(pc["logo"], width=72)
                except (ValueError, OSError):
                    pass
            st.caption(f"{pc.get('group', 'Genel')} · {pc.get('durum', '❔')}")

            if "VPN" in pc.get("durum", ""):
                st.warning("🌍 Bölgesel kısıtlama (VPN gerekebilir)")

            b_stop, b_dl = st.columns(2)
            with b_stop:
                st.button("⏹ Durdur", width="stretch", on_click=_stop_player)
            with b_dl:
                data = st.session_state.data
                match = data[data[CHANNEL_ID] == pc.get("id")] if pc.get("id") else data.iloc[0:0]
                if match.empty:
                    match = data[data["URL"] == pc["url"]]
                single_m3u = convert_df_to_m3u(match.head(1))
                st.download_button(
                    "📥 İndir",
                    data=single_m3u,
                    file_name=f"{_safe_filename(pc['name'])}.m3u",
                    width="stretch",
                )

            proxy_srv = get_proxy_server()
            with st.expander("Bağlantı adresleri"):
                st.caption("Akış URL")
                st.code(pc["url"], language=None)
                st.caption("Yerel proxy URL")
                st.code(proxy_srv.get_proxy_url(pc["url"], public=True), language=None)
        else:
            st.caption("İzlemek istediğiniz kanalı listeden seçin.")

    with p_right:
        if st.session_state.play_channel:
            pc = st.session_state.play_channel
            if ENABLE_LIVE_PLAYER:
                proxy_base = get_proxy_server().endpoint_url("proxy", public=True)
                player_html = render_live_player(
                    pc["url"],
                    height=420,
                    proxy_base_url=proxy_base,
                    use_proxy=st.session_state.get("use_player_proxy", True),
                    cloud_proxy_base_url=PLAYER_CLOUD_PROXY_URL,
                    user_agent=USER_AGENT_PROFILES.get(
                        st.session_state.selected_ua_profile, USER_AGENT
                    ),
                    referer=st.session_state.custom_referer,
                )
                components.html(player_html, height=450)
            else:
                st.info("Canlı oynatıcı yapılandırmada kapalı.")
        else:
            st.markdown(
                "<div class='player-placeholder'>"
                "<span class='player-placeholder__icon' aria-hidden='true'>▷</span>"
                "<p>Soldan bir kanal seçtiğinizde yayın burada başlar.</p>"
                "</div>",
                unsafe_allow_html=True,
            )
