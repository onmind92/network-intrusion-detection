"""Validate the labeled partition CSV format, without fitting transformations."""

from pathlib import Path

import pandas as pd

FEATURES = """
dur proto service state spkts dpkts sbytes dbytes rate sttl dttl sload dload
sloss dloss sinpkt dinpkt sjit djit swin stcpb dtcpb dwin tcprtt synack ackdat
smean dmean trans_depth response_body_len ct_srv_src ct_state_ttl ct_dst_ltm
ct_src_dport_ltm ct_dst_sport_ltm ct_dst_src_ltm is_ftp_login ct_ftp_cmd
ct_flw_http_mthd ct_src_ltm ct_srv_dst is_sm_ips_ports
""".split()
CATEGORICAL = ["proto", "service", "state"]
CATEGORIES = {
    "Normal", "Analysis", "Backdoor", "DoS", "Exploits", "Fuzzers",
    "Generic", "Reconnaissance", "Shellcode", "Worms",
}


def load_csv(path: Path) -> pd.DataFrame:
    """Load one partition. Preserve missing features for the quality audit."""
    frame = pd.read_csv(
        path, encoding="utf-8-sig", keep_default_na=False, na_values=[""],
        dtype={name: "string" for name in [*CATEGORICAL, "attack_cat", "label"]},
        skip_blank_lines=False,
    )
    expected = {"id", *FEATURES, "attack_cat", "label"}
    missing = expected.difference(frame.columns)
    extra = set(frame.columns).difference(expected)
    if missing or extra:
        raise ValueError(f"Invalid columns. Missing {sorted(missing)}, unexpected {sorted(extra)}")
    if frame.empty or not isinstance(frame.index, pd.RangeIndex):
        raise ValueError("Expected at least one record with the same width as the header")

    ids = frame["id"]
    if not pd.api.types.is_integer_dtype(ids) or ids.min() < 1 or not ids.is_unique:
        raise ValueError("Expected unique positive integer id values")
    if not frame["label"].isin(["0", "1"]).all():
        raise ValueError("Expected label values of 0 or 1")
    frame["label"] = frame["label"].astype("int8")
    if not frame["attack_cat"].isin(CATEGORIES).all():
        raise ValueError("Missing or unknown attack_cat")
    if (frame["attack_cat"].eq("Normal") != frame["label"].eq(0)).any():
        raise ValueError("Inconsistent attack_cat and label")

    for name in FEATURES:
        column = frame[name]
        if name in CATEGORICAL:
            if column.str.strip().eq("").any():
                raise ValueError(f"Whitespace-only value in {name}")
        elif (
            not pd.api.types.is_numeric_dtype(column)
            or pd.api.types.is_bool_dtype(column)
            or (column < 0).any()
            or (column == float("inf")).any()
        ):
            raise ValueError(f"Expected finite non-negative numbers in {name}")
    return frame
