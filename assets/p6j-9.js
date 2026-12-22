
/* ============ Showcase → PRO 연결 입구 (?from=showcase) ============ */
(function () {
  var q;
  try { q = new URLSearchParams(location.search); } catch (e) { q = null; }
  if (!q) return;
  var from = (q.get("from") || "").toLowerCase();
  if (!(from === "showcase" || from === "show-case" || q.get("sc") === "1")) return;

  var T = function (k) { return window.AIDODO_T ? window.AIDODO_T(k) : k; };
  var T2 = function (k, v) { return window.AIDODO_T2 ? window.AIDODO_T2(k, v) : k; };
  var cases = parseInt(q.get("cases") || "", 10);
  var ppr = parseInt(q.get("ppr") || "", 10);
  if (isNaN(cases) || cases < 0) cases = 0;
  if (isNaN(ppr) || ppr < 0) ppr = 0;
  var name = (q.get("name") || "").trim();
  var field = (q.get("field") || "").trim();
  var know = (q.get("know") || "").trim();
  var hasData = cases > 0 || ppr > 0 || !!name || !!field || !!know;

  var scIn = document.getElementById("scIn");
  var scCard = document.getElementById("scCard");
  var scStatus = document.getElementById("scInStatus");
  var scSay = document.getElementById("scSay");
  if (scIn) scIn.hidden = false;
  if (scCard) scCard.hidden = false;
  if (scStatus && hasData) {
    scStatus.textContent = T2("쇼케이스에서 판단 사례 {cases}건 · PPR {ppr}건을 가져올 준비가 되었습니다.", { cases: cases, ppr: ppr });
  }

  var TEMPLATE = "저는 (분야)에서 (경험 기간) 동안 쌓은 판단으로 (고객)의 (문제)를 봅니다. 상담은 (여기까지) 하고, 그 뒤는 (이렇게) 진행합니다.";
  var TPL_FIELD = "AX · 경영진단";
  var filled = { name: null, know: null };

  function matchOption(sel, value) {
    if (!sel || !value) return false;
    var key = value.replace(/[\s·]/g, "");
    var opt = [].slice.call(sel.options).filter(function (o) {
      var txt = (o.textContent || "").replace(/[\s·]/g, "");
      return txt && (txt.indexOf(key) >= 0 || key.indexOf(txt.split("·")[0]) >= 0);
    })[0];
    if (!opt) return false;
    sel.value = opt.value || opt.textContent;
    return true;
  }

  function say(text) {
    if (!scSay) return;
    scSay.textContent = text;
    scSay.hidden = false;
  }

  function fillDraft() {
    var nameEl = document.getElementById("twinName");
    var catEl = document.getElementById("twinCat");
    var knowEl = document.getElementById("twinKnow");
    var did = [];
    if (nameEl && name) { nameEl.value = name.slice(0, 60); filled.name = nameEl.value; did.push(T("이름")); }
    if (catEl) {
      if (matchOption(catEl, field || "")) did.push(T("분야"));
      else if (!field && !catEl.value) { /* 기본값 유지 */ }
    }
    if (knowEl) {
      knowEl.value = (know || T(TEMPLATE)).slice(0, 120);
      filled.know = knowEl.value;
      did.push(T("노하우 한 줄"));
    }
    if (did.length) {
      say(T2("쇼케이스에서 {list}을(를) 채웠습니다. 내용을 확인하고 [미리보기]를 눌러 주세요. 자동 동기화는 준비 중입니다.", { list: did.join(" · ") }));
    } else {
      say(T("채울 칸을 찾지 못했습니다. 아래 입력란에 직접 적어 주세요."));
    }
    var box = document.getElementById("apply-form");
    if (box) setTimeout(function () { try { box.scrollIntoView({ behavior: "smooth", block: "start" }); } catch (e) { box.scrollIntoView(); } }, 30);
    if (knowEl) setTimeout(function () { try { knowEl.focus({ preventScroll: true }); } catch (e) {} }, 380);
  }

  function clearDraft() {
    var nameEl = document.getElementById("twinName");
    var knowEl = document.getElementById("twinKnow");
    if (nameEl && filled.name && nameEl.value === filled.name) nameEl.value = "";
    if (knowEl && filled.know && knowEl.value === filled.know) knowEl.value = "";
    filled.name = null; filled.know = null;
    say(T("쇼케이스에서 채운 초안을 지웠습니다. 직접 적어도 됩니다."));
  }

  var fill1 = document.getElementById("scFillBtn");
  var fill2 = document.getElementById("scInFill");
  var clr = document.getElementById("scClearBtn");
  if (fill1) fill1.addEventListener("click", fillDraft);
  if (fill2) fill2.addEventListener("click", function () { setTimeout(fillDraft, 60); });
  if (clr) clr.addEventListener("click", clearDraft);

  document.addEventListener("aidodo:lang", function () {
    if (scStatus && hasData) scStatus.textContent = T2("쇼케이스에서 판단 사례 {cases}건 · PPR {ppr}건을 가져올 준비가 되었습니다.", { cases: cases, ppr: ppr });
    if (scSay && !scSay.hidden) scSay.textContent = T("초안 상태는 아래 버튼으로 다시 채우거나 지울 수 있습니다.");
  });
})();
