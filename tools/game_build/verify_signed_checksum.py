"""Verify the relationship between the licensed signed release and its unsigned reference."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from retail_headers import image_checksum

SIGNED = 'a48035e0e5532280836928cc821e45f31a648e0d644dc810d8067c45eefa9440'
UNSIGNED = 'd30310a76307edcf79da1a57e239c6edd77ddf637a6a33e37592659add35ce30'


def inspect(path):
    signed = path.read_bytes()
    if hashlib.sha256(signed).hexdigest() != SIGNED:
        raise ValueError('This input is not the measured signed release')
    optional = struct.unpack_from('<I', signed, 60)[0] + 24
    directory = optional + 128
    start, size = struct.unpack_from('<II', signed, directory)
    if start + size != len(signed):
        raise ValueError('Unexpected certificate extent')
    rows = []
    for certificate in (True, False):
        for entry in (True, False):
            image = bytearray(signed if certificate else signed[:start])
            if not entry:
                struct.pack_into('<II', image, directory, 0, 0)
            rows.append(dict(certificate=certificate, directory=entry,
                             computed=hex(image_checksum(image))))
    if hashlib.sha256(image).hexdigest() != UNSIGNED:
        raise ValueError('Unexpected normalized release')
    return dict(stored=hex(struct.unpack_from('<I', signed, optional + 64)[0]),
                certificate_offset=start, certificate_size=size, checks=rows,
                unsigned_sha256=UNSIGNED)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('signed', type=Path)
    print(json.dumps(inspect(parser.parse_args().signed), indent=2))

