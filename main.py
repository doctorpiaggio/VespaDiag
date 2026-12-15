import threading
import time
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.utils import platform

Window.clearcolor = (0.09, 0.10, 0.12, 1)


class TarjetaDato(BoxLayout):

  def __init__(self, titulo, unidad, color_acento, **kwargs):
    super().__init__(orientation='vertical', padding=12, spacing=4, **kwargs)
    self.unidad = unidad
    with self.canvas.before:
      Color(0.15, 0.17, 0.21, 1)
      self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[14])
    self.bind(pos=self.actualizar_rect, size=self.actualizar_rect)

    self.lbl_titulo = Label(
        text=titulo,
        font_size='14sp',
        color=(0.65, 0.70, 0.78, 1),
        size_hint_y=0.35,
        halign='left',
    )
    self.lbl_titulo.bind(size=self.lbl_titulo.setter('text_size'))

    self.lbl_valor = Label(
        text=f'-- {unidad}',
        font_size='28sp',
        bold=True,
        color=color_acento,
        size_hint_y=0.65,
    )
    self.add_widget(self.lbl_titulo)
    self.add_widget(self.lbl_valor)

  def actualizar_rect(self, *args):
    self.rect.pos = self.pos
    self.rect.size = self.size

  def poner_valor(self, val):
    self.lbl_valor.text = f'{val} {self.unidad}'


class VespaDiagApp(App):

  def build(self):
    self.conectado = False
    self.puerto_serial = None

    raiz = BoxLayout(orientation='vertical', padding=16, spacing=12)

    cabecera = BoxLayout(orientation='vertical', size_hint_y=0.16, spacing=6)
    titulo = Label(
        text='MOTO DIAG PRO - K-LINE',
        font_size='20sp',
        bold=True,
        color=(0.25, 0.75, 1, 1),
        size_hint_y=0.45,
    )

    self.selector_moto = Spinner(
        text='Vespa GTS 250 (2006 - Marelli MIU1)',
        values=(
            'Vespa GTS 250 (2006 - Marelli MIU1)',
            'Benelli TNT 125 (Athena - Próximamente)',
        ),
        size_hint_y=0.55,
        background_color=(0.20, 0.24, 0.30, 1),
        font_size='15sp',
    )
    cabecera.add_widget(titulo)
    cabecera.add_widget(self.selector_moto)
    raiz.add_widget(cabecera)

    self.btn_conectar = Button(
        text='CONECTAR CABLE INPA (USB-OTG)',
        size_hint_y=0.10,
        background_normal='',
        background_color=(0.15, 0.65, 0.35, 1),
        font_size='16sp',
        bold=True,
    )
    self.btn_conectar.bind(on_press=self.alternar_conexion)
    raiz.add_widget(self.btn_conectar)

    grid_datos = GridLayout(cols=2, spacing=12, size_hint_y=0.38)
    self.card_rpm = TarjetaDato('RÉGIMEN MOTOR', 'RPM', (0.30, 0.85, 0.95, 1))
    self.card_temp = TarjetaDato('TEMP. MOTOR', '°C', (1.0, 0.55, 0.25, 1))
    self.card_bat = TarjetaDato('BATERÍA', 'V', (0.35, 0.90, 0.45, 1))
    self.card_tps = TarjetaDato(
        'MARIPOSA (TPS)', '°', (0.85, 0.65, 1.0, 1)
    )

    grid_datos.add_widget(self.card_rpm)
    grid_datos.add_widget(self.card_temp)
    grid_datos.add_widget(self.card_bat)
    grid_datos.add_widget(self.card_tps)
    raiz.add_widget(grid_datos)

    grid_acciones = GridLayout(cols=1, spacing=10, size_hint_y=0.22)

    fila_errores = BoxLayout(orientation='horizontal', spacing=10)
    self.btn_leer_err = Button(
        text='LEER ERRORES',
        background_normal='',
        background_color=(0.25, 0.45, 0.75, 1),
        font_size='15sp',
        bold=True,
    )
    self.btn_leer_err.bind(on_press=self.leer_errores)

    self.btn_borrar_err = Button(
        text='BORRAR ERRORES',
        background_normal='',
        background_color=(0.85, 0.50, 0.15, 1),
        font_size='15sp',
        bold=True,
    )
    self.btn_borrar_err.bind(on_press=self.borrar_errores)

    fila_errores.add_widget(self.btn_leer_err)
    fila_errores.add_widget(self.btn_borrar_err)

    self.btn_reset_tps = Button(
        text='RESETEAR TPS (PUESTA A CERO)',
        background_normal='',
        background_color=(0.75, 0.22, 0.28, 1),
        font_size='15sp',
        bold=True,
    )
    self.btn_reset_tps.bind(on_press=self.resetear_tps)

    grid_acciones.add_widget(fila_errores)
    grid_acciones.add_widget(self.btn_reset_tps)
    raiz.add_widget(grid_acciones)

    scroll_log = ScrollView(size_hint_y=0.14)
    self.lbl_log = Label(
        text='[Listo] Conecta el adaptador OTG y pulsa Conectar.',
        font_size='13sp',
        color=(0.75, 0.80, 0.85, 1),
        size_hint_y=None,
        halign='left',
        valign='top',
    )
    self.lbl_log.bind(texture_size=self.lbl_log.setter('size'))
    self.lbl_log.bind(
        width=lambda *x: self.lbl_log.setter('text_size')(
            self.lbl_log, (self.lbl_log.width, None)
        )
    )
    scroll_log.add_widget(self.lbl_log)
    raiz.add_widget(scroll_log)

    return raiz

  def log(self, mensaje):
    Clock.schedule_once(lambda dt: self._agregar_log(mensaje))

  def _agregar_log(self, mensaje):
    hora = time.strftime('%H:%M:%S')
    self.lbl_log.text = f'[{hora}] {mensaje}\n' + self.lbl_log.text

  def calcular_checksum(self, datos):
    return sum(datos) & 0xFF
  def enviar_kwp(self, payload):
    if not self.puerto_serial:
      return None
    try:
      longitud = 0x80 + len(payload)
      trama = [longitud, 0x10, 0xF1] + payload
      trama.append(self.calcular_checksum(trama))
      self.puerto_serial.write(bytes(trama))
      time.sleep(0.06)
      respuesta = self.puerto_serial.read(64)
      return list(respuesta)
    except Exception as e:
      self.log(f'Error TX/RX: {e}')
      return None

  def alternar_conexion(self, instance):
    if not self.conectado:
      threading.Thread(target=self.conectar_moto, daemon=True).start()
    else:
      self.desconectar_moto()

  def conectar_moto(self):
    self.log('Buscando cable USB FTDI/INPA...')
    try:
      if platform == 'android':
        from usb4a import usb
        from usbserial4a import serial4a

        dispositivos = usb.get_usb_device_list()
        if not dispositivos:
          self.log(
              'No se detecta cable USB. Activa OTG en Ajustes de Xiaomi.'
          )
          return
        dev = dispositivos[0]
        if not usb.has_usb_permission(dev):
          usb.request_usb_permission(dev)
          self.log('Acepta el permiso USB en pantalla y pulsa Conectar de nuevo.')
          return
        self.puerto_serial = serial4a.get_serial_port(
            dev.getDeviceName(), 10400, 8, 'N', 1, timeout=0.5
        )
      else:
        import serial

        self.puerto_serial = serial.Serial('COM3', 10400, timeout=0.5)

      self.log('Cable abierto. Enviando despertar 25ms (Fast Init)...')
      self.puerto_serial.break_condition = True
      time.sleep(0.025)
      self.puerto_serial.break_condition = False
      time.sleep(0.025)

      resp = self.enviar_kwp([0x81])
      if resp and len(resp) > 3:
        self.conectado = True
        self.log('¡CONECTADO! Centralita Magneti Marelli MIU1 detectada.')
        Clock.schedule_once(lambda dt: self._ui_conectado(True))
        self.bucle_datos()
      else:
        self.log(
            'Sin respuesta de la Vespa. Comprueba contacto puesto y cables.'
        )
        self.desconectar_moto()

    except Exception as e:
      self.log(f'Fallo de conexión: {str(e)}')
      self.desconectar_moto()

  def _ui_conectado(self, estado):
    if estado:
      self.btn_conectar.text = 'DESCONECTAR'
      self.btn_conectar.background_color = (0.75, 0.25, 0.25, 1)
    else:
      self.btn_conectar.text = 'CONECTAR CABLE INPA (USB-OTG)'
      self.btn_conectar.background_color = (0.15, 0.65, 0.35, 1)

  def desconectar_moto(self):
    self.conectado = False
    if self.puerto_serial:
      try:
        self.puerto_serial.close()
      except Exception:
        pass
      self.puerto_serial = None
    Clock.schedule_once(lambda dt: self._ui_conectado(False))
    self.log('Desconectado.')

  def bucle_datos(self):
    while self.conectado:
      resp = self.enviar_kwp([0x21, 0x01])
      if resp and len(resp) >= 12:
        try:
          rpm = (resp[5] * 256 + resp[6]) // 4
          temp = resp[7] - 40
          bat = round(resp[8] * 0.1, 1)
          tps = round((resp[9] * 256 + resp[10]) * 0.1, 1)
          Clock.schedule_once(
              lambda dt, r=rpm, t=temp, b=bat, p=tps: self._actualizar_tarjetas(
                  r, t, b, p
              )
          )
        except Exception:
          pass
      time.sleep(0.25)

  def _actualizar_tarjetas(self, rpm, temp, bat, tps):
    self.card_rpm.poner_valor(rpm)
    self.card_temp.poner_valor(temp)
    self.card_bat.poner_valor(bat)
    self.card_tps.poner_valor(tps)

  def leer_errores(self, instance):
    if not self.conectado:
      self.log('Conecta primero la moto para leer errores.')
      return
    threading.Thread(target=self._tarea_leer_errores, daemon=True).start()

  def _tarea_leer_errores(self):
    self.log('Leyendo memoria de averías...')
    resp = self.enviar_kwp([0x18, 0x00, 0xFF, 0x00])
    if resp:
      self.log(f'Respuesta ECU errores (HEX): {[hex(x) for x in resp]}')
    else:
      self.log('No se recibieron códigos de error.')

  def borrar_errores(self, instance):
    if not self.conectado:
      self.log('Conecta primero la moto para borrar errores.')
      return
    threading.Thread(target=self._tarea_borrar_errores, daemon=True).start()

  def _tarea_borrar_errores(self):
    self.log('Enviando orden de borrado de errores (0x14)...')
    resp = self.enviar_kwp([0x14, 0xFF, 0x00])
    if resp and 0x54 in resp:
      self.log('¡ÉXITO! Memoria de errores borrada.')
    else:
      self.log('Orden enviada. Quita y pon el contacto de la Vespa.')

  def resetear_tps(self, instance):
    if not self.conectado:
      self.log('Conecta primero la moto (motor parado, contacto puesto).')
      return
    threading.Thread(target=self._tarea_reset_tps, daemon=True).start()

  def _tarea_reset_tps(self):
    self.log('Ejecutando autoadaptación / puesta a cero TPS...')
    resp = self.enviar_kwp([0x31, 0x01, 0x00])
    if resp and 0x71 in resp:
      self.log('¡RESET TPS COMPLETADO! Quita contacto 15 segundos.')
    else:
      self.log('Rutina TPS enviada. Quita contacto 15 seg para guardar.')


if __name__ == '__main__':
  VespaDiagApp().run()
