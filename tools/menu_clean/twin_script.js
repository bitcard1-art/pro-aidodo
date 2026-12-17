
  /* ---------- 통합 신청서 · 내 분신 카드 미리보기 + 증명서류 (전문가 등록) ---------- */
  var apForm = document.getElementById('applyForm');
  var preview = document.getElementById('twinPreview');
  if (!apForm || !preview) return;

  var priceLabel = document.getElementById('twinPriceLabel');
  var priceInput = document.getElementById('twinPrice');
  var twinState = null; /* {cat, know, price, who} — 언어를 바꿔도 같은 카드를 다시 그린다 */

  function escT(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function syncBill() {
    if (priceLabel) priceLabel.textContent = T('상담 상품 가격 (30분 정액)');
    if (priceInput) priceInput.placeholder = T('예: 49,000원 (VAT 포함)');
  }
  syncBill();

  /* ---------- 입점 자격 증명서류 (자격증·면허·사업자등록증) ---------- */
  var CERT_MAX = 3;
  var CERT_BYTES = 1.5 * 1024 * 1024;
  var CERT_DIM = 1400;
  var certFiles = [];
  var certInput = document.getElementById('twinCertFile');
  var certList = document.getElementById('twinCertList');
  var certCount = document.getElementById('twinCertCount');

  function certSay(text, kind) {
    var el = document.getElementById('twinApplyMsg');
    if (!el) return;
    el.textContent = text || '';
    el.style.color = kind === 'err' ? '#B42318' : kind === 'ok' ? '#0F766E' : 'var(--muted-2)';
  }
  function fileSizeText(n) {
    if (!n) return '';
    return n >= 1024 * 1024 ? (n / 1024 / 1024).toFixed(2) + ' MB' : Math.max(1, Math.round(n / 1024)) + ' KB';
  }
  function dataUrlBytes(u) {
    var m = String(u || '').split(',')[1] || '';
    var pad = m.slice(-2) === '==' ? 2 : m.slice(-1) === '=' ? 1 : 0;
    return Math.max(0, Math.round(m.length * 3 / 4) - pad);
  }

  function renderCerts() {
    if (certList) {
      certList.innerHTML = certFiles.map(function (f, i) {
        var thumb = f.type === 'application/pdf'
          ? '<span class="cert-chip-thumb is-pdf">PDF</span>'
          : '<span class="cert-chip-thumb" style="background-image:url(\'' + f.dataUrl + '\')"></span>';
        return '<li><span class="cert-chip">' + thumb +
          '<span class="cert-chip-body"><span class="cert-chip-n">' + escT(f.name) + '</span>' +
          '<span class="cert-chip-s">' + escT(fileSizeText(f.size)) + (f.reduced ? ' · ' + T('자동 축소') : '') + '</span></span>' +
          '<button type="button" class="cert-del" data-cert-del="' + i + '" aria-label="' + escT(T('이 서류 빼기')) + ' ' + escT(f.name) + '">×</button></span></li>';
      }).join('');
    }
    if (certCount) {
      certCount.hidden = certFiles.length === 0;
      certCount.textContent = TV('{n}/{max}장 첨부', { n: certFiles.length, max: CERT_MAX });
      certCount.classList.toggle('is-warn', certFiles.length >= CERT_MAX);
    }
  }

  function readAsDataUrl(file) {
    return new Promise(function (res, rej) {
      var r = new FileReader();
      r.onload = function () { res(String(r.result || '')); };
      r.onerror = function () { rej(new Error('read_failed')); };
      r.readAsDataURL(file);
    });
  }
  function loadImage(dataUrl) {
    return new Promise(function (res, rej) {
      var img = new Image();
      img.onload = function () { res(img); };
      img.onerror = function () { rej(new Error('image_failed')); };
      img.src = dataUrl;
    });
  }
  /* 휴대폰 고해상도 사진(5~12MB)도 전송되게 — 긴 변 1400px·JPEG 로 줄인다. */
  function shrinkImage(file) {
    return readAsDataUrl(file).then(loadImage).then(function (img) {
      var w = img.naturalWidth || img.width;
      var h = img.naturalHeight || img.height;
      var dims = [CERT_DIM, 1100, 900, 700];
      var best = null;
      for (var d = 0; d < dims.length; d++) {
        var scale = Math.min(1, dims[d] / Math.max(w, h));
        var cw = Math.max(1, Math.round(w * scale));
        var ch = Math.max(1, Math.round(h * scale));
        var canvas = document.createElement('canvas');
        canvas.width = cw;
        canvas.height = ch;
        var ctx = canvas.getContext('2d');
        if (!ctx) return null;
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(0, 0, cw, ch);
        ctx.drawImage(img, 0, 0, cw, ch);
        var q = 0.84;
        var out = canvas.toDataURL('image/jpeg', q);
        while (dataUrlBytes(out) > CERT_BYTES && q > 0.5) {
          q -= 0.1;
          out = canvas.toDataURL('image/jpeg', q);
        }
        best = out;
        if (dataUrlBytes(out) <= CERT_BYTES) break;
      }
      return best;
    });
  }

  function prepareCert(file) {
    var name = String(file.name || 'document');
    var type = String(file.type || '').toLowerCase();
    var isPdf = type === 'application/pdf' || /\.pdf$/i.test(name);
    if (!isPdf && !/^image\//.test(type) && !/\.(jpe?g|png|webp|heic|heif|gif|bmp)$/i.test(name)) {
      return Promise.resolve({ ok: false, name: name, why: T('이미지나 PDF만 올릴 수 있습니다') });
    }
    if (isPdf) {
      if (file.size > CERT_BYTES) return Promise.resolve({ ok: false, name: name, why: T('PDF는 1.5MB 이하만 올릴 수 있습니다') });
      return readAsDataUrl(file).then(function (dataUrl) {
        return { ok: true, file: { name: name, type: 'application/pdf', size: file.size, dataUrl: dataUrl } };
      }).catch(function () { return { ok: false, name: name, why: T('파일을 읽지 못했습니다') }; });
    }
    return shrinkImage(file).then(function (dataUrl) {
      if (!dataUrl) return { ok: false, name: name, why: T('사진을 줄이지 못했습니다') };
      var bytes = dataUrlBytes(dataUrl);
      if (bytes > CERT_BYTES) return { ok: false, name: name, why: T('사진을 1.5MB 이하로 줄이지 못했습니다') };
      var base = name.replace(/\.[^.]+$/, '') || 'document';
      return { ok: true, file: { name: base + '.jpg', type: 'image/jpeg', size: bytes, dataUrl: dataUrl, reduced: true } };
    }).catch(function () { return { ok: false, name: name, why: T('사진을 읽지 못했습니다') }; });
  }

  function addCertFiles(fileList) {
    var picked = [].slice.call(fileList || []).filter(Boolean);
    if (!picked.length) return;
    var room = CERT_MAX - certFiles.length;
    if (room <= 0) {
      certSay(TV('증명서류는 최대 {n}장까지 올릴 수 있습니다. 빼고 다시 올려 주세요.', { n: CERT_MAX }), 'err');
      return;
    }
    var dropped = picked.length > room ? picked.length - room : 0;
    if (dropped) picked = picked.slice(0, room);
    certSay(T('서류를 준비하는 중…'));
    Promise.all(picked.map(prepareCert)).then(function (results) {
      var fails = [];
      results.forEach(function (r) {
        if (r.ok) certFiles.push(r.file);
        else fails.push(r.name + ' — ' + r.why);
      });
      renderCerts();
      if (fails.length) {
        certSay(fails.join(' / ') + (dropped ? ' / ' + TV('{n}장은 최대 장수를 넘어 제외했습니다.', { n: dropped }) : ''), 'err');
      } else if (dropped) {
        certSay(TV('{n}장은 최대 장수를 넘어 제외했습니다.', { n: dropped }), 'err');
      } else {
        certSay(TV('증명서류 {n}장을 첨부했습니다. 신청할 때 함께 전송됩니다.', { n: picked.length }), 'ok');
      }
    });
  }

  if (certInput) {
    certInput.addEventListener('change', function () {
      addCertFiles(certInput.files);
      try { certInput.value = ''; } catch (e) {}
    });
  }
  if (certList) {
    certList.addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('[data-cert-del]') : null;
      if (!b) return;
      var i = Number(b.getAttribute('data-cert-del'));
      if (!isFinite(i) || i < 0 || i >= certFiles.length) return;
      var gone = certFiles.splice(i, 1)[0];
      renderCerts();
      certSay(TV('{name} 을(를) 뺐습니다.', { name: gone ? gone.name : '' }));
    });
  }
  renderCerts();
  window.AIDODO_TWIN_CERT = {
    max: CERT_MAX,
    bytes: CERT_BYTES,
    files: function () { return certFiles.slice(); },
    count: function () { return certFiles.length; },
    clear: function () { certFiles = []; renderCerts(); },
    add: addCertFiles,
    render: renderCerts,
  };

  function emptyHTML() {
    return '<p class="mp-k">' + T('Preview · 내 분신 카드') + '</p><p class="mk-empty"><b>' + T('아직 카드가 없습니다.') + '</b><br>' + T('분야·노하우·상담 가격을 채우고 <b>카드 미리보기</b>를 누르면, 이 자리에 24시간 조율하는 분신 카드가 그려집니다. 입력한 내용은 서버로 보내지 않습니다.') + '</p>';
  }

  /* 활동 유형 — 개인 전문가 / 사업자 인증 / 면허 인증 */
  function whoMeta(who) {
    if (who === 'biz') return { cls: 'is-biz', tag: T('사업자 인증'), small: T('사업자등록증 · 진위확인'), mail: T('사업자 전문가') };
    if (who === 'license') return { cls: 'is-license', tag: T('면허 인증'), small: T('법정 면허·등록증 확인'), mail: T('면허·등록 전문가') };
    return { cls: 'is-personal', tag: T('개인 전문가'), small: T('본인인증 · 작업물·경력 확인'), mail: T('개인 프리랜서(무사업자)') };
  }

  function renderTwin(state) {
    var cat = state.cat, know = state.know, price = state.price, who = state.who || 'person';
    var wm = whoMeta(who);
    var priceText = price || T('요금 미정');
    var nameText = cat + ' (' + T('AI 분신 카드') + ')';
    var initial = cat.charAt(0);

    preview.innerHTML =
      '<p class="mp-k">' + T('Preview · 내 분신 카드') + '</p>' +
      '<div class="mp-top"><span class="mp-ava">' + escT(initial) + '</span>' +
      '<div><div class="mp-name">' + escT(nameText) + '</div><div class="mp-cat">' + escT(cat) + '</div></div>' +
      '<span class="mp-state">' + T('24시간 조율') + '</span></div>' +
      '<p class="mp-know">' + escT(know) + '</p>' +
      '<p class="mp-price">' + escT(priceText) + '<small>' + escT(T('30분 정액 · 상담 1건')) + '</small></p>' +
      '<div class="mp-bill"><span class="mc-bill-tag is-time">' + T('30분 정액') + '</span><span>' + T('상담 1건 · 30분 정액') + '</span></div>' +
      '<div class="mp-badges"><span class="' + wm.cls + '">' + wm.tag + '</span><span>' + wm.small + '</span><span>' + T('사람·AI 비서 사전 조율') + '</span><span>' + T('TRACE 검증(예정)') + '</span></div>' +
      '<div class="mp-foot"><a class="btn btn-light btn-sm" href="https://panc.krsys.net/" target="_blank" rel="noopener">' + T('PANC 명함 만들기') + '</a>' +
      '<a class="btn btn-ghost-light btn-sm" id="twinInquiry" href="#apply-form">' + T('자격 정보·서류 넣고 입점 신청') + '</a></div>' +
      '<p class="mp-note">' + T('화면 예시입니다. 입력은 저장·전송되지 않고 이 브라우저 안에서만 그려집니다.') + '</p>';

    var inq = document.getElementById('twinInquiry');
    if (inq) inq.setAttribute('aria-label', T('자격 정보·서류 넣고 입점 신청') + ' · ' + cat);
  }

  if (preview) {
    preview.addEventListener('click', function (e) {
      var a = e.target && e.target.closest ? e.target.closest('#twinInquiry') : null;
      if (!a) return;
      e.preventDefault();
      var btn = document.getElementById('apSubmit');
      if (!btn) return;
      btn.scrollIntoView({ behavior: 'smooth', block: 'center' });
      btn.classList.add('is-hl');
      setTimeout(function () { btn.classList.remove('is-hl'); }, 2400);
      var msg = document.getElementById('twinApplyMsg');
      if (msg && !msg.textContent) {
        msg.textContent = T('이름·노하우·요금을 채우고 동의한 뒤 이 버튼을 누르면 접수됩니다. 사업자·면허는 위 칸에 자격 정보나 증명서류를 넣어 주세요.');
        msg.style.color = 'var(--muted-2)';
      }
    });
  }

  var previewBtn = document.getElementById('twinPreviewBtn');
  if (previewBtn) {
    previewBtn.addEventListener('click', function () {
      var catEl = document.getElementById('twinCat');
      var knowEl = document.getElementById('twinKnow');
      var priceEl = document.getElementById('twinPrice');
      var know = knowEl ? knowEl.value.trim() : '';
      var price = priceEl ? priceEl.value.trim() : '';
      var whoPicked = apForm.querySelector('input[name="twinWho"]:checked');
      var who = whoPicked ? whoPicked.value : 'person';
      if (!know) {
        preview.innerHTML = '<p class="mp-k">' + T('Preview · 내 분신 카드') + '</p><p class="mk-empty"><b>' + T('노하우 한 줄만 있으면 됩니다.') + '</b><br>' + T('무엇을, 어디까지 해 주는지 한 문장으로 적어 보세요.') + '</p>';
        if (knowEl) knowEl.focus();
        return;
      }
      twinState = { cat: catEl ? catEl.value : '', know: know, price: price, who: who };
      renderTwin(twinState);
    });
  }

  document.addEventListener('aidodo:lang', function () {
    syncBill();
    if (twinState) {
      if (preview && !preview.hidden) renderTwin(twinState);
    } else if (preview && preview.querySelector('.mk-empty')) {
      preview.innerHTML = emptyHTML();
    }
  });
  if (preview && !preview.querySelector('.mp-name')) preview.innerHTML = emptyHTML();
})();
