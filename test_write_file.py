"""Tests for functions/write_to_file.py"""

import contextlib
import io
import os
import unittest

from functions.write_file import write_file


_WORK_DIR = "calculator"
_LOREM_FILE = os.path.join(_WORK_DIR, "lorem.txt")
_MORELOREM_FILE = os.path.join(_WORK_DIR, "pkg/morelorem.txt")


def _capture_write(file_path: str, content: str) -> str:
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        write_file(_WORK_DIR, file_path, content)
    return buffer.getvalue().strip()


class TestWriteFile(unittest.TestCase):
    def tearDown(self) -> None:
        for candidate in (_LOREM_FILE, _MORELOREM_FILE):
            if os.path.exists(candidate) and os.path.isfile(candidate):
                os.remove(candidate)

    def test_write_lorem_txt(self) -> None:
        content = "wait, this isn't lorem ipsum"
        output = _capture_write("lorem.txt", content)
        expected = (
            f'Successfully wrote to "lorem.txt" ({len(content)} characters written)'
        )
        self.assertEqual(output, expected)
        with open(_LOREM_FILE, "r") as reader:
            self.assertEqual(reader.read(), content)
        print(output)

    def test_write_pkg_morelorem_txt(self) -> None:
        content = "lorem ipsum dolor sit amet"
        output = _capture_write("pkg/morelorem.txt", content)
        expected = f'Successfully wrote to "pkg/morelorem.txt" ({len(content)} characters written)'
        self.assertEqual(output, expected)
        with open(_MORELOREM_FILE, "r") as reader:
            self.assertEqual(reader.read(), content)
        print(output)

    def test_write_outside_workdir(self) -> None:
        with self.assertRaises(Exception) as cm:
            write_file(_WORK_DIR, "/tmp/temp.txt", "this should not be allowed")
        message = str(cm.exception)
        self.assertEqual(
            message,
            'Error: Cannot read "/tmp/temp.txt" as it is outside the permitted working directory',
        )
        print(message)


if __name__ == "__main__":
    unittest.main()
