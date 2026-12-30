"""Boot shim to launch any Gradio project script under a custom port and root_path.

Allows unmodified Gradio apps (using demo.launch() or app.launch(server_port=7860))
to run behind the portfolio's reverse proxy on /apps/<project_id>/.
"""

from __future__ import annotations

import os
import runpy
import sys
import types
from pathlib import Path


def _install_spaces_stub() -> None:
    """Provide a no-op `spaces` module if Hugging Face ZeroGPU `spaces` is not installed."""
    try:
        import spaces  # noqa: F401
    except ImportError:
        stub = types.ModuleType("spaces")

        def gpu(func=None, *args, **kwargs):
            if func is not None and callable(func):
                return func
            return lambda f: f

        stub.GPU = gpu
        sys.modules["spaces"] = stub


def main() -> None:
    if len(sys.argv) < 4:
        raise SystemExit("Usage: python gradio_boot.py <entry_script> <port> <root_path>")

    entry = Path(sys.argv[1]).resolve()
    port = int(sys.argv[2])
    root_path = sys.argv[3]

    os.chdir(entry.parent)
    if str(entry.parent) not in sys.path:
        sys.path.insert(0, str(entry.parent))

    os.environ["GRADIO_SERVER_NAME"] = "127.0.0.1"
    os.environ["GRADIO_SERVER_PORT"] = str(port)
    os.environ["GRADIO_ROOT_PATH"] = root_path

    _install_spaces_stub()

    import gradio as gr

    orig_launch = gr.Blocks.launch

    def patched_launch(self, *args, **kwargs):
        kwargs["server_name"] = "127.0.0.1"
        kwargs["server_port"] = port
        kwargs["root_path"] = root_path
        kwargs["share"] = False
        kwargs["inbrowser"] = False
        kwargs["prevent_thread_lock"] = False
        return orig_launch(self, *args, **kwargs)

    gr.Blocks.launch = patched_launch
    runpy.run_path(str(entry), run_name="__main__")


if __name__ == "__main__":
    main()
