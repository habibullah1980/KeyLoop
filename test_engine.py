import time
import os
import json
import logging
from config import ConfigManager, DEFAULT_CONFIG, DEFAULT_PROFILE_SETTINGS
from macro_engine import MacroEngine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TestRun")

def test_config_profiles():
    logger.info("Testing configuration profiles logic...")
    config_file = "test_profiles.json"
    if os.path.exists(config_file):
        os.remove(config_file)
        
    cfg = ConfigManager(config_file)
    
    # Verify defaults
    assert cfg.get_active_profile_name() == "Default"
    assert cfg.get_active_settings()["start_hotkey"] == "F9"
    assert cfg.get_active_settings()["macro_keys"] == ["space"]
    
    # Verify update active profile settings
    cfg.update_active_setting("delay_ms", 123)
    assert cfg.get_active_settings()["delay_ms"] == 123
    
    # Create profile
    success, msg = cfg.create_profile("Gaming")
    assert success is True
    assert cfg.get_active_profile_name() == "Gaming"
    assert cfg.get_active_settings()["delay_ms"] == 123  # copied from active profile
    
    # Update new profile settings
    cfg.update_active_setting("delay_ms", 456)
    assert cfg.get_active_settings()["delay_ms"] == 456
    
    # Switch profile back
    assert cfg.set_active_profile("Default") is True
    assert cfg.get_active_profile_name() == "Default"
    assert cfg.get_active_settings()["delay_ms"] == 123
    
    # Delete profile
    success, msg = cfg.delete_profile("Gaming")
    assert success is True
    assert "Gaming" not in cfg.get_all_profiles()
    
    # Clean up
    if os.path.exists(cfg.config_path):
        os.remove(cfg.config_path)
    logger.info("Configuration profiles test passed!")

def test_config_migration():
    logger.info("Testing configuration legacy format migration...")
    config_file = "test_migration.json"
    if os.path.exists(config_file):
        os.remove(config_file)
        
    # Create old flat style configuration file
    old_data = {
        "start_hotkey": "F12",
        "stop_hotkey": "Escape",
        "macro_key": "x",
        "delay_ms": 77,
        "repeat_infinitely": False,
        "repeat_count": 55
    }
    with open(config_file, 'w') as f:
        json.dump(old_data, f)
        
    # Instantiate manager (should trigger load and migrate automatically)
    cfg = ConfigManager(config_file)
    
    # Verify migrated values
    assert cfg.get_active_profile_name() == "Default"
    active_settings = cfg.get_active_settings()
    assert active_settings["start_hotkey"] == "F12"
    assert active_settings["stop_hotkey"] == "Escape"
    assert active_settings["macro_keys"] == ["x"]
    assert active_settings["delay_ms"] == 77
    assert active_settings["repeat_infinitely"] is False
    assert active_settings["repeat_count"] == 55
    
    # Clean up
    if os.path.exists(cfg.config_path):
        os.remove(cfg.config_path)
    logger.info("Configuration migration test passed!")

def test_multi_key_engine():
    logger.info("Testing multi-key macro engine execution...")
    config_file = "test_multi_engine.json"
    if os.path.exists(config_file):
        os.remove(config_file)
        
    cfg = ConfigManager(config_file)
    active_settings = cfg.get_active_settings()
    
    # Configure simultaneous keys and short delay
    cfg.update_active_setting("macro_keys", ["space", "ctrl"])
    cfg.update_active_setting("delay_ms", 100)
    cfg.update_active_setting("repeat_infinitely", True)
    
    events = []
    def callback(event_type, msg):
        logger.info(f"Engine event: {event_type} | {msg}")
        events.append(event_type)
        
    engine = MacroEngine(cfg, status_callback=callback)
    
    # Start engine
    logger.info("Starting engine...")
    started = engine.start()
    assert started is True
    assert engine.is_running is True
    
    # Wait for repetition ticks
    time.sleep(0.6)
    
    # Stop engine
    logger.info("Stopping engine...")
    stopped = engine.stop()
    assert stopped is True
    assert engine.is_running is False
    
    # Cleanup
    engine.cleanup()
    if os.path.exists(cfg.config_path):
        os.remove(cfg.config_path)
        
    # Verify stats simulated
    assert engine.total_presses > 0
    assert "start" in events
    assert "stop" in events or "finished" in events
    logger.info("Multi-key engine execution test passed!")

if __name__ == "__main__":
    try:
        test_config_profiles()
        test_config_migration()
        test_multi_key_engine()
        print("ALL TESTS PASSED")
    except Exception as e:
        logger.error(f"TEST FAILED: {e}", exc_info=True)
        exit(1)
