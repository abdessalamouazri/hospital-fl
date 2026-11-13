from hospital_fl.data.cleaner import PIPELINE, clean


def test_pipeline_has_three_documented_steps():
    assert [s.__name__ for s in PIPELINE] == [
        "drop_columns", "drop_missing_rows", "binarise_target"]


def test_clean_drops_configured_columns_and_gap_rows(raw_frame, cfg):
    df, audit = clean(raw_frame, cfg)
    for col in cfg["data"]["drop_columns"]:
        assert col not in df.columns
    assert len(df) == 39                       # only row 0 removed
    assert audit[1] == {"step": "drop_missing_rows", "rows_before": 40, "rows_after": 39}


def test_target_is_binary(raw_frame, cfg):
    df, audit = clean(raw_frame, cfg)
    assert set(df["num"].unique()) <= {0, 1}
    assert audit[2]["positives"] == int((raw_frame["num"].iloc[1:] > 0).sum())
