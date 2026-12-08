"""Small stateless helpers. Blind positions receive only the immutable case."""

from ..schemes import Argument


def premise_ids(case, *names, subject=None):
    return tuple(
        f.id for f in case.facts if f.name in names and (subject is None or f.subject_id == subject)
    )


def latest(case):
    health = case.select(kind="measurement", name="health")
    return max(health, key=lambda f: (f.as_of, f.subject_id), default=None)


def support(agent, case, scheme, action, *names, subject=None):
    return Argument(agent, 1, scheme, premise_ids(case, *names, subject=subject), action=action)


def preferred(arguments):
    """An agent's position follows its filed order, never other agents' popularity."""
    return next((a.action for a in arguments if a.action), None)
