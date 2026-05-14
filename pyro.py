import cv2
import numpy as np
import time
import requests

SERVER_URL = "http://127.0.0.1:5000/fire"


class FireDetection:

    def __init__(self):
        self.last_alert_time = 0
        self.alert_message = ""
        self.alert_display_time = 0

    # 🔥 Fire Color Detection
    def detect_fire_color(self, frame):
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        lower1 = np.array([0, 120, 150])
        upper1 = np.array([15, 255, 255])

        lower2 = np.array([160, 120, 150])
        upper2 = np.array([180, 255, 255])

        mask = cv2.inRange(hsv, lower1, upper1) | cv2.inRange(hsv, lower2, upper2)

        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.dilate(mask, kernel, iterations=2)

        return mask

    # 🔥 Region Filtering
    def detect_regions(self, mask, frame):
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        regions = []

        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < 200:
                continue

            x, y, w, h = cv2.boundingRect(cnt)
            roi = frame[y:y+h, x:x+w]

            if roi.size == 0:
                continue

            hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
            gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)

            sat = np.mean(hsv[:, :, 1])
            val = np.mean(hsv[:, :, 2])
            texture = np.var(gray)

            if sat < 80: continue
            if val < 100: continue
            if texture < 80: continue

            regions.append((x, y, w, h))

        return regions

    # 🔥 Confidence
    def calculate_confidence(self, regions, mask):
        if not regions:
            return 0

        fire_pixels = cv2.countNonZero(mask)
        total_pixels = mask.shape[0] * mask.shape[1]

        return min((fire_pixels / total_pixels) * 2, 1.0)

    # 🔥 Send Alert + Save Message
    def send_alert(self, confidence):
        message = f"🔥 FIRE ALERT! Confidence: {confidence:.2f}"

        try:
            requests.post(SERVER_URL, json={"confidence": confidence})
        except:
            print("Server not reachable")

        # Save message for display
        self.alert_message = message
        self.alert_display_time = time.time()

    # 🔥 Main Processing
    def process(self, frame):
        frame = cv2.resize(frame, (640, 480))

        mask = self.detect_fire_color(frame)
        regions = self.detect_regions(mask, frame)
        confidence = self.calculate_confidence(regions, mask)

        fire_detected = confidence > 0.4

        return fire_detected, confidence, regions, mask


# 🎥 MAIN FUNCTION
def main():
    detector = FireDetection()
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Camera error")
        return

    print("🔥 Fire Detection Started")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        detected, confidence, regions, mask = detector.process(frame)

        display = cv2.resize(frame, (800, 600))

        sx = 800 / 640
        sy = 600 / 480

        # Draw bounding boxes
        for (x, y, w, h) in regions:
            x, y, w, h = int(x*sx), int(y*sy), int(w*sx), int(h*sy)
            cv2.rectangle(display, (x, y), (x+w, y+h), (0, 0, 255), 2)

        # Fire detected
        if detected:
            cv2.putText(display, "🔥 FIRE DETECTED!", (200, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)

            if time.time() - detector.last_alert_time > 5:
                detector.send_alert(confidence)
                detector.last_alert_time = time.time()

        # 🔥 Show SMS message on screen (5 seconds)
        if time.time() - detector.alert_display_time < 5:
            y0 = 80
            for i, line in enumerate(detector.alert_message.split("\n")):
                y = y0 + i * 30
                cv2.putText(display, line,
                            (50, y),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.8,
                            (0, 0, 255),
                            2)

        cv2.putText(display, f"Confidence: {confidence:.2f}",
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2)

        cv2.imshow("Fire Detection", display)
        cv2.imshow("Mask", mask)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()