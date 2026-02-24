from yolobit import *
button_a.on_pressed = None
button_b.on_pressed = None
button_a.on_pressed_ab = button_b.on_pressed_ab = -1
from event_manager import *
import time
from machine import Pin, SoftI2C
from aiot_dht20 import DHT20
import sys
import uselect

event_manager.reset()

aiot_dht20 = DHT20()

def on_event_timer_callback_s_l_C_c_Z():
  global Cmd, tmp, FanStatus, start, device, LedStatus, end, device_status
  aiot_dht20.read_dht20()
  print((''.join([str(x3) for x3 in ['!', aiot_dht20.dht20_temperature(), ':', aiot_dht20.dht20_humidity(), ':', round(translate((pin1.read_analog()), 0, 4095, 0, 100)), ':', pin16.read_digital()==1, '#']])), end =' ')

event_manager.add_timer_event(1000, on_event_timer_callback_s_l_C_c_Z)

def read_terminal_input():
  spoll=uselect.poll()        # Set up an input polling object.
  spoll.register(sys.stdin, uselect.POLLIN)    # Register polling object.

  input = ''
  if spoll.poll(0):
    input = sys.stdin.read(1)

    while spoll.poll(0):
      input = input + sys.stdin.read(1)

  spoll.unregister(sys.stdin)
  return input

def on_event_timer_callback_A_Y_g_g_o():
  global Cmd, tmp, FanStatus, start, device, LedStatus, end, device_status
  Cmd = read_terminal_input()
  start = Cmd.find('!') + 1
  end = Cmd.find('#') + 1
  while start and end:
    processCmd()
    Cmd = Cmd[int((end + 1) - 1) : ]
    start = Cmd.find('!') + 1
    end = Cmd.find('#') + 1

event_manager.add_timer_event(500, on_event_timer_callback_A_Y_g_g_o)

def on_event_timer_callback_q_B_A_N_O():
  global Cmd, tmp, FanStatus, start, device, LedStatus, end, device_status
  if LedStatus == 'MANUAL0':
    pin14.write_analog(round(translate(0, 0, 100, 0, 1023)))
  if LedStatus == 'MANUAL1':
    pin14.write_analog(round(translate(20, 0, 100, 0, 1023)))
  if LedStatus == 'MANUAL2':
    pin14.write_analog(round(translate(40, 0, 100, 0, 1023)))
  if LedStatus == 'MANUAL3':
    pin14.write_analog(round(translate(60, 0, 100, 0, 1023)))
  if LedStatus == 'AUTO':
    pin14.write_analog(round(translate(50, 0, 100, 0, 1023)))

event_manager.add_timer_event(500, on_event_timer_callback_q_B_A_N_O)

# Mô tả hàm này...
def processCmd():
  global Cmd, tmp, FanStatus, start, device, LedStatus, end, device_status, aiot_dht20
  tmp = Cmd.find(':') + 1
  device = Cmd[int((start + 1) - 1) : int(tmp - 1)]
  device_status = Cmd[int((tmp + 1) - 1) : int(end - 1)]
  if device == 'FAN':
    FanStatus = device_status
  if device == 'LED':
    LedStatus = device_status

def on_event_timer_callback_l_u_Z_e_E():
  global Cmd, tmp, FanStatus, start, device, LedStatus, end, device_status
  if FanStatus == 'MANUAL0':
    pin0.write_analog(round(translate(0, 0, 100, 0, 1023)))
  if FanStatus == 'MANUAL1':
    pin0.write_analog(round(translate(20, 0, 100, 0, 1023)))
  if FanStatus == 'MANUAL2':
    pin0.write_analog(round(translate(40, 0, 100, 0, 1023)))
  if FanStatus == 'MANUAL3':
    pin0.write_analog(round(translate(60, 0, 100, 0, 1023)))
  if FanStatus == 'AUTO':
    pin0.write_analog(round(translate(70, 0, 100, 0, 1023)))

event_manager.add_timer_event(500, on_event_timer_callback_l_u_Z_e_E)

if True:
  display.scroll('AIOT')
  FanStatus = 'MANUAL0'
  LedStatus = 'MANUAL0'
  print((''.join([str(x) for x in ['!', 'FAN', ':', FanStatus, '#']])), end =' ')
  print((''.join([str(x2) for x2 in ['!', 'LED', ':', LedStatus, '#']])), end =' ')
  display.scroll('OK')

while True:
  event_manager.run()
  time.sleep_ms(1000)
  time.sleep_ms(10)
