
# Dahua Attendance (Python, Windows)

This is a **console** attendance forwarder for Dahua ASI/Access devices using the **official Dahua Python SDK**.
It logs in, subscribes to **ACCESS_CTL** events, prints them, and forwards each event to your HTTP API.

## 1) Install Python 3.10+ (x64) and pip

## 2) Install the Dahua NetSDK wheel
From this folder:

```powershell
pip install .\sdk\NetSDK-2.0.0.1-py3-none-win_amd64.whl
```

This installs the `NetSDK` package and the required DLLs to your Python site-packages.

## 3) Configure & run

Set env vars (PowerShell):

```powershell
$env:DAHUA_HOST="192.168.1.108"
$env:DAHUA_PORT="37777"
$env:DAHUA_USER="admin"
$env:DAHUA_PASS="YourPass"
$env:ATTEND_API="http://localhost:3000/api/attendance"   # your Node endpoint
python .\app\attendance.py
```

You should see:
- ✅ Logged in
- 📡 Subscribed
- ➡️ Attendance: { ... } + ✅ Forwarded to server

### Notes
- Ensure your device emits access events (face/card verified) and that the **device time is synced** (NTP).
- You can toggle image subscription with `NEED_PIC=0|1` (images are not forwarded in this sample).
- If you get DLL load issues, ensure you're on **Windows x64** and installed the wheel above.
