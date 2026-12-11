# 이번에는 아쿠아리움 데이터셋을 통해서 yolo실습을 해보자.
# pip install pyyaml

# zip파일을 직접 다운로드 한 경우
from pathlib import Path
import zipfile

BASE_DIR = Path(__file__).resolve().parent

ZIP_PATH = BASE_DIR / "AquariumDataset.zip"
DATASET_DIR = BASE_DIR / 'AquariumData'

# with zipfile.ZipFile(ZIP_PATH, 'r') as target_file:
#     target_file.extractall(DATASET_DIR)

print('압축 해제 완료 : ', DATASET_DIR)

# zip 파일을 그대로 가져온 경우 위 코드로실행하면 zip파일이 풀린다. 하지만 나는 풀고 나서 복붙했기에 굳이 위에꺼 실행안해도 된다. yaml이 있다.