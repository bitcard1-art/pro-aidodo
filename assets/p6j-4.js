
/* ============ 통합 신청서 — 전문가 등록(내 분신 올리기) · 상담 뒤 심화 과정 · 기업 도입·제휴 ============ */
(function () {
  "use strict";

  var API = (window.AIDODO_PRO_API || "https://api.aidodo.kr").replace(/\/+$/, "");
  var ENDPOINT = (window.AIDODO_PRO_ENDPOINT || "https://api.aidodo.kr/api/rfq");
  var MAIL_TO = "godori@aidodo.kr";
  var VERTICAL = "AX Consulting Package";
  var T = function (k, v) {
    try { return window.AIDODO_T2 ? window.AIDODO_T2(k, v) : (window.AIDODO_T ? window.AIDODO_T(k) : k); } catch (e) { return k; }
  };
  var TV = T;
  function curLang() {
    var l = (document.documentElement.getAttribute("lang") || "ko").slice(0, 2).toLowerCase();
    return (["ko", "en", "vi", "ja", "zh"].indexOf(l) >= 0) ? l : "ko";
  }

  var PRODUCTS = {
    p40:  { label: "40만 원 · 비동기 AX 심화 리포트",            short: "비동기 AX 심화 리포트 (40만 원)" },
    p80:  { label: "80만 원 · AI 리노 런치 패키지(90분)",         short: "AI 리노 런치 패키지 (80만 원)" },
    p150: { label: "150만 원 · 경영진 60분 라이브 특강",          short: "경영진 60분 라이브 특강 (150만 원)" }
  };
  var ACTS = {
    person:  { label: "개인 프리랜서(무사업자)", badge: "개인 전문가", docs: "본인인증 · 작업물·경력" },
    biz:     { label: "사업자 전문가",           badge: "사업자 인증", docs: "사업자등록증 · 진위확인" },
    license: { label: "면허·등록 전문가",         badge: "면허 인증",   docs: "법정 면허·등록증" }
  };
  var CAT_MAP = {
    "AX · 경영진단": "ax", "세무 · 지방세": "tax", "K-뷰티 · 무역": "trade", "법무 · 특허": "legal",
    "노무 · 인사": "labor", "IT · 아키텍처": "it", "마케팅 · SNS": "marketing",
    "크리에이티브 · 번역": "creative", "생활 · 시공(도배·장판)": "field", "철거 · 폐기 · 설비": "field"
  };
  var WHO_MAP = { person: "personal", biz: "business", license: "license" };

  var form = document.getElementById("applyForm");
  if (!form) return;

  var errEl = document.getElementById("apErr");
  var resultEl = document.getElementById("apResult");
  var resultTitle = document.getElementById("apResultTitle");
  var resultMsg = document.getElementById("apResultMsg");
  var resultSummary = document.getElementById("apResultSummary");
  var submitBtn = document.getElementById("apSubmit");
  var submitTx = document.getElementById("apSubmitTx");
  var copyBtn = document.getElementById("apCopy");
  var mailBtn = document.getElementById("apMail");
  var kindWrap = document.getElementById("apKinds");
  var choiceWrap = document.getElementById("productChoice");
  var whoWrap = document.getElementById("twinWhoChoice");
  var consentWrap = document.getElementById("apConsentWrap");
  var previewBox = document.getElementById("twinPreview");
  var lastSummary = "";
  var lastPaint = null;

  var EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

  function kind() {
    var p = form.querySelector('input[name="apKind"]:checked');
    return p ? p.value : "expert";
  }
  function val(id) {
    var el = document.getElementById(id);
    return el ? String(el.value || "").trim() : "";
  }
  function pad(n) { return n < 10 ? "0" + n : "" + n; }
  function stamp() {
    var d = new Date();
    var off = -d.getTimezoneOffset() / 60;
    return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()) + " " +
           pad(d.getHours()) + ":" + pad(d.getMinutes()) + " (UTC" + (off >= 0 ? "+" : "") + off + ")";
  }
  function escapeHtml(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function money(n, cur) {
    var v = Math.max(0, Math.round(Number(n) || 0));
    if (String(cur || "KRW").toUpperCase() === "KRW") return "₩" + v.toLocaleString("ko-KR");
    return v.toLocaleString("en-US") + " " + String(cur).toUpperCase();
  }
  function parsePrice(raw) {
    var s = String(raw || "").trim();
    if (!s) return null;
    var currency = /[$]|usd|달러/i.test(s) ? "USD" : "KRW";
    var m = s.replace(/,/g, "").match(/(\d+(?:\.\d+)?)/);
    if (!m) return null;
    var n = Number(m[1]);
    if (/만/.test(s)) n = n * 10000;
    if (!isFinite(n) || n <= 0) return null;
    return { amount: Math.round(n), currency: currency };
  }

  function paintPicked(wrap) {
    if (!wrap) return;
    var labels = wrap.querySelectorAll("label");
    for (var i = 0; i < labels.length; i++) {
      var input = labels[i].querySelector("input");
      labels[i].classList.toggle("is-picked", !!(input && input.checked));
    }
  }

  function paintKind() {
    var k = kind();
    [].slice.call(form.querySelectorAll("[data-ap-for]")).forEach(function (el) {
      el.hidden = el.getAttribute("data-ap-for") !== k;
    });
    if (consentWrap) consentWrap.hidden = (k === "expert");
    if (previewBox) previewBox.hidden = (k !== "expert");
    var wrap = form.parentNode;
    if (wrap && wrap.classList) wrap.classList.toggle("is-single", k !== "expert");
    paintPicked(kindWrap); paintPicked(choiceWrap); paintPicked(whoWrap);
    var phone = document.getElementById("apPhone");
    if (phone) {
      if (k === "package") phone.setAttribute("required", "");
      else phone.removeAttribute("required");
    }
  }
  window.AIDODO_APPLY_PAINT = paintKind;

  function setKind(k) {
    var input = form.querySelector('input[name="apKind"][value="' + k + '"]');
    if (input) input.checked = true;
    paintKind();
  }
  window.AIDODO_APPLY_KIND = setKind;

  form.addEventListener("change", function (e) {
    if (e.target && e.target.name === "apKind") paintKind();
    paintPicked(kindWrap); paintPicked(choiceWrap); paintPicked(whoWrap);
  });
  form.addEventListener("input", function (e) {
    if (e.target && e.target.removeAttribute) e.target.removeAttribute("aria-invalid");
  });

  /* 링크에서 신청 종류 미리 고르기 — data-apply-kind="expert|package|biz" · data-product="p40|p80|p150" */
  document.addEventListener("click", function (e) {
    var a = e.target && e.target.closest ? e.target.closest("[data-apply-kind], [data-product]") : null;
    if (!a) return;
    var k = a.getAttribute("data-apply-kind");
    if (k) setKind(k);
    var prod = a.getAttribute("data-product");
    if (prod) {
      setKind("package");
      var input = form.querySelector('input[name="apProduct"][value="' + prod + '"]');
      if (input) input.checked = true;
      paintKind();
    }
  });

  /* URL ?product=p80 / ?kind=expert 로 들어오면 미리 선택 */
  try {
    var qs = new URLSearchParams(location.search);
    var qk = (qs.get("kind") || "").toLowerCase();
    if (qk === "expert" || qk === "package" || qk === "biz") setKind(qk);
    var q = qs.get("product") || "";
    if (q && PRODUCTS[q]) {
      setKind("package");
      var qinput = form.querySelector('input[name="apProduct"][value="' + q + '"]');
      if (qinput) qinput.checked = true;
    }
  } catch (err) {}
  paintKind();

  function clearInvalid() {
    var marks = form.querySelectorAll('[aria-invalid="true"]');
    for (var i = 0; i < marks.length; i++) marks[i].removeAttribute("aria-invalid");
  }
  function showErr(text) {
    errEl.style.color = "";
    errEl.textContent = text || "";
    resultEl.hidden = true;
    lastPaint = null;
  }
  function showResult(kindName, title, msgHtml, summary) {
    resultEl.hidden = false;
    resultEl.classList.toggle("is-warn", kindName === "warn");
    resultTitle.textContent = title;
    resultMsg.innerHTML = msgHtml;
    if (summary) {
      resultSummary.hidden = false;
      resultSummary.textContent = summary;
    } else {
      resultSummary.hidden = true;
      resultSummary.textContent = "";
    }
    try { resultEl.scrollIntoView({ behavior: "smooth", block: "nearest" }); } catch (e) {}
  }
  function fail(bad) {
    for (var i = 0; i < bad.length; i++) {
      var el = document.getElementById(bad[i][0]);
      if (el) el.setAttribute("aria-invalid", "true");
    }
    errEl.style.color = "";
    errEl.textContent = bad[0][1];
    var first = document.getElementById(bad[0][0]);
    if (!first) first = form.querySelector('input[name="apKind"]:checked') || form.querySelector("input,select,textarea");
    if (first && first.focus) {
      try { first.focus(); } catch (e) {}
    }
    resultEl.hidden = true;
    lastPaint = null;
  }
  function busy(on, label) {
    if (submitBtn) submitBtn.disabled = !!on;
    if (submitTx) submitTx.textContent = on ? (label || T("접수 중…")) : T("신청서 접수하기");
    errEl.style.color = "";
    errEl.textContent = on ? T("접수 서버로 보내는 중입니다…") : "";
  }

  function readCommon() {
    return {
      kind: kind(),
      company: val("apCompany"), name: val("apName"), email: val("apEmail"), phone: val("apPhone"),
      biz: val("apBiz"), taxEmail: val("apTax"), honeypot: val("apWebsite"), at: stamp(),
      date: val("apDate"), timeSlot: val("apTime")
    };
  }

  function whenFromForm() {
    var dt = val("apDate"), tm = val("apTime");
    if (dt || tm) return (dt || T("날짜 미정")) + " " + (tm || T("시간대 미정")) + " (KST)";
    return val("apWhen");
  }

  function commonBad(d, needPhone) {
    var bad = [];
    if (!d.company) bad.push(["apCompany", T("회사명 또는 활동명을 적어 주세요.")]);
    if (!d.name) bad.push(["apName", T("담당자 이름을 적어 주세요.")]);
    if (!d.email || !EMAIL_RE.test(d.email)) bad.push(["apEmail", T("이메일 주소를 확인해 주세요.")]);
    if (needPhone && (!d.phone || String(d.phone).replace(/[^0-9]/g, "").length < 8)) bad.push(["apPhone", T("연락처를 확인해 주세요 (숫자 8자리 이상).")]);
    if (d.taxEmail && !EMAIL_RE.test(d.taxEmail)) bad.push(["apTax", T("세금계산서 수취 이메일 주소를 확인해 주세요.")]);
    return bad;
  }

  /* ---------- 전문가 등록 (내 분신 올리기) ---------- */
  function submitExpert(d) {
    var certPayload = d.certFiles.map(function (f) { return { name: f.name, type: f.type, size: f.size, dataUrl: f.dataUrl }; });
    var certNote = d.certInfo || (certPayload.length ? "증명서류 " + certPayload.length + "장 제출" : "");
    var note = [certNote, d.company, d.name, d.email, d.phone].filter(Boolean).join(" · ");
    var payload = {
      displayName: d.displayName,
      roleTitle: d.catLabel,
      category: CAT_MAP[d.catLabel] || "ax",
      bio: d.know,
      knowledgeSummary: d.know,
      verifyType: WHO_MAP[d.who] || "personal",
      rateMode: "time",
      rateAmount: d.price.amount,
      currency: d.price.currency,
      certInfo: d.certInfo || undefined,
      certFiles: certPayload.length ? certPayload : undefined,
      applyNote: note || undefined,
      agree: true
    };
    var summary = [
      T("[AIDODO PRO 전문가 등록 신청]"),
      T("신청 시각") + " : " + d.at,
      T("활동 유형") + " : " + (whoLabel(d.who)),
      T("분야") + " : " + d.catLabel,
      T("카드에 표시할 이름") + " : " + d.displayName,
      T("내 노하우 한 줄") + " : " + d.know,
      T("상담 상품 가격 (30분 정액)") + " : " + d.priceRaw,
      T("회사명") + " : " + d.company,
      T("담당자") + " : " + d.name,
      T("이메일") + " : " + d.email,
      T("연락처") + " : " + (d.phone || "—"),
      T("희망 일정") + " : " + (d.when || "—"),
      T("자격증 · 면허 · 사업자등록번호") + " : " + (d.certInfo || "—"),
      T("출처: pro.aidodo.kr/ · 이 화면에서는 결제하지 않았습니다.")
    ].join("\n");
    lastSummary = summary;

    busy(true, T("접수 중…"));
    var ctrl = ("AbortController" in window) ? new AbortController() : null;
    var timer = ctrl ? setTimeout(function () { ctrl.abort(); }, 20000) : null;

    fetch(API + "/v1/pro/experts/apply", {
      method: "POST",
      credentials: "include",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(payload),
      signal: ctrl ? ctrl.signal : undefined
    })
      .then(function (r) {
        return r.json().then(function (j) { return { status: r.status, d: j }; }).catch(function () { return { status: r.status, d: {} }; });
      })
      .then(function (res) {
        if (timer) clearTimeout(timer);
        busy(false);
        if (res.status === 201 && res.d && res.d.ok) {
          var ex = res.d.expert || {};
          var slug = ex.slug || "";
          var msg = T("접수 완료! 제출하신 자격증·증명서 확인 후 관리자가 승인하면 마켓이 열립니다.")
            + " — " + escapeHtml(d.displayName) + " · " + escapeHtml(d.catLabel) + " · " + T("30분 정액") + " " + escapeHtml(money(d.price.amount, d.price.currency))
            + (certPayload.length ? " · " + TV("증명서류 {n}장", { n: certPayload.length }) : (d.certInfo ? " · " + T("자격 정보 접수") : ""))
            + (slug ? " (" + T("신청") + " " + escapeHtml(slug) + ")" : "");
          lastPaint = { kind: "ok", d: d, id: slug, mailOk: null, summary: summary };
          showResult("ok", T("신청이 접수되었습니다"), msg, summary + (slug ? "\n" + T("접수 번호") + " : " + slug : ""));
          setMail("expert", d, slug, summary);
          if (window.AIDODO_TWIN_CERT && typeof window.AIDODO_TWIN_CERT.clear === "function") window.AIDODO_TWIN_CERT.clear();
          var twMsg = document.getElementById("twinApplyMsg");
          if (twMsg) { twMsg.textContent = ""; twMsg.style.color = ""; }
          return;
        }
        if (res.status === 401) {
          showErr(T("로그인 후 신청할 수 있습니다. cloud.aidodo.kr/account/ 에서 통합 로그인한 뒤 다시 눌러 주세요."));
          return;
        }
        if (res.status === 409 && res.d && res.d.error === "expert_application_pending") {
          showResult("ok", T("신청이 접수되었습니다"), T("이미 심사 중인 신청이 있습니다. 관리자 승인을 기다려 주세요."), "");
          return;
        }
        if (res.status === 409 && res.d && res.d.error === "expert_already_listed") {
          showResult("ok", T("신청이 접수되었습니다"), T("이미 마켓에 게시된 전문가입니다. 수정은 관리자에게 요청해 주세요."), "");
          return;
        }
        var fk = res.d && Array.isArray(res.d.fields) ? res.d.fields.join(" ") : "";
        if (/certFiles/i.test(fk)) {
          showErr(T("증명서류를 보내지 못했습니다 — 사진은 장당 1.5MB 이하·최대 3장(이미지·PDF)까지입니다. 줄여서 다시 올려 주세요."));
          return;
        }
        if (/certInfo_or_certFiles/i.test(fk)) {
          showErr(T("사업자·면허 전문가는 자격 정보나 증명서류 중 하나가 있어야 접수됩니다."));
          return;
        }
        var f = res.d && res.d.fields ? " (" + res.d.fields.join(", ") + ")" : "";
        showErr(T("신청을 접수하지 못했습니다. ") + (res.d && res.d.error ? res.d.error : res.status) + f);
      })
      .catch(function () {
        if (timer) clearTimeout(timer);
        busy(false);
        showErr(T("API에 연결하지 못했습니다. 잠시 뒤 다시 시도해 주세요."));
      });
  }
  function whoLabel(who) {
    var a = ACTS[who] || ACTS.person;
    return T(a.label) + " (" + T(a.badge) + " " + T("배지") + " · 확인: " + T(a.docs) + ")";
  }

  /* ---------- 상담 뒤 심화 과정 · 기업 도입·제휴 → 접수 원장(/api/rfq) ---------- */
  function packageApiMessage(d) {
    var p = PRODUCTS[d.product];
    return [
      "■ 신청 상품: " + (p ? p.label : "-"),
      "■ 연락처: " + (d.phone || "미입력"),
      "■ 사업자등록번호: " + (d.biz || "미입력"),
      "■ 세금계산서 수취 이메일: " + (d.taxEmail || "담당자 이메일과 동일"),
      "■ 희망 일정: " + (d.when || "미정 — 회신으로 조정"),
      "",
      "■ 고민 업무",
      d.task
    ].join("\n");
  }
  function packageSummary(d) {
    var p = PRODUCTS[d.product];
    return [
      T("[AIDODO 2단계 패키지 신청]"),
      T("신청 시각") + " : " + d.at,
      T("상품") + "      : " + (p ? p.label : "-"),
      T("회사명") + "    : " + d.company,
      T("담당자") + "    : " + d.name,
      T("이메일") + "    : " + d.email,
      T("연락처") + "    : " + (d.phone || "—"),
      T("사업자번호") + ": " + (d.biz || "—"),
      T("세금계산서") + ": " + (d.taxEmail || T("담당자 이메일과 동일")),
      T("희망 일정") + " : " + (d.when || T("미정")),
      "",
      T("고민 업무") + " :",
      d.task,
      "",
      T("출처: pro.aidodo.kr/ · 이 화면에서는 결제하지 않았습니다."),
      T("금액·일정·계약은 회신으로 확정합니다.")
    ].join("\n");
  }
  function bizSummary(d) {
    return [
      T("[AIDODO PRO 기업 도입 · 제휴 신청]"),
      T("신청 시각") + " : " + d.at,
      T("회사명") + "    : " + d.company,
      T("담당자") + "    : " + d.name,
      T("이메일") + "    : " + d.email,
      T("연락처") + "    : " + (d.phone || "—"),
      T("사업자번호") + ": " + (d.biz || "—"),
      T("희망 일정") + " : " + (d.when || "—"),
      "",
      T("하고 싶은 것") + " :",
      d.memo || "—",
      "",
      T("출처: pro.aidodo.kr/ · 이 화면에서는 결제하지 않았습니다.")
    ].join("\n");
  }
  function setMail(mode, d, id, summary) {
    if (!mailBtn) return;
    var subject;
    if (mode === "expert") subject = "[AIDODO PRO 전문가 등록 신청] " + d.company + " · " + d.displayName;
    else if (mode === "package") subject = "[AIDODO 패키지 신청] " + d.company + " · " + (PRODUCTS[d.product] ? PRODUCTS[d.product].short : "상품 미선택");
    else subject = "[AIDODO PRO 기업 도입·제휴 신청] " + d.company;
    mailBtn.setAttribute("href", "mailto:" + MAIL_TO + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(lastSummary || summary || ""));
  }

  function showSuccessRfq(d, id, mailOk) {
    lastPaint = { kind: "rfq-ok", d: d, id: id, mailOk: mailOk, summary: null };
    lastSummary = (d.kind === "package" ? packageSummary(d) : bizSummary(d)) + (id ? "\n" + T("접수 번호") + " : " + id : "");
    var lines = [
      TV("접수 번호 {id}", { id: '<span class="ref">' + escapeHtml(id || "—") + "</span>" }),
      mailOk === false
        ? TV("확인 메일 발송이 지연되고 있습니다. 접수는 저장되었으니 아래 내용을 복사해 두시고, 메일이 오지 않으면 {mail} 으로 알려 주세요.", { mail: MAIL_TO })
        : TV("확인 메일은 {email} 주소로 발송됩니다. 몇 분 안에 오지 않으면 스팸함을 확인해 주세요.", { email: "<strong>" + escapeHtml(d.email) + "</strong>" }),
      T("다음 순서: AI 리노가 고민 업무를 읽고 <strong>범위·일정·세금계산서 정보</strong>를 회신합니다. 그 회신에서 금액과 일정이 확정되고, 그 뒤에 세금계산서 발행과 선금 50%가 진행됩니다. 이 화면에서는 결제하지 않았습니다.")
    ];
    showResult("ok", T("신청이 접수되었습니다"), lines.join("<br>"), lastSummary);
    setMail(d.kind, d, id);
  }
  function showFallback(d, why) {
    lastPaint = { kind: "rfq-warn", d: d, why: why, summary: null };
    lastSummary = d.kind === "package" ? packageSummary(d) : bizSummary(d);
    var lines = [
      escapeHtml(why || T("자동 접수에 실패했습니다.")),
      TV("<strong>아직 접수되지 않았습니다.</strong> 아래 ‘메일로도 보내기’를 누르면 신청 내용이 그대로 담긴 메일이 열립니다. 보내 주시면 같은 순서로 처리합니다. 메일 앱이 열리지 않으면 ‘신청 내용 복사’로 내용을 복사해 {mail} 로 보내 주세요.", { mail: MAIL_TO })
    ];
    showResult("warn", T("자동 접수에 실패했습니다 — 메일로 보내 주세요"), lines.join("<br>"), lastSummary);
    setMail(d.kind, d, "");
  }

  function submitRfq(d) {
    var isPkg = d.kind === "package";
    var payload = isPkg ? {
      role: "AX 패키지 신청",
      company: d.company, name: d.name, email: d.email,
      category: PRODUCTS[d.product].label,
      market: "", quantity: "",
      message: packageApiMessage(d),
      vertical: VERTICAL,
      source: "/", lang: curLang(), at: d.at, website: d.honeypot
    } : {
      role: "전문가 등록·기업 도입 신청",
      company: d.company, name: d.name, email: d.email,
      category: "기업 도입 · 제휴·협업",
      market: "", quantity: "",
      message: d.memo || ("PRO 기업 도입 신청"),
      vertical: "PRO 전문가 등록·기업 도입 신청",
      source: "/", lang: curLang(), at: d.at, website: d.honeypot
    };

    busy(true, T("접수 중…"));
    var ctrl = ("AbortController" in window) ? new AbortController() : null;
    var timer = ctrl ? setTimeout(function () { ctrl.abort(); }, 20000) : null;

    fetch(ENDPOINT, {
      method: "POST",
      credentials: "include",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(Object.assign({ site: "pro" }, payload)),
      signal: ctrl ? ctrl.signal : undefined
    }).then(function (res) {
      return res.text().then(function (t) {
        var json = null;
        try { json = JSON.parse(t); } catch (err) {}
        return { ok: res.ok, status: res.status, json: json };
      });
    }).then(function (r) {
      if (timer) clearTimeout(timer);
      busy(false);
      if (r.ok && r.json && r.json.ok) {
        var mailOk = (r.json.mail && typeof r.json.mail.confirmation === "boolean") ? r.json.mail.confirmation : null;
        showSuccessRfq(d, r.json.id, mailOk);
      } else if (r.json && r.json.fields) {
        showFallback(d, "입력값 확인이 필요합니다 (" + Object.keys(r.json.fields).join(", ") + ").");
      } else {
        showFallback(d, "접수 서버가 응답 " + r.status + " 을 돌려줬습니다.");
      }
    }).catch(function () {
      if (timer) clearTimeout(timer);
      busy(false);
      showFallback(d, "네트워크 문제로 전송이 끝나지 않았습니다.");
    });
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    clearInvalid();
    errEl.textContent = "";
    errEl.style.color = "";
    var d = readCommon();

    if (d.kind === "expert") {
      d.who = (form.querySelector('input[name="twinWho"]:checked') || {}).value || "person";
      d.catLabel = (document.getElementById("twinCat") || {}).value || "";
      d.displayName = val("twinName");
      d.know = val("twinKnow");
      d.priceRaw = val("twinPrice");
      d.price = parsePrice(d.priceRaw);
      d.certInfo = val("twinCertInfo");
      d.certFiles = (window.AIDODO_TWIN_CERT && typeof window.AIDODO_TWIN_CERT.files === "function") ? window.AIDODO_TWIN_CERT.files() : [];
      d.agree = !!(document.getElementById("twinAgree") || {}).checked;
      d.when = whenFromForm();
      var bad = commonBad(d, false);
      if (!d.displayName) bad.push(["twinName", T("카드에 표시할 이름을 적어 주세요.")]);
      if (!d.know) bad.push(["twinKnow", T("내 노하우 한 줄을 적어 주세요.")]);
      if (!d.price) bad.push(["twinPrice", T("상담 상품 가격을 적어 주세요. 예: 49,000원 (30분 정액)")]);
      if ((d.who === "biz" || d.who === "license") && !d.certInfo && !d.certFiles.length) {
        bad.push(["twinCertInfo", d.who === "biz"
          ? T("사업자 전문가는 사업자등록번호를 적거나 사업자등록증을 첨부해야 접수됩니다.")
          : T("면허·등록 전문가는 면허·등록번호를 적거나 면허증을 첨부해야 접수됩니다.")]);
      }
      if (!d.agree) bad.push(["twinAgree", T("아래 동의 항목을 확인해 주세요.")]);
      if (bad.length) { fail(bad); return; }
      submitExpert(d);
      return;
    }

    if (d.kind === "package") {
      var picked = form.querySelector('input[name="apProduct"]:checked');
      d.product = picked ? picked.value : "";
      d.task = val("apTask");
      d.when = whenFromForm();
      d.consent = !!(document.getElementById("apConsent") || {}).checked;
      var bad2 = commonBad(d, true);
      if (!d.product) bad2.push(["productChoice", T("신청할 상품을 하나 골라 주세요.")]);
      if (!d.task || d.task.length < 10) bad2.push(["apTask", T("고민 업무를 두어 줄 이상 적어 주세요.")]);
      if (!d.consent) bad2.push(["apConsent", T("정보 사용 동의에 체크해 주세요.")]);
      if (bad2.length) { fail(bad2); return; }
      submitRfq(d);
      return;
    }

    d.memo = val("apMemo");
    d.when = whenFromForm();
    d.consent = !!(document.getElementById("apConsent") || {}).checked;
    var bad3 = commonBad(d, false);
    if (!d.consent) bad3.push(["apConsent", T("정보 사용 동의에 체크해 주세요.")]);
    if (bad3.length) { fail(bad3); return; }
    submitRfq(d);
  });

  function repaint() {
    if (!lastPaint || resultEl.hidden) return;
    if (lastPaint.kind === "rfq-ok") showSuccessRfq(lastPaint.d, lastPaint.id, lastPaint.mailOk);
    else if (lastPaint.kind === "rfq-warn") showFallback(lastPaint.d, lastPaint.why);
    else if (lastPaint.kind === "ok") {
      var d = lastPaint.d;
      var msg = T("접수 완료! 제출하신 자격증·증명서 확인 후 관리자가 승인하면 마켓이 열립니다.")
        + " — " + escapeHtml(d.displayName) + " · " + escapeHtml(d.catLabel) + " · " + T("30분 정액") + " " + escapeHtml(money(d.price.amount, d.price.currency));
      showResult("ok", T("신청이 접수되었습니다"), msg, lastPaint.summary);
    }
  }

  document.addEventListener("aidodo:lang", function () {
    paintKind();
    if (submitBtn && !submitBtn.disabled && submitTx) submitTx.textContent = T("신청서 접수하기");
    repaint();
  });

  function fallbackCopy(text, done) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.left = "-9999px";
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); done(); } catch (e) {}
    document.body.removeChild(ta);
  }
  if (copyBtn) {
    copyBtn.addEventListener("click", function () {
      if (!lastSummary) return;
      var done = function () {
        var original = copyBtn.textContent;
        copyBtn.textContent = T("복사했습니다");
        setTimeout(function () { copyBtn.textContent = original; }, 1600);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(lastSummary).then(done, function () { fallbackCopy(lastSummary, done); });
      } else {
        fallbackCopy(lastSummary, done);
      }
    });
  }
})();
