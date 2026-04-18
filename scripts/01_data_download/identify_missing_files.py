import os, glob, re
import pandas as pd

year = "2018"
folder = fr"data/imerg/clipped/imerg_{year}"
files = sorted(glob.glob(os.path.join(folder, "*.nc")))

# Extract datetime from IMERG filename like: ...20180101-S000000-E002959...
pat = re.compile(rf"\.{year}(\d{{4}})-S(\d{{6}})-E")

times = []
for f in files:
    m = pat.search(os.path.basename(f))
    if m:
        ymd = m.group(1)          # MMDD
        hhmmss = m.group(2)       # HHMMSS
        dt = pd.to_datetime(f"{year}{ymd}{hhmmss}", format="%Y%m%d%H%M%S")
        times.append(dt)

times = pd.DatetimeIndex(times).sort_values()
full = pd.date_range(f"{year}-01-01 00:00:00", f"{year}-12-31 23:30:00", freq="30min")

missing = full.difference(times)
print("Missing steps:", len(missing))
if len(missing) > 0:
    print("First missing:", missing[0])
    print("Last missing:", missing[-1])
    # show contiguous missing blocks
    gaps = missing.to_series().diff().ne(pd.Timedelta("30min")).cumsum()
    blocks = missing.to_series().groupby(gaps).agg(["min","max","count"])
    print(blocks.sort_values("count", ascending=False).head(10))
