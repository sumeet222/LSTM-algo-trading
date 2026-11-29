"""Lossless packing of this task's own bounded witnesses; never touches old runs."""
from __future__ import annotations
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import tarfile

from .common import HOME,digest,publish


def traces(run: Path) -> list[dict]:
    path=run/'BOUNDED_CAUSAL_TRACES.json'
    data=path.read_bytes() if path.exists() else gzip.decompress((run/'BOUNDED_CAUSAL_TRACES.json.gz').read_bytes())
    value=json.loads(data)
    if not isinstance(value,list):raise ValueError('TRACE_SCHEMA_HOLD')
    return value


def pack(run: Path) -> None:
    if not run.resolve().is_relative_to((HOME/'runs').resolve()):raise ValueError('ONLY_NEW_SCREEN_RUN_CAN_BE_PACKED')
    raw=run/'BOUNDED_CAUSAL_TRACES.json';compressed=run/'BOUNDED_CAUSAL_TRACES.json.gz'
    if raw.exists():
        data=raw.read_bytes()
        with compressed.open('xb') as stream:stream.write(gzip.compress(data,compresslevel=9,mtime=0))
        assert gzip.decompress(compressed.read_bytes())==data
        publish(run/'TRACE_ARCHIVE_RECEIPT.json',{'original_bytes':len(data),'packed_bytes':compressed.stat().st_size,'decompressed_SHA256':hashlib.sha256(data).hexdigest(),'status':'LOSSLESS_BYTE_PARITY_PASS'})
        raw.unlink()
    folders=[run/name for name in ['tiny_engine','gates','smoke20','smoke20_final','smoke20_delivery'] if (run/name).is_dir()]
    if not folders:return
    entries={str(p.relative_to(run)):{'sha256':digest(p),'bytes':p.stat().st_size} for folder in folders for p in folder.rglob('*') if p.is_file()}
    assert all(not p.is_symlink() for folder in folders for p in folder.rglob('*'))
    archive=run/'BOUNDED_GATE_FIXTURES.tar.xz'
    with tarfile.open(archive,'x:xz',preset=6) as out:
        for name in sorted(entries):
            p=run/name;info=out.gettarinfo(str(p),arcname=name);info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=''
            with p.open('rb') as stream:out.addfile(info,stream)
    with tarfile.open(archive,'r:xz') as source:
        names={m.name for m in source.getmembers() if m.isfile()};assert names==set(entries)
        for name,row in entries.items():
            stream=source.extractfile(name)
            if stream is None:raise AssertionError('ARCHIVE_MEMBER_HOLD')
            with stream:actual=hashlib.sha256(stream.read()).hexdigest()
            assert actual==row['sha256'],'ARCHIVE_BYTE_PARITY_HOLD'
    publish(run/'FIXTURE_ARCHIVE_RECEIPT.json',{'status':'LOSSLESS_ALL_FILE_SHA_PARITY_PASS','archive':archive.name,'original_bytes':sum(r['bytes'] for r in entries.values()),'archive_bytes':archive.stat().st_size,'files':entries,
        'scope':'ONLY_OWN_NEW_BOUNDED_DEVELOPMENT_FIXTURES; NO_ORIGINAL_SOURCE_OR_PREVIOUS_EXPERIMENT_CHANGED'})
    for folder in folders:shutil.rmtree(folder)
