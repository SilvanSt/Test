from machine import Pin, time_pulse_us
import time

# Pin-Definitionen
pin_sensor_trig = Pin(5, Pin.OUT)
pin_sensor_echo = Pin(18, Pin.IN)

def entfernung():
    # Trigger-Pin für 2µs auf 0 setzen
    pin_sensor_trig.value(0)
    time.sleep_us(2)
    
    # 10µs Startimpuls senden
    pin_sensor_trig.value(1)
    time.sleep_us(10)
    pin_sensor_trig.value(0)
    
    # Echo-Signal einlesen (Timeout nach 30ms)
    dauer = time_pulse_us(pin_sensor_echo, 1, 30000)
    
    if dauer < 0:
        return -1
        
    # Distanz in cm berechnen (Schallgeschwindigkeit: 0.0343 cm/µs)
    dist = (dauer * 0.0343) / 2
    return round(dist, 1)

# Einfache Testschleife für die Konsole
while True:
    distanz = entfernung()
    if distanz == -1:
        print("Kein Hindernis erkannt")
    else:
        print("Distanz:", distanz, "cm")
    time.sleep(0.5)