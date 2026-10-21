/* 우아나이 계산기 — scripts/age.py 와 같은 식 */
var AG = (function () {
  var STEMS = '갑을병정무기경신임계', BR = '자축인묘진사오미신유술해';
  var ZOD = ['쥐', '소', '호랑이', '토끼', '용', '뱀', '말', '양', '원숭이', '닭', '개', '돼지'], COL = ['푸른', '푸른', '붉은', '붉은', '누런', '누런', '하얀', '하얀', '검은', '검은'];
  function mod(a, n) { return ((a % n) + n) % n; }
  function ganji(y) { return STEMS[mod(y - 4, 10)] + BR[mod(y - 4, 12)] + '년'; }
  function colorZodiac(y) { return COL[mod(y - 4, 10)] + ' ' + ZOD[mod(y - 4, 12)] + '띠'; }
  function manAge(by, bm, bd, y, m, d) { var a = y - by; if (m < bm || (m === bm && d < bd)) a -= 1; return a; }
  return { ganji: ganji, colorZodiac: colorZodiac, manAge: manAge };
})();

(function () {
  if (typeof document === 'undefined' || !document.getElementById('b-go')) return;
  function $(i) { return document.getElementById(i); }
  $('b-go').onclick = function () {
    var bv = $('b-d').value; if (!bv) { $('b-out').textContent = '생년월일을 입력해 주세요.'; return; }
    var b = bv.split('-').map(Number), tv = $('b-t').value, now = new Date(), t = tv ? tv.split('-').map(Number) : [now.getFullYear(), now.getMonth() + 1, now.getDate()];
    var man = AG.manAge(b[0], b[1], b[2], t[0], t[1], t[2]);
    var base = Date.UTC(t[0], t[1] - 1, t[2]), nextY = (t[1] > b[1] || (t[1] === b[1] && t[2] >= b[2])) ? t[0] + 1 : t[0];
    var next = Date.UTC(nextY, b[1] - 1, b[2]), days = Math.round((next - base) / 86400000);
    $('b-out').innerHTML = '<b>만 ' + man + '세</b> · 세는 나이 ' + (t[0] - b[0] + 1) + '세 · 연 나이 ' + (t[0] - b[0]) + '세<br>' + b[0] + '년생 ' + AG.ganji(b[0]) + ' ' + AG.colorZodiac(b[0]) + '<br>다음 생일까지 ' + (days === 0 ? '오늘이 생일입니다' : days + '일');
  };
})();
if (typeof module !== 'undefined') module.exports = AG;
