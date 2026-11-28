"""
Bind a function's arguments late: at call time, just before it runs, without
changing its signature.

    injects   supply an argument the caller didn't pass
    composes  transform an argument the caller did pass
    surjects  compute an argument from other arguments

Each has a `.ctx` form (`injects.ctx`, `composes.ctx`, `surjects.ctx`) whose
callables return context managers: the context is entered for the duration of
the call, and the function receives what it yields.

All of them decorate `async def` functions too.  There, a coroutine a callable
returns is awaited before the function sees it, and the `.ctx` forms also enter
async context managers.
"""
from .decorators import composes
from .decorators import injects
from .decorators import surjects

__all__ = ('composes', 'injects', 'surjects')
