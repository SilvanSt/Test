# Quellen:
# Display-Bibliothek (lcd128_32): https://docs.keyestudio.com/projects/KS5012/en/latest/docs/4-1Python.html#thonny-common-operations
# Grundstruktur/Dummycodes (Sensor, Display Text & Balken): KI-Unterstützung (Gemini)
# Zusammenführung und Anpassung in Eigenleistung erledigt

from lcd128_32 import lcd128_32
from machine import Pin, time_pulse_us
import time

# Pin-Definitionen
pin_sensor_trig = Pin(5, Pin.OUT)
pin_sensor_echo = Pin(18, Pin.IN)

pin_piper = Pin(25, Pin.OUT)

Display_SDA = 21
Display_SCL = 22
display = lcd128_32(Display_SDA, Display_SCL, 0, 0x3f)


#Funktion um Distanz abzurufen:
def entfernung():
    # trig-Pin für 2µs auf 0 setzen
    pin_sensor_trig.value(0)
    time.sleep_us(2)
    
    # 10µs Impuls senden
    pin_sensor_trig.value(1)
    time.sleep_us(10)
    pin_sensor_trig.value(0)
    
    # Echo-Signal einlesen (Timeout nach 30ms)
    dauer = time_pulse_us(pin_sensor_echo, 1, 30000)
    
    # Zeitüberschreitung 30ms oder Kein Objekt
    if dauer < 0:
        return -1 
        
    # Distanz in cm berechnen
    dist = (dauer * 0.0343) / 2 #Schallgeschwindigkeit in Luft: 0.0343cm/µs
    dist = round(dist, 1)
    return dist

#Distanz wird in Gefahrenstufen aufgeteilt:
#Ausgabe [stufe, piperimpuls, text display, text display zusatz, distanz display]
def auswertung(distanz):
    if distanz > 50:
        return [4, 0, "Feind wird gesucht", "Distanz >50cm", ""]
    elif distanz <= 50 and distanz > 30:
        return [3, 2, "Feind in der Naehe", "Distanz:", f"{distanz} cm"]
    elif distanz <=30 and distanz > 20:
        return [2, 1, "Feind ist nah!", "Distanz:", f"{distanz} cm"]
    elif distanz <= 20 and distanz > 10:
        return [1, 0.5, "Feind sehr nah!!", "Distanz:", f"{distanz} cm"]
    elif distanz <= 10 and distanz >= 0:
        return [0, 0.1, "ALARM, ALARM!", "Distanz: <10cm", ""]
    #bei Fehlern wird -1 wiedergeben
    else:
        return [-1, 0, "Feind wird gesucht", "Distanz >50cm", ""]

#Display Code Balken:
def displaybalken(distanz):
    
    zeilebalken = 3 #Zeile 0 bis 3 sind möglich
    
    if distanz >= 0 and distanz <= 50:
        prozent = round(1/50*(50-distanz),1)
        prozent = prozent * 100
        voll = round(126/100*prozent + 1,)
        leer = 127-voll
    else:
        voll = 1
        leer = 126


    # Liste Balken (1 Pixel links Rand, Pixel voll, Pixel leer mit Rahmen + 1 Pixel rechter Rand = 128 Pixel)
    pixel_spalten = [255] * voll + [129] * leer + [255]
    
    # 1. Dem Display sagen, in welche Zeile (0 bis 3) und an welche X-Position (0 bis 127) gemalt wird
    display.WriteByte_command(0xb0 + zeilebalken)
    display.WriteByte_command(0x10 + (0 // 16))
    display.WriteByte_command(0x00 + (0 % 16))
    
    # 2. Die einzelnen Pixel-Spalten ans Display schicken
    for spalte in pixel_spalten:
        display.WriteByte_dat(spalte)

#Display Code Text
def displaytext(zeiletext,xposition, textinhalt):
    
    display.Cursor(zeiletext, xposition)
    display.Display(textinhalt)



#Variablen-Definition
stufe_alt = -2
stufe_test1 = -1
dist_alt = 0

#Begrüssung:
print("Welcom back Champ, Feind wird gesucht")
#Displayausgabe
display.Clear()
displaytext(0, 0, "Welcome back Champ")
displaytext(2, 0, "Feind wird gesucht")
                
time.sleep(3)

while True:

    #Sicherheitsschleife (wenn zwei Messungen hintereinander gleich sind, wird das Ergebnis verwendet)
    zähler = 0
    while zähler < 2:
        distanz = entfernung()
        
        ergebnis = auswertung(distanz)
        stufe = ergebnis[0]
        text1display = ergebnis[2]
        text2display = ergebnis[3]
        text3display = ergebnis[4]
        
        if zähler == 0:
            stufe_test1 = stufe
                
        time.sleep(0.05)
        
        zähler = zähler + 1
        
    #Wenn der Test in der Sicherheitsschleife bestenanden wurde,
    #wird überprüft, ob die neue Stufe eine Ausgabe verlangt (4 und -1 verlangen keine),
    #wenn die Stufe zur lezten Messung anderst ist, wird die Ausgabe gemäss neuer Stufe angepasst
    #Achtung: keine Zeitverzögerung damit der Piper durchgehend läufty

    if stufe == stufe_test1:
        
        dist_rest = abs(distanz - dist_alt) #Rechned das Produkt von Distanz-Distanz alt 
        
        if stufe >= 0 and stufe < 4:
            if stufe != stufe_alt or dist_rest >= 5:
                #Distanz alt wird durch die neue Distanz überschrieben
                dist_alt = distanz
                
                #Komandozeile Ausgabe:
                print("Stufe: ", stufe, "Distanz:", distanz, "cm")
                
                #Display Ausgabe:
                display.Clear()
                displaytext(0, 0, text1display) #zeiletext,xposition, textinhalt
                displaytext(2, 0, text2display) #zeiletext,xposition, textinhalt
                displaytext(2, 9, text3display) #zeiletext,xposition, textinhalt
                displaybalken(distanz)
                
            #Piper:
            impuls = ergebnis[1]
            pin_piper.value(1)
            time.sleep(0.2)
            pin_piper.value(0)
            time.sleep(impuls)
                            
        
        else:
            if stufe != stufe_alt:
                #Komandozeile Ausgabe:
                print("Stufe: ", stufe, "Kein Feind entdeckt!")
                
                #Display Ausgabe:
                display.Clear()
                displaytext(0, 0, text1display) #zeiletext,xposition, textinhalt
                displaytext(2, 0, text2display) #zeiletext,xposition, textinhalt
                displaytext(2, 9, text3display) #zeiletext,xposition, textinhalt
                displaybalken(distanz)
                
            #Piper (um Sicher zu sein auf 0 setzen):
            pin_piper.value(0)
            time.sleep(0.05)
        
        
        stufe_alt = stufe

        
