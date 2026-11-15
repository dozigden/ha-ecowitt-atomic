# Development with FacoWitt

[FacoWitt](https://github.com/dozigden/facowitt) is the independent Ecowitt
LAN HTTP gateway simulator developed alongside Atomic. Its repository is currently
private. It provides a compact web UI and a Python library; its presets, protocol
renderer, package, tests and CI live in that repository.

Start it from its checkout with `uv run facowitt`. Configure the simulator's
reachable base URL as another gateway in Atomic. See FacoWitt's README for Docker
connectivity, saved scenarios and API behaviour.

Atomic's normal checks do not require access to the private repository. An
optional interoperability test exercises Atomic's real HTTP client, HA setup,
changing readings, reporting pauses and reload against FacoWitt. With a local
FacoWitt checkout, run it from this repository:

```sh
uv run --locked --with ../facowitt pytest -q tests/test_facowitt.py
```

The temporary dependency is installed for that command without adding private
repository access to the public CI or runtime dependencies. If FacoWitt is not
installed, this one optional test module is skipped; the existing integration
tests continue to run normally.
