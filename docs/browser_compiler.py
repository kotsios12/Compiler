
from ast import literal_eval
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import json
import runpy
import sys
import tempfile


def compile_source(source):
    compiler = Path(__file__).with_name("compiler.py")
    diagnostics = StringIO()

    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "program.ci"
        path.write_text(source, encoding="utf-8")
        original_args = sys.argv
        try:
            sys.argv = [str(compiler), str(path)]
            with redirect_stdout(diagnostics):
                namespace = runpy.run_path(str(compiler), run_name="__main__")
                for name in ("infile", "outfile", "outfile2", "outfile4"):
                    namespace[name].close()
        except SystemExit as error:
            message = diagnostics.getvalue().strip()
            return json.dumps({"error": message or f"Compiler stopped ({error.code})."})
        except Exception as error:
            return json.dumps({"error": f"{type(error).__name__}: {error}"})
        finally:
            sys.argv = original_args

        outputs = {
            suffix: path.with_suffix("." + suffix).read_text(encoding="utf-8").strip()
            for suffix in ("int", "symb", "asm")
        }
        quads = (literal_eval(line) for line in outputs["int"].splitlines())
        if not any(quad[1] in {"call", "par", "retv"} for quad in quads):
            outputs["c"] = path.with_suffix(".c").read_text(encoding="utf-8").strip()
        return json.dumps({"outputs": outputs})
