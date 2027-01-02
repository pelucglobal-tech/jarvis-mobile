"""Read-only local resource preflight. No inference, network client or installation."""
from __future__ import annotations

import argparse
import ctypes
import json
import os
from pathlib import Path
import re
import shutil
import sys
from typing import Callable

GIB=1024**3
ARCHES={"amd64":"x86_64","x86_64":"x86_64","arm64":"arm64","aarch64":"arm64",
        "x86":"x86","i386":"x86","i686":"x86","armv7l":"arm32","arm":"arm32","arm32":"arm32","riscv64":"riscv64"}
LOCAL_FS={"ext2","ext3","ext4","xfs","btrfs","overlay","tmpfs","ramfs","f2fs","zfs","vfat","exfat","ntfs","ntfs3"}
MAX_MEMINFO=64*1024
MAX_MOUNTINFO=2*1024*1024

class MemoryStatus(ctypes.Structure):
    """Fixed Win32 MEMORYSTATUSEX layout, independent of host C long width."""
    _fields_=[("dwLength",ctypes.c_uint32),("dwMemoryLoad",ctypes.c_uint32)]+[
        (name,ctypes.c_uint64) for name in ("ullTotalPhys","ullAvailPhys","ullTotalPageFile",
           "ullAvailPageFile","ullTotalVirtual","ullAvailVirtual","ullAvailExtendedVirtual")]

class SystemInfo(ctypes.Structure):
    _fields_=[("wProcessorArchitecture",ctypes.c_uint16),("wReserved",ctypes.c_uint16),
        ("dwPageSize",ctypes.c_uint32),("lpMinimumApplicationAddress",ctypes.c_void_p),
        ("lpMaximumApplicationAddress",ctypes.c_void_p),("dwActiveProcessorMask",ctypes.c_size_t),
        ("dwNumberOfProcessors",ctypes.c_uint32),("dwProcessorType",ctypes.c_uint32),
        ("dwAllocationGranularity",ctypes.c_uint32),("wProcessorLevel",ctypes.c_uint16),("wProcessorRevision",ctypes.c_uint16)]

def _size(value, *, zero=False):
    return value if type(value) is int and (value>=0 if zero else value>0) and value<2**63 else None

def _valid_memory(total,available):
    total=_size(total);available=_size(available,zero=True)
    if total is None or available is None or available>total:
        available=None
    return total,available

def parse_linux_memory(text):
    """Only these two numeric fields are used; MemFree is not a substitute."""
    values={}
    for line in text.splitlines():
        if line.startswith(("MemTotal:","MemAvailable:")):
            key=line.split(":",1)[0]
            m=re.fullmatch(r"(MemTotal|MemAvailable):\s+([0-9]{1,15})\s+kB\s*",line)
            if key in values:return None,None
            values[key]=int(m[2])*1024 if m else None
    return _valid_memory(values.get("MemTotal"),values.get("MemAvailable"))

def _bounded_read(path,limit):
    with open(path,"r",encoding="ascii",errors="strict") as f:
        text=f.read(limit+1)
    if len(text)>limit:raise ValueError("system_info_oversize")
    return text

def linux_memory(read=_bounded_read):
    return parse_linux_memory(read("/proc/meminfo",MAX_MEMINFO))

def windows_memory(kernel):
    status=MemoryStatus();status.dwLength=ctypes.sizeof(status)
    if not kernel.GlobalMemoryStatusEx(ctypes.byref(status)):return None,None
    return _valid_memory(status.ullTotalPhys,status.ullAvailPhys)

def windows_arch(kernel):
    info=SystemInfo();kernel.GetNativeSystemInfo(ctypes.byref(info))
    return {0:"x86",5:"arm32",9:"x86_64",12:"arm64"}.get(info.wProcessorArchitecture,"unknown")

def _mount_unescape(value):
    return re.sub(r"\\([0-7]{3})",lambda m:chr(int(m[1],8)),value)

def linux_local_mount(path,mountinfo):
    """Longest lexical mountpoint wins; reject network/unknown filesystems."""
    matches=[]
    for line in mountinfo.splitlines():
        left,sep,right=line.partition(" - ")
        if not sep:continue
        fields=left.split();rest=right.split()
        if len(fields)<5 or not rest:continue
        mount=_mount_unescape(fields[4])
        if path==mount or path.startswith(mount.rstrip("/")+"/"):
            matches.append((len(mount),rest[0]))
    if not matches:return False
    longest=max(length for length,_ in matches)
    return all(fs in LOCAL_FS for length,fs in matches if length==longest)

def _safe_local_target(path,system,kernel=None,read=_bounded_read):
    # No resolved path, hostname or volume label is returned. Explicitly refuse
    # network/unknown mounts and links before calling disk_usage.
    try:
        if not isinstance(path,(str,os.PathLike)):return None
        raw=os.fspath(path)
        if not isinstance(raw,str) or not raw or len(raw)>4096 or "\x00" in raw:return None
        if system=="windows":
            if raw.startswith(("\\\\","//")):return None
            target=Path(os.path.abspath(raw))
            if not target.drive or kernel is None or kernel.GetDriveTypeW(str(target.anchor))!=3:return None
        elif system=="linux":
            target=Path(os.path.abspath(raw))
            if not linux_local_mount(str(target),read("/proc/self/mountinfo",MAX_MOUNTINFO)):return None
        else:return None
        # Reject all symlink/junction components, including the target.
        for component in (*reversed(target.parents),target):
            if component.is_symlink() or bool(getattr(component,"is_junction",lambda:False)()):return None
            # Reparse points on Windows may redirect even without symlink syntax.
            if system=="windows" and getattr(component.lstat(),"st_file_attributes",0)&0x400:return None
        return target if target.is_dir() else None
    except (OSError,ValueError,TypeError,AttributeError):return None

def collect(*, target=".", system=None, arch_probe=None, memory_probe=None,
            cpu_probe=os.cpu_count, disk_probe=None, read=_bounded_read, kernel=None):
    """Injectable probes make Windows/Linux tests independent of real hardware."""
    if system is None:
        system="windows" if sys.platform=="win32" else "linux" if sys.platform.startswith("linux") else "unknown"
    if system not in {"windows","linux"}:system="unknown"
    if system=="windows" and kernel is None:
        try:kernel=ctypes.windll.kernel32
        except AttributeError:kernel=None
    def safe(probe:Callable,default):
        try:return probe()
        except (OSError,ValueError,AttributeError,TypeError,OverflowError):return default
    if arch_probe is None:
        arch_probe=(lambda:os.uname().machine) if system=="linux" else (lambda:windows_arch(kernel)) if system=="windows" and kernel else lambda:"unknown"
    raw_arch=safe(arch_probe,"unknown")
    arch=ARCHES.get(raw_arch.lower(),"unknown") if isinstance(raw_arch,str) else "unknown"
    if memory_probe is None:
        memory_probe=(lambda:linux_memory(read)) if system=="linux" else (lambda:windows_memory(kernel)) if system=="windows" and kernel else lambda:(None,None)
    memory=safe(memory_probe,(None,None))
    total,available=_valid_memory(*memory) if isinstance(memory,(tuple,list)) and len(memory)==2 else (None,None)
    cpu=_size(safe(cpu_probe,None))
    if disk_probe is None:
        local=_safe_local_target(target,system,kernel,read)
        disk_probe=lambda:shutil.disk_usage(local).free if local is not None else None
    free=_size(safe(disk_probe,None),zero=True)
    # Resource numbers can be host-visible from a VM/container; do not infer
    # physical installed RAM or effective model quota from these values.
    measurements={"os":system,"architecture":arch,"logical_cpu_count":cpu,"reported_ram_total_bytes":total,
                  "reported_ram_available_bytes":available,"target_free_bytes":free,"gpu":"unknown"}
    unknown=[key for key,v in measurements.items() if v is None or v=="unknown"]
    return {"schema_version":1,"mode":"read_only_local_resource_preflight",
            "measurements":measurements,"unknown_fields":unknown,
            "measurement_scope":"operating_system_reported_resources_may_be_virtual_or_container_host_visible",
            "model_compatibility_verified":False,"benchmark_performed":False,"model_installed":False,
            "model_downloaded":False,"model_executed":False,"network_requests":0,"provider_calls":0,"external_actions":0,
            "credentials_read":False,"host_identifiers_reported":False,"activation_authorized":False,
            "anticipated_local_provider_fee_eur_per_query_if_offline":0,"electricity_hardware_total_cost_verified":False,
            "cost_note":"A local engine could avoid per-query provider fees; electricity, hardware and storage costs remain. No model was run."}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--target",default=".",help="existing local directory to check free disk space (path not reported)")
    args=p.parse_args(argv)
    print(json.dumps(collect(target=args.target),indent=2,ensure_ascii=False,allow_nan=False))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
