# Embedded_Linux_Project
Project for the Embedded Linux class, E26.

Main idea: Collect bike ride data without having to do anything (not even a button click).

# Roadmap / ToDo-List

- [x] Solder hardware together
- [x] Test on bike
- [x] Record data
- [x] Show GPS data on map

- [x] Make presentation
- [x] Write report

- [ ] Optional: Add Strava interface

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

# Resources
### LC86L GNSS Module
GPS HAT User Manual: [https://www.dragino.com/downloads/downloads/LoRa-GPS-HAT/LoRa_GPS_HAT_UserManual_v1.0.pdf]
