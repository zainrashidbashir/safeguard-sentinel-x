# Viva Live Demo Commands (Run in PowerShell to Show Sir)

### 1. Show All Active Ports (ESP32 ↔ Mosquitto ↔ Backend ↔ PostgreSQL ↔ Dashboard)
```powershell
netstat -ano | Select-String -Pattern ":(1883|5432|8000|5173)\s"
```

### 2. Show Live MQTT Messages Coming from ESP32 through Mosquitto
```powershell
wsl.exe -d Ubuntu-24.04 -u root -- mosquitto_sub -h 127.0.0.1 -p 1883 -u backend_service -P change_this_mqtt_password -t "safeguard/#" -v
```

### 3. Show Mosquitto Broker Config & Topic ACLs
```powershell
wsl.exe -d Ubuntu-24.04 -u root -- cat /etc/mosquitto/conf.d/safeguard.conf
```

### 4. Show PostgreSQL Database Tables & Live Sensor Rows
```powershell
# List all 8 tables in safeguard_sentinel
wsl.exe -d Ubuntu-24.04 -u root -- su - postgres -c "psql -d safeguard_sentinel -c '\dt'"

# Show latest 10 sensor readings saved in PostgreSQL
wsl.exe -d Ubuntu-24.04 -u root -- su - postgres -c "psql -d safeguard_sentinel -c 'SELECT id, device_id, gas_raw, flame_detected, temperature, humidity, hazard_status, recorded_at FROM sensor_readings ORDER BY id DESC LIMIT 10;'"

# Show total rows count
wsl.exe -d Ubuntu-24.04 -u root -- su - postgres -c "psql -d safeguard_sentinel -c 'SELECT count(*) FROM sensor_readings;'"
```

### 5. Show Browser UIs
- **Web Dashboard:** `http://localhost:5173` (`admin` / `change_this_admin_password`)
- **FastAPI Swagger Docs:** `http://localhost:8000/docs`
- **Mobile App Server URL:** `http://192.168.103.238:8000`
