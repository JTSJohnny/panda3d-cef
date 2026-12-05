"""
MIT License

Copyright (c) 2018 Jordan Maxwell
"""
from panda3d.core import TransparencyAttrib


class PythonBridge:
    def send_message(self, message):
        print("JavaScript sent:", message)
        base.chrome_node.execute_javascript(
            'fromPython(%r)' % ('Received by Python: ' + message)
        )


if __name__ == '__main__':
    import examplebase
    examplebase.ExampleShowbase()

    import pchrome
    bridge = PythonBridge()
    base.chrome_node = pchrome.ChromiumNode.load_from_file(
        'resources/example.html',
        python_objects={'pythonBridge': bridge})
    base.chrome_node.setTransparency(TransparencyAttrib.MAlpha, 1)
    base.chrome_node.reparent_to(render)

    base.run()
