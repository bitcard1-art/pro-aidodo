
/* ============ 상담 신청 — 희망 날짜·시간대 선택 시트 (리노 명함 링크에 희망 시간을 함께 싣는다) ============ */
(function () {
  var PANC = "https://panc.krsys.net/c/cmxb4crzj011d8pn7jvjchriw";
  var sheet = document.getElementById("bookSheet");
  if (!sheet) return;
  var dEl = document.getElementById("bookDate"), tEl = document.getElementById("bookTime");
  var go = document.getElementById("bookGo"), pv = document.getElementById("bookPreview");
  var copy = document.getElementById("bookCopy"), close = document.getElementById("bookClose");
  var T = function (k) { return window.AIDODO_T ? window.AIDODO_T(k) : k; };
  function slotText() {
    var d = dEl.value || "", t = tEl.value || "";
    if (!d && !t) return "";
    return T("희망 상담") + ": " + (d || T("날짜 미정")) + " " + (t || T("시간대 미정")) + " (KST)";
  }
  function sync() {
    var slot = slotText();
    var raw = (dEl.value || tEl.value) ? (((dEl.value || "") + " " + (tEl.value || "")).trim() + " (KST)") : "";
    go.setAttribute("href", PANC + (raw ? ("?slot=" + encodeURIComponent(raw)) : ""));
    pv.textContent = slot ? (T("선택한 날짜·시간대가 리노 명함 링크에 함께 전달됩니다. 오픈테스트 기간 무료(0원 · 결제 없음)입니다.") + " · " + slot)
                          : T("날짜를 고르지 않아도 명함에서 바로 상담할 수 있습니다. 오픈테스트 기간 무료(0원 · 결제 없음)입니다.");
    copy.disabled = !slot;
  }
  function open(e) {
    if (e) e.preventDefault();
    sheet.hidden = false;
    document.body.style.overflow = "hidden";
    sync();
    try { dEl.focus(); } catch (err) {}
  }
  function shut() { sheet.hidden = true; document.body.style.overflow = ""; }
  document.addEventListener("click", function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href*="panc.krsys.net/c/cmxb4crzj011d8pn7jvjchriw"]') : null;
    if (a && !sheet.contains(a)) open(e);
  });
  dEl.addEventListener("change", sync); tEl.addEventListener("change", sync);
  close.addEventListener("click", shut);
  sheet.addEventListener("click", function (e) { if (e.target === sheet) shut(); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !sheet.hidden) shut(); });
  if (copy) copy.addEventListener("click", function () {
    var slot = slotText(); if (!slot) return;
    try {
      navigator.clipboard.writeText(slot);
      copy.textContent = T("복사됨");
      setTimeout(function () { copy.textContent = T("희망 시간 복사"); }, 1600);
    } catch (err) {}
  });
  sync();
})();
