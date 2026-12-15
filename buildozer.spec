[app]
title = VespaDiag Pro
package.name = vespadiag
package.domain = org.vespa
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0
requirements = python3,kivy==2.3.0,pyjnius,android,usb4a,usbserial4a
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,USB_PERMISSION
android.api = 31
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a
android.allow_backup = True
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
