# -*- coding: utf-8 -*-
import os
import sys

def write_utf8(s: str) -> None:
    b = s.encode('utf-8')
    # On Windows, redirection may wrap stdout in a UTF-16 TextIOWrapper.
    # Try to force a binary write to the underlying raw stream.
    try:
        if hasattr(sys.stdout, "buffer") and hasattr(sys.stdout.buffer, "raw"):
            sys.stdout.buffer.raw.write(b)
            return
    except Exception:
        pass
    try:
        os.write(sys.stdout.fileno(), b)
        return
    except Exception:
        pass
    try:
        sys.stdout.buffer.write(b)
        return
    except Exception:
        pass
    # Fallback (may be re-encoded)
    sys.stdout.write(s)
