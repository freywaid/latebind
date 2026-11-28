import asyncio
import contextlib

import latebind


# -- an async callable is awaited before the decorated coroutine sees it --

def test_composes_awaits_async_composer():
    """
    An async composer's result reaches the function awaited, not as a coroutine.
    """
    async def plus_one(x):
        return x + 1

    @latebind.composes(x=plus_one)
    async def foo(x):
        return x

    assert asyncio.run(foo(1)) == 2


def test_injects_awaits_async_injector():
    """
    An async injector's result reaches the function awaited, not as a coroutine.
    """
    async def seven():
        return 7

    @latebind.injects(x=seven)
    async def foo(x):
        return x

    assert asyncio.run(foo()) == 7


def test_surjects_awaits_async_surjector():
    """
    An async surjector's result reaches the function awaited, not as a coroutine.
    """
    async def double(y):
        return y * 2

    @latebind.surjects('y', x=double)
    async def foo(x, y):
        return x

    assert asyncio.run(foo(0, 3)) == 6


# -- sync .ctx binds keyword-only arguments --

def test_injects_ctx_sync_keyword_only():
    """
    A sync injects.ctx enters the context for a keyword-only argument.
    """
    @contextlib.contextmanager
    def ctx():
        yield 7

    @latebind.injects.ctx(x=ctx)
    def foo(*, x):
        return x

    assert foo() == 7


def test_surjects_ctx_sync_keyword_only():
    """
    A sync surjects.ctx enters the context for a keyword-only argument.
    """
    @contextlib.contextmanager
    def ctx(mode):
        yield f'ctx-{mode}'

    @latebind.surjects.ctx('mode', x=ctx)
    def foo(*, x=None, mode=None):
        return x

    assert foo(mode='hello') == 'ctx-hello'
