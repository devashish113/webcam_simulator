import cv2
import requests
import time
import base64
import json
from datetime import datetime

API_GATEWAY_URL = "https://h2dcv0tpta.execute-api.ap-south-1.amazonaws.com/dev/frame"
FRAME_INTERVAL = 2

def capture_and_send():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Could not open webcam")
        return

    print("✅ Webcam started. Sending frames to AWS...")
    print(f"📡 Target: {API_GATEWAY_URL}")
    print("-" * 50)

    frame_count = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        success, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
        if not success:
            continue

        # ✅ Base64 encode karke JSON mein bhejo
        frame_b64 = base64.b64encode(buffer.tobytes()).decode('utf-8')
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        frame_count += 1

        payload = {
            "frame": frame_b64,
            "timestamp": timestamp,
            "frame_id": frame_count
        }

        print(f"[{timestamp}] 📸 Frame #{frame_count} | Sending...")

        try:
            response = requests.post(
                API_GATEWAY_URL,
                json=json.dumps(payload),  # ← JSON bhej raha hai ab
                headers={"Content-Type": "application/json"},
                timeout=15
            )
            if response.status_code == 200:
                result = response.json()
                print(f"  ✅ Response: {result}")
            else:
                print(f"  ⚠️ Status {response.status_code}: {response.text}")

        except Exception as e:
            print(f"  ❌ Error: {e}")

        cv2.putText(frame, f"Frame #{frame_count}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("AI Surveillance Simulator", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

        time.sleep(FRAME_INTERVAL)

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    capture_and_send()