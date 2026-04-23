def clean_noaa(df):
    df = df.dropna().copy()

    df.loc[:, "sst"] = df["sst"].clip(lower=0)

    if "dhw" not in df.columns:
        df.loc[:, "dhw"] = 0.0
    else:
        df.loc[:, "dhw"] = df["dhw"].clip(lower=0)

    return df


def clean_allen(df):
    df = df.dropna().copy()

    if "reef_health_baseline" in df.columns:
        df.loc[:, "reef_health_baseline"] = df["reef_health_baseline"].clip(0, 100)
    else:
        df.loc[:, "reef_health_baseline"] = 80

    return df