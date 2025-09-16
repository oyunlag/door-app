
import os
import time
import json
import requests
from datetime import datetime
from ctypes import byref, c_int, c_ulong, c_void_p
from NetSDK.NetSDK import NetClient
from NetSDK.SDK_Struct import NET_DEVICEINFO_Ex
from NetSDK.SDK_Enum import EVENT_IVS_TYPE
from NetSDK.SDK_Callback import fAnalyzerDataCallBack

# ---- Config via env or defaults ----
HOST = os.getenv("DAHUA_HOST", "192.168.1.108")
PORT = int(os.getenv("DAHUA_PORT", "37777"))
USER = os.getenv("DAHUA_USER", "admin")
PASS = os.getenv("DAHUA_PASS", "YourPass")
API  = os.getenv("ATTEND_API", "http://localhost:3000/api/attendance")
NEED_PIC = int(os.getenv("NEED_PIC", "1"))  # 1=sub with images

def main():
    # Init and auto-reconnect
    NetClient.InitEx()
    NetClient.SetAutoReconnect(None, None)

    # Login
    dev_info = NET_DEVICEINFO_Ex()
    error = c_int(0)
    login = NetClient.LoginEx2(HOST, PORT, USER, PASS, 0, None, dev_info, error)
    if login == 0:
        raise RuntimeError("Login failed: " + str(NetClient.GetLastErrorMessage()))
    print(f"✅ Logged in to {HOST}. SN: {bytes(dev_info.sSerialNumber).decode('ascii', 'ignore').strip(chr(0))}")

    # Subscribe to Access Control events
    @fAnalyzerDataCallBack
    def analyzer_cb(lAnalyzerHandle, dwAlarmType, pAlarmInfo, pBuffer, dwBufSize, dwUser, nSequence, reserved):
        try:
            if dwAlarmType == EVENT_IVS_TYPE.ACCESS_CTL:
                # DEV_EVENT_ACCESS_CTL_INFO layout handled by NetClient in GetPointerData helper
                info = NetClient.GetPointerData(pAlarmInfo, "DEV_EVENT_ACCESS_CTL_INFO")
                # Extract strings (strip trailing nulls)
                user_id = info.stuUserInfo.szUserID.decode(errors="ignore").strip("\x00")
                name    = info.stuUserInfo.szName.decode(errors="ignore").strip("\x00")
                card    = info.stuUserInfo.szCardNo.decode(errors="ignore").strip("\x00")

                ts = f"{info.UTC.dwYear:04d}-{info.UTC.dwMonth:02d}-{info.UTC.dwDay:02d} " \
                     f"{info.UTC.dwHour:02d}:{info.UTC.dwMinute:02d}:{info.UTC.dwSecond:02d}"

                payload = {
                    "userId": user_id or card,
                    "name": name,
                    "cardNo": card,
                    "result": int(info.emAccessResult),
                    "method": int(info.emOpenMethod),
                    "doorNo": int(info.nDoor),
                    "timestamp": ts
                }
                print("➡️  Attendance:", payload)

                # Forward
                # try:
                #     r = requests.post(API, json=payload, timeout=3)
                #     if r.ok:
                #         print("   ✅ Forwarded to server")
                #     else:
                #         print(f"   ❌ Server error: {r.status_code} {r.text[:200]}")
                # except Exception as e:
                #     print("   ❌ POST failed:", e)
        except Exception as e:
            print("Callback error:", e)
        return 0

    event_id = NetClient.RealLoadPictureEx(login, 0, EVENT_IVS_TYPE.ACCESS_CTL, NEED_PIC, analyzer_cb, 0, None)
    if not event_id:
        raise RuntimeError("Subscribe failed: " + str(NetClient.GetLastErrorMessage()))
    print(f"📡 Subscribed to ACCESS_CTL events (needPic={NEED_PIC}). Forwarding to: {API}")

    try:
        while True:
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("Stopping...")
    finally:
        try:
            NetClient.StopLoadPic(event_id)
        except Exception:
            pass
        NetClient.Logout(login)
        NetClient.Cleanup()
        print("👋 Cleaned up.")

if __name__ == "__main__":
    main()
