# yolo 모델을 사용한 segmentation
# segmentation을 사용한 픽셀 단위 객체 분할 방법을 학습한다.

# yolo segmentation은 이미지나 영상에서 객체를 찾아 사각형 박스(Bounding Box)로
# 표시하는데 그치지 않고, 객체별 정확한 윤곽선과 픽셀영역(Mask)까지 
# 분리해 내는 Instance Segmentation 기능

# 장점
# 1. 정확한 경계 : 픽셀 단위 객체 영역
# 2. 면적계산 : 실제 객체 크기 측정
# 3. 겹침 처리 : 여러 객체 구분
# 4. 정밀 제어 : 로봇 그리핑 최정ㄱ화

# 현재 Yolo모델이 이미지 탐지르 위해 사용할 이미지 데이터셋은 폴더 yolo_imgs에 있다.

import os, cv2, numpy as np
from ultralytics import YOLO

IMG_PATH = 'yolo_imgs/image1.jpg'
OUT_DIR = 'seg_min_out'
os.makedirs(OUT_DIR, exist_ok=True)

im = cv2.imread(IMG_PATH)
assert im is not None, f"이미지 읽기 실패:{IMG_PATH}"

# 원본이미지의 높이와 너비
Height, Weight = im.shape[:2] 
print(Height, Weight)

# yolo sementation모델
model = YOLO("yolo11n-seg.pt")
res = model(im)[0]
imsi = res
print("탐지 박스 정보 : ", imsi.boxes)
print("segmentation mask 정보 : ", imsi.masks)
# yolo segmentation 모델을 하나 만들었다 : sem_min_out

cv2.imwrite(os.path.join(OUT_DIR, '00_anno.jpg'), res.plot())
# res.plot() : 원본 이미지 위에 Bounding Box, class명, confidence(신뢰도), mask를 한번에 그림
#              = Box와 Mask를 image 위에 자동으로 그려준다.

# Detection과 Segmentation 구분하기!

if res.masks is None or len(res.masks.data) == 0:
    print('mask가 없다(Segmetation 결과가 없다!)')
    raise SystemExit

m_small = res.masks.data.cpu().numpy()
# 각 객체 마스크를 (N, H, W) 크기의 텐서로 만듦

masks = np.stack([
    # 각 Instance Mask를 원본 크기(Height, Weight)로 resize한 후, 0이나 1로 이진분류하였다. 
    cv2.resize(m, (Weight, Height), cv2.INTER_NEAREST) > 0.5 for m in m_small
    # cv2.INTER_NEAREST : 흐림 방지용 보간법
], axis=0)

# segmentation 전 단계 : mask preview
# 모든 instance에 대하여 'OR'연산을 한다.
mask_union = (masks.any(axis=0).astype(np.uint8) * 255) # 횡방향 
cv2.imwrite(os.path.join(OUT_DIR, '01_mask_preview.png'), mask_union)

# 최종 segmentation 작업 : color overlay + 외곽선
def colorFunc(i):
    return ((37 * i) % 256, (17 * i) % 256, (91 * i) % 256) # BGR(순서!)를 위한 특성부여
    # 각 channel은 다른 계수를 곱하고 256으로 나눈 나머지를 취하는 방식 -> 0~255의 범위 내에 들어오게 된다

final = im.copy() # im은 원본 이미지위에 그릴 것이다.
# 최종 합성본 캔버스(원본을 복사한 것)
blend = np.zeros_like(im) # Overlay 색 채우기용 캔버스  ->  현재는 zeros로 채웠으니 비어있다.

for i, m in enumerate(masks):
    blend[m] = colorFunc(i) # 마스크 영역에 color overlay
    cnts,_ = cv2.findContours( # 마스크 경계 추출
        (m.astype(np.uint8) * 255), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE # 메모리 절약을 위해 꼭짓점만 뽑아냄.
    )

    # 원본 이미지의 복사본에 외곽선(흰색)만을 얹어 경계를 시각화함
    cv2.drawContours(final, cnts, -1, (255, 255, 255),  2,  cv2.LINE_AA)
    #                                      색깔        두께 외곽선 시각화

# 반투명 합성 : 원본(외곽선 포함) + Color Overlay
final = cv2.addWeighted(final, 1.0, blend, 0.45, 0.0)
final_path = os.path.join(OUT_DIR, '02_final_seg.jpg')
if not cv2.imwrite(final_path, final):
    raise OSError(f"이미지 저장 실패: {os.path.abspath(final_path)}")
print(f"최종 이미지 저장 완료: {os.path.abspath(final_path)}")

cv2.imshow('final seg', final)
cv2.waitKey(0)
cv2.destroyAllWindows()
