import json
import logging
import os
import tempfile
import threading
from datetime import datetime

logger = logging.getLogger(__name__)


_global_vc_lock = threading.Lock()

# Dedup için bellekte/diskte tutulacak en fazla oturum sayısı.
# Bu sınır, visitor_data.json dosyasının süresiz büyümesini (RAM/disk şişmesi)
# engeller. Tekil ziyaretçi sayısı ayrı bir tamsayı sayaçta tutulduğu için
# bu pencere küçük olsa bile toplam tekil sayısı doğru kalır.
MAX_TRACKED_SESSIONS = 5000


class VisitorCounter:
    """Ziyaretçi sayacı - JSON dosyası ile ziyaretçi sayısını takip eder."""

    def __init__(self, counter_file="visitor_data.json"):
        # Streamlit Cloud uyumluluğu: yazılabilir dizin bul
        self.counter_file = self._resolve_path(counter_file)
        self.lock = _global_vc_lock
        self._ensure_file_exists()

    @staticmethod
    def _resolve_path(filename: str) -> str:
        """Yazılabilir bir dizinde dosya yolu döndürür."""
        # Zaten mutlak yol verilmişse olduğu gibi kullan
        if os.path.isabs(filename):
            return filename
        # Yazılabilir geçici dizin bul (Linux /tmp, TMPDIR veya Windows temp dizini)
        candidates = ["/tmp", os.environ.get("TMPDIR", ""), tempfile.gettempdir()]  # noqa: S108
        for d in candidates:
            if d and os.path.isdir(d):
                try:
                    test = os.path.join(d, ".vc_test")
                    with open(test, "w") as f:
                        f.write("t")
                    os.remove(test)
                    return os.path.join(d, filename)
                except OSError:
                    continue
        return filename

    def _ensure_file_exists(self):
        """Sayaç dosyası yoksa oluştur."""
        with self.lock:
            if not os.path.exists(self.counter_file):
                initial_data = {
                    "total_visits": 0,
                    "unique_visitors": 0,
                    "recent_sessions": [],
                    "first_visit": datetime.now().isoformat(),
                    "last_visit": datetime.now().isoformat(),
                }
                self._save_data_lockless(initial_data)

    def _load_data_lockless(self):
        """Kilit olmadan sayaç verisini yükle (sadece dahili kullanım)."""
        try:
            with open(self.counter_file, encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            logger.error(f"Veri yükleme hatası: {e}", exc_info=True)
            return {
                "total_visits": 0,
                "unique_visitors": 0,
                "recent_sessions": [],
                "first_visit": datetime.now().isoformat(),
                "last_visit": datetime.now().isoformat(),
            }

        # Geriye dönük uyum: eski format sınırsız "unique_sessions" listesi
        # tutuyordu. Bunu yeni "unique_visitors" sayacı + sınırlı
        # "recent_sessions" penceresine taşı.
        legacy_sessions = data.get("unique_sessions")
        if legacy_sessions is not None and "unique_visitors" not in data:
            data["unique_visitors"] = len(legacy_sessions)
            data["recent_sessions"] = list(dict.fromkeys(legacy_sessions))[-MAX_TRACKED_SESSIONS:]
        else:
            data["recent_sessions"] = list(dict.fromkeys(data.get("recent_sessions", [])))[
                -MAX_TRACKED_SESSIONS:
            ]
            data.setdefault("unique_visitors", 0)
        data.pop("unique_sessions", None)
        return data

    def _save_data_lockless(self, data):
        """Kilit olmadan sayaç verisini kaydet (sadece dahili kullanım)."""
        try:
            save_data = data.copy()
            # Sırayı koruyarak son N oturumla sınırla
            sessions = list(dict.fromkeys(data.get("recent_sessions", [])))
            save_data["recent_sessions"] = sessions[-MAX_TRACKED_SESSIONS:]
            save_data.pop("unique_sessions", None)

            # Write to a sibling temp file and atomically replace, so a crash or full disk
            # never leaves a truncated counter file (and concurrent processes see whole files).
            directory = os.path.dirname(os.path.abspath(self.counter_file))
            fd, staged = tempfile.mkstemp(prefix=".vc-", suffix=".json", dir=directory)
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as f:
                    json.dump(save_data, f, indent=2, ensure_ascii=False)
                os.replace(staged, self.counter_file)
            finally:
                if os.path.exists(staged):
                    os.unlink(staged)
        except OSError as e:
            logger.error(f"Veri kaydetme hatası: {e}", exc_info=True)

    def _load_data(self):
        """Sayaç verisini kilit kullanarak yükle."""
        with self.lock:
            return self._load_data_lockless()

    def _save_data(self, data):
        """Sayaç verisini kilit kullanarak kaydet."""
        with self.lock:
            self._save_data_lockless(data)

    def increment_visit(self, session_id=None):
        """Ziyaret sayısını artır."""
        with self.lock:
            data = self._load_data_lockless()
            data["total_visits"] += 1
            data["last_visit"] = datetime.now().isoformat()

            if session_id and session_id not in data["recent_sessions"]:
                data["unique_visitors"] += 1
                data["recent_sessions"].append(session_id)

            self._save_data_lockless(data)
            return data["total_visits"]

    def get_stats(self):
        """İstatistikleri getir."""
        with self.lock:
            data = self._load_data_lockless()
            return {
                "total_visits": data["total_visits"],
                "unique_visitors": data["unique_visitors"],
                "first_visit": data.get("first_visit", "Bilinmiyor"),
                "last_visit": data.get("last_visit", "Bilinmiyor"),
            }

    def reset_counter(self):
        """Sayacı sıfırla."""
        with self.lock:
            initial_data = {
                "total_visits": 0,
                "unique_visitors": 0,
                "recent_sessions": [],
                "first_visit": datetime.now().isoformat(),
                "last_visit": datetime.now().isoformat(),
            }
            self._save_data_lockless(initial_data)
