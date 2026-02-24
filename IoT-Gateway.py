import json
import time
import serial
import serial.tools.list_ports as lp
import requests
import threading
from sseclient import SSEClient

# Function to get the port of the desire connecting device
def get_device_port(deviceName):
    ports = lp.comports()  # returns a list of available ports (type is not str)
    device_port = "None"
    for port in ports:
        strPort = str(port)
        if deviceName in strPort:
            splitStrPort = strPort.split(" - ")
            device_port = splitStrPort[0]
            """
            On Ubuntu: strPort followed a format: /dev/tty* - (Name of device)
            On Windows: strPort followed a format: COM* - USB Serial Device (COM*)
            """
    return device_port

# Function to process the message to a dictionary
# Note: message's format is !TEMP:HUMI:LIGHT:PRES#
def processMsg(msg):
    global url
    msg = msg[1: -1]  # remove the SoC and EoC, leaving the TEMP:HUMI:LIGHT:PRES
    splitMsg = msg.split(":")
    print(f"Received message: {splitMsg}")
    TEMP = splitMsg[0]
    HUMI = splitMsg[1]
    LIGHT = splitMsg[2]
    DIS = splitMsg[3]
    
    if int(DIS) < 100:
        PRES = True
    else:
        PRES = False

    data = {
        "TEMP": TEMP,
        "HUMI": HUMI,
        "LIGHT": LIGHT,
        "PRES": PRES
    }
    requests.post(url, json=data)  # a POST request to the API

"""
Function to process the command to the format!DEVICE:VALUE#
Note: command's format is
{
  "device": DEVICE,
  "value": VALUE
}
If there is no new command, then DEVICE and VALUE shall be None
"""
def receive_and_send_Cmd(url_receive):
    # Create Connection with server and keep it
    response = requests.get(url_receive, stream=True)
    client = SSEClient(response)

    for event in client.events(): 
        cmd = json.loads(event.data)
        print("Received Command: ", cmd)
        DEVICE = cmd["device"]
        VALUE = cmd["value"]
        # If received new message from server, send the message to yolo:bit
        if (DEVICE is not None) and (VALUE is not None):
            command = f"!{DEVICE}:{VALUE}#"
            print(f"Sending command: {command} to yolo:bit")
            # ser.write(command.encode("UTF-8"))

"""
Function to read messages from serial
"""
msgBuffer = "!20:20:20:20#!20:20:20:20#!20:20:20:20#!20:20:20:20#"
def read_and_send_Msg():
    # global ser
    # bytesRead = ser.in_waiting  # returns number of bytes received
    if True:
        global msgBuffer
        # msgBuffer += ser.read(bytesRead).decode("UTF-8")  # read the bytes waiting in the port's buffer
        while "!" in msgBuffer and "#" in msgBuffer:
            SoC = msgBuffer.find("!")
            EoC = msgBuffer.find("#")
            sendMsg = msgBuffer[SoC: EoC + 1]
            print(f"Received message: {sendMsg} from yolo:bit")
            processMsg(sendMsg)

            if EoC == len(msgBuffer):  # if read until the end, then restart the msgBuffer
                msgBuffer = ""
            else:  # if there are still messages sent, cut the old message
                msgBuffer = msgBuffer[EoC + 1:]

# Get the serial port of the connected yolo:bit
# ser = serial.Serial(port=get_device_port("yolo:bit"), baudrate=115200)
host = "localhost:3000"
if __name__ == "__main__":
    url = f"http://{host}/api/iot/sensor"
    url_receive = f"http://{host}/api/iot/commandStream"
    # Create a child thread which runs parallel with the parent thread
    threading.Thread(target=receive_and_send_Cmd, args=(url_receive,)).start()
    while True:
        read_and_send_Msg()
        time.sleep(1)

# while True:
#     response = requests.get(url)  # a GET request to the API, also to check if the server is ok
#     if response.status_code == 200:
#         try:
#             # =================== command from server ===================
#             payload = processedCmd(response.json())  # .json(): format the .json file to dict
#             if payload is not None: # if received new message from server, send the message to yolo:bit
#                 print(f"Sending payload: {payload} to yolo:bit")
#                 ser.write(payload.encode("UTF-8"))
#
#             # =================== message from yolo:bit ===================
#             yoloMsg = readSerial()  # listen to the message sent from yolo:bit
#             if len(yoloMsg) > 0:
#                 print(f"Received message: {yoloMsg} from yolo:bit")
#                 message = processMsg(yoloMsg)
#                 requests.post(url, json=message)  # a POST request to the API
#         except ValueError:
#             print("Response not in .json file")
#     else:
#         print(f"Error: {response.status_code}")
#
#
#
#     time.sleep(0.1)


