"""Tiny invented records exercise the code only. No dataset download required."""

import csv
import json

import pytest

from nid import eda
from nid.data import FEATURES, load_csv

HEADER = (
    "id,dur,proto,service,state,spkts,dpkts,sbytes,dbytes,rate,sttl,dttl,sload,"
    "dload,sloss,dloss,sinpkt,dinpkt,sjit,djit,swin,stcpb,dtcpb,dwin,tcprtt,"
    "synack,ackdat,smean,dmean,trans_depth,response_body_len,ct_srv_src,"
    "ct_state_ttl,ct_dst_ltm,ct_src_dport_ltm,ct_dst_sport_ltm,ct_dst_src_ltm,"
    "is_ftp_login,ct_ftp_cmd,ct_flw_http_mthd,ct_src_ltm,ct_srv_dst,"
    "is_sm_ips_ports,attack_cat,label"
).split(",")


def write_sample(tmp_path, **changes):
    row = dict.fromkeys(HEADER, 0)
    row.update(id=1, proto="tcp", state="FIN", service="-", attack_cat="Normal")
    second = {**row, "id": 2, "attack_cat": "DoS", "label": 1, **changes}
    path = tmp_path / "synthetic.csv"
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=HEADER)
        writer.writeheader()
        writer.writerows([row, second])
    return path


def test_feature_boundary_and_conflicting_targets(tmp_path):
    frame = load_csv(write_sample(tmp_path))
    assert FEATURES == HEADER[1:-2]
    report = eda.summarize(frame)
    assert report["predictors"] == 42
    assert report["binary"]["1"] == {"count": 1, "percent": 50}
    assert report["multiclass"]["Normal"]["count"] == 1
    assert report["categorical"]["service"]["-"]["count"] == 2
    assert report["repeated_rows_beyond_first"] == 1
    assert report["groups_with_conflicting_targets"] == {"label": 1, "attack_cat": 1}


def test_feature_gaps_are_reported_without_imputation(tmp_path):
    frame = load_csv(write_sample(tmp_path, dur="", service=""))
    report = eda.summarize(frame)
    assert report["missing"]["dur"] == report["missing"]["service"] == 1
    assert report["numeric"]["dur"]["count"] == 1
    assert report["repeated_rows_beyond_first"] == 0
    json.dumps(report, allow_nan=False)


@pytest.mark.parametrize(("field", "value"), [
    ("label", 2), ("label", ""), ("label", 0), ("attack_cat", "Unknown"),
    ("attack_cat", ""), ("id", 1), ("id", -1), ("id", 1.5),
    ("dur", "oops"), ("dur", -1), ("dur", "inf"), ("proto", "  "),
])
def test_bad_records(tmp_path, field, value):
    with pytest.raises(ValueError, match=field):
        load_csv(write_sample(tmp_path, **{field: value}))


@pytest.mark.parametrize("replacement", ["other", "dur"])
def test_unexpected_and_duplicate_columns(tmp_path, replacement):
    path = write_sample(tmp_path)
    path.write_text(path.read_text().replace("proto", replacement))
    with pytest.raises(ValueError, match="proto"):
        load_csv(path)


def test_empty_partition(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text(",".join(HEADER))
    with pytest.raises(ValueError, match="at least one"):
        load_csv(path)


def test_extra_field_cannot_become_index(tmp_path):
    path = write_sample(tmp_path)
    header, *rows = path.read_text().splitlines()
    path.write_text("\n".join([header, *("0," + row for row in rows)]))
    with pytest.raises(ValueError, match="width"):
        load_csv(path)


def test_wrong_partition_size_stops_before_writing(tmp_path, monkeypatch):
    monkeypatch.setattr(eda, "TRAIN", write_sample(tmp_path))
    monkeypatch.setattr(eda, "REPORT", tmp_path / "report.json")
    with pytest.raises(ValueError, match="training rows"):
        eda.main()
    assert not eda.REPORT.exists()
