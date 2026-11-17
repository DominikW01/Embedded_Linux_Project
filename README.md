# Embedded_Linux_Project
Project for the Embedded Linux class, E26.

Main idea: Collect bike ride data without having to do anything (not even a button click).

# Roadmap / ToDo-List

- [x] Setup Raspberry
- [ ] Get materials
- [x] Run program autmatically -> setup routine (or however that is called?)
- [ ] Timer (to activate service)
- [x] Service (to launch python script)
- [ ] Read sensor IMU
- [ ] Read sensor GNSS/GPS
- [ ] Do some smart stuff with that (is bike moving?) -> python program
- [ ] Save to csv (one file per bike-trip)
- [ ] Save GPS positions and overall data like "how long?", "how far?", "where?", "average speed?", ...

Service is set up on raspberry: bike.service
Should run/restart always when rebooted or when a failure happens.

Change service file:
```
sudo nano /etc/systemd/system/bike.service
```
After making changes run the restart:
```
sudo systemctl restart bike.service
```
Setting it up the first time required those commands:
```
sudo systemctl daemon-reload
sudo systemctl enable bike.service
sudo systemctl start bike.service
```

# Setup
Raspberry OS: user: raspberry, passwort: 1234

Wifi: iPhone Dominik, Passwort: 987654321

ip address of raspberry: 172.20.10.11

### Raspberry Pi account:
email: dom.wer@web.de

passwort: passwortForRaspberry

remote access: [https://connect.raspberrypi.com/devices]

# Resources
### LC86L GNSS Module
GPS HAT User Manual: [https://www.dragino.com/downloads/downloads/LoRa-GPS-HAT/LoRa_GPS_HAT_UserManual_v1.0.pdf]
