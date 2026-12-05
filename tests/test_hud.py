import os
import unittest
from unittest.mock import patch

import jarvis


class GuiCommandTests(unittest.TestCase):
    def test_explicit_launch(self):
        with patch("sys.argv", ["jarvis.py", "gui"]), patch.object(jarvis, "open_gui", return_value=0) as gui:
            self.assertEqual(jarvis.main(), 0)
            gui.assert_called_once_with()

    def test_return_to_prompt_after_closing(self):
        with patch("sys.argv", ["jarvis.py"]), patch("builtins.input", side_effect=["GUI", "exit"]), patch.object(jarvis, "open_gui") as gui:
            self.assertEqual(jarvis.main(), 0)
            gui.assert_called_once_with()


@unittest.skipUnless(os.environ.get("DISPLAY"), "X display required")
class WindowTests(unittest.TestCase):
    def test_buttons_and_typing(self):
        from hud import Hud, connect_display

        root = connect_display()
        self.addCleanup(root.destroy)
        hud = Hud(root, jarvis.respond)
        root.geometry("360x480")
        root.update()
        self.assertTrue(hud.entry.winfo_ismapped())
        self.assertLessEqual(hud.send.winfo_rootx() + hud.send.winfo_width(),
                             root.winfo_rootx() + root.winfo_width())
        shortcuts = root.grid_slaves(row=3)[0]
        button = next(b for b in shortcuts.winfo_children() if b.cget("text") == "Status")
        button.invoke()
        self.assertIn("Disk free:", hud.log.get("1.0", "end"))
        hud.entry.insert(0, "system")
        hud.send.invoke()
        self.assertIn(jarvis.respond("system"), hud.log.get("1.0", "end"))

    def test_existing_termux_session_before_starting_a_server(self):
        import hud

        window = object()
        with (patch.dict(os.environ, {"DISPLAY": ""}),
              patch.object(hud.shutil, "which", return_value="/termux-x11"),
              patch.object(hud.tk, "Tk", side_effect=[hud.tk.TclError("absent"), window]) as create,
              patch.object(hud.subprocess, "Popen") as start):
            self.assertIs(hud.connect_display(), window)
            self.assertEqual([call.kwargs["screenName"] for call in create.call_args_list],
                             [":1", ":0"])
            start.assert_not_called()

    def test_start_termux_x11_if_no_session_exists(self):
        import hud

        absent = hud.tk.TclError("absent")
        window = object()
        with (patch.dict(os.environ, {"DISPLAY": ""}),
              patch.object(hud.shutil, "which", return_value="/termux-x11"),
              patch.object(hud.tk, "Tk", side_effect=[absent, absent, absent, window]),
              patch.object(hud.time, "sleep"),
              patch.object(hud.subprocess, "Popen") as start):
            self.assertIs(hud.connect_display(), window)
            self.assertEqual(start.call_args.args[0], ["/termux-x11", ":1"])
