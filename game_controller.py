import threading
import time
from pynput import keyboard
from pynput.keyboard import Key, Controller

class GameController:
    def __init__(self):
        self.keyboard = Controller()
        self.active_keys = set()
        self.left_keys = {'1': 1.0, '2': 0.8, '3': 0.6, '4': 0.4}  # Keys and their duty cycles
        self.right_keys = {'9': 1.0, '8': 0.8, '7': 0.6, '6': 0.4}  # Keys and their duty cycles
        self.left_pressed = False
        self.right_pressed = False
        self.running = True
        # Start the duty cycle threads
        self.left_thread = threading.Thread(target=self._left_duty_cycle)
        self.right_thread = threading.Thread(target=self._right_duty_cycle)
        self.left_thread.daemon = True
        self.right_thread.daemon = True
        self.left_thread.start()
        self.right_thread.start()

    def _left_duty_cycle(self):
        while self.running:
            if self.left_pressed and self.get_active_duty_cycle(self.left_keys) < 1.0:
                # Press the left arrow key
                self.keyboard.press(Key.left)
                # Hold for duty cycle duration
                time.sleep(0.1 * self.get_active_duty_cycle(self.left_keys))
                # Release the key
                self.keyboard.release(Key.left)
                # Wait for the remainder of the cycle
                time.sleep(0.1 * (1 - self.get_active_duty_cycle(self.left_keys)))
            elif self.left_pressed:
                # For 100% duty cycle, just keep the key pressed
                self.keyboard.press(Key.left)
                time.sleep(0.1)
            else:
                self.keyboard.release(Key.left)
                time.sleep(0.1)

    def _right_duty_cycle(self):
        while self.running:
            if self.right_pressed and self.get_active_duty_cycle(self.right_keys) < 1.0:
                # Press the right arrow key
                self.keyboard.press(Key.right)
                # Hold for duty cycle duration
                time.sleep(0.1 * self.get_active_duty_cycle(self.right_keys))
                # Release the key
                self.keyboard.release(Key.right)
                # Wait for the remainder of the cycle
                time.sleep(0.1 * (1 - self.get_active_duty_cycle(self.right_keys)))
            elif self.right_pressed:
                # For 100% duty cycle, just keep the key pressed
                self.keyboard.press(Key.right)
                time.sleep(0.1)
            else:
                self.keyboard.release(Key.right)
                time.sleep(0.1)

    def get_active_duty_cycle(self, key_map):
        active_duties = [key_map[key] for key in self.active_keys if key in key_map]
        return max(active_duties) if active_duties else 0.0

    def on_press(self, key):
        try:
            key_char = key.char.lower()
            if key_char in self.left_keys:
                self.active_keys.add(key_char)
                self.left_pressed = True
            elif key_char in self.right_keys:
                self.active_keys.add(key_char)
                self.right_pressed = True
        except AttributeError:
            if key == Key.esc:
                self.running = False
                return False

    def on_release(self, key):
        try:
            key_char = key.char.lower()
            if key_char in self.left_keys:
                self.active_keys.discard(key_char)
                if not any(k in self.active_keys for k in self.left_keys):
                    self.left_pressed = False
            elif key_char in self.right_keys:
                self.active_keys.discard(key_char)
                if not any(k in self.active_keys for k in self.right_keys):
                    self.right_pressed = False
        except AttributeError:
            pass

def main():
    controller = GameController()
    with keyboard.Listener(
        on_press=controller.on_press,
        on_release=controller.on_release
    ) as listener:
        listener.join()

if __name__ == "__main__":
    main()