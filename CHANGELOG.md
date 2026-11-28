# Changelog

All notable changes to `latebind` are recorded here.

## [0.0.1]

First release as `latebind`.

### Added
- `injects`, `composes` and `surjects`, each with a `.ctx` form whose callables
  return context managers. All of them decorate `async def` functions too.
