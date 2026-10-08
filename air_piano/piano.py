import cv2
import mediapipe as mp
import math
import time

try:
    import winsound
    SOUND=True
except:
    SOUND=False

def play(freq):
    if SOUND:
        winsound.Beep(freq,180)

cap=cv2.VideoCapture(0)
cap.set(3,1280)
cap.set(4,720)

mp_hands=mp.solutions.hands
hands=mp_hands.Hands(max_num_hands=2,min_detection_confidence=0.7,min_tracking_confidence=0.7)
drawer=mp.solutions.drawing_utils

WHITE=[("C",261),("D",294),("E",329),("F",349),("G",392),("A",440),("B",494),
       ("C2",523),("D2",587),("E2",659),("F2",698),("G2",784),("A2",880),("B2",988)]

START_X=20
START_Y=360
KEY_W=90
KEY_H=320
MARGIN=12

last_key=None
last_time=0
prev_points={}

smooth=0.7

while True:
    ok,img=cap.read()
    if not ok:
        break

    img=cv2.flip(img,1)
    rgb=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)
    result=hands.process(rgb)

    current_key=None

    # draw keys
    for i,(name,freq) in enumerate(WHITE):
        x=START_X+i*KEY_W
        color=(255,255,255)
        if last_key==i:
            color=(0,255,255)
        cv2.rectangle(img,(x,START_Y),(x+KEY_W,START_Y+KEY_H),color,-1)
        cv2.rectangle(img,(x,START_Y),(x+KEY_W,START_Y+KEY_H),(0,0,0),2)
        cv2.putText(img,name,(x+18,START_Y+170),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,0),2)

    if result.multi_hand_landmarks:
        for hidx,hand in enumerate(result.multi_hand_landmarks):
            drawer.draw_landmarks(img,hand,mp_hands.HAND_CONNECTIONS)
            h,w,_=img.shape
            lm=hand.landmark
            ix=int(lm[8].x*w)
            iy=int(lm[8].y*h)

            # smoothing
            if hidx not in prev_points:
                prev_points[hidx]=(ix,iy)
            px,py=prev_points[hidx]
            ix=int(px*smooth+ix*(1-smooth))
            iy=int(py*smooth+iy*(1-smooth))
            prev_points[hidx]=(ix,iy)

            cv2.circle(img,(ix,iy),10,(0,0,255),-1)

            oldy=py
            downward=(iy-oldy)>8

            if START_Y-MARGIN<iy<START_Y+KEY_H:
                for i,(name,freq) in enumerate(WHITE):
                    x=START_X+i*KEY_W
                    if x-MARGIN<ix<x+KEY_W+MARGIN:
                        current_key=i
                        break

            if current_key is not None:
                x=START_X+current_key*KEY_W
                cv2.rectangle(img,(x,START_Y),(x+KEY_W,START_Y+KEY_H),(0,255,255),-1)
                cv2.rectangle(img,(x,START_Y),(x+KEY_W,START_Y+KEY_H),(0,0,0),2)
                cv2.putText(img,WHITE[current_key][0],(x+18,START_Y+170),
                            cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,0),2)

                if downward and (current_key!=last_key or time.time()-last_time>0.25):
                    play(WHITE[current_key][1])
                    last_key=current_key
                    last_time=time.time()

    cv2.putText(img,"AI Air Piano",(20,40),cv2.FONT_HERSHEY_SIMPLEX,1,(0,255,0),2)
    cv2.putText(img,"Touch keys with your INDEX finger (downward motion).",(20,75),
                cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,255,255),2)
    cv2.putText(img,"Q : Quit",(20,105),cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,255,255),2)

    cv2.imshow("AI Air Piano",img)

    if cv2.waitKey(1)&0xFF==ord('q'):
        break

cap.release()
cv2.destroyAllWindows()