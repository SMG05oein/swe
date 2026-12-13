// 개발자용 메뉴(사고 연도, 데이터 수신 상태, API 키, 관리자 페이지)와 AI 모델 이름은 평소에는 숨김
// 주소 끝에 ?dev=1 을 붙여 한 번 들어오면 이 브라우저에서 계속 보이고, ?dev=0 으로 다시 숨김
const STORAGE_KEY = 'swe_dev_mode';

export function isDevMode() {
  try {
    const param = new URLSearchParams(window.location.search).get('dev');
    if (param === '1') localStorage.setItem(STORAGE_KEY, '1');
    if (param === '0') localStorage.removeItem(STORAGE_KEY);
    return localStorage.getItem(STORAGE_KEY) === '1';
  } catch {
    return false;
  }
}
