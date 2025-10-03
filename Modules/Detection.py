from http import client
from tkinter import W
import discord
from discord.ext import commands
from os import path
import time
import os
import argparse
import cv2 
import sys
client= commands.Bot(command_prefix="+",help_command=None,intents=discord.Intents.all())
client.remove_command('help')
@client.event
async def on_ready():
    print('Logged in ')
os.chdir(os.path.dirname(os.path.abspath(__file__)))
  
@client.command(pass_content=True)    
async def Security(message):
 member=message.author.id
 member2=message.author
 if member== '#Replace With your user id': 
   await message.channel.send(":rotating_light: Surveillance Activated :rotating_light:")   
   parser = argparse.ArgumentParser(
    description='Script to run MobileNet-SSD object detection network ')
   parser.add_argument("--video", help="path to video file. If empty, camera's stream will be used")
   parser.add_argument("--prototxt", default=r".\Ssd\MobileNetSSD_deploy.prototxt" )
   parser.add_argument("--weights", default=r".\Ssd\MobileNetSSD_deploy.caffemodel")
   parser.add_argument("--thr", default=0.75, type=float, help="confidence threshold to filter out weak detections")
   args = parser.parse_args()


# Labels of Network.
   classNames = { 0: 'background',
    1: 'aeroplane', 2: 'bicycle', 3: 'bird', 4: 'boat',
    5: 'bottle', 6: 'bus', 7: 'car', 8: 'cat', 9: 'chair',
    10: 'cow', 11: 'diningtable', 12: 'dog', 13: 'horse',
    14: 'motorbike', 15: 'person', 16: 'pottedplant',
    17: 'sheep', 18: 'sofa', 19: 'train', 20: 'tvmonitor' }

   if args.video:
    cap = cv2.VideoCapture(args.video)
   else:
    cap = cv2.VideoCapture(0)

   net = cv2.dnn.readNetFromCaffe(args.prototxt, args.weights)

   while True:
    ret, frame = cap.read()
    frame_resized = cv2.resize(frame,(300,300)) 

    blob = cv2.dnn.blobFromImage(frame_resized, 0.007843, (300, 300), (127.5, 127.5, 127.5), False)
    net.setInput(blob)
    detections = net.forward()

    cols = frame_resized.shape[1] 
    rows = frame_resized.shape[0]

    for i in range(detections.shape[2]):
        confidence = detections[0, 0, i, 2] 
        if confidence > args.thr:  
            class_id = int(detections[0, 0, i, 1]) 

            xLeftBottom = int(detections[0, 0, i, 3] * cols) 
            yLeftBottom = int(detections[0, 0, i, 4] * rows)
            xRightTop   = int(detections[0, 0, i, 5] * cols)
            yRightTop   = int(detections[0, 0, i, 6] * rows)
            
            heightFactor = frame.shape[0]/300.0  
            widthFactor = frame.shape[1]/300.0 
            
            xLeftBottom = int(widthFactor * xLeftBottom) 
            yLeftBottom = int(heightFactor * yLeftBottom)
            xRightTop   = int(widthFactor * xRightTop)
            yRightTop   = int(heightFactor * yRightTop)

            cv2.rectangle(frame, (xLeftBottom, yLeftBottom), (xRightTop, yRightTop),
                          (0, 255, 0))

            if class_id in classNames:
                label = classNames[class_id] + ": " + str(confidence)
                label2 = classNames[class_id]
                
                labelSize, baseLine = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
                
                yLeftBottom = max(yLeftBottom, labelSize[1])
                cv2.rectangle(frame, (xLeftBottom, yLeftBottom - labelSize[1]),
                                     (xLeftBottom + labelSize[0], yLeftBottom + baseLine),
                                     (255, 255, 255), cv2.FILLED)
                cv2.putText(frame, label, (xLeftBottom, yLeftBottom),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0))
                        
                if label2=='bicycle'or label2=='bus'or label2=='car'or label2=='motorbike'or label2=='person':
                    cv2.imwrite(r".\Discord\Threat.png",frame)
                    final=label2.strip("'}{")
                    Color= 0xFF6500
                    embed=discord.Embed(title='__**Video Surveillance**__',description='__**Powered by SSD**__',color=Color)
                    embed.set_thumbnail(url=f'https://cdn.discordapp.com/attachments/933791569398628442/944551379073105961/1200px-VanguardInfo.jpg')
                    embed.add_field(name=f'**Security Alert**', value=f'OpenCV detected a {final}.')
                    file = discord.File(r".\Discord\Threat.png", filename="Threat.png")
                    embed.set_image(url="attachment://Threat.png")
                    time.sleep(5)
                    await message.send(file=file,embed=embed)   
                 
    
    cv2.namedWindow("frame", cv2.WINDOW_NORMAL)
    cv2.imshow("frame", frame)
    if cv2.waitKey(5) >= 0:   
        break 
 else:
    await message.channel.send(f'{member2.mention}Not authorized')     
 

@client.command(pass_content=True)    
async def Stop(message):
    member=message.author.id
    member2=message.author
    if member==504564888576983050:
        sys.exit({message})
    else:
        await message.channel.send(f'{member2.mention}Not authorized')     
     
client.run('Place your Discord Bot Token Here')