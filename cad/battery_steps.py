"""Number the battery steps of a plan on from its build. They take units off, open the EV3 and add no parts."""
from contextlib import contextmanager

import step_plan

TITLE = ['Change the batteries', 'Bytt batterier', 'Замена батареек', 'Batterien wechseln']
KEYS = {'id', 'text', 'eye', 'off', 'back', 'show', 'hand', 'draw', 'routes', 'unplug', 'arrows', 'whole', 'alone'}


def load(folder, option=None):
    """Read a plan like step_plan.load. The steps in plan['batteries'] become a chapter after the last one.

    off: units that leave, with the way they are drawn from the robot. back: units that return.
    show: parts in full colour that stay in place. hand: a removed unit, drawn on its own.
    draw: the only parts in the picture. unplug: the ends of the leads to pull out, 0 at the device and 1 at the EV3.
    """
    plan, parts, frames = step_plan.load(folder, option)
    steps = plan.get('batteries', [])
    if not steps:
        return plan, parts, frames
    plan['chapters'][str(len(frames) + 1)] = TITLE
    plan['reader']['extra'] = [TITLE]
    names, there, away = {step['id'] for step in plan['steps']}, list(frames[-1].assembled), set()
    for source in steps:
        name = source['id']

        def require(ok, message):
            if not ok:
                raise ValueError(f'Battery step {name!r}: {message}')

        require(name not in names and not set(source) - KEYS, 'repeated ID or unknown field')
        names.add(name)
        require(len(source['text']) == 4 and len({len(t) for t in source['text']}) == 1
                and len(source['text'][0]) <= 3, 'check captions')
        require(set(source.get('unplug', {})) <= set(source.get('routes', [])) <= plan['routes'].keys(),
                'unknown cable route')
        off, back, show, hand = (source.get(key, []) for key in ('off', 'back', 'show', 'hand'))
        leave, enter = ([i for ids, _ in units for i in ids] for units in (off, back))
        moving = leave + enter + show
        require(len(set(moving)) == len(moving) and set(leave + show) <= set(there), 'cannot move an absent part')
        require(set(enter + hand) <= away and not (hand and moving), 'only a removed part can return')
        before = [i for i in there if i not in moving]
        there = [i for i in there if i not in leave] + enter
        away = (away | set(leave)) - set(enter)
        if 'draw' in source:
            require(set(moving) <= set(source['draw']) <= set(before) | set(moving), 'cannot draw an absent part')
            before = [i for i in before if i in set(source['draw'])]
        pull = [*off, *back, *([ids, [0, 0, 0]] for ids in (show, hand) if ids)]
        step = {**source, 'refs': [], 'pull': pull, 'optional': 1}
        plan['steps'].append(step)
        frames.append(step_plan.Frame(step, [] if hand else before, pull, list(there)))
    return plan, parts, frames


def unplugged(step, routes):
    """Point from each plug of the step out of its socket. A plug leaves along its local z."""
    for name, ends in step.get('unplug', {}).items():
        for end in ends:
            pose = routes[name][0][1][end]
            yield tuple([tuple(pose[:3, 3] + way * pose[:3, 2]) for way in (20, 80)])


@contextmanager
def outwards(step):
    """Turn the arrows of a step around when its units come off."""
    import pull
    aim = pull.pull

    def away(*args):
        moved, arrows = aim(*args)
        return moved, [(end, start) for start, end in arrows]

    if 'off' in step:
        pull.pull = away
    try:
        yield
    finally:
        pull.pull = aim
