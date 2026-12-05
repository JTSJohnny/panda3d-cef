# JavaScript/Python interoperability

PandaChromium can expose Python objects to JavaScript and execute JavaScript from Python.

## JavaScript to Python

Pass a dictionary or iterable of objects to `python_objects`:

```python
class Bridge:
    def send_message(self, message):
        print(message)

bridge = Bridge()
node = pchrome.ChromiumNode.load_from_file(
    'page.html',
    python_objects={'pythonBridge': bridge})
```

The object is then available to JavaScript:

```javascript
pythonBridge.send_message("Hello");
```

## Python to JavaScript

```python
node.execute_javascript('document.body.style.background = "blue"')
```

Python bindings can also be added after browser creation:

```python
node.bind({'anotherBridge': another_object})
```

Run `python examples/03-python-bridge.py` from the `examples` directory for a complete example.
