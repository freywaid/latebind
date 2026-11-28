# latebind

Argument injection, composition and surjection at call time.

While there are a few dependency injection packages out there, I found that they aren't
very pythonic and thus not very concise.  These decorators have turned out to be
surprising useful for my projects.  Some of the things I've used them for:

1. Dynamic containers at call time (like creating a dict at runtime)
2. Supersede `contextlib.contextmanager` to fetch return value
3. Dealing with async calls inside a sync-style system

One important thing to note, these decorators do not change the signature of the wrapped
function.  That is, the signature will still be the same even though arguments are
effectively defaulted and/or modified just before the function is entered.

    >>> from latebind import composes, injects, surjects

Each decorator has a `.ctx` form (`injects.ctx`, `composes.ctx`, `surjects.ctx`) whose
callables return context managers: the context is entered for the duration of the call,
and the function receives what it yields.

All of them work on `async def` functions too.  There, a coroutine returned by an
injector, composer or surjector is awaited before the function sees it, and the `.ctx`
forms also enter async context managers.

## Injection

Look at the docstrings for basic use-cases.  Basically, you can inject and argument
into a function if it's not passed in explicitly.  Kinda acts like a default arg.

### Inject args

    >>> @injects(arg1=lambda: 7, arg2=6, arg3=5)
    ... def foo(arg1, arg2, arg3='ignored'):
    ...     return arg1, arg2, arg3
    >>> foo()           # arg3 default parameter is ignored; `injects` has precedence
    (7, 6, 5)
    >>> foo(9)
    (9, 6, 5)
    >>> foo(arg2=88)    # arg2 takes value passed in
    (7, 88, 5)
    >>> foo(arg1=None)  # arg1 takes value passed in
    (None, 6, 5)

### Inject a context

    >>> import contextlib
    >>> @contextlib.contextmanager
    ... def ctx():
    ...     yield 7
    >>> @injects.ctx(arg1=ctx)
    ... def foo(arg1):
    ...     return arg1
    >>> foo()
    7

### More examples

    @injects.ctx(session=create_session)
    async def do_something(session=None):
        await session.execute(...)

    asyncio.run(do_something())

    # OR if you already have a session
    my_session = ...
    asyncio.run(do_something(my_session))


## Composition

Again look at docstrings for base use-cases.  You can re-compose an argument passed in
to a function.


### Compose args

    >>> @composes(lambda x: x+1, y=lambda y: y+2, hello=lambda x: 'bye')
    ... def foo(x, y=2, *args, **kwargs):
    ...     return x, y
    >>> foo(0, 1, 'me', ignored=7)
    (1, 3)
    >>> foo(1)   # defaults are not composed
    (2, 2)


### Compose a context

    >>> import contextlib
    >>> @contextlib.contextmanager
    ... def ctx(x):
    ...     yield x + 1
    >>> @composes.ctx(arg1=lambda x: ctx(x))
    ... def foo(arg1, arg2='me'):
    ...     return arg1, arg2
    >>> foo(7)
    (8, 'me')


## Surjection

A surjection computes an argument from other arguments.  The first parameter names the
arguments to read (a name, a position, or a list of them), and each surjector receives
their values in that order.  The surjected argument replaces whatever was passed for it.


### Surject args

    >>> @surjects('y', x=lambda y: y+1)
    ... def foo(x, y, *args, **kwargs):
    ...     return x, y
    >>> foo(1, 1, 'me', ignored=7)
    (2, 1)
    >>> @surjects(['x', 'y'], x=lambda x, y: x+y+1)
    ... def foo(x, y, *args, **kwargs):
    ...     return x, y
    >>> foo(1, 1, 'me', ignored=7)
    (3, 1)


### Stack with injection

A surjector reads the arguments as they arrive, not values surjected by the same
decorator; stack decorators to chain them.  Under `injects`, a surjection can read an
injected value.

    >>> @injects(mode=lambda: 'hello')
    ... @surjects('mode', lambda mode: dict(val=mode))
    ... def bar(session=None, mode=None):
    ...     return session
    >>> bar()
    {'val': 'hello'}


### Surject a context

    >>> import contextlib
    >>> @contextlib.contextmanager
    ... def ctx(mode):
    ...     yield f'ctx-{mode}'
    >>> @surjects.ctx('mode', arg1=lambda mode: ctx(mode))
    ... def foo(arg1, mode=None):
    ...     return arg1
    >>> foo(mode='hello')
    'ctx-hello'
