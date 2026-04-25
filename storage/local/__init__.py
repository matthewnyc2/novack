"""Local storage adapters."""

from storage.local.jsonl_store import append_market_data, iter_market_data_dicts, read_market_data_dicts
from storage.local.odds_snapshot_store import append_odds_snapshots, iter_odds_snapshot_dicts, read_odds_snapshot_dicts

__all__ = [
    "append_market_data",
    "append_odds_snapshots",
    "iter_market_data_dicts",
    "iter_odds_snapshot_dicts",
    "read_market_data_dicts",
    "read_odds_snapshot_dicts",
]
