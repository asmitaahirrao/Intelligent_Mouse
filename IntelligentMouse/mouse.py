import cv2
import mediapipe as mp
import pyautogui
import random
import threading
import time
import util
import speech_recognition as sr
from pynput.mouse import Button, Controller

# Initialize the mouse controller and screen dimensions
mouse = Controller()
screen_width, screen_height = pyautogui.size()

# Set up MediaPipe Hands for gesture detection
mpHands = mp.solutions.hands
hands = mpHands.Hands(
    static_image_mode=False,
    model_complexity=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7,
    max_num_hands=1
)

# Voice command flag
stop_threads = False

# Define voice thread to listen for commands
def voice_thread():
    global stop_threads
    r = sr.Recognizer()
    with sr.Microphone() as source:
        while not stop_threads:
            try:
                print("Listening for voice command...")
                audio = r.listen(source, timeout=5)  # Timeout after 5 seconds
                command = r.recognize_google(audio).lower()
                print(f"Command received: {command}")
                
                # Voice command operations
                if command == "left click":
                    pyautogui.click()
                    print("Left Click.")
                elif command == "right click":
                    pyautogui.rightClick()
                    print("Right Click.")
                elif command == "double click":
                    pyautogui.doubleClick()
                    print("Double Click.")
                elif command == "scroll up":
                    pyautogui.scroll(10)
                    print("Scrolled Up.")
                elif command == "scroll down":
                    pyautogui.scroll(-10)
                    print("Scrolled Down.")
                elif command == "screenshot":
                    pyautogui.screenshot("screenshot.png")
                    print("Screenshot taken.")
                elif command == "move up":
                    pyautogui.move(0, -20)
                    print("Mouse moved up.")
                elif command == "move down":
                    pyautogui.move(0, 20)
                    print("Mouse moved down.")
                elif command == "move left":
                    pyautogui.move(-20, 0)
                    print("Mouse moved left.")
                elif command == "move right":
                    pyautogui.move(20, 0)
                    print("Mouse moved right.")
                elif "maximize window" in command:
                    print("Maximizing window...")
                    pyautogui.hotkey('win', 'up')
                elif "minimize window" in command:
                    print("Minimizing window...")
                    pyautogui.hotkey('win', 'down')
                elif "volume up" in command:
                    print("Increasing volume...")
                    pyautogui.hotkey('volumeup')
                elif "volume down" in command:
                    print("Decreasing volume...")
                    pyautogui.hotkey('volumedown')
                elif "mute" in command:
                    print("Muting volume...")
                    pyautogui.hotkey('volumemute')
                elif "close window" in command:
                    print("Closing window...")
                    pyautogui.hotkey('alt', 'f4')
            except Exception as e:
                print(f"Error in voice recognition: {e}")
            time.sleep(1)  # Small delay to reduce processing load

# Start the voice thread
def start_voice_thread():
    global stop_threads
    stop_threads = False
    voice_thread_instance = threading.Thread(target=voice_thread)
    voice_thread_instance.start()

# Stop the voice thread
def stop_voice_thread():
    global stop_threads
    stop_threads = True

# Main gesture detection loop
def find_finger_tip(processed):
    if processed.multi_hand_landmarks:
        hand_landmarks = processed.multi_hand_landmarks[0]
        index_finger_tip = hand_landmarks.landmark[mpHands.HandLandmark.INDEX_FINGER_TIP]
        return index_finger_tip
    return None, None

def move_mouse(index_finger_tip):
    if index_finger_tip is not None:
        x = int(index_finger_tip.x * screen_width)
        y = int(index_finger_tip.y / 2 * screen_height)
        pyautogui.moveTo(x, y)

# Gesture Definitions
def is_left_click(landmark_list, thumb_index_dist):
    return (
        util.get_angle(landmark_list[5], landmark_list[6], landmark_list[8]) < 50 and
        util.get_angle(landmark_list[9], landmark_list[10], landmark_list[12]) > 90 and
        thumb_index_dist > 50
    )

def is_right_click(landmark_list, thumb_index_dist):
    return (
        util.get_angle(landmark_list[9], landmark_list[10], landmark_list[12]) < 50 and
        util.get_angle(landmark_list[5], landmark_list[6], landmark_list[8]) > 90 and
        thumb_index_dist > 50
    )

def is_double_click(landmark_list, thumb_index_dist):
    return (
        util.get_angle(landmark_list[5], landmark_list[6], landmark_list[8]) < 50 and
        util.get_angle(landmark_list[9], landmark_list[10], landmark_list[12]) < 50 and
        thumb_index_dist > 50
    )

def is_screenshot(landmark_list, thumb_index_dist):
    return (
        util.get_angle(landmark_list[5], landmark_list[6], landmark_list[8]) < 50 and
        util.get_angle(landmark_list[9], landmark_list[10], landmark_list[12]) < 50 and
        thumb_index_dist < 50
    )

def is_scroll_up(landmark_list):
    return (
        landmark_list[4][1] < landmark_list[2][1] and  # Thumb raised up
        landmark_list[8][1] > landmark_list[6][1] and  # Index curled
        landmark_list[12][1] > landmark_list[10][1] and  # Middle curled
        landmark_list[16][1] > landmark_list[14][1] and  # Ring curled
        landmark_list[20][1] > landmark_list[18][1]  # Pinky curled
    )

def is_scroll_down(landmark_list):
    return (
        landmark_list[8][1] > landmark_list[6][1] and
        landmark_list[12][1] > landmark_list[10][1]
    )

def detect_gesture(frame, landmark_list, processed):
    if len(landmark_list) >= 21:
        index_finger_tip = find_finger_tip(processed)
        thumb_index_dist = util.get_distance([landmark_list[4], landmark_list[5]])

        if util.get_distance([landmark_list[4], landmark_list[5]]) < 50 and util.get_angle(landmark_list[5], landmark_list[6], landmark_list[8]) > 90:
            move_mouse(index_finger_tip)
        elif is_left_click(landmark_list, thumb_index_dist):
            mouse.press(Button.left)
            mouse.release(Button.left)
            cv2.putText(frame, "Left Click", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        elif is_right_click(landmark_list, thumb_index_dist):
            mouse.press(Button.right)
            mouse.release(Button.right)
            cv2.putText(frame, "Right Click", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        elif is_double_click(landmark_list, thumb_index_dist):
            pyautogui.doubleClick()
            cv2.putText(frame, "Double Click", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
        elif is_screenshot(landmark_list, thumb_index_dist):
            im1 = pyautogui.screenshot()
            label = random.randint(1, 1000)
            im1.save(f'my_screenshot_{label}.png')
            cv2.putText(frame, "Screenshot Taken", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
        elif is_scroll_up(landmark_list):
            pyautogui.scroll(10)
            cv2.putText(frame, "Scroll Up", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
        elif is_scroll_down(landmark_list):
            pyautogui.scroll(-10)
            cv2.putText(frame, "Scroll Down", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

def main():
    draw = mp.solutions.drawing_utils
    cap = cv2.VideoCapture(0)

    # Start voice command thread
    start_voice_thread()

    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            frame = cv2.flip(frame, 1)
            frameRGB = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            processed = hands.process(frameRGB)

            landmark_list = []
            if processed.multi_hand_landmarks:
                hand_landmarks = processed.multi_hand_landmarks[0]
                draw.draw_landmarks(frame, hand_landmarks, mpHands.HAND_CONNECTIONS)
                for lm in hand_landmarks.landmark:
                    landmark_list.append((lm.x, lm.y))

            detect_gesture(frame, landmark_list, processed)

            cv2.imshow('Frame', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        stop_voice_thread()  # Stop voice listening thread
        cap.release()
        cv2.destroyAllWindows()

if __name__ == '__main__':
    main()