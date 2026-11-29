# Connectivity beta

This experimental release only checks ADB connectivity and publishes an MQTT discovery binary sensor. It never opens or controls vehicle apps.

Configure the Android device IP, a unique device ID and an optional ADB connect port. Port 0 requests mDNS discovery. Wireless debugging must be enabled and the add-on's own ADB key must be paired; pairing on another computer is not sufficient. Interactive pairing is not implemented in this beta. mDNS availability depends on the network and Android device.

ADB keys are stored under /data/.android. Do not share them. Use a trusted network and restrict ADB access. No unattended vehicle operation is supported.

Provider, app package and dashboard package are reserved configuration for future releases.
