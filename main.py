import tkinter as tk
import sys
import logging
from config import ConfigManager
from macro_engine import MacroEngine
from gui import KeyLoopGUI

# Set up logging with console/file configurations
logger = logging.getLogger("KeyLoopMain")

def main():
    try:
        # Initialize configuration manager
        config = ConfigManager()

        # Initialize macro execution engine
        engine = MacroEngine(config)

        # Setup tkinter root window
        root = tk.Tk()

        # Initialize the custom GUI dashboard
        app = KeyLoopGUI(root, config, engine)

        # Handle clean closing of applications (unhooking threads and keyboard hooks)
        def on_closing():
            logger.info("Application shutting down...")
            try:
                engine.cleanup()
            except Exception as e:
                logger.error(f"Error during engine cleanup: {e}")
            try:
                root.destroy()
            except Exception as e:
                logger.error(f"Error destroying GUI: {e}")
            sys.exit(0)

        root.protocol("WM_DELETE_WINDOW", on_closing)

        # Execute Tkinter main event loop
        root.mainloop()

    except Exception as e:
        logger.critical(f"Unhandled exception during startup: {e}", exc_info=True)
        # If GUI fails to launch, try to show error before crashing
        try:
            from tkinter import messagebox
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Fatal Error", f"Failed to launch KeyLoop:\n{e}")
        except Exception:
            pass
        sys.exit(1)

if __name__ == "__main__":
    main()
