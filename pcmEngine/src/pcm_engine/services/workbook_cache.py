from __future__ import annotations

import threading
import time
import uuid
from dataclasses import dataclass

from ..schemas.workbook import ParsedWorkbook
from ..config import get_settings


@dataclass
class _CacheEntry:
    workbook: ParsedWorkbook
    created_at: float
    last_access_at: float


class WorkbookCache:
    """In-memory TTL cache for parsed workbooks."""

    def __init__(
        self,
        ttl_seconds: int | None = None,
        max_entries: int | None = None,
    ) -> None:
        settings = get_settings()
        self.ttl_seconds = ttl_seconds if ttl_seconds is not None else settings.cache_ttl_seconds
        self.max_entries = max_entries if max_entries is not None else settings.cache_max_entries
        self._lock = threading.Lock()
        self._entries: dict[str, _CacheEntry] = {}

    def put(self, workbook: ParsedWorkbook) -> None:
        now = time.time()
        with self._lock:
            self._entries[workbook.workbook_id] = _CacheEntry(
                workbook=workbook,
                created_at=now,
                last_access_at=now,
            )
            self._evict_if_needed_locked()

    def get(self, workbook_id: str) -> ParsedWorkbook | None:
        now = time.time()
        with self._lock:
            entry = self._entries.get(workbook_id)
            if entry is None:
                return None
            if now - entry.created_at > self.ttl_seconds:
                # expire
                self._entries.pop(workbook_id, None)
                return None
            entry.last_access_at = now
            return entry.workbook

    def cached_workbooks_count(self) -> int:
        with self._lock:
            self._expire_locked()
            return len(self._entries)

    def _expire_locked(self) -> None:
        now = time.time()
        expired = [
            wid
            for wid, entry in self._entries.items()
            if now - entry.created_at > self.ttl_seconds
        ]
        for wid in expired:
            self._entries.pop(wid, None)

    def _evict_if_needed_locked(self) -> None:
        self._expire_locked()
        if len(self._entries) <= self.max_entries:
            return
        # Evict LRU among entries
        sorted_items = sorted(
            self._entries.items(),
            key=lambda kv: kv[1].last_access_at,
        )
        while len(self._entries) > self.max_entries and sorted_items:
            wid, _entry = sorted_items.pop(0)
            self._entries.pop(wid, None)


# Singleton-ish cache instance for the app process.
cache = WorkbookCache()

