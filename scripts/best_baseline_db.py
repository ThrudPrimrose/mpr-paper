"""Copy a canon DB and add one column, ``baseline``: per (run, kernel), the fastest verified time of
sequential C (``cc``), C autopar (``cc_autopar``) and Numba (``numba``).

The scientific kernels are timed against that best baseline (2026-09-22 decision). The source DB is only
read; the plot reads the copy with ``--baseline baseline``.

Usage: python3 scripts/best_baseline_db.py <canon.db> <out.db>
"""

import shutil
import sqlite3
import sys

SOURCES = ("cc", "cc_autopar", "numba")


def main(src: str, dst: str) -> None:
    shutil.copyfile(src, dst)
    con = sqlite3.connect(dst)
    marks = ",".join("?" * len(SOURCES))
    con.execute(
        f"""insert into canon (run, column, kernel, preset, datatype, median_ms, validated)
            select run, 'baseline', kernel, preset, datatype, min(median_ms), 'True' from canon
            where column in ({marks}) and validated = 'True' and median_ms > 0
            group by run, kernel, preset, datatype""",
        SOURCES,
    )
    con.commit()
    n = con.execute("select count(distinct kernel) from canon where column = 'baseline'").fetchone()[0]
    print(f"baseline: {n} kernels")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
