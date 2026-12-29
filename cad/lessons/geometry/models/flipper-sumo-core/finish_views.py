"""Use the same accessory views as the Home guide, with the 1:1 gear train."""
from pathlib import Path
import sys
from unittest.mock import patch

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
        # Three details share a row on the wheel steps. Allow extra space
        # for the number over each picture when the reader enlarges the text.
        drawings = service_views.drawings
        original_compare = drawings.compare
        plan, _, _ = service_views.load(HERE)
        wheels = {f"{HERE.name}-step-{n:02}-right"
                  for n, step in enumerate(plan["steps"], 1)
                  if step["id"] in ("wheel-inner-left", "wheel-inner-right")}

        def compare(right, wrong):
            shift = 235 if right.stem in wheels else 165

            def shifted(sign):
                lines, ink = sign
                return [[(x + shift, y - 9) for x, y in line] for line in lines], ink

            with patch.multiple(drawings, TICK=shifted(drawings.TICK), CROSS=shifted(drawings.CROSS)):
                return original_compare(right, wrong)

        sys.argv.remove('--plates')
        sys.argv.insert(1, HERE.name)
        with patch.object(drawings, "compare", compare):
            drawings.main()
    elif '--service' in sys.argv:
        sys.argv.remove('--service')
        service_views.main()
    else:
        fork_views.main()
