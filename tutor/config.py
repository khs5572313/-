"""문제풀이 비서 설정. 모든 값은 환경변수로 덮어쓸 수 있다."""
import os

from docread import config as _dc

MODEL = os.getenv("TUTOR_MODEL", "claude-opus-5-5")
EFFORT = os.getenv("TUTOR_EFFORT", "high")              # 풀이 본문
EFFORT_CHECK = os.getenv("TUTOR_EFFORT_CHECK", "high")  # 이중 풀이의 독립 검산
DEFAULT_SUBJECT = os.getenv("TUTOR_SUBJECT", "integrated_social")

MAX_IMAGES = 6                       # 한 문항에 올릴 수 있는 사진 수
IMAGE_LONG_EDGE = 2576               # Claude 고해상도 비전 한계
MAX_UPLOAD_BYTES = 40 * 1024 * 1024
MAX_FOLLOWUPS = 5                    # 한 문항당 후속 질문 횟수
SESSION_TTL_SEC = 3 * 3600           # 후속 질문용 대화 보관 시간(메모리)

PRICES = _dc.PRICES
LOG_DIR = os.path.join(_dc.DATA_DIR, "tutor")
