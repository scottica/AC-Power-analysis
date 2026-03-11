import serial
import sys
import os

PORT = 'COM10'
BAUD = 115200
CSV_FILENAME = 'saved_data.csv'

file_exists = os.path.isfile(CSV_FILENAME)

csv_file = open(CSV_FILENAME, 'a')

if not file_exists:
    csv_file.write("Voltage,Phase\n")
    csv_file.flush()
    
try:
    ser = serial.Serial(
        port=PORT,
        baudrate=BAUD,
        parity=serial.PARITY_NONE,
        stopbits=serial.STOPBITS_TWO,
        bytesize=serial.EIGHTBITS,
        timeout=1
    )
    print(f"Connected to {PORT}! Ready to Log to {CSV_FILENAME}...\n")
except Exception as e:
    print(f"Port error. Make sure PuTTY is completely CLOSED! Error: {e}")
    sys.exit(1)

def clear_csv():
    global csv_file
    csv_file.close()
    csv_file = open(CSV_FILENAME, 'w')
    csv_file.write("Voltage,Phase\n")
    csv_file.flush()
    print("\n[Cleared]", flush=True)

try:
    while True:
        line_raw = ser.readline().decode('utf-8').strip()
        
        if not line_raw:
            continue

        if line_raw == 'C':
            clear_csv()
            continue
            
        if line_raw.startswith('S'):
            try:
                clean_str = line_raw[1:]
                values = clean_str.split(',')
                
                if len(values) == 2:
                    v1 = float(values[0])
                    phase = float(values[1])
                    csv_file.write(f"{v1},{phase}\n")
                    csv_file.flush()
                    
            except ValueError:
                pass

        elif line_raw.startswith('U'):
            try:
                clean_str = line_raw[1:]
                values = clean_str.split(',')
                
                if len(values) == 3:
                    v0 = float(values[0])
                    v1 = float(values[1])
                    phase = float(values[2])
                    
                    # Displays Vrms and radians
                    print(f"\rLive Data -> V0_rms: {v0:7.5f} Vrms | V1_rms: {v1:7.5f} Vrms | Phase: {phase:7.5f} rads       ", end='', flush=True)
            except ValueError:
                pass
                
        else:
            values = line_raw.split(',')
            if len(values) == 3:
                try:
                    v0 = float(values[0])
                    v1 = float(values[1])
                    phase = float(values[2])
                    
                    # Default display for Peak and Degrees
                    print(f"\rLive Data -> V0_peak: {v0:7.5f} V | V1_peak: {v1:7.5f} V | Phase: {phase:7.2f}°       ", end='', flush=True)
                except ValueError:
                    pass

except KeyboardInterrupt:
    print("\n\n--- Data Collection Stopped ---")
    ser.close()
    csv_file.close()