"""Safe player HTML using only the deployment's explicitly selected stream relay."""

import json

from utils.security import validate_url


def render_live_player(
    stream_url: str,
    height: int = 420,
    *,
    proxy_base_url: str = "",
    use_proxy: bool = True,
    cloud_proxy_base_url: str = "",
    user_agent: str = "",
    referer: str = "",
) -> str:
    validate_url(stream_url)
    if cloud_proxy_base_url and validate_url(cloud_proxy_base_url).scheme != "https":
        raise ValueError("Bulut oynatıcı proxy adresi HTTPS olmalı.")
    url_json = (
        json.dumps(stream_url, ensure_ascii=True)
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )
    proxy_json = json.dumps(proxy_base_url, ensure_ascii=True).replace("<", "\\u003c")
    cloud_json = json.dumps(cloud_proxy_base_url, ensure_ascii=True).replace("<", "\\u003c")
    headers_json = json.dumps({"ua": user_agent, "referer": referer}, ensure_ascii=True).replace(
        "<", "\\u003c"
    )
    proxies = (
        '[{name:"Proxy", fn:makeProxyUrl}]'
        if use_proxy and proxy_base_url
        else '[{name:"Doğrudan", fn:null}]'
    )
    h = str(int(height))

    return f"""
    <link href="https://vjs.zencdn.net/8.10.0/video-js.css" rel="stylesheet"
          integrity="sha384-6LeG/ONVwTyNrI1eNFYoIcUrglv6y7o8hvl3DB8Qd4K2/wD8niobYgHS3RJSO7uL" crossorigin="anonymous" />
    <link href="https://unpkg.com/@videojs/themes@1.0.1/dist/city/index.css" rel="stylesheet"
          integrity="sha384-V2xseSUONgtzbJmbRE6AcZKgNzg/ETLSoDR2d2Ix5LHhx4y+Nm92INutIlYvnPy0" crossorigin="anonymous" />
    <style>
        .player-wrap {{
            position: relative; width: 100%; height: {h}px; background: #000;
            border-radius: 12px; overflow: hidden; border: 1px solid rgba(255,255,255,0.08);
        }}
        .video-js {{ width: 100%; height: 100%; }}
        .vjs-city .vjs-big-play-button {{
            left: 50% !important; top: 50% !important; transform: translate(-50%, -50%) !important;
            margin: 0 !important; width: 2.5em !important; height: 2.5em !important; border-radius: 50% !important;
        }}
        #ps {{
            position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
            z-index: 20; pointer-events: none; text-align: center; color: #fff;
        }}
        #ps.active {{ background: rgba(0,0,0,0.65); pointer-events: auto; }}
        #ps .box {{
            background: rgba(15,23,42,0.92); padding: 22px 32px; border-radius: 16px;
            font-size: 0.92rem; border: 1px solid rgba(255,255,255,0.15); backdrop-filter: blur(10px);
            max-width: 420px;
        }}
        .abtn {{
            display: inline-block; margin: 5px; padding: 10px 20px; border: none; border-radius: 8px;
            cursor: pointer; font-size: 0.82rem; font-weight: 600; color: #fff; text-decoration: none;
        }}
        .abtn-blue {{ background: #3b82f6; }}
        .abtn-green {{ background: #10b981; }}
        .abtn-red {{ background: #ef4444; }}
        .abtn-gray {{ background: #475569; }}
    </style>

    <div class="player-wrap">
        <video id="vp" class="video-js vjs-theme-city vjs-big-play-centered"></video>
        <div id="ps"><div class="box" id="psb"><div id="pst">⏳ Başlatılıyor...</div><div id="ps-actions"></div></div></div>
    </div>

    <script src="https://vjs.zencdn.net/8.10.0/video.min.js"
            integrity="sha384-KUwosImoEnKt2Q36Bs3MxeOh0vghQarvecyjG6yVFknPMBxWK1YB0/gqXVWFgzsj" crossorigin="anonymous"></script>
    <script src="https://cdn.jsdelivr.net/npm/hls.js@1.5.7/dist/hls.min.js"
            integrity="sha384-1B+J55elPxu+trIhW7QThjZg3evX8C5P6zjB82Xnn46RKPAXpL+vkanRSjCidsJv" crossorigin="anonymous"></script>
    <script src="https://cdn.jsdelivr.net/npm/mpegts.js@1.7.3/dist/mpegts.js"
            integrity="sha384-gWBszQzp4KdKY3PNUrFbTuvAcChcUSMKpSrt/OjDS3qe16Ef4OZSfP5E/+KcPueP" crossorigin="anonymous"></script>

    <script>
    (function(){{
        var origUrl = {url_json};
        var proxyBase = {proxy_json};
        var cloudProxyBase = {cloud_json};
        var providerHeaders = {headers_json};
        var usingCloudProxy = false;
        var useProxy = {json.dumps(bool(use_proxy))};
        if (!origUrl) return;

        var player = videojs('vp', {{
            autoplay:true, controls:true, responsive:true, fluid:false,
            liveui:true, preload:'auto', userActions:{{hotkeys:true}}
        }});

        var ps  = document.getElementById('ps');
        var pst = document.getElementById('pst');
        var ok  = false;
        var curHls = null;
        var curTs  = null;

        /* ── Proxy zinciri ── */
        var PROXIES = {proxies};
        // srcdoc inherits its base URI even when the referrer is suppressed.
        var pageUrl = new URL(document.referrer || document.baseURI || window.location.href);
        function isLoopback(host) {{
            return host === 'localhost' || host.endsWith('.localhost')
                || /^127[.]/.test(host) || host === '[::1]';
        }}
        function makeProxyUrl(u, format) {{
            var target = new URL(proxyBase, pageUrl);
            target.searchParams.set('url', u);
            if (usingCloudProxy) {{
                if (format === 'ts') target.searchParams.set('format', 'ts');
                Object.keys(providerHeaders).forEach(function(key) {{
                    if (providerHeaders[key]) target.searchParams.set(key, providerHeaders[key]);
                }});
            }}
            return target.toString();
        }}
        if (PROXIES[0].fn) {{
            var proxyUrl = new URL(proxyBase, pageUrl);
            var remoteLoopback = isLoopback(proxyUrl.hostname) && !isLoopback(pageUrl.hostname);
            var insecureProxy = pageUrl.protocol === 'https:' && proxyUrl.protocol === 'http:';
            if (remoteLoopback || insecureProxy) {{
                PROXIES = [{{name:'Doğrudan', fn:null}}];
            }}
        }}
        if (useProxy && !PROXIES[0].fn && cloudProxyBase && !isLoopback(pageUrl.hostname)) {{
            proxyBase = cloudProxyBase;
            usingCloudProxy = true;
            PROXIES = [{{name:'HTTPS Proxy', fn:makeProxyUrl}}];
        }}

        function log(m) {{
            console.log('[IPTV]', m);
        }}
        function clearActions() {{
            var actions = document.getElementById('ps-actions');
            if (actions) actions.textContent = '';
        }}
        function show(m, lock) {{
            clearActions();
            pst.textContent = m;
            ps.style.display = 'flex';
            ps.classList.toggle('active', !!lock);
        }}
        function hide() {{
            clearActions();
            ps.style.display = 'none';
        }}

        function cleanup() {{
            if(curHls) {{ try{{curHls.destroy();}}catch(e){{}} curHls=null; }}
            if(curTs) {{
                var ts = curTs;
                curTs = null;
                try{{ if (typeof ts.off === 'function') ts.off(mpegts.Events.ERROR); }}catch(e){{}}
                try{{ ts.unload(); }}catch(e){{}}
                try{{ ts.detachMediaElement(); }}catch(e){{}}
                try{{ ts.destroy(); }}catch(e){{}}
            }}
        }}

        var mediaEl = player.tech({{IWillNotUseThisInPlugins:true}}).el();

        /* ══════════════════════════════════════
           ANA DENEME FONKSİYONU
           ══════════════════════════════════════ */
        function tryAttempt(idx) {{
            if (ok) return;
            if (idx >= PROXIES.length) {{
                cleanup();
                showFail();
                return;
            }}

            cleanup();
            var p = PROXIES[idx];
            log('▶ Deneme ' + idx + ': ' + p.name);
            show('🔄 ' + p.name + ' deneniyor...', false);

            var streamUrl = new URL(origUrl);
            var path = streamUrl.pathname.toLowerCase();
            var extension = (streamUrl.searchParams.get('extension') || '').toLowerCase();
            var isTS = path.endsWith('.ts') || extension === 'ts';
            var isMP4 = path.endsWith('.mp4') || path.endsWith('.webm');
            var isDASH = path.endsWith('.mpd');
            var isHLS = !isTS && !isMP4 && !isDASH && (
                path.endsWith('.m3u8') || extension === 'm3u8'
                || path.indexOf('/live/') !== -1 || path.indexOf('/hls') !== -1
                || path.indexOf('playlist') !== -1);

            if (!p.fn && pageUrl.protocol === 'https:' && streamUrl.protocol === 'http:') {{
                showFail('Bu HTTP yayınını HTTPS sayfasında oynatmak için erişilebilir bir HTTPS proxy gerekir. Kanalı indirip VLC ile açabilir veya uygulamayı yerelde çalıştırabilirsiniz.');
                return;
            }}

            /* ── HLS Oynatma ── */
            if (typeof Hls !== 'undefined' && Hls.isSupported() && (isHLS || (!isTS && !isMP4 && !isDASH))) {{
                var cfg = {{
                    enableWorker: true,
                    lowLatencyMode: true,
                    manifestLoadingTimeOut: 8000,
                    fragLoadingTimeOut: 10000,
                    levelLoadingTimeOut: 8000,
                }};

                var hls = new Hls(cfg);
                curHls = hls;

                hls.loadSource(p.fn ? p.fn(origUrl) : origUrl);
                hls.attachMedia(mediaEl);

                var tout = setTimeout(function() {{
                    if (!ok) {{
                        log('⏱ Timeout (' + p.name + ')');
                        tryAttempt(idx + 1);
                    }}
                }}, 12000);

                hls.on(Hls.Events.MANIFEST_PARSED, function(e, d) {{
                    clearTimeout(tout);
                    log('✅ Manifest OK! (' + d.levels.length + ' level)');
                    ok = true;
                    hide();
                    mediaEl.play().catch(function(err) {{
                        show('▶️ Oynatmak için tıklayın', false);
                        mediaEl.addEventListener('click', function() {{
                            mediaEl.play(); hide();
                        }}, {{once:true}});
                    }});
                }});

                hls.on(Hls.Events.FRAG_LOADED, function() {{
                    if (!ok) {{ log('İlk segment alındı'); }}
                }});

                hls.on(Hls.Events.ERROR, function(e, d) {{
                    log('⚠ HLS: ' + d.details + ' fatal=' + d.fatal);
                    if (d.fatal) {{
                        clearTimeout(tout);
                        ok = false;
                        tryAttempt(idx + 1);
                    }}
                }});

                return;
            }}

            /* ── MPEG-TS ── */
            if (isTS && typeof mpegts !== 'undefined' && mpegts.isSupported()) {{
                var tsUrl = p.fn ? p.fn(origUrl, 'ts') : origUrl;

                var m = mpegts.createPlayer({{type:'mpegts', url:tsUrl, isLive:true}});
                var tsFailed = false;
                curTs = m;
                var ttout = setTimeout(function(){{
                    if (!ok && curTs === m && !tsFailed) {{
                        tsFailed = true;
                        tryAttempt(idx + 1);
                    }}
                }}, 10000);
                m.on(mpegts.Events.ERROR, function(){{
                    if (tsFailed || curTs !== m) return;
                    tsFailed = true;
                    clearTimeout(ttout);
                    setTimeout(function() {{
                        if (curTs === m) tryAttempt(idx + 1);
                    }}, 0);
                }});
                mediaEl.addEventListener('playing', function(){{
                    if (curTs !== m || tsFailed) return;
                    clearTimeout(ttout); ok=true; hide();
                }}, {{once:true}});
                m.attachMediaElement(mediaEl);
                m.load();
                var tsPlay = m.play();
                if (tsPlay && typeof tsPlay.catch === 'function') {{
                    tsPlay.catch(function(err) {{
                        if (ok || tsFailed || curTs !== m) return;
                        if (err && err.name && err.name !== 'NotAllowedError') return;
                        clearTimeout(ttout);
                        show('▶️ Oynatmak için tıklayın', false);
                        mediaEl.addEventListener('click', function() {{
                            if (curTs === m && !tsFailed) {{
                                var clickPlay = m.play();
                                if (clickPlay && typeof clickPlay.catch === 'function') clickPlay.catch(function(){{}});
                                hide();
                            }}
                        }}, {{once:true}});
                    }});
                }}
                return;
            }}

            /* ── Genel Video ── */
            var vUrl = p.fn ? p.fn(origUrl) : origUrl;
            player.src({{src:vUrl, type:isHLS ? 'application/x-mpegURL' : (isDASH ? 'application/dash+xml' : (path.endsWith('.webm') ? 'video/webm' : 'video/mp4'))}});
            var dtout = setTimeout(function(){{ if(!ok) tryAttempt(idx+1); }}, 8000);
            player.one('playing', function(){{ clearTimeout(dtout); ok=true; hide(); }});
            player.one('error', function(){{ clearTimeout(dtout); tryAttempt(idx+1); }});
            player.play().catch(function(){{}});
        }}

        function copyToClipboard(text, btn) {{
            if (navigator.clipboard && navigator.clipboard.writeText) {{
                navigator.clipboard.writeText(text).then(function() {{
                    if (btn) btn.textContent = '✅ Kopyalandı!';
                }}).catch(function() {{
                    legacyCopy(text, btn);
                }});
            }} else {{
                legacyCopy(text, btn);
            }}
        }}
        function legacyCopy(text, btn) {{
            var ta = document.createElement('textarea');
            ta.value = text;
            ta.style.position = 'fixed';
            ta.style.opacity = '0';
            document.body.appendChild(ta);
            ta.select();
            try {{
                document.execCommand('copy');
                if (btn) btn.textContent = '✅ Kopyalandı!';
            }} catch(e) {{
                if (btn) btn.textContent = '❌ Kopyalanamadı';
            }}
            document.body.removeChild(ta);
        }}

        /* ── Başarısız UI ── */
        function showFail(message) {{
            show(message || 'Oynatılamadı. Sağlık kontrolü tarayıcıda oynatmayı doğrulamaz. Doğrudan yayın için sağlayıcının HTTPS/CORS desteği, proxy ile yayın için erişilebilir bir HTTPS proxy gerekir.', true);
            var actions = document.getElementById('ps-actions') || document.getElementById('psb');
            var retry = document.createElement('button');
            retry.className = 'abtn abtn-blue';
            retry.textContent = 'Tekrar dene';
            retry.onclick = function(){{ ok = false; tryAttempt(0); }};
            actions.appendChild(retry);
            var copy = document.createElement('button');
            copy.className = 'abtn abtn-green';
            copy.textContent = 'URL kopyala';
            copy.onclick = function(){{ copyToClipboard(origUrl, copy); }};
            actions.appendChild(copy);
        }}

        /* ── Global hata yakalama ── */
        player.on('playing', function(){{ ok=true; hide(); }});
        player.on('error', function(){{ if(!ok) log('Oynatıcı hatası'); }});

        /* ══ BAŞLAT ══ */

        tryAttempt(0);
    }})();
    </script>
    """
