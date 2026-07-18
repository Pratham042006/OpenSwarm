# OpenSwarm App workspace

Do not hand-build a legacy flat App in this directory.

Gate 0 creates the App in the installed OpenSwarm 1.5.8 App Builder, initializes its optional
backend, verifies the native bridge, and then commits the generated React/Vite/FastAPI workspace
here. Platform scaffold files remain frozen after that commit.

See `docs/OPENSWARM_INTEGRATION.md` for the exact runtime spike and path ownership.
