#!/usr/bin/env python3
"""Agente de estatísticas do ThinkPad para a Verbena do Redmi.

Roda no Windows (não na WSL, para medir o PC de verdade), só leitura:
CPU, RAM, disco C: e tempo ligado. Escuta na rede de casa na porta 8766
e exige um token, gerado na primeira execução e guardado ao lado do script.
"""
import ctypes
import hmac
import json
import os
import secrets
import re
import shutil
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
TOKEN_FILE = os.path.join(ROOT, "pc-agent-token.txt")
PORT = 8766
# 0.0.0.0 porque o Redmi é outro aparelho da rede de casa. Para apertar,
# VERBENA_PC_BIND=<IP LAN do PC> escuta só nessa interface. O token vai em
# HTTP claro: só rede privada de casa, firewall limitado (ver COMO-USAR.md),
# nunca port-forward nem rede pública.
BIND = os.environ.get("VERBENA_PC_BIND", "0.0.0.0")

if os.path.exists(TOKEN_FILE):
    TOKEN = open(TOKEN_FILE, encoding="utf-8").read().strip()
else:
    TOKEN = secrets.token_urlsafe(24)
    with open(TOKEN_FILE, "w", encoding="utf-8") as fh:
        fh.write(TOKEN)
    try:
        os.chmod(TOKEN_FILE, 0o600)
    except OSError:
        pass


class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


def cpu_times():
    idle, kernel, user = (ctypes.c_ulonglong(), ctypes.c_ulonglong(), ctypes.c_ulonglong())
    ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user))
    return idle.value, kernel.value + user.value


_last = cpu_times()
_last_at = time.time()


class SYSTEM_POWER_STATUS(ctypes.Structure):
    _fields_ = [("ACLineStatus", ctypes.c_ubyte), ("BatteryFlag", ctypes.c_ubyte),
                ("BatteryLifePercent", ctypes.c_ubyte), ("SystemStatusFlag", ctypes.c_ubyte),
                ("BatteryLifeTime", ctypes.c_ulong), ("BatteryFullLifeTime", ctypes.c_ulong)]


def battery():
    try:
        st = SYSTEM_POWER_STATUS()
        if ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(st)):
            pct = None if st.BatteryLifePercent == 255 else int(st.BatteryLifePercent)
            return pct, bool(st.ACLineStatus == 1)
    except Exception:
        pass
    return None, None


_net_last = None


def network():
    """Bytes recebidos/enviados via netstat -e, convertidos em taxa."""
    global _net_last
    try:
        out = subprocess.run(["netstat", "-e"], capture_output=True, text=True, timeout=5).stdout
        nums = []
        for line in out.splitlines():
            found = re.findall(r"\d+", line.replace(".", "").replace(",", ""))
            if len(found) >= 2 and int(found[0]) > 1000000:
                nums = [int(found[0]), int(found[1])]
                break
        if not nums:
            return None, None
        now = time.time()
        if _net_last is None:
            _net_last = (now, nums[0], nums[1])
            return None, None
        dt = max(now - _net_last[0], 0.1)
        down = max(0, (nums[0] - _net_last[1]) / dt)
        up = max(0, (nums[1] - _net_last[2]) / dt)
        _net_last = (now, nums[0], nums[1])
        return round(down), round(up)
    except Exception:
        return None, None


_gpu_name = None
_gpu_query = None
_gpu_counters = []
_gpu_at = 0


def gpu_name():
    global _gpu_name
    if _gpu_name is not None:
        return _gpu_name
    _gpu_name = ""
    try:
        out = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "(Get-CimInstance Win32_VideoController | Select-Object -First 1 -ExpandProperty Name)"],
            capture_output=True, text=True, timeout=15).stdout.strip()
        if out:
            _gpu_name = out.splitlines()[0][:42]
    except Exception:
        pass
    return _gpu_name


class PDH_FMT_COUNTERVALUE(ctypes.Structure):
    _fields_ = [("CStatus", ctypes.c_ulong), ("doubleValue", ctypes.c_double)]


def gpu_percent():
    """Utilização da GPU pelos contadores do Windows (PDH, nomes em inglês).

    Soma os motores gráficos como o Gerenciador de Tarefas faz por tipo;
    aqui pegamos o maior total por processo/motor para não passar de 100.
    Qualquer falha devolve None e o painel mostra --.
    """
    global _gpu_query, _gpu_counters, _gpu_at
    try:
        pdh = ctypes.windll.pdh
        now = time.time()
        if _gpu_query is None or now - _gpu_at > 120:
            if _gpu_query is not None:
                pdh.PdhCloseQuery(_gpu_query)
            query = ctypes.c_void_p()
            if pdh.PdhOpenQueryW(None, 0, ctypes.byref(query)) != 0:
                return None
            size = ctypes.c_ulong(0)
            path = "\\GPU Engine(*)\\Utilization Percentage"
            pdh.PdhExpandWildCardPathW(None, path, None, ctypes.byref(size), 0)
            if size.value == 0:
                pdh.PdhCloseQuery(query)
                return None
            buf = ctypes.create_unicode_buffer(size.value)
            if pdh.PdhExpandWildCardPathW(None, path, buf, ctypes.byref(size), 0) != 0:
                pdh.PdhCloseQuery(query)
                return None
            paths = []
            # A lista é multi-string: lê até ao duplo zero final.
            text = ""
            i = 0
            while True:
                chunk = ctypes.wstring_at(ctypes.addressof(buf) + i * 2)
                if not chunk:
                    break
                paths.append(chunk)
                i += len(chunk) + 1
            counters = []
            for item in paths:
                handle = ctypes.c_void_p()
                if pdh.PdhAddEnglishCounterW(query, item, 0, ctypes.byref(handle)) == 0:
                    counters.append(handle)
            if not counters:
                pdh.PdhCloseQuery(query)
                return None
            _gpu_query, _gpu_counters, _gpu_at = query, counters, now
            pdh.PdhCollectQueryData(_gpu_query)
            time.sleep(0.25)
        pdh.PdhCollectQueryData(_gpu_query)
        best = 0.0
        for handle in _gpu_counters:
            value = PDH_FMT_COUNTERVALUE()
            if pdh.PdhGetFormattedCounterValue(handle, 0x00000200, None, ctypes.byref(value)) == 0:
                best = max(best, float(value.doubleValue))
        return round(min(best, 100.0), 1)
    except Exception:
        return None


def stats():
    global _last, _last_at
    idle, total = cpu_times()
    now = time.time()
    d_idle, d_total = idle - _last[0], total - _last[1]
    cpu = round(100 * (1 - d_idle / d_total), 1) if d_total > 0 and now - _last_at > 0.2 else None
    if cpu is not None:
        _last, _last_at = (idle, total), now
    mem = MEMORYSTATUSEX()
    mem.dwLength = ctypes.sizeof(mem)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
    disk = shutil.disk_usage("C:\\")
    batt_pct, batt_charging = battery()
    net_down, net_up = network()
    return {
        "cpu_percent": cpu,
        "gpu_percent": gpu_percent(),
        "gpu_name": gpu_name(),
        "ram_used_gb": round((mem.ullTotalPhys - mem.ullAvailPhys) / 1e9, 1),
        "ram_total_gb": round(mem.ullTotalPhys / 1e9, 1),
        "ram_percent": round(100 * (mem.ullTotalPhys - mem.ullAvailPhys) / mem.ullTotalPhys, 1),
        "disk_free_gb": round(disk.free / 1e9),
        "disk_total_gb": round(disk.total / 1e9),
        "disk_percent": round(100 * disk.used / disk.total, 1),
        "battery_percent": batt_pct,
        "battery_charging": batt_charging,
        "net_down_bps": net_down,
        "net_up_bps": net_up,
        "uptime_hours": round(ctypes.windll.kernel32.GetTickCount64() / 3_600_000, 1),
    }


# Contadores globais: um pedido de cada vez.
STATS_LOCK = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path != "/stats" or not hmac.compare_digest((self.headers.get("X-Verbena-Token") or "").encode(), TOKEN.encode()):
            self.send_response(403)
            self.end_headers()
            return
        with STATS_LOCK:
            data = stats()
        body = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print(f"Agente do PC a ouvir em {BIND}:{PORT} (só rede de casa). Ctrl+C para parar.")
    print("Aviso: HTTP sem TLS, o token vai em claro na LAN. Firewall só em")
    print("rede privada, nunca abrir a porta no router (sem port-forward).")
    print(f"Token para colar no Redmi: {TOKEN}")
    ThreadingHTTPServer((BIND, PORT), Handler).serve_forever()
