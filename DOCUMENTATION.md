# PandaChromium

PandaChromium renders HTML content in Panda3D using CEFPython. Browser pages can call exposed Python objects, and Python code can execute JavaScript in the page.

## Features

- Render browser content onto a Panda3D texture and scene-graph card.
- Load a URL or a local HTML file.
- Call exposed Python object methods from JavaScript.
- Execute JavaScript from Python.
- Configure CEFPython and browser texture dimensions.

## Requirements

Install compatible versions of Panda3D and CEFPython for your Python version and operating system. CEFPython bundles Chromium binaries, so its supported Python versions and platform requirements depend on the CEFPython release. Consult the CEFPython installation instructions for your environment.

Make sure CEFPython's resources and subprocess executable are available. PandaChromium configures their paths relative to `cefpython.GetModuleDirectory()` by default.

## Quick start

Initialize CEFPython before creating a browser. The example support class in `examples/examplebase.py` does this and shuts CEFPython down when the application exits.

```python
import examplebase
examplebase.ExampleShowbase()

import pchrome
from panda3d.core import TransparencyAttrib

node = pchrome.ChromiumNode(
    name="browser",
    navigation_url="https://example.com"
)
node.setTransparency(TransparencyAttrib.MAlpha, 1)
node.reparent_to(render)

base.run()
```

To load a local HTML file:

```python
node = pchrome.ChromiumNode.load_from_file("resources/example.html")
```

`create_uri_from_file(path)` reads the file and builds a data URI. For local pages that load other relative files, consider serving the page from a local HTTP server or using a URL scheme supported by your CEFPython setup.

## JavaScript and Python bridge

Pass a dictionary of names and Python objects through `python_objects`. JavaScript can access each bound object by its dictionary key.

```python
class GameBridge:
    def show_message(self, message):
        print("Page says:", message)

bridge = GameBridge()
node = pchrome.ChromiumNode.load_from_file(
    "resources/example.html",
    python_objects={"game": bridge}
)
```

Call the exposed method in the page:

```javascript
game.show_message("Hello from the page");
```

You can also bind objects after browser creation:

```python
node.bind({"game": bridge})
```

Python can execute JavaScript in the browser's main frame:

```python
node.execute_javascript(
    'document.body.style.backgroundColor = "lightblue";'
)
```

The `python_objects` argument is also accepted by `ChromiumTexture` and by both `load_from_file` class methods. If an iterable rather than a dictionary is provided to `bind`, each object is registered under its class name.

For a runnable bridge example, start from the `examples` directory and run:

```bash
python 03-python-bridge.py
```

The example page calls Python when its button is pressed; Python then calls a page function to update the displayed result.

## API reference

### `PandaChromiumManager`

```python
manager = pchrome.PandaChromiumManager()
manager.initialize(settings=None)
manager.shutdown()
```

Initializes and shuts down CEFPython and runs its message loop as a Panda3D task. Call `initialize()` once before creating browser instances, and call `shutdown()` during application cleanup. `settings` can override the default CEFPython settings.

### `ChromiumNode`

```python
node = pchrome.ChromiumNode(
    name=None,
    navigation_url=None,
    browser_settings=None,
    python_objects=None
)
```

A Panda3D `NodePath` containing a card textured with browser output.

- `node.chrome_texture`: the underlying `ChromiumTexture`.
- `node.card`: the card displaying the browser.
- `node.bind(objects)`: expose Python objects to JavaScript.
- `node.execute_javascript(code)`: execute JavaScript in the main frame.
- `ChromiumNode.load_from_file(path, name=None, browser_settings=None, python_objects=None)`: create a node displaying a local HTML file.

### `ChromiumTexture`

```python
texture = pchrome.ChromiumTexture(
    name=None,
    window_handle=None,
    browser_settings=None,
    navigation_url=None,
    python_objects=None
)
```

A Panda3D `Texture` backed by an off-screen browser.

- `texture.browser`: the CEFPython browser instance.
- `texture.handler`: its client handler.
- `texture.bind(objects)`: expose Python objects to JavaScript.
- `texture.execute_javascript(code)`: execute JavaScript in the main frame.
- `ChromiumTexture.load_from_file(path, window_handle=None, browser_settings=None, python_objects=None)`: create a texture displaying a local HTML file.

### `create_uri_from_file(path)`

Reads a local HTML file and returns a base64 `data:text/html` URI.

## Configuration

PandaChromium reads these Panda3D PRC variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `notify-level` | `info` | Panda3D notification level used as the default CEFPython log level. |
| `cefpython-level` | `info` | CEFPython log level: `info`, `warning`, or `error`. |
| `cefpython-release-dcheck-enabled` | `false` | CEFPython release DCHECK setting. |
| `cefpython-gdebug` | `false` | Set CEFPython's global debug flag. |
| `pchromium-texture-width` | `1024` | Initial browser texture width in pixels. |
| `pchromium-texture-height` | `1024` | Initial browser texture height in pixels. |

Set PRC variables before creating the manager or browser, for example:

```python
from panda3d.core import loadPrcFileData
loadPrcFileData("", "pchromium-texture-width 1280")
loadPrcFileData("", "pchromium-texture-height 720")
```

CEFPython settings may also be supplied to `manager.initialize(settings={...})`. Supplied settings override the defaults assembled by PandaChromium.

## Lifecycle and limitations

- Initialize the manager before constructing `ChromiumNode` or `ChromiumTexture`.
- Keep Python bridge objects alive for as long as the page needs them.
- Use only trusted pages with Python bindings. A bound object gives page JavaScript access to its exposed methods; do not bind privileged application functionality to untrusted sites.
- The browser is rendered off-screen. This project does not currently provide complete Panda3D input forwarding to the browser or audio management.
- Browser behavior and supported settings depend on the installed CEFPython/Chromium version.
- JavaScript execution requires a loaded browser frame. Consider page-load timing when calling page-defined functions.

## Troubleshooting

**Import errors for `cefpython3` or Panda3D:** Install versions compatible with your Python interpreter and platform. Check CEFPython's compatibility requirements.

**Browser subprocess or resource errors:** Verify that CEFPython's resources, locales, and subprocess executable are installed where `cefpython.GetModuleDirectory()` expects them.

**Blank or incorrectly sized texture:** Confirm the browser was initialized, check `pchromium-texture-width` and `pchromium-texture-height`, and verify that the page loaded successfully.

**JavaScript cannot find the Python object:** Ensure the object is included in `python_objects` or passed to `node.bind()`, and check that the binding name and JavaScript spelling match.

**Python cannot call a page function:** Wait until the page and its scripts have loaded before calling `execute_javascript()`.

## Examples

- `examples/01-youtube.py` — browser navigation example.
- `examples/02-html-ui.py` — local HTML rendered in Panda3D.
- `examples/03-python-bridge.py` — JavaScript-to-Python and Python-to-JavaScript example.
- `examples/examplebase.py` — example initialization and shutdown.

## License

PandaChromium is distributed under the MIT License. See [LICENSE](LICENSE).
