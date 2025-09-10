import mss
import numpy as np
import cv2
from Quartz import CGWindowListCopyWindowInfo, kCGWindowListOptionOnScreenOnly, kCGNullWindowID

# Step 1: Get all open windows
window_list = CGWindowListCopyWindowInfo(kCGWindowListOptionOnScreenOnly, kCGNullWindowID)

print("Open windows:")
target_bounds = None
for win in window_list:
    name = win.get("kCGWindowName", "")
    owner = win.get("kCGWindowOwnerName", "")
    bounds = win.get("kCGWindowBounds", {})
    if name or owner:
        print(f"- {owner}: {name} {bounds}")

    # Step 2: Detect the emulator window (Android Device instead of MuMu Manager)
    if "Android" in owner or "Android" in name:
        target_bounds = bounds

if not target_bounds:
    raise Exception("Android Device window not found! Check the printed list above to confirm its exact name.")

# Step 3: Convert bounds into mss format
left = int(target_bounds["X"])
top = int(target_bounds["Y"])
width = int(target_bounds["Width"])
height = int(target_bounds["Height"])

monitor = {"top": top, "left": left, "width": width, "height": height}
print("Android Device window detected:", monitor)

# Step 4: Capture the emulator
with mss.mss() as sct:
    while True:
        # Re-check if the window bounds exist PREVENTS ERRORS IF WINDOW DOESN'T EXIST OR IS CLOSED
        if not target_bounds:
            window_list = CGWindowListCopyWindowInfo(kCGWindowListOptionOnScreenOnly, kCGNullWindowID)
            for win in window_list:
                name = win.get("kCGWindowName", "")
                owner = win.get("kCGWindowOwnerName", "")
                bounds = win.get("kCGWindowBounds", {})
                if "Android" in owner or "Android" in name:
                    target_bounds = bounds
                    left = int(target_bounds["X"])
                    top = int(target_bounds["Y"])
                    width = int(target_bounds["Width"])
                    height = int(target_bounds["Height"])
                    monitor = {"top": top, "left": left, "width": width, "height": height}
                    print("Android Device window detected again:", monitor)
                    break

        if not target_bounds:
            print("Window not found, retrying...")
            cv2.waitKey(500)
            continue

        img = np.array(sct.grab(monitor))
        img = img[:, :, :3]  # remove alpha

        cv2.imshow("Android Device Capture", img)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

cv2.destroyAllWindows()



