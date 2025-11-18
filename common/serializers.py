from __future__ import annotations

from typing import Dict, List, Optional

import pandas as pd


def frame_to_records(frame: pd.DataFrame) -> List[Dict]:
    frame = frame.reset_index()
    frame["index"] = frame["index"].astype(str)
    return frame.to_dict(orient="records")


def records_to_frame(records: List[Dict], index_col: Optional[str] = "index") -> pd.DataFrame:
    frame = pd.DataFrame.from_records(records)
    if index_col and index_col in frame.columns:
        frame[index_col] = pd.to_datetime(frame[index_col])
        frame = frame.set_index(index_col)
    return frame

