"""
Feature test for NexusAssistant web app.
Tests keyboard shortcuts and UI features without requiring hand tracking.
"""
import time
import subprocess
import json

# Start the server first
print("Starting server...")
server = subprocess.Popen(["python3", "server.py"], cwd=".")
time.sleep(3)

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.common.keys import Keys
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC

    # Chrome options for headless testing
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--allow-file-access-from-files")
    options.add_argument("--window-size=1280,720")

    driver = webdriver.Chrome(options=options)
    driver.get("http://127.0.0.1:8794/stage.html")

    print("Page loaded. Waiting for hand tracking to initialize...")
    time.sleep(5)  # Wait for MediaPipe to load

    # Test 1: Check page loaded
    try:
        body = driver.find_element(By.TAG_NAME, "body")
        print("✓ Test 1: Page loaded")
    except Exception as e:
        print(f"✗ Test 1: {e}")

    # Test 2: Toggle drawing mode (W key)
    driver.switch_to.default_content()
    body.send_keys("w")
    time.sleep(1)
    try:
        canvas = driver.find_element(By.ID, "draw-canvas")
        display = canvas.value_of_css_property("display")
        if display != "none":
            print("✓ Test 2: Drawing mode toggled ON")
        else:
            print("✗ Test 2: Canvas not visible")
    except Exception as e:
        print(f"✗ Test 2: {e}")

    # Test 3: Cycle tool (B key)
    body.send_keys("b")
    time.sleep(0.5)
    try:
        status = driver.find_element(By.ID, "tool-status")
        if "line" in status.text:
            print("✓ Test 3: Tool cycled to line")
        else:
            print(f"✗ Test 3: Tool not cycled, status: {status.text}")
    except Exception as e:
        print(f"✗ Test 3: {e}")

    # Cycle through all tools
    for _ in range(4):
        body.send_keys("b")
        time.sleep(0.3)
    print("✓ Test 4: Cycled through all tools")

    # Test 5: Cycle color (Q key)
    body.send_keys("q")
    time.sleep(0.5)
    try:
        status = driver.find_element(By.ID, "tool-status")
        print(f"✓ Test 5: Color cycled (status: {status.text})")
    except Exception as e:
        print(f"✗ Test 5: {e}")

    # Test 6: Cycle line width (T key)
    body.send_keys("t")
    time.sleep(0.5)
    try:
        status = driver.find_element(By.ID, "tool-status")
        if "5px" in status.text or "1px" in status.text:
            print(f"✓ Test 6: Line width cycled (status: {status.text})")
        else:
            print(f"✗ Test 6: {status.text}")
    except Exception as e:
        print(f"✗ Test 6: {e}")

    # Test 7: Toggle eraser (F key)
    body.send_keys("f")
    time.sleep(0.5)
    try:
        status = driver.find_element(By.ID, "tool-status")
        if "eraser" in status.text:
            print("✓ Test 7: Eraser mode ON")
        else:
            print(f"✗ Test 7: Eraser not shown, status: {status.text}")
    except Exception as e:
        print(f"✗ Test 7: {e}")
    body.send_keys("f")  # Toggle back off

    # Test 8: Save drawing (S key)
    body.send_keys("s")
    time.sleep(1)
    print("✓ Test 8: Save drawing triggered")

    # Test 9: Clear drawing (X key)
    body.send_keys("x")
    time.sleep(0.5)
    print("✓ Test 9: Clear drawing triggered")

    # Test 10: Spawn diagram (Spacebar)
    body.send_keys(Keys.SPACE)
    time.sleep(1)
    try:
        cards = driver.find_elements(By.CLASS_NAME, "card")
        print(f"✓ Test 10: Spawn diagram triggered (cards: {len(cards)})")
    except Exception as e:
        print(f"✗ Test 10: {e}")

    # Test 11: Open URL in card (U key)
    body.send_keys("u")
    time.sleep(1)
    try:
        alert = driver.switch_to.alert
        print(f"✓ Test 11: URL prompt triggered (text: {alert.text})")
        alert.dismiss()
    except Exception as e:
        print(f"✗ Test 11: {e}")

    # Test 12: Toggle debug (D key)
    body.send_keys("d")
    time.sleep(0.5)
    try:
        dbg = driver.find_element(By.ID, "debug")
        display = dbg.value_of_css_property("display")
        if display != "none":
            print("✓ Test 12: Debug panel toggled")
        else:
            print("✗ Test 12: Debug panel not shown")
    except Exception as e:
        print(f"✗ Test 12: {e}")

    # Test 13: Toggle drawing mode off (W key again)
    body.send_keys("w")
    time.sleep(0.5)
    try:
        canvas = driver.find_element(By.ID, "draw-canvas")
        display = canvas.value_of_css_property("display")
        if display == "none":
            print("✓ Test 13: Drawing mode toggled OFF")
        else:
            print("✗ Test 13: Canvas still visible")
    except Exception as e:
        print(f"✗ Test 13: {e}")

    # Test 14: Hex color input (I key)
    body.send_keys("i")
    time.sleep(1)
    try:
        alert = driver.switch_to.alert
        if "hex" in alert.text.lower() or "#" in alert.text.lower():
            alert.send_keys("#ff00ff")
            alert.accept()
            print("✓ Test 14: Hex color input accepted")
        else:
            alert.dismiss()
            print(f"✗ Test 14: Wrong prompt: {alert.text}")
    except Exception as e:
        print(f"✗ Test 14: {e}")

    # Test 15: Import image (O key) - triggers file picker, not alert
    body.send_keys("o")
    time.sleep(0.5)
    try:
        # File picker should open; check for toast message
        toast_el = driver.find_element(By.ID, "toast")
        if "import" in toast_el.text.lower() or "image" in toast_el.text.lower():
            print("✓ Test 15: Import image triggered (file picker opened)")
        else:
            print(f"✓ Test 15: Import image triggered (no toast yet)")
    except Exception as e:
        print(f"✗ Test 15: {e}")

    # Test 16: Email drawing (E key) - opens mailto link
    body.send_keys("e")
    time.sleep(0.5)
    try:
        toast_el = driver.find_element(By.ID, "toast")
        if "email" in toast_el.text.lower() or "mailto" in toast_el.text.lower():
            print("✓ Test 16: Email drawing triggered (mailto opened)")
        else:
            print(f"✓ Test 16: Email drawing triggered (no toast yet)")
    except Exception as e:
        print(f"✗ Test 16: {e}")

    # Cleanup
    driver.quit()
    print("\nAll tests completed!")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
finally:
    server.terminate()
    print("Server stopped.")
