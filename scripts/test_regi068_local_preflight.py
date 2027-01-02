import ctypes
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from regi068_local_preflight import (GIB,MemoryStatus,SystemInfo,collect,parse_linux_memory,
    linux_local_mount,windows_memory,windows_arch,_safe_local_target)

class KernelFixture:
    """Win32 calls are fixtures, not a physical Windows machine."""
    def GlobalMemoryStatusEx(self,pointer):
        status=ctypes.cast(pointer,ctypes.POINTER(MemoryStatus)).contents
        if status.dwLength!=ctypes.sizeof(MemoryStatus):return 0
        status.ullTotalPhys=8*GIB;status.ullAvailPhys=3*GIB
        return 1
    def GetNativeSystemInfo(self,pointer):
        ctypes.cast(pointer,ctypes.POINTER(SystemInfo)).contents.wProcessorArchitecture=9
    def GetDriveTypeW(self,root):return 3

class LocalPreflightTests(unittest.TestCase):
    def test_linux_fixture_uses_memavailable_not_memfree(self):
        def read(path,limit):
            self.assertEqual(path,"/proc/meminfo")
            return "MemTotal: 8388608 kB\nMemFree: 30 kB\nMemAvailable: 3145728 kB\n"
        report=collect(system="linux",arch_probe=lambda:"aarch64",read=read,cpu_probe=lambda:4,disk_probe=lambda:10*GIB)
        self.assertEqual(report["measurements"],{"os":"linux","architecture":"arm64","logical_cpu_count":4,
            "reported_ram_total_bytes":8*GIB,"reported_ram_available_bytes":3*GIB,
            "target_free_bytes":10*GIB,"gpu":"unknown"})
        self.assertEqual(report["unknown_fields"],["gpu"])
        self.assertFalse(report["model_compatibility_verified"])

    def test_windows_fixture_native_api(self):
        kernel=KernelFixture()
        self.assertEqual(windows_memory(kernel),(8*GIB,3*GIB))
        self.assertEqual(windows_arch(kernel),"x86_64")
        report=collect(system="windows",kernel=kernel,cpu_probe=lambda:4,disk_probe=lambda:12*GIB)
        self.assertEqual(report["measurements"]["architecture"],"x86_64")
        self.assertEqual(report["measurements"]["reported_ram_total_bytes"],8*GIB)
        self.assertEqual(report["measurements"]["reported_ram_available_bytes"],3*GIB)
        self.assertFalse(report["benchmark_performed"])

    def test_failed_windows_memory_probe_unknown(self):
        kernel=KernelFixture()
        kernel.GlobalMemoryStatusEx=lambda pointer:0
        report=collect(system="windows",kernel=kernel,cpu_probe=lambda:None,disk_probe=lambda:None)
        self.assertIsNone(report["measurements"]["reported_ram_total_bytes"])
        self.assertIsNone(report["measurements"]["reported_ram_available_bytes"])

    def test_meminfo_unknown_or_inconsistent(self):
        for text,expected in [("MemTotal: 8 kB\nMemFree: 2 kB",(8192,None)),
            ("MemTotal: 8 kB\nMemAvailable: 9 kB",(8192,None)),
            ("MemTotal: 8 MB\nMemAvailable: 2 kB",(None,None)),
            ("MemTotal: 8 kB\nMemTotal: 7 kB",(None,None)),
            ("MemTotal: 8 kB\nMemAvailable: 0 kB",(8192,0))]:
            self.assertEqual(parse_linux_memory(text),expected)

    def test_failures_unknown_and_no_private_exception_output(self):
        def unavailable():raise OSError("private name /secret/user")
        report=collect(system="linux",arch_probe=unavailable,memory_probe=unavailable,cpu_probe=unavailable,disk_probe=unavailable,target="/private/name")
        self.assertEqual(set(report["unknown_fields"]),{"architecture","logical_cpu_count","reported_ram_total_bytes","reported_ram_available_bytes","target_free_bytes","gpu"})
        payload=json.dumps(report)
        self.assertNotIn("/private/name",payload)
        self.assertNotIn("/secret/user",payload)
        self.assertEqual(report["network_requests"],0)
        self.assertFalse(report["credentials_read"])
        self.assertFalse(report["activation_authorized"])

    def test_unexpected_probe_types_and_unknown_os_fail_closed(self):
        report=collect(system="unexpected host identifier",arch_probe=lambda:"private machine name",
            memory_probe=lambda:(True,False),cpu_probe=lambda:True,disk_probe=lambda:-1)
        self.assertEqual(report["measurements"]["os"],"unknown")
        self.assertEqual(report["measurements"]["architecture"],"unknown")
        self.assertIsNone(report["measurements"]["reported_ram_total_bytes"])
        self.assertIsNone(report["measurements"]["logical_cpu_count"])
        self.assertIsNone(report["measurements"]["target_free_bytes"])

    def test_local_mount_longest_match_rejects_network_and_unknown(self):
        mi="1 0 1:1 / / rw - ext4 dev rw\n2 1 1:2 / /mnt/share rw - nfs remote rw\n3 1 1:3 / /mnt/space\\040name rw - tmpfs tmpfs rw\n4 1 1:4 / /somewhere rw - unknown x rw"
        self.assertTrue(linux_local_mount("/local",mi))
        self.assertFalse(linux_local_mount("/mnt/share/files",mi))
        self.assertTrue(linux_local_mount("/mnt/space name/xyz",mi))
        self.assertFalse(linux_local_mount("/somewhere/a",mi))
        self.assertFalse(linux_local_mount("/local",""))

    def test_missing_target_and_symlink_not_probed(self):
        read=lambda *args:"1 0 1:1 / / rw - ext4 dev rw"
        with tempfile.TemporaryDirectory() as tmp:
            directory=Path(tmp)
            self.assertEqual(_safe_local_target(directory,"linux",read=read), directory)
            link=directory/"link"
            link.symlink_to(directory,target_is_directory=True)
            self.assertIsNone(_safe_local_target(link,"linux",read=read))
            with patch("regi068_local_preflight.shutil.disk_usage",side_effect=AssertionError("must not probe")):
                report=collect(target=directory/"missing",system="linux",read=read,arch_probe=lambda:"x86_64",
                               memory_probe=lambda:(8*GIB,3*GIB),cpu_probe=lambda:4)
            self.assertIsNone(report["measurements"]["target_free_bytes"])

    def test_windows_unc_rejected_without_disk_probe(self):
        self.assertIsNone(_safe_local_target(r"\\server\share","windows",KernelFixture()))
        self.assertIsNone(_safe_local_target("//server/share","windows",KernelFixture()))

    def test_no_model_or_energy_claim_and_no_identifying_fields(self):
        r=collect(system="linux",arch_probe=lambda:"x86_64",memory_probe=lambda:(16*GIB,8*GIB),
                  cpu_probe=lambda:8,disk_probe=lambda:20*GIB)
        for key in ["model_installed","model_downloaded","model_executed","benchmark_performed",
                    "model_compatibility_verified","electricity_hardware_total_cost_verified","host_identifiers_reported"]:
            self.assertIs(r[key],False)
        self.assertEqual(r["anticipated_local_provider_fee_eur_per_query_if_offline"],0)
        self.assertEqual(set(r["measurements"]),{"os","architecture","logical_cpu_count","reported_ram_total_bytes",
                         "reported_ram_available_bytes","target_free_bytes","gpu"})

if __name__=="__main__":
    unittest.main()
