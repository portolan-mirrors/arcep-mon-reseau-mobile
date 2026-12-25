"""Run gpio with a larger memory budget for its post-write statistics read.

Run it with the interpreter of the gpio install:

    "$(dirname "$(readlink -f "$(command -v gpio)")")/python" tools/gpio_wrap.py convert ...

gpio 1.8.0 measures the written file's geometry types and bbox on a DuckDB
connection hard-limited to 256 MB (geo_metadata._file_stats_many). On ARCEP's
coverage maps, a few hundred multipolygons with hundreds of thousands of
vertices each, that read fails with "Out of Memory Error ... 244.1 MiB used"
(first seen on portolan-mirrors/os-opendata). This wrapper raises only that limit, to 16 GB (or
ARCEP_GPIO_STATS_MEMORY), and changes nothing else. Remove it once gpio sizes that read from the data.
"""

import os
import sys

import geoparquet_io.core.memory_limits as memory_limits
from geoparquet_io.cli.main import main

_original = memory_limits.scoped_bounded_connection


def _scoped(*args, memory_limit=None, **kwargs):
    if memory_limit == "256MB":
        memory_limit = os.environ.get("ARCEP_GPIO_STATS_MEMORY", "16GB")
    return _original(*args, memory_limit=memory_limit, **kwargs)


memory_limits.scoped_bounded_connection = _scoped

if __name__ == "__main__":
    sys.argv[0] = "gpio"
    sys.exit(main())
