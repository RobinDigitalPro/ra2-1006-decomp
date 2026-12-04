"""Give VC6 a fixed DOS drive, current directory, staged headers and environment.

The scoped drive mapping is adapted from RobinDigitalPro/ra2-1001-decomp at
23ce71aa8e2a8c6aa913d70f0a71a5af4b34f5cb, tools/game_build/compiler_view.py.
"""
import contextlib
import ctypes
from ctypes import wintypes
import hashlib
import os
from pathlib import Path

DRIVE = "R:"
ROOT = Path(DRIVE + "\\")
PROFILE = "ra2-1006-v1"


@contextlib.contextmanager
def mapped_root(stage):
    """Serialize cooperating users of this drive; remove only our exact mapping."""
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    create = kernel.CreateMutexW
    create.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
    create.restype = wintypes.HANDLE
    wait = kernel.WaitForSingleObject
    wait.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    wait.restype = wintypes.DWORD
    release = kernel.ReleaseMutex
    release.argtypes = [wintypes.HANDLE]
    close = kernel.CloseHandle
    close.argtypes = [wintypes.HANDLE]
    query = kernel.QueryDosDeviceW
    query.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD]
    define = kernel.DefineDosDeviceW
    define.argtypes = [wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR]

    # RAW_TARGET_PATH and NO_BROADCAST_SYSTEM. EXACT_MATCH_ON_REMOVE prevents
    # accidentally taking down a network drive or another program's mapping.
    flags = 0x1 | 0x8
    target = str(stage.resolve())
    if target.startswith('\\\\'):
        target = 'UNC\\' + target[2:]
    target = '\\??\\' + target
    mutex = create(None, False, r'Local\RA2_GAME_VC6_R_DRIVE')
    if not mutex:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        # Interruptible wait. If a previous owner died, the drive check below
        # still refuses to use any pre-existing mapping, including a stale one.
        while True:
            result = wait(mutex, 500)
            if result in (0, 0x80):
                break
            if result != 0x102:
                raise ctypes.WinError(ctypes.get_last_error())
        try:
            target_buf = ctypes.create_unicode_buffer(32768)
            if query(DRIVE, target_buf, len(target_buf)):
                raise SystemExit(f'compiler view requires a free {DRIVE} drive (currently {target_buf.value})')
            if ctypes.get_last_error() != 2:
                raise ctypes.WinError(ctypes.get_last_error())
            if not define(flags, DRIVE, target):
                raise ctypes.WinError(ctypes.get_last_error())
            try:
                if not ROOT.samefile(stage):
                    raise SystemExit(f'{DRIVE} does not resolve to the private compiler directory')
                yield ROOT
            finally:
                if not define(flags | 0x2 | 0x4, DRIVE, target):
                    raise ctypes.WinError(ctypes.get_last_error())
        finally:
            release(mutex)
    finally:
        close(mutex)



def source_copy(src, dst):
    data = Path(src).read_bytes()
    Path(dst).write_bytes(data.replace(b"\r\n", b"\n"))
    return dst


def stage_headers(source, target, files, exclude=()):
    for relative, expected in sorted(files.items()):
        if relative in exclude:
            continue
        data = (source / relative).read_bytes()
        observed = hashlib.sha256(data).hexdigest()
        if observed != expected:
            raise ValueError(f"{source / relative}: expected {expected}, found {observed}")
        path = target / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def compiler_environment(compiler):
    return {"SystemRoot": os.environ["SystemRoot"], "PATH": str(compiler.parent)}
