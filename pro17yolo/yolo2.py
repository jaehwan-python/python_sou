import os
from pathlib import Path
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'
BASE_DIR = Path(__file__).resolve().parent

# pip install ultralytics opencv-python

import ultralytics
from ultralytics import YOLO
import matplotlib.pyplot as plt
import koreanize_matplotlib
import cv2
import numpy as np

model = YOLO(BASE_DIR / 'yolov8n.pt')

image_path = BASE_DIR / 'yolo_imgs' / 'image1.jpg'
image = cv2.imread(str(image_path))

if image is None:
    print('작업할 이미지 없음')
    exit()

results = model(image)  
# print(results)  # 0: 416x640 2 persons, 135.9ms ...

# 박스 처리 안한 원본 복사본
original = image.copy()

person_count = 0

for result in results:
    for box in result.boxes:
        x1,y1,x2,y2 = map(int, box.xyxy[0])   # 박스 좍표
        label = result.names[int(box.cls[0])] # 클래스 이름
        confidence = box.conf[0].item()       # 신뢰도

        if label.lower() == 'person':
            person_count += 1

        # 박스 그리기
        cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 255), 2)
        
        # 클래스, 신뢰도 텍스트 출력
        cv2.putText(image, f"{label}:{confidence:.2f}", (x1, y1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)

print(f'감지된 사람 수 : {person_count}명')

# 시각화
plt.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
plt.axis('off')
plt.title(f'감지된 인원 수 : {person_count}')
plt.show()

# 이미지 저장
output_path = 'output2.jpg'
cv2.imwrite(output_path, image)
print(f'감지된 결과가 {output_path}로 저장')

# 바운딩 박스 좌표 관련
print('\n감지된 객체들의 위치 : ')
for result in results:
    for box in result.boxes:
        label = result.names[int(box.cls[0])]
        confidence = box.conf[0].item()
        x1,y1,x2,y2 = map(int, box.xyxy[0])
        print(f'{label} : {confidence:.2f}, 좌표:({x1},{y1},{x2},{y2})')

# 신뢰도가 70% 이상만 핕터링
print('\n신뢰도가 70% 이상만 ...')
for idx, result in enumerate(results):
    print(f'이미지 {idx}번째 결과 : ')
    found = False

    for box in result.boxes:
        x1,y1,x2,y2 = map(int, box.xyxy[0])
        label = result.names[int(box.cls[0])]
        confidence = box.conf[0].item()
        if confidence >= 0.7:
            print(f' - {label} ({confidence:.2f})')
            found = True

    if not found:
        print('신뢰도가 70% 이상인 감지 객체는 없음')

print('--------------')
# 바운딩 박스 내부 객체만 따로 저장 (crop)
for idx, result in enumerate(results):
    for j, box in enumerate(result.boxes):
        x1,y1,x2,y2 = map(int, box.xyxy[0])
        label = result.names[int(box.cls[0])]
        confidence = box.conf[0].item()

        cropped = image[y1:y2, x1:x2]
        # 선택 이미지 저장(라벨, 인덱스, 신뢰도)
        crop_path = f'crop_{idx}_{j}_{label}_{confidence:.2f}.jpg'
        cv2.imwrite(crop_path, cropped)
        print(f' - 객체 {label}이 저장된 : {crop_path}')

# 바운딩 박스 내부 객체만 따로 저장 (crop : 박스없는 원본에서 선택된 객체 얻기)
for idx, result in enumerate(results):
    for j, box in enumerate(result.boxes):
        x1,y1,x2,y2 = map(int, box.xyxy[0])
        label = result.names[int(box.cls[0])]
        confidence = box.conf[0].item()

        cropped2 = original[y1:y2, x1:x2] # 관심영역(ROI, Region of Interes)
        # 선택 이미지 저장(라벨, 인덱스, 신뢰도)
        crop_path2 = f'crops_{idx}_{j}_{label}_{confidence:.2f}.jpg'
        cv2.imwrite(crop_path2, cropped2)
        print(f' - 객체 {label}이 저장된 : {crop_path2}')        

print('------------------')
# 감지된 객체 중심 좌표 출력
person_count = 0

for result in results:
    for box in result.boxes:
        label = result.names[int(box.cls[0])]
        confidence = box.conf[0].item()
        x1,y1,x2,y2 = map(int, box.xyxy[0])

        # 중심 좌표 계산
        center_x = (x1 + x2) // 2
        center_y = (y1 + y2) // 2

        if label == 'person':
            person_count += 1
            print(f'person ==> {person_count} : 중심좌표=({center_x}.{center_y}), \
                신뢰도={confidence:.2f}')

            # 중심점(circle)
            cv2.circle(image, (center_x, center_y), 5, (0,0,255), -1)
            # 좌표 테스트
            coord_text = f'({center_x, {center_y}})'
            cv2.putText(image, coord_text, (center_x + 10, center_y), \
                        cv2.FONT_HERSHEY_SIMPLEX, 0.3, (0,0,255), 1)

        # 박스 그리기
        cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 255), 2)
        
        # 클래스, 신뢰도 텍스트 출력
        cv2.putText(image, f"{label}:{confidence:.2f}", (x1, y1-10), \
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)

# 시각화
plt.figure(figsize=(10, 8))
plt.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
plt.axis('off')
plt.title(f'감지된 사람 수 : {person_count}명 (중심점 포함)')
plt.show()

print('\n이미지 복수 처리 -------')
image_paths = [
    str(BASE_DIR / 'yolo_imgs' / 'image1.jpg'),
    str(BASE_DIR / 'yolo_imgs' / 'image2.jpg'),
]
results = model(image_paths)
fig, axes = plt.subplots(1, len(image_paths), figsize=(12, 5))

# 1행 2열로 시각화
for idx, (result, image_path) in enumerate(zip(results, image_paths)):
    print(f'\n이미지 {idx} ({image_path}) 결과 : ')
    found = False

    image = cv2.imread(image_path)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    for box in result.boxes:
        label = model.names[int(box.cls[0])]
        confidence = box.conf[0].item()

        if confidence >=0.5:
            print(f' - {label} ({confidence:.2f})')
            found = True
            cv2.rectangle(image, (x1,y1),(x2,y2), (0,255,0), 2)
            cv2.putText(image, f"{label}:{confidence:.2f}", (x1, y1 - 10), \
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)

    if not found:
        print('신뢰도 50% 이상 객체 없음')

    axes[idx].imshow(image)
    axes[idx].set_title(f'image {idx}')
    axes[idx].axis('off')

plt.tight_layout()
plt.show()
# -------------------------
'''
Figma를 이용하여 웹사이트 제작
웹사이트 제작 시 필요한 객체 : 웹 상황도(3D), 전차의 구조(상태)
Figma : 전체 웹 개발 및 UI.UX설계
Spline : 웹용 3D 디자인 비교적 쉽게 3D 객체, 애니메이션, 마우스 인터랙션을 제작하고 웹에 삽입
Blender : 자동차, 건물, 기계 등 복잡한 3D 객체를 직접 모델링하고 재질 및 텍스쳐를 제작
Three.js : JavaScript 기반의 3D 그래픽 라이브러리야. 브라우저에서 3D 객체를 렌더링하고 사용자 이벤트에 연결
이 3가지 프로그램에서 만든 객체를 Figma에 옮겨서 웹사이트로 제작.

에셋 : 웹디자인에 사용되는 이미지, 아이콘, 3D모델 등의 외부 리소스
에셋을 구하는 방법
Unsplash : 고화질 사진 및 웹사이트 배경 이미지
Lucide : 웹사이트 버튼, 메뉴, 사이드바에 사용하는 SVG 아이콘
Sketchfab : 다양한 3D 모델 검색 및 다운로드
Poly Have : 무료 3D 모델, 텍스처, 환경 조명 설정
Kenny : 가볍고 단순한 3D 모델 및 UI 에셋
Spline Commuity : 다른 사용자가 제작한 3D 디자인과 애니메이션 참고

2D 객체를 넣는 방법 : 2D 에셋을 직접 삽입(PNG, JPG, SVG, WebP)
3D 객체를 넣는 방법 : 3D 에셋을 외부 프로그램과 연동하는 방식(GLB, GLTF, OBJ, FBX)

Scroll-Drive Animation(스크롤 기반 애니매이션) : 마우스 스크롤에 따라 객체가 회전하거나 이동하고, 카메라 시점이 바뀌거나 새로운 콘텐츠가 나타나는 웹디자인 방식
- Parallax Scrolling : 배경과 전경의 이미지가 서로 다른 속도로 움직이면서 입체감을 만드는 방식
- 3D Object Rotation : 스크롤에 따라 3D 객체가 회전하거나 크기가 변경되는 방식
- Exploded View Animation : 스크롤에 따라 하나의 객체가 여러 부품으로 분리되면서 내부 구조를 보여주는 방식
- Camera Animation : 스크롤에 따라 3D 공간 내부에서 카메라가 이동하고 시점이 변경되는 방식
/ -> spline을 이용하는 걸 추천
'''
