// Screen-side guard for AI tips: statistics come from the request data, model sentences are checked.
// Mirrors map_diagnosis_to_tips in Back/run.py so an outdated backend cannot show false statements.

const num = (v) => Number(v) || 0;

function buildDiagnosis(p) {
  const deaths = num(p.deaths);
  const serious = num(p.serious);
  const minor = num(p.minor);
  const casualties = num(p.casualties) || deaths + serious + minor;
  const occ = num(p.occrrnc_cnt);
  if (!occ && !casualties) {
    return '이 지점은 등록된 사고 통계가 없어 시설 점검 결과를 기준으로 안내합니다.';
  }

  const facts = [];
  if (occ) facts.push(`사고 ${occ}건`);
  if (casualties) {
    const parts = [['사망', deaths], ['중상', serious], ['경상', minor]]
      .filter(([, n]) => n)
      .map(([name, n]) => `${name} ${n}명`);
    facts.push(`사상자 ${casualties}명${parts.length ? `(${parts.join(', ')})` : ''}`);
  }
  return `${p.year || '2023'}년 통계에서 이 지점은 ${facts.join(', ')}이 확인됩니다.`;
}

function isRuleConsistent(text, p, elder) {
  if (/[A-Za-z]{2,}/.test(text.replace(/CCTV|km/g, ''))) return false;
  if (/사망|치명|사상|주행|서행/.test(text)) return false; // statistics or driver instructions
  if (/부재|결측|미설치|설치되어 있지|없으므로/.test(text)) return false;
  if (!num(p.ped_light_count) && text.includes('신호')) return false;
  if (!num(p.countdown_count) && text.includes('잔여')) return false;
  if (!p.has_zone && text.includes('보호구역')) return false;
  return elder ? !text.includes('어린이') : !/어르신|고령|노인/.test(text);
}

function guardianAdvice(p, withWho) {
  if (!num(p.ped_light_count)) {
    return `보행신호가 확인되지 않는 곳에서는 ${withWho} 함께 차가 완전히 멈춘 것을 보고 건너세요.`;
  }
  if (!num(p.countdown_count)) {
    return `남은 시간을 알 수 없는 신호에서는 ${withWho} 함께 다음 녹색 신호를 기다리세요.`;
  }
  if (!num(p.bump_count)) {
    return `차량 속도가 빠를 수 있으니 ${withWho} 걸을 때는 차도 쪽에 서 주세요.`;
  }
  return `${withWho} 건너기 전에 모퉁이를 도는 차량까지 함께 확인하세요.`;
}

export function guardTips(data, payload) {
  const elder = String(payload.category || '').includes('elder');
  const withWho = elder ? '어르신과' : '어린이와';
  const missing = payload.missing_labels || [];

  const guardian = [buildDiagnosis(payload)];
  if (missing.length) {
    guardian.push(
      `점검에서 확인되지 않은 시설(${missing.join(', ')})이 있으니 ${withWho} 건널 때 좌우를 더 살펴 주세요.`,
    );
  }
  guardian.push(guardianAdvice(payload, withWho));

  const fromModel = (data?.pedestrianTips || [])
    .map((t) => String(t).trim())
    .filter((t) => t.length >= 5 && t !== data?.diagnosis && isRuleConsistent(t, payload, elder))
    .map((t) => (/[.!]$/.test(t) ? t : `${t}.`));
  const fallback = [
    num(payload.ped_light_count)
      ? '녹색 신호로 바뀌어도 차가 멈췄는지 먼저 확인하세요.'
      : '건너기 전에 멈춰 서서 왼쪽과 오른쪽의 차를 확인하세요.',
    elder ? '급하게 건너지 말고 발밑의 턱을 살피며 천천히 걸으세요.' : '주차된 차 사이로 갑자기 나가지 마세요.',
  ];
  const pedestrian = [...new Set([...fromModel, ...fallback])].filter((t) => !guardian.includes(t));

  return {
    ...data,
    guardianTips: guardian.slice(0, 3),
    pedestrianTips: pedestrian.slice(0, 2),
    diagnosis: guardian[0],
  };
}
