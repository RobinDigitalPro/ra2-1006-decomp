"""Compile the bracketed definitions retained from the pinned 1.001 project."""
from pathlib import Path
import shutil
from compiler_view import source_copy


def compile_retained(source, work, logs, objects, invoke, compiler_id, comp_id, publish_object):
    stage = work / "data1001"
    shutil.copytree(source, stage, copy_function=source_copy)
    for path in sorted(stage.glob("*.cpp")):
        name = "data1001_" + path.stem
        obj = stage / (name + ".obj")
        args = ["/nologo", "/c", "/TP", "/GX-", "/W3", "/DNDEBUG", "/DWIN32", "/O1",
                r"/I..\include", r"/I..\sdk", "/Fo" + obj.name, path.name]
        if path.stem == "progress_rtti":
            args.insert(1, "/GR")
        invoke(args, stage, logs / (name + ".log"))
        if comp_id(obj) != compiler_id:
            raise ValueError(f"{path.name}: inconsistent VC6 compiler ID")
        publish_object(obj, objects / obj.name)

