# YOLO(You Only Look Once) : 이미지나 영상 속 물체의 위치와 종류를 동시에 예측하는 대표 딥러닝 객체 탐지 모델 
# [핵심 특징] 
# 1) 단일단계처리 : 입력된 이미지를 신경망에서 딱 한 번만 처리하여 물체의 위치(Bounding Box)와 종류(class)를 동시에 예측
# 2) 빠른 속도 : 단일단계처리로 인해 다른 객체 탐지 모델에 비해 빠른 속도를 보임
# 3) 기능 확장 : 객체분할(Segmentation)이나 객체추적(Tracking), 포즈 추정, 회전객체탐지(OBB) 등 다양한 기능(컴퓨터 비전 작업)을 확장 가능

# [작동원리]
# 입력 이미지를 격자(Grid)형태로 나누고, 각 격자마다 물체가 '존재할 확률'과 '위치'(Bounding Box)와 '종류'(class)를 예측
# 1. 입력 이미지를 격차 형태로 나눈다.
# 2. 각 격자 셀이 물체의 중심 위치, 경계 상자 좌표, 신뢰도, 클래스 확률을 예측한다.
# 3. 예측된 경계 상자 중 신뢰도가 높은 것(IOU)들을 선택하고, 비최대 억제(Non-Maximum Suppression, NMS)를 통해 중복된 상자를 제거한다.  
# 4. IOU(Intersection over Union) : 예측된 경계 상자와 실제 경계 상자 간의 겹치는 영역을 계산하여, 겹치는 정도를 나타내는 지표
#                                    -> IOU = 이미지와 격자가 겹치는 부분 / 이미지의 전체 면적
#                                   만약 IOU가 0.5 이상이면, 예측된 경계 상자가 실제 경계 상자와 충분히 겹친다고 판단하여, 해당 예측을 올바른 것으로 간주 
#                                   = IOU값이 크면 이미지 Detection을 잘한 것이다.

# [Key Word]  =>  YOLO, 객체 탐지, Bounding Box, IOU, NMS, Confusion Matrix, Precision, Recall, AP, mAP, Precision-Recall Curve
# IOU : 이미지에서 Bounding Box를 예측할 때, 예측된 Bounding Box와 실제 Bounding Box가 얼마나 겹치는지를 나타내는 지표 -> 1에 가까울수록 이미지 감지를 잘 한 모델이다
# NMS : 한 물체에 대해서 유사한 Bounding Box가 여러 개 예측될 수 있는데, 이 중에서 가장 신뢰도가 높은 Bounding Box만 남기고 나머지는 제거하는 기법
# mAP : mean Average Precision(평균 정밀도)로 객체 탐지 모델의 성능을 평가하는 지표로, 모든 클래스에 대한 '평균 정밀도'를 계산하여 모델의 전반적인 성능을 나타냄 
#       -> 각 클래스에 대한 Recall과 Precision을 계산하여 PR곡선을 그리고 해당 곡선의 면적을 구한다. 모든 클래스들에 대해서 이 과정을 거치고 해당 클래스들에 대한 각 값들을 평균 낸 것이 mAP이다. 해당 mAP값이 높을수록 모델의 성능이 좋다. 
# Recall(재현율) = TP / (TP + FN)
# Precision(정밀도) = TP / (TP + FP) 

# Confusion Matrix(오차행렬표)
#                                     <Model 예측값>
#                              True                    False 
# <실제값>    True    |   True Positive(TP)  |   False Positive(FP)  |
#            False    |  False Negative(FN)  |   True Negative(TN)   |

# ---------------------------------------------------------------------------
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"  # Mac OS에서 발생하는 오류 방지

# pip install ultralytics opencv-python해주기

import ultralytics
ultralytics.checks()

from ultralytics import YOLO
# ultralytics YOLO 모델을 사용하여 객체 탐지 수행

model = YOLO("yolov8n.pt")  # 사전 학습된 YOLOv8n 모델 로드 : 실습하기에 가장 좋은 가벼운 YOLO모델
print(model.names, len(model.names))  # 모델이 학습한 클래스 이름과 클래스 개수 확인
# 사전 학습된 모델이 어떤 데이터셋에 대해서 학습했는지 확인함.
# 결과 :  {0: 'person', 1: 'bicycle', 2: 'car', 3: 'motorcycle', 4: 'airplane', 5: 'bus', 6: 'train', 7: 'truck', 8: 'boat', 9: 'traffic light', ... ,  76: 'scissors', 77: 'teddy bear', 78: 'hair drier', 79: 'toothbrush'} => 80가지 클래스
# 즉, 이 80가지 클래스는 'COCO 데이터셋'에 있는 80가지 클래스들에 대해서만 예측이 가능하다.
# Tank Challenge에서 사용하기 위해서는 Fine Tuning이 필요함

# COCO데이터셋 : 80개의 클래스를 포함하는 대규모 이미지 인식 데이터셋
# -> 규모 : 총 약 33만 장의 이미지로 구성되며, 약 20만 장에 는 객체에 대한 주석(Annotation)이 포함되어 있음
# -> 클래스 : 사람, 동물, 차량, 가전제품 등 다양한 객체를 포함하며, 총 80개의 클래스가 존재
# -> 지원 작업 : Object Detection, Instance Segmentation, Keypoint Detection 등 다양한 컴퓨터 비전 작업을 지원
# -> 평가 지표 : 평균 정밀도(mAP, mean Average Precision)와 평균 재현율(Average Recall)같은 평가 지표를 사용하여 모델 성능을 평가
print()

# 모델 성능 지표 알아보기
# IOU(Intersection over Union) : 예측된 경계 상자와 실제 경계 상자 간의 겹치는 영역을 계산하여, 겹치는 정도를 나타내는 지표 -> IOU = 이미지와 격자가 겹치는 부분 / 이미지의 전체 면적
# NMS(Non-Maximum Suppression) : 한 물체에 대해서 유사한 Bounding Box가 여러 개 예측될 수 있는데, 이 중에서 가장 신뢰도가 높은 Bounding Box만 남기고 나머지는 제거하는 기법 = IOU값이 0.5 이상이면, 예측된 경계 상자가 실제 경계 상자와 충분히 겹친다고 판단하여, 해당 예측을 올바른 것으로 간주
# mAP(mean Average Precision) : 객체 탐지 모델의 성능을 평가하는 지표로, 모든 클래스에 대한 '평균 정밀도'를 계산하여 모델의 전반적인 성능을 나타냄
# ---------------------------------------------------------------------------

# [1단계] : 데이터 준비
# 1. Lib 불러오기
from PIL import Image
import matplotlib.pyplot as plt
import koreanize_matplotlib
import sys
image_path = './yolo_imgs/dog.jpg'

# 2. 이미지 불러오기
try:
    image = Image.open(image_path)
    plt.imshow(image)
    plt.axis('off')
    plt.title('이미지 보기')
    plt.show()
except Exception as e:
    print(f"이미지를 불러오는 중 오류 발생: {e}")
    sys.exit()

# 3. YOLO 모델을 사용하여 객체 탐지 수행
import cv2
import numpy as np

try:
    # results = model(image) # 아까 위에서 yolo11n.pt로 학습된 모델을 불러왔으므로, 해당 모델을 사용하여 Object Detection 수행. 그 model에 이미지를 넣음
    results = model(image, conf=0.25)  # conf=0.25 : 신뢰도(confidence) 임계값 설정, 0.25보다 낮은 예측은 무시, 신뢴도가 25% 이상인 예측만 결과로 반환
    print('해당 이미지의 탐지 결과', results[0].orig_shape) 
except Exception as e:
    print(f"YOLO 모델을 사용하여 객체 탐지 수행 중 오류 발생: {e}")
    sys.exit()

# Pillow 이미지를 numpy배열로 변환
image = np.array(image) # RGB channel의 사진이 numpy자료형으로 바뀜.
print('image shape : ', image.shape)
print('image의 특정부분(5행 2열) 부분의 이미지 픽셀값 확인 : ', image[:5, :2]) # 5행 2열 = 10개의 픽셀 -> RGB이므로 30개의 픽셀
# 결과 :                1열                2열
#  첫번째 행       [[[ 70  61  30]    [106  97  66]]
#  두번째 행        [[ 81  72  39]    [ 62  53  22]]
#  세번째 행        [[108 102  66]    [ 73  67  31]]
#  네번째 행        [[141 136  96]    [ 37  34   0]]
#  다섯번째 행      [[120 117  72]    [ 94  93  47]]] 
print('image의 특정부분(0행 0열) 부분의 이미지 픽셀값 확인 : ', image[0, 0])  
# 결과 : [70 61 30]
# 해당 이미지에서 x행 y열 부분의 픽셀값을 보는 것임 

# 이미지의 영역 자르기
cropped = image[:100, :100]
print('cropped : ', cropped)
plt.imshow(cropped)
plt.axis('off')
plt.show()
# 이미지에서 100행 100열까지에 해당하는 부분을 자름
print()

# 모델 성능 지표 알아보기 
# IOU 계산 코드 : torchvision.ops.box_iou() 함수를 사용하면 간단하게 계산 가능
# -> 실제의 Bounding Box 좌표 : [x1, y1, x2, y2] x1, y1의 좌표는 왼쪽 위 / x2, y2의 좌표는 오른쪽 아래
# -> 예측된 Bounding Box 좌표 : [x1, y1, x2, y2] 
# 점 '4개'가 있는 이유
# 이미지 왼쪽 위 (0, 0)
#       ─────────────────────→ x
#      │
#      │   (50, 40)
#      │       ┌────────────────┐
#      │       │                │
#      │       │    물체 영역   │
#      │       │                │
#      │       └────────────────┘
#      │                     (400, 350)
#      ↓ y

from torchvision.ops import box_iou
import torch

true_box = torch.tensor([[50, 40, 400, 350]])    # 실제 Bounding Box 좌표
pred_box = torch.tensor([[150, 150, 250, 250]])  # 예측된 Bounding Box 좌표
# ture_box : 사람이 강아지의 위치를 표시해 둔 사각형
# pred_box : YOLO모델이 '여기에 강아지가 있어요~'라고 예측한 사각형
# 즉, (50, 40, 400, 350) 위치에 실제로 강아지가 있는데 YOLO model은 (150, 150, 250, 250) 이 좌표에 강아지가 있다고 탐지함.

iou = box_iou(true_box, pred_box)
print('IOU(Intersection over Union : 교집합 영역 / 합집합 영역) : ', iou)
# 교집합 넓이 = 예측 박스 넓이
#            = (250−150) × (250−150) = 10,000

# 합집합 넓이 = 정답 박스 넓이
#            = (400−50)  ×  (350−40) = 108,500

# IoU = 10,000 / 108,500 ≈ 0.0922 (9.22%)
# 즉, 해당 이미지를 강아지라고 탐지한 확률이 9.22%이므로 우리가 위에서 설정한 신뢰도 25%에 못미친다. 버린다!
# 이런 식으로 DeepLearning을 활용하여 이미지의 어디 부분이 가장 잘 설명하는지(IOU값이 높은지) 찾는다.

# YOLO 모델의 mAP 확인 : model.val()를 이용해 모델 성능 평가
metrics = model.val(data="coco8.yaml") # validation용 dataset을 이용한 성능평가!
print('Precision(정밀도) : ', metrics.box.mp)  # mean Precision
print('Recall(재현율) : ', metrics.box.mr)     # mean Recall

print('mAP@50 : ', metrics.box.map50)   # IOU 0.50 기준 mAP : 0.9016 = 약 90.2%
print('mAP@75 : ', metrics.box.map75)   # IOU 0.75 기준 mAP : 0.6413 = 약 64.1%
print('mAP@50:95 : ', metrics.box.map)  # IOU 0.50 ~ 0.95 기준 mAP : 0.6355 = 약 63.6%
# YOLO 11나노 모델의 mAP이다 

# <이미지 탐지 원리>
# 1. 원본 이미지
# 2. Localization
# 3. IOU를 이용하여 신뢰도가 가장 높은 Bounding Box빼고 모두 버린다.
# 4. Classification -> 몇 명? 누구? 사람? 동물? 등을 판단

# <자료 유형>
# 텍스트 -> NLP
# 이미지 -> CNN / YOLO
# 사운드 ->  ...

# 1209 수업 ---------------------------------------------------------------------------------------
# 감지된 이미지에 박스 채우기
image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
# Heigh Weight Channel을 Channel Height Weight 순서로 바꾼야 한다
dog_detected = False

for result in results:
    try:
        for box in result: # 감지된 객체들의 Bounding Box.
            print(box)
            x1, y1, x2, y2 = map(int, box.xyxy)
            print(x1, y1, x2, y2)

            label = result.names[int(box.cls[0])] # 감지된 객체 클래스명 얻기
            print(label)
            print('box의 신뢴도는 : ', box.conf[0]) # 신뢰도에 충족하는 만족도 값을 넣는다.
            confidence = box.conf[0].item

            if label == 'dog' and confidence > 0.4:
                dog_detected = True

            # 박스 그리기
            cv2.rectangle(image, (x1, y1), (x2, y2),(0, 255, 0))

    except Exception as e:
        print(f"Error Processing results : {e}")

# YOLO는 한 개의 박스(box)에 대해 크게 두 가지를 예측한다:
# 1) Objectness Score :  이 박스 안에 “물체가 있을 확률”.  범위: 0 ~ 1
#    예: 0.9 → 90% 확률로 뭔가 물체가 있음
# 2) Class Probability Distribution :  그 물체가 어떤 클래스인지의 확률 분포
#    softmax나 sigmoid를 통해 각 클래스별 확률을 출력
#    예: {dog: 0.8, cat: 0.15, person: 0.05}

# 간단히 말해 YOLO의 confidence = Objectness × Class probability로 계산한다.
#   - objectness → 이 위치에 물체가 있을 가능성
#   - class prob → 그것이 특정 클래스일 가능성

#   이 두 개를 곱해 최종 confidence가 출력됨

plt.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
plt.axis('off')
plt.show()

