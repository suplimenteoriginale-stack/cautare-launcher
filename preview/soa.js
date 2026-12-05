(function(){
  if(window.soArt) return; window.soArt = 1;
  if(location.pathname.indexOf('/en/') === 0) return;

  function run(){
  var post = document.querySelector('.-g-blog-post');
  var src = post && post.querySelector('.-g-post-content-detail');
  if(!src || document.querySelector('.soa-article')) return;

  var BS = String.fromCharCode(92), A = String.fromCharCode(38);
  var HOUR = Math.floor(Date.now() / 36e5);
  var CDN = 'https://suplimenteoriginale-stack.github.io/cautare-launcher/so/';
  var LUNI = ['ianuarie','februarie','martie','aprilie','mai','iunie','iulie','august','septembrie','octombrie','noiembrie','decembrie'];
  var LABEL = {
    'articole-despre-suplimente-pentru-articulatii': 'Articulații',
    'detoxifiere-si-tranzit-intestinal': 'Detoxifiere',
    'vitamine-si-minerale': 'Vitamine și minerale',
    'nutrienti-esentiali': 'Nutrienți esențiali',
    'sfaturi': 'Sfaturi',
    'dieta-si-slabire': 'Dietă și slăbire',
    'echilibru-hormonal': 'Echilibru hormonal',
    'program-de-antrenament': 'Antrenament',
    'flora-intestinala': 'Floră intestinală',
    'somn-stres-anxietate': 'Somn, stres, anxietate',
    'suplimente': 'Suplimente'
  };
  var ESC = {'<':A+'lt;','>':A+'gt;','"':A+'quot;',"'":A+'#39;'}; ESC[A] = A+'amp;';
  function esc(s){ return String(s == null ? '' : s).replace(/[&<>"']/g, function(c){ return ESC[c]; }); }
  function el(tag, cls, html){ var e = document.createElement(tag); if(cls) e.className = cls; if(html != null) e.innerHTML = html; return e; }
  function slug(s){
    s = String(s || '').toLowerCase();
    try{ s = s.normalize('NFD'); }catch(e){}
    var o = '';
    for(var i = 0; i < s.length; i++){ var c = s.charCodeAt(i); if(c >= 0x300 && c <= 0x36f) continue; o += s.charAt(i); }
    return o.replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
  }
  function lastSeg(u){
    u = String(u || '').split('?')[0].split('#')[0].replace(/[/]+$/, '');
    u = u.slice(u.lastIndexOf('/') + 1);
    try{ u = decodeURIComponent(u); }catch(e){}
    return u.toLowerCase();
  }
  function fmtDate(d){
    var m = /^([0-9]{4})-([0-9]{2})-([0-9]{2})/.exec(d || '');
    return m ? (parseInt(m[3], 10) + ' ' + LUNI[parseInt(m[2], 10) - 1] + ' ' + m[1]) : '';
  }
  function money(v){ return (Math.round(v * 100) / 100).toFixed(2).replace('.', ',') + ' RON'; }
  function getJSON(name, cb){
    var cb0 = cb; cb = function(x){ try{ cb0(x); }catch(e){ try{ console.warn('soa', e); }catch(e2){} } };
    var key = 'soa_' + name + '_' + HOUR, raw = null;
    try{ raw = sessionStorage.getItem(key); }catch(e){}
    if(raw){ try{ cb(JSON.parse(raw)); return; }catch(e){} }
    fetch(CDN + name + '?v=' + HOUR).then(function(r){ if(!r.ok) throw 0; return r.text(); }).then(function(t){
      try{ sessionStorage.setItem(key, t); }catch(e){}
      cb(JSON.parse(t));
    }).catch(function(){ cb(null); });
  }
  var ICO = {
    clock: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
    cal: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/></svg>',
    check: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 2l7 4v6c0 5-3 8-7 10-4-2-7-5-7-10V6z"/><path d="M9 12l2 2 4-4"/></svg>',
    down: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>',
    book: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5v14z"/></svg>',
    truck: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M3 6h11v10H3zM14 9h4l3 3v4h-7"/><circle cx="7" cy="18" r="2"/><circle cx="17" cy="18" r="2"/></svg>',
    card: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/></svg>',
    fb: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 8h3V4h-3c-2.8 0-4 1.7-4 4.3V10H7v4h3v8h4v-8h3l1-4h-4V8.6c0-.4.3-.6.7-.6z"/></svg>',
    wa: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 11.9 11.9 0 0 0 4.6 4c1.7.7 2.4.8 3.2.7a2.8 2.8 0 0 0 1.8-1.3 2.3 2.3 0 0 0 .2-1.3c-.1-.1-.2-.2-.5-.3z"/></svg>',
    link: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-1 1"/><path d="M14 11a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l1-1"/></svg>'
  };

  var EMOJI = null;
  try{ EMOJI = new RegExp('^' + BS + 's*((?:' + BS + 'p{Extended_Pictographic}|' + BS + 'p{Regional_Indicator})(?:' + BS + 'uFE0F|' + BS + 'u200D(?:' + BS + 'p{Extended_Pictographic}))*)' + BS + 's*', 'u'); }catch(e){}
  function splitEmoji(node){
    if(!EMOJI) return null;
    var w = document.createTreeWalker(node, NodeFilter.SHOW_TEXT, null), t = w.nextNode();
    while(t && !t.nodeValue.trim()) t = w.nextNode();
    if(!t) return null;
    var m = t.nodeValue.match(EMOJI);
    if(!m) return null;
    t.nodeValue = t.nodeValue.slice(m[0].length);
    return m[1];
  }

  var comp = src.closest('.blogComponent') || src.parentNode;
  var col = src.parentNode;
  var h1 = col.querySelector('h1');
  var info = col.querySelector('.-g-post-info');
  var imgHold = col.querySelector('.-g-post-info-image-holder');
  var cover = imgHold && imgHold.querySelector('img');
  var title = h1 ? h1.textContent.trim() : document.title;
  var catLinks = info ? info.querySelectorAll('.-g-post-info-categories-a') : [];
  var catA = catLinks.length ? catLinks[catLinks.length - 1] : null;
  var url = location.href.split('#')[0].split('?')[0];

  // ---- curatare continut ----
  var body = src;
  body.classList.add('soa-body');
  Array.prototype.slice.call(body.querySelectorAll('p, h2, h3, h4')).forEach(function(e){
    if(!e.textContent.trim() && !e.querySelector('img, iframe, video, table')) e.remove();
  });
  var caption = '', updated = '';
  Array.prototype.slice.call(body.children).slice(0, 6).forEach(function(e){
    var t = e.textContent.trim();
    if(/^sursa foto/i.test(t) && t.length < 120 && !e.querySelector('img')){ caption = t; e.remove(); }
    else if(/^actualizat la/i.test(t) && t.length < 60){ updated = t.replace(/^actualizat la:?/i, '').trim(); e.remove(); }
  });
  // cuprinsul vechi scris in articol (il inlocuim cu cel automat)
  Array.prototype.slice.call(body.querySelectorAll('p, h2, h3, h4, div')).forEach(function(e){
    if(!e.parentNode) return;
    var t = e.textContent.trim();
    if(/^cuprins/i.test(t) && t.length < 40){
      var n = e.nextElementSibling;
      if(n && /^(UL|OL|NAV|DIV)$/.test(n.tagName) && n.querySelector('a[href^="#"]') && n.querySelectorAll('a').length === n.querySelectorAll('a[href^="#"]').length){ n.remove(); e.remove(); }
    }
  });

  var h2s = Array.prototype.slice.call(body.querySelectorAll('h2'));
  var firstH2 = h2s[0] || null;
  var lead = null, kp = null;
  for(var i = 0; i < body.children.length; i++){
    var c = body.children[i];
    if(c === firstH2) break;
    if(!lead && c.tagName === 'P' && c.textContent.trim().length > 60){ lead = c; }
    else if(!kp && (c.tagName === 'OL' || c.tagName === 'UL') && c.children.length >= 2){ kp = c; }
  }
  if(kp){
    kp.classList.add('soa-keypoints');
    Array.prototype.forEach.call(kp.children, function(li){
      var e = splitEmoji(li), tx = el('div', 'soa-kp-text');
      while(li.firstChild) tx.appendChild(li.firstChild);
      if(e){ var ic = el('span', 'soa-kp-icon'); ic.setAttribute('aria-hidden', 'true'); ic.textContent = e; li.appendChild(ic); }
      li.appendChild(tx);
    });
  }
  Array.prototype.forEach.call(body.querySelectorAll('h2, h3'), function(h){
    var e = splitEmoji(h);
    if(e){ var s = el('span', 'soa-h-icon'); s.setAttribute('aria-hidden', 'true'); s.textContent = e; h.insertBefore(s, h.firstChild); h.classList.add('soa-hasicon'); }
  });
  Array.prototype.forEach.call(body.querySelectorAll('table'), function(t){
    if(t.parentNode.classList.contains('soa-table')) return;
    var w = el('div', 'soa-table'); t.parentNode.insertBefore(w, t); w.appendChild(t);
    if(t.querySelectorAll('tr:first-child th, tr:first-child td').length > 2){
      var hint = el('p', 'soa-table-hint'); hint.textContent = '← Glisează pentru a vedea tot tabelul →';
      w.parentNode.insertBefore(hint, w.nextSibling);
    }
  });
  var disc = null;
  Array.prototype.forEach.call(body.querySelectorAll('p'), function(p){
    var t = p.textContent.trim();
    if(/^(informațiile|informatiile|acest articol are scop|notă:|nota:|disclaimer)/i.test(t) && t.length < 400){ p.classList.add('soa-disclaimer'); disc = p; }
  });
  if(disc){
    var pv = disc.previousElementSibling;
    if(pv && pv.tagName === 'P' && pv.querySelector('a') && pv.textContent.length > 120) pv.classList.add('soa-conclusion');
  }

  // surse
  function linkify(root){
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null), list = [], n;
    while((n = w.nextNode())){ if(n.nodeValue.indexOf('http') > -1 && !(n.parentNode.closest && n.parentNode.closest('a'))) list.push(n); }
    list.forEach(function(t){
      var v = t.nodeValue, frag = document.createDocumentFragment(), pos = 0, k;
      while((k = v.indexOf('http', pos)) > -1){
        var e = k;
        while(e < v.length && v.charAt(e) !== ' ' && v.charCodeAt(e) > 32) e++;
        var u = v.slice(k, e);
        while(u && '.,;)'.indexOf(u.charAt(u.length - 1)) > -1){ u = u.slice(0, -1); }
        if(!/^https?:[/][/]/.test(u)){ pos = k + 4; continue; }
        frag.appendChild(document.createTextNode(v.slice(pos, k)));
        var a = el('a'); a.href = u; a.target = '_blank'; a.rel = 'noopener nofollow';
        a.textContent = u.indexOf('pubmed') > -1 ? 'PubMed ↗' : 'Vezi sursa ↗';
        frag.appendChild(a); pos = k + u.length;
      }
      if(!pos) return;
      frag.appendChild(document.createTextNode(v.slice(pos)));
      t.parentNode.replaceChild(frag, t);
    });
  }
  var srcHead = null;
  Array.prototype.some.call(body.querySelectorAll('p, h2, h3, h4'), function(e){
    var t = e.textContent.trim();
    if(/^(surse|bibliografie|referințe|referinte)/i.test(t) && t.length < 60){ srcHead = e; return true; }
    return false;
  });
  var nodes = [];
  if(srcHead){
    for(var n2 = srcHead.nextElementSibling; n2 && !/^H[1-3]$/.test(n2.tagName);){ var nx = n2.nextElementSibling; nodes.push(n2); n2 = nx; }
  } else {
    var land = post.querySelector('._descriptionTab');
    var landTxt = '';
    if(land) Array.prototype.forEach.call(land.children, function(ch){ if(ch.tagName !== 'STYLE' && ch.tagName !== 'SCRIPT') landTxt += ch.textContent; });
    if(land && /^surse/i.test(landTxt.trim())){
      Array.prototype.forEach.call(land.children, function(ch){ if(ch.tagName !== 'STYLE') nodes.push(ch); });
      if(nodes.length && /^surse/i.test(nodes[0].textContent.trim()) && nodes[0].textContent.trim().length < 30) nodes.shift().remove();
      land.classList.add('soa-moved');
    }
  }
  var hasSources = false;
  if(nodes.length){
    var det = el('details', 'soa-sources'), inner = el('div', 'soa-sources__body');
    nodes.forEach(function(x){ inner.appendChild(x); });
    var cnt = inner.querySelectorAll('li').length || inner.querySelectorAll('p').length;
    det.innerHTML = '<summary>' + ICO.book + 'Surse și referințe științifice' + (cnt ? ' <span class="soa-sources__count">' + cnt + '</span>' : '') + ICO.down + '</summary>';
    det.appendChild(inner);
    if(srcHead){ srcHead.parentNode.replaceChild(det, srcHead); } else { body.appendChild(det); }
    linkify(inner);
    hasSources = true;
  }
  Array.prototype.forEach.call(body.querySelectorAll('a[href^="http"]'), function(a){
    if(a.hostname && a.hostname !== location.hostname){ a.target = '_blank'; a.rel = 'noopener'; }
  });

  // id-uri pentru cuprins
  var toc = [];
  h2s = Array.prototype.slice.call(body.querySelectorAll('h2')).filter(function(h){ return !h.closest('.soa-sources') && h.textContent.trim(); });
  h2s.forEach(function(h, k){
    var ic = h.querySelector('.soa-h-icon'), t = h.textContent;
    if(ic) t = t.replace(ic.textContent, '');
    t = t.trim();
    if(!h.id) h.id = 's' + (k + 1) + '-' + slug(t).slice(0, 60);
    toc.push({id: h.id, t: t});
  });
  function tocList(){
    return '<ol class="soa-toc__list">' + toc.map(function(x, k){
      return '<li><a href="#' + esc(x.id) + '"><span class="soa-toc__num">' + (k + 1) + '</span><span class="soa-toc__label">' + esc(x.t) + '</span></a></li>';
    }).join('') + '</ol>';
  }

  var words = String(body.textContent || '').replace(/[^a-zA-Z0-9ăâîșțşţĂÂÎȘȚ]+/g, ' ').trim().split(' ').length;
  var mins = Math.max(1, Math.round(words / 200));

  // ---- structura ----
  var art = el('article', 'soa-article');
  art.setAttribute('data-soa-article', '');
  var prog = el('div', 'soa-progress', '<span class="soa-progress__bar"></span>');
  prog.setAttribute('aria-hidden', 'true');
  var catName = catA ? catA.textContent.trim() : '';
  var catLabel = LABEL[slug(catName)] || catName;
  var hero = el('header', 'soa-hero',
    '<div class="soa-wrap"><div class="soa-hero__inner">' +
      '<p class="soa-eyebrow"><a href="/blog">Blog</a>' + (catA ? '<span class="soa-eyebrow__dot" aria-hidden="true">·</span><a href="' + esc(catA.href) + '" data-soa-cat>' + esc(catLabel) + '</a>' : '') + '</p>' +
      '<div data-soa-h></div>' +
      '<div class="soa-meta"><div class="soa-meta__author"><span class="soa-avatar" aria-hidden="true">SO</span><span class="soa-meta__text"><span class="soa-meta__name">Echipa Suplimente Originale</span><span class="soa-meta__role">Redacția SuplimenteOriginale.ro</span></span></div>' +
        '<ul class="soa-meta__facts"><li data-soa-date>' + ICO.cal + '<span></span></li><li>' + ICO.clock + '<span data-soa-min>' + mins + ' min de citit</span></li>' +
        (hasSources ? '<li class="soa-meta__verified">' + ICO.check + 'Bazat pe surse științifice</li>' : '') + '</ul></div>' +
    '</div><figure class="soa-cover" data-soa-cover></figure></div>');
  var hslot = hero.querySelector('[data-soa-h]');
  if(h1){ h1.className = 'soa-title'; hslot.parentNode.replaceChild(h1, hslot); } else { var nh = el('h1', 'soa-title'); nh.textContent = title; hslot.parentNode.replaceChild(nh, hslot); }
  if(lead){ lead.classList.add('soa-lead'); var hh = hero.querySelector('.soa-title'); hh.parentNode.insertBefore(lead, hh.nextSibling); }
  var fig = hero.querySelector('[data-soa-cover]');
  if(cover){
    cover.removeAttribute('style'); cover.loading = 'eager';
    fig.appendChild(cover);
    if(caption){ var fc = el('figcaption', 'soa-cover__caption'); fc.textContent = caption; fig.appendChild(fc); }
  } else { fig.remove(); }
  var dateTxt = info && info.querySelector('.-g-post-info-date') ? info.querySelector('.-g-post-info-date').textContent.trim().replace(/^0/, '') : '';
  function setDate(t){ var d = hero.querySelector('[data-soa-date] span'); if(t){ d.textContent = t; } else { d.parentNode.remove(); } }
  setDate(updated ? 'Actualizat ' + updated : dateTxt.toLowerCase());

  var wrap = el('div', 'soa-wrap');
  var layout = el('div', 'soa-layout');
  var main = el('div', 'soa-main');
  var side = el('aside', 'soa-side');
  if(toc.length >= 2){
    var tm = el('details', 'soa-toc soa-toc--mobile', '<summary><span>Cuprins</span><span class="soa-toc__count">' + toc.length + ' secțiuni</span>' + ICO.down + '</summary>' + tocList());
    main.appendChild(tm);
  }
  main.appendChild(body);
  main.appendChild(el('section', 'soa-author',
    '<span class="soa-avatar soa-avatar--lg" aria-hidden="true">SO</span><div><p class="soa-author__label">Scris de</p><p class="soa-author__name">Echipa Suplimente Originale</p>' +
    '<div class="soa-author__bio"><p>Documentăm fiecare articol din studii publicate și surse oficiale (EFSA, NIH, Regulamentul UE 432/2012), ca să alegi suplimentele informat. Conținutul are scop informativ și nu înlocuiește sfatul medicului.</p></div></div>'));
  var enc = encodeURIComponent(url);
  main.appendChild(el('div', 'soa-share',
    '<span class="soa-share__label">Ți-a fost util? Trimite-l mai departe</span><div class="soa-share__btns">' +
    '<a class="soa-share__btn" href="https://www.facebook.com/sharer/sharer.php?u=' + enc + '" target="_blank" rel="noopener" aria-label="Distribuie pe Facebook">' + ICO.fb + '<span>Facebook</span></a>' +
    '<a class="soa-share__btn" href="https://wa.me/?text=' + encodeURIComponent(title + ' ' + url) + '" target="_blank" rel="noopener" aria-label="Trimite pe WhatsApp">' + ICO.wa + '<span>WhatsApp</span></a>' +
    '<button type="button" class="soa-share__btn" data-soa-copy aria-label="Copiază linkul">' + ICO.link + '<span data-soa-copy-label>Copiază linkul</span></button></div>'));
  var sticky = el('div', 'soa-side__sticky');
  if(toc.length >= 2) sticky.appendChild(el('nav', 'soa-toc soa-toc--side', '<p class="soa-side__title">Cuprins</p>' + tocList()));
  var sideCard = el('div', 'soa-side-card', '<p class="soa-side__title">Recomandarea noastră</p><div class="soa-skel" aria-label="Se încarcă"></div>');
  sticky.appendChild(sideCard);
  sticky.appendChild(el('ul', 'soa-trust',
    '<li>' + ICO.truck + 'Transport gratuit pentru comenzile peste 300 RON</li>' +
    '<li>' + ICO.truck + 'Livrare prin Fan Courier sau Sameday</li>' +
    '<li>' + ICO.card + 'Plătești în 3 rate fără dobândă</li>'));
  side.appendChild(sticky);
  layout.appendChild(main); layout.appendChild(side);
  wrap.appendChild(layout);
  art.appendChild(hero); art.appendChild(wrap);

  var prods = el('section', 'soa-products', '<div class="soa-wrap"><div class="soa-section-head"><div><p class="soa-section-head__kicker">Din magazinul Suplimente Originale</p><h2 class="soa-section-head__title">Produse recomandate</h2></div></div><ul class="soa-pgrid"><li class="soa-skel"></li><li class="soa-skel"></li><li class="soa-skel"></li><li class="soa-skel"></li></ul></div>');
  prods.id = 'soa-products';
  var rel = el('section', 'soa-related');
  rel.hidden = true;
  var mbar = el('div', 'soa-mbar', '<div class="soa-mbar__text"><span class="soa-mbar__kicker">Recomandate pentru tine</span><span class="soa-mbar__title"></span></div><a href="#soa-products" class="soa-btn soa-btn--sm" tabindex="-1">Vezi produsele</a>');
  mbar.setAttribute('aria-hidden', 'true');
  mbar.hidden = true;

  post.insertBefore(prog, post.firstChild);
  post.insertBefore(art, comp);
  post.insertBefore(prods, comp);
  var fbc = post.querySelector('.fb-comments');
  var relAnchor = post.querySelector('.wordpress-articles-h') || null;
  post.insertBefore(rel, relAnchor && relAnchor.parentNode === post ? relAnchor : null);
  document.body.appendChild(mbar);
  document.documentElement.classList.add('soa-ready');

  // ---- produse ----
  function stars(r, rc){
    if(!rc) return '<div class="soa-rt"></div>';
    return '<div class="soa-rt"><span class="soa-stars" aria-label="' + r + ' din 5">★★★★★<span style="width:' + Math.round(r / 5 * 100) + '%">★★★★★</span></span>(' + rc + ')</div>';
  }
  function priceH(x){ return '<span class="soa-price">' + money(x.p) + (x.op && x.op > x.p ? ' <s>' + money(x.op) + '</s>' : '') + '</span>'; }
  function imgH(x, w){ return x.img ? '<img alt="' + esc(x.t) + '" loading="lazy" decoding="async" width="' + w + '" height="' + w + '" ' + 'sr' + 'c="' + esc(x.img) + '">' : ''; }
  function pcard(x){
    var off = x.op && x.op > x.p ? Math.round((1 - x.p / x.op) * 100) : 0;
    return '<li class="soa-pc"><a class="soa-pc__img" href="' + esc(x.u) + '">' + imgH(x, 300) + '</a>' + (off >= 5 ? '<span class="soa-pc__badge">-' + off + '%</span>' : '') +
      '<span class="soa-pc__brand">' + esc(x.b) + '</span><a class="soa-pc__title" href="' + esc(x.u) + '">' + esc(x.t) + '</a>' + stars(x.r, x.rc) + priceH(x) +
      '<a class="soa-btn soa-btn--sm" href="' + esc(x.u) + '">Vezi produsul</a></li>';
  }
  function mini(x){
    return '<li class="soa-mini"><a href="' + esc(x.u) + '" class="soa-mini__img">' + imgH(x, 120) + '</a><div class="soa-mini__info"><span class="soa-mini__vendor">' + esc(x.b) + '</span>' +
      '<a href="' + esc(x.u) + '" class="soa-mini__title">' + esc(x.t) + '</a>' + priceH(x) + '</div><a href="' + esc(x.u) + '" class="soa-btn soa-btn--sm">Vezi produsul</a></li>';
  }
  var me = lastSeg(url), meK = slug(me);
  function isMe(u){ var x = lastSeg(u); return x === me || slug(x) === meK; }
  getJSON('blog-pr.json', function(d){
    var info2 = d && d.posts && d.posts[me];
    if(!info2 && d && d.posts){ for(var pk in d.posts){ if(isMe(pk)){ info2 = d.posts[pk]; break; } } }
    var list = info2 ? (info2.pr || []).map(function(id){ return d.prods[id]; }).filter(Boolean) : [];
    if(!list.length){ prods.remove(); sideCard.remove(); mbar.remove(); return; }
    var kw = info2.kw || 'pentru tine', cat = info2.cat || '/suplimente-a-la-z';
    var head = prods.querySelector('.soa-section-head');
    head.querySelector('.soa-section-head__title').textContent = 'Produse recomandate: ' + kw;
    head.insertAdjacentHTML('beforeend', '<a class="soa-link-arrow" href="' + esc(cat) + '">Vezi toate produsele →</a>');
    prods.querySelector('.soa-pgrid').innerHTML = list.map(pcard).join('');
    var f = list[0];
    sideCard.innerHTML = '<p class="soa-side__title">Recomandarea noastră</p><a href="' + esc(f.u) + '" class="soa-side-card__img">' + imgH(f, 400) + '</a>' +
      '<span class="soa-mini__vendor">' + esc(f.b) + '</span><a href="' + esc(f.u) + '" class="soa-side-card__title">' + esc(f.t) + '</a>' + priceH(f) +
      '<a href="' + esc(f.u) + '" class="soa-btn soa-btn--block">Vezi produsul</a><a href="' + esc(cat) + '" class="soa-side-card__more">Toate produsele: ' + esc(kw) + '</a>';
    var cta = el('aside', 'soa-inline-cta', '<div class="soa-inline-cta__head"><p class="soa-inline-cta__kicker">Produse potrivite pentru acest subiect</p><a class="soa-inline-cta__all" href="#soa-products">Vezi toate (' + list.length + ') →</a></div><ul class="soa-mini-products">' + list.slice(0, 2).map(mini).join('') + '</ul>');
    cta.setAttribute('data-soa-cta', '');
    var hs = toc.length ? h2s : [], target = hs.length >= 4 ? hs[2] : (hs.length >= 2 ? hs[1] : null);
    if(target){ target.parentNode.insertBefore(cta, target); cta.classList.add('is-placed'); }
    mbar.querySelector('.soa-mbar__title').textContent = kw;
    mbar.hidden = false;
    document.documentElement.classList.add('soa-pr');
    update();
  });

  // ---- articole: data, minute, anterior/urmator, inrudite ----
  getJSON('blog.json', function(d){
    var posts = d && d.posts ? d.posts : [];
    var idx = -1;
    for(var k = 0; k < posts.length; k++){ if(isMe(posts[k].u)){ idx = k; break; } }
    if(idx < 0){ var tk = slug(title); for(k = 0; k < posts.length; k++){ if(slug(posts[k].t) === tk){ idx = k; break; } } }
    if(idx < 0) return;
    var p = posts[idx];
    if(p.m) hero.querySelector('[data-soa-min]').textContent = p.m + ' min de citit';
    if(!updated && p.d){ var ds = hero.querySelector('[data-soa-date] span'); if(ds) ds.textContent = fmtDate(p.d); }
    if(p.cs && LABEL[p.cs]){ var ca = hero.querySelector('[data-soa-cat]'); if(ca) ca.textContent = LABEL[p.cs]; }
    var older = posts[idx + 1], newer = posts[idx - 1];
    if(older || newer){
      main.appendChild(el('nav', 'soa-pager',
        (older ? '<a class="soa-pager__item" href="' + esc(older.u) + '"><span class="soa-pager__dir">← Articolul anterior</span><span class="soa-pager__title">' + esc(older.t) + '</span></a>' : '<span></span>') +
        (newer ? '<a class="soa-pager__item soa-pager__item--next" href="' + esc(newer.u) + '"><span class="soa-pager__dir">Articolul următor →</span><span class="soa-pager__title">' + esc(newer.t) + '</span></a>' : '')));
    }
    var same = posts.filter(function(x, k){ return k !== idx && p.cs && x.cs === p.cs; });
    var rest = posts.filter(function(x, k){ return k !== idx && same.indexOf(x) < 0; });
    var pick = same.concat(rest).slice(0, 3);
    if(!pick.length) return;
    rel.innerHTML = '<div class="soa-wrap"><div class="soa-section-head"><div><p class="soa-section-head__kicker">Continuă să citești</p><h2 class="soa-section-head__title">Articole care te-ar putea interesa</h2></div><a class="soa-link-arrow" href="/blog">Toate articolele →</a></div><ul class="soa-related__grid">' +
      pick.map(function(x){
        return '<li class="soa-card"><a class="soa-card__img" href="' + esc(x.u) + '" tabindex="-1" aria-hidden="true">' + (x.img ? '<img alt="" loading="lazy" decoding="async" ' + 'sr' + 'c="' + esc(x.img) + '">' : '') + '</a>' +
          '<div class="soa-card__body">' + (x.cs && LABEL[x.cs] ? '<span class="soa-card__cat">' + esc(LABEL[x.cs]) + '</span>' : '') +
          '<h3 class="soa-card__title"><a href="' + esc(x.u) + '">' + esc(x.t) + '</a></h3><p class="soa-card__meta">' + esc(fmtDate(x.d)) + (x.m ? ' · ' + x.m + ' min de citit' : '') + '</p>' +
          '<a class="soa-card__link" href="' + esc(x.u) + '">Citește articolul →</a></div></li>';
      }).join('') + '</ul></div>';
    rel.hidden = false;
    document.documentElement.classList.add('soa-rel');
  });

  // ---- interactiuni ----
  var copyBtn = art.querySelector('[data-soa-copy]');
  if(copyBtn) copyBtn.addEventListener('click', function(){
    var lab = copyBtn.querySelector('[data-soa-copy-label]');
    function done(){ if(lab){ lab.textContent = 'Link copiat ✓'; setTimeout(function(){ lab.textContent = 'Copiază linkul'; }, 2000); } }
    if(navigator.share && window.matchMedia('(max-width: 767px)').matches){ navigator.share({title: title, url: url}).catch(function(){}); }
    else if(navigator.clipboard){ navigator.clipboard.writeText(url).then(done, function(){}); }
  });
  Array.prototype.forEach.call(art.querySelectorAll('.soa-toc--mobile a'), function(a){
    a.addEventListener('click', function(){ var d = a.closest('details'); if(d) d.open = false; });
  });
  var bar = prog.firstChild;
  var tocLinks = Array.prototype.slice.call(art.querySelectorAll('.soa-toc--side a'));
  var heads = tocLinks.map(function(a){ return document.getElementById(decodeURIComponent(a.hash.slice(1))); });
  var ticking = false;
  function update(){
    ticking = false;
    var r = body.getBoundingClientRect(), total = r.height - window.innerHeight * 0.6;
    var p = Math.min(1, Math.max(0, -r.top / (total > 0 ? total : 1)));
    bar.style.transform = 'scaleX(' + p + ')';
    if(mbar.parentNode && !mbar.hidden){
      var show = p > 0.15;
      if(prods.parentNode && prods.getBoundingClientRect().top < window.innerHeight) show = false;
      mbar.classList.toggle('is-visible', show);
      mbar.setAttribute('aria-hidden', show ? 'false' : 'true');
      mbar.querySelector('a').tabIndex = show ? 0 : -1;
    }
    if(tocLinks.length){
      var act = -1;
      for(var k = 0; k < heads.length; k++){ if(heads[k] && heads[k].getBoundingClientRect().top < 170) act = k; }
      tocLinks.forEach(function(a, k){ a.classList.toggle('is-active', k === act); });
    }
  }
  window.addEventListener('scroll', function(){ if(!ticking){ ticking = true; requestAnimationFrame(update); } }, {passive: true});
  window.addEventListener('resize', update);
  update();
  }

  if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
