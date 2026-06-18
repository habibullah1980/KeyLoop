import threading
import time
import keyboard
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("KeyLoopEngine")

# Normalize keyboard library event.name values to the short names stored in config
# The keyboard library fires e.g. 'escape', 'space', 'enter' etc.
# We normalize both the event name AND the stored config value so comparisons always match.
KEY_NAME_NORMALIZE = {
    "escape": "esc",
    "space": "space",
    "enter": "enter",
    "return": "enter",
    "backspace": "backspace",
    "tab": "tab",
    "delete": "delete",
    "insert": "insert",
    "home": "home",
    "end": "end",
    "page up": "page up",
    "page down": "page down",
    "caps lock": "caps lock",
    "num lock": "num lock",
    "scroll lock": "scroll lock",
    "print screen": "print screen",
    "pause": "pause",
    "left ctrl": "ctrl",
    "right ctrl": "ctrl",
    "left shift": "shift",
    "right shift": "shift",
    "left alt": "alt",
    "right alt": "alt",
    "left windows": "windows",
    "right windows": "windows",
    "up": "up",
    "down": "down",
    "left": "left",
    "right": "right",
}

def normalize_key(name: str) -> str:
    """Normalize a key name to the short form used in config (e.g. 'escape' -> 'esc')."""
    if not name:
        return ""
    n = name.lower().strip()
    return KEY_NAME_NORMALIZE.get(n, n)

class MacroEngine:
    def __init__(self, config_manager, status_callback=None):
        self.config = config_manager
        self.status_callback = status_callback
        
        self.is_running = False
        self.thread = None
        self.stop_event = threading.Event()
        
        # Keep track of pressed keys to ignore repeat events
        self.pressed_keys = set()
        
        # Debounce timestamps
        self.last_start_time = 0.0
        self.last_stop_time = 0.0
        
        # Global keyboard hook handler
        self.hook_handler = None
        
        # Statistics
        self.total_presses = 0
        self.current_cps = 0.0
        
        # Lock for safe thread status updates
        self.lock = threading.Lock()
        
        # Setup initial hotkeys
        self.setup_hotkeys()
        self.setup_panic_key()
        
    def setup_panic_key(self):
        """Set up the hardcoded panic hotkey."""
        try:
            # Register panic key globally (Ctrl+Shift+P and Ctrl+Alt+Shift+P)
            keyboard.add_hotkey("ctrl+shift+p", self.panic_stop, suppress=False)
            keyboard.add_hotkey("ctrl+alt+shift+p", self.panic_stop, suppress=False)
            logger.info("Panic hotkeys registered (Ctrl+Shift+P).")
        except Exception as e:
            logger.error(f"Failed to register panic hotkey: {e}")

    def setup_hotkeys(self):
        """Register start/stop hotkeys using a global hook to avoid key-repeat oscillations."""
        self.clear_hotkeys()
        
        try:
            self.hook_handler = keyboard.hook(self._on_key_event)
            logger.info("Global keyboard hook registered successfully.")
        except Exception as e:
            logger.error(f"Failed to register keyboard hook: {e}")
            self._trigger_callback("error", f"Hook registration error: {e}")

    def _on_key_event(self, event):
        """Process keyboard events sequentially, ignoring repeats and matching hotkeys."""
        settings = self.config.get_active_settings()
        # Normalize both the stored config keys and the incoming event key
        start_key = normalize_key(settings.get("start_hotkey", "F9"))
        stop_key  = normalize_key(settings.get("stop_hotkey", "Esc"))
        
        if not event.name:
            return
            
        # Always normalize the incoming event name for consistent comparison
        key_name = normalize_key(event.name)
        
        if event.event_type == keyboard.KEY_DOWN:
            # Ignore OS-level key-repeat events (key held down)
            if key_name not in self.pressed_keys:
                self.pressed_keys.add(key_name)
                logger.debug(f"Key DOWN: [{key_name}] | start={start_key} stop={stop_key}")
                
                if key_name == start_key:
                    logger.info(f"Start hotkey [{start_key}] physically pressed.")
                    self.start_from_hotkey()
                elif key_name == stop_key:
                    logger.info(f"Stop hotkey [{stop_key}] physically pressed.")
                    self.stop_from_hotkey()
                    
        elif event.event_type == keyboard.KEY_UP:
            self.pressed_keys.discard(key_name)

    def clear_hotkeys(self):
        """Remove previously registered global hook."""
        if self.hook_handler is not None:
            try:
                keyboard.unhook(self.hook_handler)
                logger.info("Keyboard hook unregistered.")
            except Exception:
                pass
            self.hook_handler = None
        self.pressed_keys.clear()

    def update_hotkeys(self):
        """Re-register hotkeys after configuration change."""
        self.setup_hotkeys()

    def start_from_hotkey(self):
        """Trigger start from global hotkey callback (run on new thread to prevent block)."""
        threading.Thread(target=self.start, daemon=True).start()

    def stop_from_hotkey(self):
        """Trigger stop from global hotkey callback (run on new thread to prevent block)."""
        threading.Thread(target=self.stop, daemon=True).start()

    def start(self):
        """Start the macro execution loop in a background thread."""
        now = time.time()
        with self.lock:
            # Debounce: Do not allow restart within 400ms of stopping
            if now - self.last_stop_time < 0.4:
                logger.info("Ignoring start request (debouncing close to stop event).")
                return False
                
            # Debounce: Prevent double start triggers within 400ms
            if now - self.last_start_time < 0.4:
                logger.info("Ignoring start request (debouncing close to start event).")
                return False
                
            if self.is_running:
                logger.info("Macro engine is already running.")
                return False
            
            self.is_running = True
            self.last_start_time = now
            self.stop_event.clear()
            
            # Reset stats for the run
            self.current_cps = 0.0
            
            self.thread = threading.Thread(target=self._run_loop, daemon=True)
            self.thread.start()
            
        logger.info("Macro engine started.")
        self._trigger_callback("start", "Macro engine running")
        return True

    def stop(self):
        """Signal the macro execution loop to stop."""
        now = time.time()
        was_running = False
        with self.lock:
            # Prevent stopping if started less than 100ms ago to protect thread transitions
            if now - self.last_start_time < 0.1:
                return False
                
            if self.is_running:
                self.is_running = False
                self.stop_event.set()
                self.last_stop_time = now
                was_running = True
                # Clear all tracked key states so a held-down stop key
                # doesn't immediately retrigger once released and re-pressed
                self.pressed_keys.clear()
                
        if was_running:
            logger.info("Macro engine stopped.")
            self._trigger_callback("stop", "Macro engine stopped")
            return True
        return False

    def panic_stop(self):
        """Emergency panic stop. Immediately terminates execution."""
        was_running = self.stop()
        logger.warning("PANIC! Emergency halt triggered.")
        self._trigger_callback("panic", "Emergency Panic Halted")
        return was_running

    def _run_loop(self):
        """Main execution loop that simulates multiple key presses simultaneously."""
        settings = self.config.get_active_settings()
        macro_keys = settings.get("macro_keys", ["space"])
        delay_ms = settings.get("delay_ms", 50)
        repeat_infinitely = settings.get("repeat_infinitely", True)
        repeat_count = settings.get("repeat_count", 100)
        
        # Ensure we have at least one key to simulate
        if not macro_keys:
            macro_keys = ["space"]
            
        delay_s = max(0.001, delay_ms / 1000.0)
        press_count = 0
        
        # For CPS calculations
        cps_interval = 0.5  # Calculate CPS twice a second for smoother display
        last_cps_time = time.time()
        presses_in_interval = 0
        
        logger.info(f"Loop running: Keys={macro_keys}, Delay={delay_ms}ms, Infinite={repeat_infinitely}, Count={repeat_count}")
        
        # Test if the macro keys can be simulated safely
        for key in macro_keys:
            try:
                keyboard.press(key)
                time.sleep(0.001)
                keyboard.release(key)
            except Exception as e:
                logger.error(f"Invalid macro key '{key}': {e}")
                with self.lock:
                    self.is_running = False
                self._trigger_callback("error", f"Invalid macro key: '{key}'")
                self._trigger_callback("finished", "Macro engine stopped due to error")
                return

        while self.is_running and not self.stop_event.is_set():
            if not repeat_infinitely and press_count >= repeat_count:
                break
                
            try:
                # Press all keys in the combination simultaneously
                for key in macro_keys:
                    keyboard.press(key)
                
                time.sleep(0.002) # Extremely fast physical hold time
                
                # Release all keys in reverse order
                for key in reversed(macro_keys):
                    keyboard.release(key)
                
                # Update stats
                press_count += 1
                presses_in_interval += 1
                
                with self.lock:
                    self.total_presses += 1
                
                # Check CPS timing
                now = time.time()
                elapsed = now - last_cps_time
                if elapsed >= cps_interval:
                    self.current_cps = presses_in_interval / elapsed
                    presses_in_interval = 0
                    last_cps_time = now
                    self._trigger_callback("stats", f"CPS: {self.current_cps:.1f} | Total: {self.total_presses}")
                
            except Exception as e:
                logger.error(f"Error simulating combination {macro_keys}: {e}")
                self._trigger_callback("error", f"Simulation error: {e}")
                break
                
            # Sleep for the remainder of the interval, checking stop event responsively
            sleep_time_left = delay_s - 0.003
            chunk_size = 0.005 # Check stop flag every 5ms
            while sleep_time_left > 0 and self.is_running and not self.stop_event.is_set():
                time.sleep(min(chunk_size, sleep_time_left))
                sleep_time_left -= chunk_size
                
        # Final cleanup
        with self.lock:
            self.is_running = False
            self.current_cps = 0.0
            
        self._trigger_callback("finished", "Macro engine idle")

    def _trigger_callback(self, event_type, message):
        """Invoke GUI callback if registered, thread-safely."""
        if self.status_callback:
            try:
                self.status_callback(event_type, message)
            except Exception as e:
                logger.error(f"Error in status callback: {e}")

    def cleanup(self):
        """Clean up all hooks on exit."""
        self.stop()
        self.clear_hotkeys()
        try:
            keyboard.unhook_all()
        except Exception:
            pass
