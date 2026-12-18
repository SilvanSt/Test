from lcd128_32 import lcd128_32

PIN_SDA = 21
PIN_SCL = 22

display = lcd128_32(PIN_SDA, PIN_SCL, 0, 0x3f)
display.Clear()

def male_muster(zeile, x_start, pixel_spalten):
    # 1. Dem Display sagen, in welche Zeile (0 bis 3) und an welche X-Position (0 bis 127) gemalt wird
    display.WriteByte_command(0xb0 + zeile)
    display.WriteByte_command(0x10 + (x_start // 16))
    display.WriteByte_command(0x00 + (x_start % 16))
    
    # 2. Die einzelnen Pixel-Spalten ans Display schicken
    for spalte in pixel_spalten:
        display.WriteByte_dat(spalte)

# Halbvoller Balken (64 Pixel voll, 63 Pixel leer mit Rahmen + 1 Pixel rechter Rand = 128 Pixel)
halbvoller_balken = [255] * 64 + [129] * 63 + [255]

# Balken in Zeile 3 ganz links (ab Pixel 0) zeichnen
male_muster(3, 0, halbvoller_balken)