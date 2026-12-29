"""Use the same accessory views as the Home guide, with the 1:1 gear train."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.with_name('flipper-sumo')), str(HERE.parent), str(HERE.parents[4]/'cad')]
import fork_views
import service_views


def equal_gears(parts, spec):
    # The Home helper rotates the output by 12/20. Use its exact input pose
    # and take the output group from the pose at the same output angle.
    first, _ = original(parts, spec)
    second, angle = original(parts, dict(spec, motorDegrees=spec['motorDegrees'] * 20 / 12))
    return {**first, **{i: second[i] for i in spec['lift']}}, angle


if __name__ == '__main__':
    fork_views.HERE = service_views.HERE = HERE
    original = fork_views.lift
    fork_views.lift = equal_gears
    if '--plates' in sys.argv:
        # Centre both marks over the part, clear of the reader's detail numbers.
        # These settings apply only in this Core drawing process.
        drawings = service_views.drawings
        def centred(sign):
            lines, ink = sign
            return [[(x + 165, y - 9) for x, y in line] for line in lines], ink
        drawings.TICK, drawings.CROSS = map(centred, (drawings.TICK, drawings.CROSS))
        sys.argv.remove('--plates')
        sys.argv.insert(1, HERE.name)
        drawings.main()
    elif '--service' in sys.argv:
        sys.argv.remove('--service')
        service_views.main()
    else:
        fork_views.main()
