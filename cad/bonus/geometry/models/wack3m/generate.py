"""Render the guide with a separate colour for each cable."""

import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import bonus  # noqa: E402


def colour_routes():
    """Tint the ribbon. The transparent plugs and port labels stay unchanged."""
    import cables

    colours = {"A": 1, "B": 4, "C": 14, "1": 0, "3": 25, "4": 2}

    class RoutedLeads(cables.Leads):
        def picture(self, *args, **kwargs):
            leads = super().picture(*args, **kwargs)
            for port, row, *_ in leads:
                row[1] = colours[port]
            return leads

    cables.Leads = RoutedLeads


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--render", type=Path, required=True, metavar="LIBRARY_DIR")
    cli.add_argument("--check", action="store_true")
    options = cli.parse_args()
    colour_routes()
    with TemporaryDirectory() as temp:
        bonus.generate(HERE.name, Path(temp), options.render, options.check)
