from lcd128_32 import lcd128_32
import time

# Pin-Definitionen und Display initialisieren
PIN_SDA = 21
PIN_SCL = 22

display = lcd128_32(PIN_SDA, PIN_SCL, 0, 0x3f)
display.Clear()

# Einfacher Funktionstest für die Textausgabe
while True:
    display.Clear()
    display.Cursor(0, 0)
    display.Display("Zeile 1")
    display.Cursor(1, 0)
    display.Display("Zeile 2")
    time.sleep(2)