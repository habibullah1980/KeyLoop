import os
import json
import logging

# Set up simple logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("KeyLoopConfig")

DEFAULT_PROFILE_SETTINGS = {
    "start_hotkey": "F9",
    "stop_hotkey": "Esc",
    "macro_keys": ["space"],
    "delay_ms": 50,
    "repeat_infinitely": True,
    "repeat_count": 100
}

DEFAULT_CONFIG = {
    "active_profile": "Default",
    "profiles": {
        "Default": DEFAULT_PROFILE_SETTINGS.copy()
    }
}

class ConfigManager:
    def __init__(self, filename="config.json"):
        self.filename = filename
        self.config_path = self._determine_config_path()
        self.settings = DEFAULT_CONFIG.copy()
        self.load()

    def _determine_config_path(self):
        """Determine a writable path for the config file."""
        # Try local folder first
        local_path = os.path.abspath(self.filename)
        try:
            # Check if directory is writable
            dir_name = os.path.dirname(local_path)
            if not dir_name:
                dir_name = "."
            test_file = os.path.join(dir_name, ".write_test")
            with open(test_file, 'w') as f:
                f.write('test')
            os.remove(test_file)
            logger.info(f"Using local path for config: {local_path}")
            return local_path
        except Exception:
            # Fall back to user home directory
            home_dir = os.path.expanduser("~")
            keyloop_dir = os.path.join(home_dir, ".keyloop")
            try:
                os.makedirs(keyloop_dir, exist_ok=True)
                home_path = os.path.join(keyloop_dir, self.filename)
                logger.info(f"Using home folder for config: {home_path}")
                return home_path
            except Exception as e:
                logger.error(f"Failed to create home config directory: {e}. Using current directory.")
                return local_path

    def load(self):
        """Load settings from JSON config file, handling migration from old flat format."""
        if not os.path.exists(self.config_path):
            logger.info("Config file does not exist, using defaults.")
            self.settings = DEFAULT_CONFIG.copy()
            return self.settings

        try:
            with open(self.config_path, 'r') as f:
                loaded = json.load(f)
            
            # Check for migration from old flat format
            if "start_hotkey" in loaded or "macro_key" in loaded:
                logger.info("Old config format detected. Migrating to profiles format...")
                migrated_profile = DEFAULT_PROFILE_SETTINGS.copy()
                
                # Copy old settings
                if "start_hotkey" in loaded: migrated_profile["start_hotkey"] = loaded["start_hotkey"]
                if "stop_hotkey" in loaded: migrated_profile["stop_hotkey"] = loaded["stop_hotkey"]
                if "delay_ms" in loaded: migrated_profile["delay_ms"] = int(loaded["delay_ms"])
                if "repeat_infinitely" in loaded: migrated_profile["repeat_infinitely"] = bool(loaded["repeat_infinitely"])
                if "repeat_count" in loaded: migrated_profile["repeat_count"] = int(loaded["repeat_count"])
                
                # Migrate single macro_key to macro_keys list
                if "macro_key" in loaded:
                    migrated_profile["macro_keys"] = [loaded["macro_key"]]
                elif "macro_keys" in loaded:
                    migrated_profile["macro_keys"] = loaded["macro_keys"]
                
                self.settings = {
                    "active_profile": "Default",
                    "profiles": {
                        "Default": migrated_profile
                    }
                }
                self.save()
                logger.info("Migration completed successfully.")
                return self.settings

            # Parse and validate the new profile format structure
            if "active_profile" in loaded and "profiles" in loaded and isinstance(loaded["profiles"], dict):
                self.settings["active_profile"] = str(loaded["active_profile"])
                self.settings["profiles"] = {}
                
                for prof_name, prof_data in loaded["profiles"].items():
                    if isinstance(prof_data, dict):
                        profile_dict = DEFAULT_PROFILE_SETTINGS.copy()
                        # Load values with type check/fallback
                        for k, default_val in DEFAULT_PROFILE_SETTINGS.items():
                            if k in prof_data:
                                if k == "macro_keys" and isinstance(prof_data[k], list):
                                    profile_dict[k] = [str(x) for x in prof_data[k]]
                                # Compatibility with older single macro_key
                                elif k == "macro_keys" and "macro_key" in prof_data:
                                    profile_dict[k] = [str(prof_data["macro_key"])]
                                elif type(prof_data[k]) == type(default_val):
                                    profile_dict[k] = prof_data[k]
                                elif k == "delay_ms" and isinstance(prof_data[k], (int, float)):
                                    profile_dict[k] = int(prof_data[k])
                                elif k == "repeat_count" and isinstance(prof_data[k], (int, float)):
                                    profile_dict[k] = int(prof_data[k])
                        
                        self.settings["profiles"][prof_name] = profile_dict
                
                # Check active profile validity
                if self.settings["active_profile"] not in self.settings["profiles"]:
                    if self.settings["profiles"]:
                        self.settings["active_profile"] = list(self.settings["profiles"].keys())[0]
                    else:
                        self.settings["active_profile"] = "Default"
                        self.settings["profiles"] = {"Default": DEFAULT_PROFILE_SETTINGS.copy()}
                
                logger.info("Configuration successfully loaded.")
            else:
                logger.warning("Invalid config format, resetting to default.")
                self.settings = DEFAULT_CONFIG.copy()
                self.save()
                
        except Exception as e:
            logger.error(f"Error loading configuration: {e}. Resetting to defaults.")
            self.settings = DEFAULT_CONFIG.copy()
            self.save()
            
        return self.settings

    def save(self):
        """Save current settings to JSON config file."""
        try:
            with open(self.config_path, 'w') as f:
                json.dump(self.settings, f, indent=4)
            logger.info("Configuration saved successfully.")
            return True
        except Exception as e:
            logger.error(f"Error saving configuration to {self.config_path}: {e}")
            return False

    def get_active_profile_name(self):
        """Get the active profile name."""
        return self.settings.get("active_profile", "Default")

    def get_active_settings(self):
        """Get the settings dictionary of the currently active profile."""
        active = self.get_active_profile_name()
        if active not in self.settings.get("profiles", {}):
            # Fallback/heal configuration if broken
            if "profiles" not in self.settings:
                self.settings["profiles"] = {}
            self.settings["profiles"][active] = DEFAULT_PROFILE_SETTINGS.copy()
        return self.settings["profiles"][active]

    def get_all_profiles(self):
        """Return a list of all profile names."""
        return list(self.settings.get("profiles", {}).keys())

    def create_profile(self, name):
        """Create a new profile copying the active profile's settings."""
        name = name.strip()
        if not name:
            return False, "Profile name cannot be empty."
        
        profiles = self.settings.setdefault("profiles", {})
        if name in profiles:
            return False, f"Profile '{name}' already exists."
        
        # Clone active settings as starting template
        profiles[name] = self.get_active_settings().copy()
        self.settings["active_profile"] = name
        self.save()
        return True, f"Profile '{name}' created."

    def delete_profile(self, name):
        """Delete a profile by name. Cannot delete the active profile if it's the last one."""
        profiles = self.settings.get("profiles", {})
        if name not in profiles:
            return False, f"Profile '{name}' does not exist."
            
        if len(profiles) <= 1:
            return False, "Cannot delete the only remaining profile."
            
        # If we are deleting the active profile, switch active first
        if self.get_active_profile_name() == name:
            for other_name in profiles:
                if other_name != name:
                    self.settings["active_profile"] = other_name
                    break
                    
        del profiles[name]
        self.save()
        return True, f"Profile '{name}' deleted."

    def set_active_profile(self, name):
        """Switch active profiles."""
        if name not in self.settings.get("profiles", {}):
            return False
        self.settings["active_profile"] = name
        self.save()
        return True

    def update_active_setting(self, key, value):
        """Update a setting value inside the active profile."""
        active_settings = self.get_active_settings()
        
        # We need validation
        if key == "delay_ms":
            value = max(1, int(value))
        elif key == "repeat_count":
            value = max(1, int(value))
        elif key == "repeat_infinitely":
            value = bool(value)
        elif key == "macro_keys":
            if not isinstance(value, list):
                value = [str(value)]
            value = [str(x) for x in value]
        elif key in ["start_hotkey", "stop_hotkey"]:
            value = str(value)
            
        active_settings[key] = value
        self.save()
        return True
