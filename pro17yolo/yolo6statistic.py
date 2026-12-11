# 복수 이미지 탐지 결과를 DataFrame에 저장한 후 통계, csv로 저장해보기

import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "True"

import ultralytics
from ultralytics import YOLO
import matplotlib.pyplot as plt
import koreanize_matplotlib
import cv2
import numpy as np
import pandas as pd
import datetime
import urllib.parse 
import csv
from datetime import datetime

model = YOLO("yolov8n.pt")
img_dir = './yolo_imgs'
img_paths = [os.path.join(img_dir, f) for f in os.listdir(img_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
print(img_paths)
# ['./yolo_imgs\\dog.jpg', './yolo_imgs\\image1.jpg', './yolo_imgs\\image2.jpg', './yolo_imgs\\image3.jpg', './yolo_imgs\\petimage.jpg', './yolo_imgs\\street_cat.jpg', './yolo_imgs\\street_dog.jpg'] # 3가지 확장자에 대해서 해당하는 7가지 이미지를 가져옴

# 결과 저장용 list
records = []


for path in img_paths:
    results = model(path, conf=0.25, verbose=False)[0] # 신뢰도는 0.25가 기본값이다.
    boxes = results.boxes
    names = results.names

    if len(boxes) == 0:
        records.append({
            'image' : os.path.basename(path),
            'object_count' : 0, 
            'classes' : '',
            'avg_confidence' : 0.0
        })
        continue

    # 객체 갯수 및 종류 확인
    class_index = boxes.cls.cpu().numpy().astype(int)
    print(class_index)
    # 결과 : [16 19 14 16]  [0 0]  [0 0]  [0 0 3 0 3 0 2 2 2]  [16 18 18]  [15 16]  [16]

    # Bounding Box에 대한 신뢰도 확인
    confs = boxes.conf.cpu().numpy()
    print(confs)
    # 결과 : [16 19 14 16] [    0.38198     0.33754     0.27912     0.26101]
    #                [0 0]                         [    0.77434     0.68036]
    #                [0 0]                         [    0.82097     0.75521]

    # 객체 분류 탐지 종류 확인
    classes = [names[i] for i in class_index]
    print(classes)

    # 
    avg_conf = float(confs.mean())
    records.append({
                'image' : os.path.basename(path),
                'object_count' : len(class_index), 
                'classes' : ','.join(sorted(set(classes))),
                'avg_confidence' : round(avg_conf, 3)
            })
    # 이후 pandas 배열에 들어갈 records를 정리해줌.

# DF에다가 사진 정보 저장하기
df = pd.DataFrame(records)
print(df)
# 결과 :
#             image      object_count              classes        avg_confidence
# 0         dog.jpg            4                bird,cow,dog           0.315
# 1      image1.jpg            2                      person           0.727
# 2      image2.jpg            2                      person           0.788
# 3      image3.jpg            9       car,motorcycle,person           0.526
# 4    petimage.jpg            3                   dog,sheep           0.575
# 5  street_cat.jpg            2                     cat,dog           0.899
# 6  street_dog.jpg            1                         dog           0.898

pd.set_option('display.max_columns', None)
print(df)

# csv로 저장
df.to_csv('yolo6_report.csv', index=False, encoding='utf-8-sig')
print('csv파일로 저장! : yolo6_report.csv')
# 그럼 이제 yolo가 탐지한 그림에 대해서 분류한 csv파일이 생겼다.
# --------------------------------------------------------

# 저장된 csv 읽고 처리
df = pd.read_csv('yolo6_report.csv')
print(df.head(3))

num_images = len(df)
total_objects = df['object_count'].sum() # 총 탐지 건수
print('total_objects : ', total_objects)

# 전체 신뢰도 평균
overall_avg_conf = df.loc[df['avg_confidence'] > 0, 'avg_confidence'].mean() if total_objects > 0 else 0.0
print('overall_avg_conf : ', overall_avg_conf)

# 클래스별 등장 빈도
class_counts = {}
for class_string in df['classes']:
    if class_string:
        for c in class_string.split(","):
            class_counts[c] = class_counts.get(c, 0) + 1

# 출력
print('처리 결과 요약 정리')
print(f'총 이미지 수 : {num_images}')
print(f'총 탐지 객체 수 : {total_objects}')
print(f'총 신뢰도(confidence)의 평균 수치 :  {overall_avg_conf:.3f}')
print(f'클래스 별 등장 이미지 수 : ')
for k, v in class_counts.items():
    print(f'{k} : {v}')
# 결과 : 총 이미지 수 : 7
#       총 탐지 객체 수 : 23
#       총 신뢰도(confidence)의 평균 수치 :  0.675
#       클래스 별 등장 이미지 수 : 
#       bird : 1
#       cow : 1
#       dog : 4
#       person : 3
#       car : 1
#       motorcycle : 1
#       sheep : 1
#       cat : 1
print()

# 처리 결과 정리
print(df[['object_count', 'avg_confidence']].describe)
# 결과 : 
#            object_count    avg_confidence
#   0             4              0.315
#   1             2              0.727
#   2             2              0.788
#   3             9              0.526
#   4             3              0.575
#   5             2              0.899
#   6             1              0.898
print()

# 처리 결과 분류
max_obj = df.loc[df['object_count'].idxmax()]
print('가장 많이 감지된 객체는 \n', max_obj)
# 결과 :
#  image           ->  image3.jpg
#  object_count    ->  9
#  classes         ->  car,motorcycle,person
#  avg_confidence  ->  0.526

# 평균 신뢰도(avg_confidence) 막대 그래프로 표현
plt.figure(figsize=(8, 4))
plt.bar(df['image'], df['avg_confidence'])
plt.title('이미지 신뢰도 평균')
plt.xlabel('이미지')
plt.ylabel('평균 신뢰도')
plt.ylim(0, 1)
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()