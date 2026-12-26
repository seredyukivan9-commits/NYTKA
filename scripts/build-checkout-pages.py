#!/usr/bin/env python3
"""Генерує сторінку кошика /cart/ і сторінку підтвердження /zamovlennya/.

Шапку, підвал, стилі та пікселі бере з petg-filament/index.html (як і сторінки товарів),
актуальні ціни та наявність — з масиву PRODUCTS в index.html.

Запуск з кореня репозиторію:  python3 scripts/build-checkout-pages.py
"""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from catalog import MATERIALS, PAGES  # noqa: E402
from sitedata import footer_html  # noqa: E402

_spec = importlib.util.spec_from_file_location("bpp", HERE / "build-product-pages.py")
bpp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bpp)

# ---------------------------------------------------------------------------
# ОРІЄНТОВНІ ТАРИФИ — перевіряйте з актуальними тарифами перевізників.
# tiers: [макс. вага кг, ціна грн]; cod: [фіксована частина грн, відсоток]
# ---------------------------------------------------------------------------
SHIPPING = {
    "np_branch": {"label": "Нова Пошта — відділення", "short": "Відділення НП",
                  "tiers": [[2, 80], [10, 120], [30, 180]], "cod": [20, 0.02], "days": [1, 2]},
    "np_locker": {"label": "Нова Пошта — поштомат", "short": "Поштомат НП",
                  "tiers": [[2, 80], [10, 120], [20, 150]], "cod": [20, 0.02], "days": [1, 2]},
    "np_courier": {"label": "Нова Пошта — кур'єр за адресою", "short": "Кур'єр НП",
                   "tiers": [[2, 125], [10, 170], [30, 240]], "cod": [20, 0.02], "days": [1, 2]},
    "up_branch": {"label": "Укрпошта — відділення", "short": "Укрпошта",
                  "tiers": [[2, 55], [10, 75], [30, 110]], "cod": [20, 0.02], "days": [2, 4]},
    "pickup": {"label": "Самовивіз — м. Ковель", "short": "Самовивіз", "pickup": True,
               "tiers": [[1000, 0]], "cod": [0, 0], "days": [0, 0]},
}
PACKAGING_KG = 0.3     # вага пакування на одну котушку
CUTOFF_HOUR = 17       # замовлення після цієї години відправляються наступного робочого дня
VOLUME_TIERS = [{"min": 10, "price": 900}]

# Реквізити для оплати переказом (показуються покупцю після оформлення замовлення)
PAYEE = {
    "name": "ФОП Середюк Ірина Валентинівна",
    "code": "2980511506",
    "bank": "АТ КБ «ПриватБанк»",
    "iban": "UA803052990000026006030823317",
    "vat": "без ПДВ",
}


def products_snapshot():
    snap = {}
    for p in bpp.load_products():
        mat = MATERIALS.get(p["cat"], {})
        snap[p["id"]] = {
            "price": p["price"], "inStock": p.get("inStock", True),
            "url": PAGES.get(p["id"], {}).get("slug", ""),
            "kg": mat.get("weight_g", 1000) / 1000,
        }
    return snap


CSS = """
.wide{max-width:1080px}
.co{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:32px;align-items:start}
.panel{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:22px;margin-bottom:20px}
.panel h2{margin:0 0 16px;font-size:20px;display:flex;align-items:center;gap:10px}
.panel h2 .n{display:inline-flex;width:26px;height:26px;border-radius:50%;background:var(--accent);font-size:14px;align-items:center;justify-content:center}
.item{display:grid;grid-template-columns:72px minmax(0,1fr) auto;gap:14px;align-items:center;padding:14px 0;border-bottom:1px solid var(--border)}
.item:last-child{border-bottom:0}
.item img{width:72px;height:72px;object-fit:cover;border-radius:10px;background:#000}
.item h3{font-size:15px;margin-bottom:4px}
.item h3 a{color:#fff}
.item .meta{font-size:13px;color:var(--text-mute)}
.item .ctl{display:flex;flex-direction:column;align-items:flex-end;gap:8px}
.item .sum{font-family:'Space Grotesk',sans-serif;font-weight:700;font-size:17px;white-space:nowrap}
.item .sum s{color:var(--text-mute);font-weight:400;font-size:13px;margin-right:6px}
.qty{display:flex;align-items:center;border:1px solid var(--border);border-radius:var(--radius-sm);background:#0b0f1f}
.qty button{background:none;border:0;color:#fff;font-size:18px;width:36px;height:36px;cursor:pointer}
.qty span{min-width:28px;text-align:center;font-weight:600}
.rm{background:none;border:0;color:var(--text-mute);font-size:13px;cursor:pointer;text-decoration:underline}
.rm:hover{color:#ff7b7b}
.hint{font-size:14px;color:#4ade80;margin-top:12px}
.empty{text-align:center;padding:30px 10px;color:var(--text-mute)}
.field{margin-bottom:14px}
.field label{display:block;font-size:13px;color:var(--text-mute);margin-bottom:6px}
.field input,.field textarea{width:100%;background:#0b0f1f;border:1px solid var(--border);border-radius:var(--radius-sm);color:#fff;font:inherit;font-size:15px;padding:12px 14px}
.field input:focus,.field textarea:focus{outline:none;border-color:var(--accent)}
.field input.invalid{border-color:#ff5c5c}
.err{display:block;color:#ff7b7b;font-size:12px;margin-top:5px;min-height:0}
.row2{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.row3{display:grid;grid-template-columns:2fr 1fr 1fr;gap:12px}
.opt{display:flex;gap:12px;align-items:flex-start;border:1px solid var(--border);border-radius:var(--radius-sm);padding:13px 14px;margin-bottom:10px;cursor:pointer;background:#0b0f1f}
.opt:has(input:checked){border-color:var(--accent);box-shadow:0 0 0 1px var(--accent)}
.opt input{margin-top:4px;accent-color:var(--accent)}
.opt .t{font-weight:600;font-size:15px}
.opt .d{font-size:13px;color:var(--text-mute)}
.opt .pr{margin-left:auto;white-space:nowrap;font-size:14px;color:#fff;font-weight:600}
.opt.disabled{opacity:.45;cursor:not-allowed}
.suggest{position:relative}
.sugg{display:none;position:absolute;left:0;right:0;top:100%;z-index:20;background:#141a33;border:1px solid var(--border);border-radius:var(--radius-sm);max-height:260px;overflow:auto;margin-top:4px}
.sugg.show{display:block}
.sugg div{padding:10px 14px;font-size:14px;cursor:pointer}
.sugg div:hover{background:rgba(23,105,255,.2)}
.check{display:flex;gap:10px;font-size:14px;color:#E5E5E5;margin:10px 0;align-items:flex-start}
.check input{margin-top:4px;accent-color:var(--accent)}
.summary{position:sticky;top:90px}
.line{display:flex;justify-content:space-between;gap:12px;padding:8px 0;font-size:15px}
.line span:first-child{color:var(--text-mute)}
.line.total{border-top:1px solid var(--border);margin-top:8px;padding-top:14px;font-size:18px;font-weight:700}
.line.total span:first-child{color:#fff}
.note{font-size:12px;color:var(--text-mute);margin:10px 0 16px;line-height:1.5}
button.btn{border:0;cursor:pointer;width:100%;justify-content:center;height:52px;font-size:16px}
button.btn[disabled]{opacity:.6;cursor:wait}
.form-err{color:#ff7b7b;font-size:14px;margin-bottom:10px;display:none}
.form-err.show{display:block}
.ok-head{text-align:center;padding:10px 0 26px}
.ok-ic{width:64px;height:64px;border-radius:50%;background:rgba(34,197,94,.15);color:#4ade80;font-size:32px;display:inline-flex;align-items:center;justify-content:center;margin-bottom:14px}
.ok-num{display:inline-block;font-family:'Space Grotesk',sans-serif;font-size:22px;font-weight:700;background:var(--card);border:1px solid var(--border);border-radius:var(--radius-sm);padding:8px 16px;margin:6px 0 4px}
.pay-panel{border-color:rgba(23,105,255,.5)}
.req{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:11px 0;border-bottom:1px solid var(--border)}
.req-l{font-size:12px;color:var(--text-mute);margin-bottom:2px}
.req-v{font-size:15px;word-break:break-word}
.req-v.big{font-family:'Space Grotesk',sans-serif;font-size:22px;font-weight:700}
.copy{flex:none;background:transparent;border:1px solid var(--border);color:#fff;border-radius:8px;padding:7px 12px;font-size:13px;cursor:pointer}
.copy:hover{border-color:var(--accent)}
.steps{padding-left:20px}
.steps li{margin-bottom:8px;color:#E5E5E5}
@media(max-width:860px){.co{grid-template-columns:1fr}.summary{position:static}}
@media(max-width:520px){.row2,.row3{grid-template-columns:1fr}.item{grid-template-columns:56px minmax(0,1fr)}.item img{width:56px;height:56px}.item .ctl{grid-column:1/-1;flex-direction:row;justify-content:space-between;align-items:center}}
"""

COMMON_JS = """
var SHIPPING = %(shipping)s;
var PRODUCTS = %(products)s;
var VOLUME_TIERS = %(tiers)s;
var PACKAGING_KG = %(pack)s, CUTOFF_HOUR = %(cutoff)s;
var PAYEE = %(payee)s;
function $(s){ return document.querySelector(s); }
function esc(s){ return String(s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
function money(n){ return Math.round(n).toLocaleString('uk-UA') + ' грн'; }
function unitPrice(base, qty){ var t = VOLUME_TIERS.find(function(t){ return qty >= t.min; }); return t ? Math.min(base, t.price) : base; }
function shipCost(method, kg){ var t = SHIPPING[method].tiers.find(function(t){ return kg <= t[0]; }); return t ? t[1] : null; }
function codFee(method, sum){ var c = SHIPPING[method].cod; return Math.round(c[0] + sum * c[1]); }
function addDays(d, n){ var x = new Date(d); x.setDate(x.getDate() + n); return x; }
function nextWorkday(d){ var x = new Date(d); while(x.getDay() === 0 || x.getDay() === 6) x = addDays(x, 1); return x; }
function deliveryWindow(method, now){
  now = now || new Date();
  var ship = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  if(now.getHours() >= CUTOFF_HOUR || ship.getDay() === 0 || ship.getDay() === 6) ship = addDays(ship, 1);
  ship = nextWorkday(ship);
  var d = SHIPPING[method].days;
  return {ship: ship, from: addDays(ship, d[0]), to: addDays(ship, d[1])};
}
function fmtDate(d){ return d.toLocaleDateString('uk-UA', {weekday:'short', day:'numeric', month:'long'}); }
function fmtShort(d){ return d.toLocaleDateString('uk-UA', {day:'numeric', month:'long'}); }
"""

CART_BODY = """
<main class="container wide" style="padding-top:32px">
  <h1>Кошик і оформлення замовлення</h1>
  <p class="lead" style="margin-bottom:22px">Реєстрація не потрібна — заповніть контакти й доставку, менеджер підтвердить замовлення в Telegram або телефоном.</p>
  <div class="co">
    <div>
      <section class="panel">
        <h2><span class="n">1</span>Товари</h2>
        <div id="items"></div>
        <div class="hint" id="volHint"></div>
      </section>

      <form id="form" novalidate>
      <section class="panel" id="secContacts">
        <h2><span class="n">2</span>Контактні дані</h2>
        <div class="row2">
          <div class="field"><label for="fName">Ім'я *</label><input id="fName" autocomplete="given-name" placeholder="Олена"><span class="err" id="eName"></span></div>
          <div class="field"><label for="fLast">Прізвище *</label><input id="fLast" autocomplete="family-name" placeholder="Коваленко"><span class="err" id="eLast"></span></div>
        </div>
        <div class="row2">
          <div class="field"><label for="fPhone">Телефон *</label><input id="fPhone" type="tel" inputmode="tel" autocomplete="tel" placeholder="+380 XX XXX XX XX"><span class="err" id="ePhone"></span></div>
          <div class="field"><label for="fEmail">Email <span style="opacity:.7">(необов'язково)</span></label><input id="fEmail" type="email" autocomplete="email" placeholder="you@example.com"><span class="err" id="eEmail"></span></div>
        </div>
      </section>

      <section class="panel" id="secDelivery">
        <h2><span class="n">3</span>Доставка</h2>
        <div id="shipOpts"></div>
        <div class="field suggest" id="cityBox"><label for="fCity">Місто або населений пункт *</label><input id="fCity" autocomplete="off" placeholder="Почніть вводити, напр. Київ"><div class="sugg" id="sCity"></div><span class="err" id="eCity"></span></div>
        <div id="branchBox" class="field suggest"><label for="fBranch" id="lBranch">Відділення *</label><input id="fBranch" autocomplete="off" placeholder="Номер або адреса"><div class="sugg" id="sBranch"></div><span class="err" id="eBranch"></span></div>
        <div id="addrBox" style="display:none">
          <div class="row3">
            <div class="field"><label for="fStreet">Вулиця *</label><input id="fStreet" autocomplete="address-line1" placeholder="вул. Хрещатик"><span class="err" id="eStreet"></span></div>
            <div class="field"><label for="fHouse">Будинок *</label><input id="fHouse" placeholder="22"><span class="err" id="eHouse"></span></div>
            <div class="field"><label for="fApt">Квартира</label><input id="fApt" placeholder="15"></div>
          </div>
        </div>
      </section>

      <section class="panel" id="secPay">
        <h2><span class="n">4</span>Оплата</h2>
        <label class="opt"><input type="radio" name="pay" value="cod" checked><div><div class="t">Накладений платіж / оплата при отриманні</div><div class="d">У відділенні чи кур'єру — перевізник бере комісію за грошовий переказ. При самовивозі — без комісії.</div></div><div class="pr" id="codPrice"></div></label>
        <label class="opt"><input type="radio" name="pay" value="iban"><div><div class="t">Оплата за реквізитами (IBAN)</div><div class="d">Реквізити, IBAN, призначення платежу та сума з’являться одразу після оформлення замовлення. Без комісії перевізника, відправка після зарахування оплати.</div></div><div class="pr">0 грн</div></label>
      </section>

      <section class="panel">
        <h2><span class="n">5</span>Додатково</h2>
        <div class="field"><label for="fComment">Коментар до замовлення</label><textarea id="fComment" rows="2" placeholder="Побажання щодо доставки, часу тощо"></textarea></div>
        <label class="check"><input type="checkbox" id="fMil"><span>Я військовий / волонтер — хочу <a href="../opt/#zsu" target="_blank" rel="noopener">спеціальну ціну</a>. Менеджер підтвердить статус і перерахує замовлення.</span></label>
      </section>
      </form>
    </div>

    <aside class="summary">
      <section class="panel">
        <h2>Ваше замовлення</h2>
        <div class="line"><span id="sItemsLbl">Товари</span><span id="sItems">0 грн</span></div>
        <div class="line" id="sDiscRow" style="display:none"><span>Знижка за обсяг</span><span id="sDisc"></span></div>
        <div class="line"><span>Доставка <span id="sShipName"></span></span><span id="sShip">—</span></div>
        <div class="line" id="sCodRow"><span>Комісія за накладений платіж</span><span id="sCod">—</span></div>
        <div class="line total"><span>Разом орієнтовно</span><span id="sTotal">0 грн</span></div>
        <div class="note" id="sNote"></div>
        <div class="note" id="sEta"></div>
        <label class="check"><input type="checkbox" id="fAgree"><span>Погоджуюсь з <a href="../oferta/" target="_blank" rel="noopener">умовами публічної оферти</a> та <a href="../privacy-policy/" target="_blank" rel="noopener">політикою конфіденційності</a></span></label>
        <div class="form-err" id="formErr"></div>
        <button type="button" class="btn" id="submitBtn">Підтвердити замовлення</button>
        <p class="note" style="text-align:center;margin-top:12px">Оформлення без реєстрації · <a href="../#catalog">Продовжити покупки</a></p>
      </section>
    </aside>
  </div>
</main>
"""

CART_JS = """
<script>
(function(){
%(common)s
var cart = [];
try{ cart = JSON.parse(localStorage.getItem('nytka_cart')) || []; }catch(e){ cart = []; }
function save(){ try{ localStorage.setItem('nytka_cart', JSON.stringify(cart)); }catch(e){} }

// Ціни та наявність беремо з каталогу — на випадок, якщо в кошику залишились старі дані.
var removed = [];
cart = cart.filter(function(i){
  var p = PRODUCTS[i.id];
  if(!p || !p.inStock){ removed.push(i.name); return false; }
  i.price = p.price; i.qty = Math.max(1, Math.min(99, parseInt(i.qty, 10) || 1));
  return true;
});
save();

function totals(){
  var qty = cart.reduce(function(s,i){ return s + i.qty; }, 0);
  var full = cart.reduce(function(s,i){ return s + i.price * i.qty; }, 0);
  var goods = cart.reduce(function(s,i){ return s + unitPrice(i.price, qty) * i.qty; }, 0);
  var kg = cart.reduce(function(s,i){ return s + ((PRODUCTS[i.id] || {}).kg || 1) * i.qty + PACKAGING_KG * i.qty; }, 0);
  return {qty: qty, full: full, goods: goods, kg: kg};
}
function method(){ var r = document.querySelector('input[name=ship]:checked'); return r ? r.value : 'np_branch'; }
function pay(){ return document.querySelector('input[name=pay]:checked').value; }

function renderItems(){
  var box = $('#items'), t = totals();
  if(!cart.length){
    box.innerHTML = '<div class="empty">🛒<br>Кошик порожній.' + (removed.length ? '<br>Товари, яких немає в наявності, прибрано: ' + esc(removed.join(', ')) + '.' : '') + '<br><br><a class="btn" href="../#catalog" style="width:auto">Перейти до каталогу</a></div>';
    $('#volHint').textContent = '';
    $('#form').style.display = 'none';
    $('#submitBtn').disabled = true;
    return;
  }
  box.innerHTML = (removed.length ? '<p class="note">Прибрано з кошика, бо немає в наявності: ' + esc(removed.join(', ')) + '.</p>' : '') +
    cart.map(function(i){
      var up = unitPrice(i.price, t.qty), url = (PRODUCTS[i.id] || {}).url;
      return '<div class="item"><img src="../' + esc(i.img.replace('.jpg', '-clean.jpg')) + '" alt="" onerror="this.src=\\'../' + esc(i.img) + '\\'">' +
        '<div><h3>' + (url ? '<a href="../' + url + '">' + esc(i.name) + '</a>' : esc(i.name)) + '</h3><div class="meta">' + esc(i.meta || '') + ' · ' + up + ' грн/шт</div></div>' +
        '<div class="ctl"><div class="qty"><button type="button" data-a="dec" data-id="' + i.id + '" aria-label="Зменшити">−</button><span>' + i.qty + '</span><button type="button" data-a="inc" data-id="' + i.id + '" aria-label="Збільшити">+</button></div>' +
        '<div class="sum">' + (up < i.price ? '<s>' + money(i.price * i.qty) + '</s>' : '') + money(up * i.qty) + '</div>' +
        '<button type="button" class="rm" data-a="rm" data-id="' + i.id + '">Видалити</button></div></div>';
    }).join('');
  $('#volHint').innerHTML = t.qty >= 10 ? '🎉 Діє ціна <b>900 грн/шт</b> за котушку від 10 шт' : 'Додайте ще <b>' + (10 - t.qty) + '</b> шт — і ціна стане <b>900 грн/шт</b>';
}

function renderShipping(){
  var t = totals(), cur = method(), html = '';
  Object.keys(SHIPPING).forEach(function(k, idx){
    var c = shipCost(k, t.kg), off = c === null;
    html += '<label class="opt' + (off ? ' disabled' : '') + '"><input type="radio" name="ship" value="' + k + '"' + ((k === cur && !off) || (!document.querySelector('input[name=ship]') && idx === 0) ? ' checked' : '') + (off ? ' disabled' : '') + '>' +
      '<div><div class="t">' + SHIPPING[k].label + '</div><div class="d">' + (off ? 'Недоступно для такої ваги посилки' : (SHIPPING[k].pickup ? 'м. Ковель, у робочі години за попередньою домовленістю; готове до видачі в день відправки' : 'Доставка ' + SHIPPING[k].days[0] + '–' + SHIPPING[k].days[1] + ' дні після відправки')) + '</div></div>' +
      '<div class="pr">' + (off ? '' : (c === 0 ? 'Безкоштовно' : '≈ ' + money(c))) + '</div></label>';
  });
  $('#shipOpts').innerHTML = html;
  if(!document.querySelector('input[name=ship]:checked')){ var f = document.querySelector('input[name=ship]:not([disabled])'); if(f) f.checked = true; }
  applyMethodUI();
}

function applyMethodUI(){
  var m = method(), courier = m === 'np_courier', pickup = m === 'pickup';
  $('#cityBox').style.display = pickup ? 'none' : '';
  $('#branchBox').style.display = courier || pickup ? 'none' : '';
  $('#addrBox').style.display = courier ? '' : 'none';
  $('#lBranch').textContent = m === 'np_locker' ? 'Поштомат *' : (m === 'up_branch' ? 'Відділення Укрпошти (номер або індекс) *' : 'Відділення *');
  $('#fBranch').placeholder = m === 'up_branch' ? 'Напр. 01001' : 'Номер або адреса';
}

function renderSummary(){
  var t = totals(), m = method(), ship = shipCost(m, t.kg), isCod = pay() === 'cod';
  var cod = isCod ? codFee(m, t.goods) : 0;
  $('#sItemsLbl').textContent = 'Товари (' + t.qty + ' шт)';
  $('#sItems').textContent = money(t.full);
  $('#sDiscRow').style.display = t.full > t.goods ? '' : 'none';
  $('#sDisc').textContent = '−' + money(t.full - t.goods);
  $('#sShipName').textContent = '(' + SHIPPING[m].short + ')';
  var pickup = m === 'pickup';
  $('#sShip').textContent = ship === null ? 'розрахує менеджер' : (ship === 0 ? 'безкоштовно' : '≈ ' + money(ship));
  $('#sCodRow').style.display = isCod && cod > 0 ? '' : 'none';
  $('#sCod').textContent = '≈ ' + money(cod);
  $('#codPrice').textContent = pickup ? '0 грн' : '≈ ' + money(codFee(m, t.goods));
  $('#sTotal').textContent = money(t.goods + (ship || 0) + cod);
  $('#sNote').innerHTML = pickup ? 'Вартість товарів — <b>' + money(t.goods) + '</b>. Самовивіз безкоштовний; адресу та час видачі в м. Ковель узгодить менеджер.' : 'Вартість товарів — <b>' + money(t.goods) + '</b>. Доставку' + (isCod ? ' і комісію за переказ' : '') + ' ви сплачуєте перевізнику при отриманні за його тарифами; суми вказані орієнтовно (посилка ≈ ' + t.kg.toFixed(1).replace('.', ',') + ' кг).';
  var w = deliveryWindow(m);
  $('#sEta').innerHTML = pickup ? '🏬 Готове до видачі: <b>' + fmtDate(w.ship) + '</b> (у робочі години)' : '📦 Відправка: <b>' + fmtDate(w.ship) + '</b><br>🚚 Орієнтовна доставка: <b>' + fmtShort(w.from) + ' – ' + fmtShort(w.to) + '</b>';
}
function renderAll(){ renderItems(); if(cart.length){ renderShipping(); renderSummary(); } }

$('#items').addEventListener('click', function(e){
  var b = e.target.closest('button[data-a]'); if(!b) return;
  var i = cart.find(function(x){ return x.id === b.dataset.id; }); if(!i) return;
  if(b.dataset.a === 'inc') i.qty = Math.min(99, i.qty + 1);
  else if(b.dataset.a === 'dec') i.qty -= 1;
  if(b.dataset.a === 'rm' || i.qty <= 0) cart = cart.filter(function(x){ return x !== i; });
  save(); renderAll();
});
document.addEventListener('change', function(e){
  if(e.target.name === 'ship'){ applyMethodUI(); resetPlace(); renderSummary(); }
  if(e.target.name === 'pay') renderSummary();
});

// ---- телефон
$('#fPhone').addEventListener('input', function(e){
  var v = e.target.value.replace(/\\D/g, '');
  if(v.indexOf('380') === 0) v = v.slice(3); else if(v.indexOf('0') === 0) v = v.slice(1);
  v = v.slice(0, 9);
  var o = '+380';
  if(v.length > 0) o += ' ' + v.slice(0, 2);
  if(v.length > 2) o += ' ' + v.slice(2, 5);
  if(v.length > 5) o += ' ' + v.slice(5, 7);
  if(v.length > 7) o += ' ' + v.slice(7, 9);
  e.target.value = o;
});

// ---- Нова Пошта: підказки міст і відділень (публічні методи API, без ключа)
var NP = 'https://api.novaposhta.ua/v2.0/json/', whs = [];
function np(model, method, props){
  return fetch(NP, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({apiKey:'', modelName:model, calledMethod:method, methodProperties:props})})
    .then(function(r){ return r.json(); }).then(function(d){ return d.success ? d.data : []; }).catch(function(){ return []; });
}
function debounce(fn, ms){ var t; return function(){ var a = arguments; clearTimeout(t); t = setTimeout(function(){ fn.apply(null, a); }, ms); }; }
function sugg(box, items, label, pick){
  box.innerHTML = '';
  if(!items.length){ box.classList.remove('show'); return; }
  items.forEach(function(it){
    var d = document.createElement('div'); d.textContent = label(it);
    d.addEventListener('mousedown', function(e){ e.preventDefault(); pick(it); box.classList.remove('show'); });
    box.appendChild(d);
  });
  box.classList.add('show');
}
function isNP(){ return method().indexOf('np_') === 0; }
function resetPlace(){ whs = []; $('#fBranch').value = ''; }
function loadWarehouses(city){
  np('AddressGeneral', 'getWarehouses', {CityName: city, Limit: '500'}).then(function(list){
    var locker = method() === 'np_locker';
    whs = list.filter(function(w){ return locker ? /postomat/i.test(w.CategoryOfWarehouse) : !/postomat/i.test(w.CategoryOfWarehouse); });
  });
}
var citySug = debounce(function(q){
  var box = $('#sCity');
  if(!isNP() || q.length < 2){ box.classList.remove('show'); return; }
  np('Address', 'getCities', {FindByString: q, Limit: '8'}).then(function(list){
    sugg(box, list, function(c){ return c.Description + ', ' + c.AreaDescription + ' обл.'; }, function(c){
      $('#fCity').value = c.Description; clearErr('fCity', 'eCity'); resetPlace(); loadWarehouses(c.Description);
    });
  });
}, 300);
$('#fCity').addEventListener('input', function(e){ citySug(e.target.value.trim()); });
$('#fCity').addEventListener('blur', function(){ setTimeout(function(){ $('#sCity').classList.remove('show'); }, 150); });
var brSug = debounce(function(q){
  var box = $('#sBranch');
  if(!isNP() || method() === 'np_courier' || !whs.length){ box.classList.remove('show'); return; }
  var ql = q.toLowerCase();
  var m = q ? whs.filter(function(w){ return w.Number.indexOf(q) === 0 || w.ShortAddress.toLowerCase().indexOf(ql) !== -1; }) : whs;
  sugg(box, m.slice(0, 8), function(w){ return '№' + w.Number + ' — ' + w.ShortAddress; }, function(w){
    $('#fBranch').value = '№' + w.Number + ' — ' + w.ShortAddress; clearErr('fBranch', 'eBranch');
  });
}, 200);
$('#fBranch').addEventListener('input', function(e){ brSug(e.target.value.trim()); });
$('#fBranch').addEventListener('focus', function(e){ brSug(e.target.value.trim()); });
$('#fBranch').addEventListener('blur', function(){ setTimeout(function(){ $('#sBranch').classList.remove('show'); }, 150); });

// ---- перевірка
function setErr(id, eid, msg){ var i = document.getElementById(id), e = document.getElementById(eid); if(i) i.classList.toggle('invalid', !!msg); if(e) e.textContent = msg || ''; return !msg; }
function clearErr(id, eid){ setErr(id, eid, ''); }
['fName:eName','fLast:eLast','fPhone:ePhone','fEmail:eEmail','fCity:eCity','fBranch:eBranch','fStreet:eStreet','fHouse:eHouse'].forEach(function(p){
  var a = p.split(':'); document.getElementById(a[0]).addEventListener('input', function(){ clearErr(a[0], a[1]); });
});
function val(id){ return document.getElementById(id).value.trim(); }
function validate(){
  var ok = true, courier = method() === 'np_courier';
  ok = setErr('fName', 'eName', val('fName') ? '' : "Вкажіть ім'я") && ok;
  ok = setErr('fLast', 'eLast', val('fLast') ? '' : 'Вкажіть прізвище') && ok;
  ok = setErr('fPhone', 'ePhone', val('fPhone').replace(/\\D/g, '').length === 12 ? '' : 'Перевірте номер телефону') && ok;
  ok = setErr('fEmail', 'eEmail', !val('fEmail') || /^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(val('fEmail')) ? '' : 'Перевірте email') && ok;
  if(method() === 'pickup') return ok;
  ok = setErr('fCity', 'eCity', val('fCity') ? '' : 'Вкажіть місто') && ok;
  if(courier){
    ok = setErr('fStreet', 'eStreet', val('fStreet') ? '' : 'Вкажіть вулицю') && ok;
    ok = setErr('fHouse', 'eHouse', val('fHouse') ? '' : 'Вкажіть будинок') && ok;
  } else {
    ok = setErr('fBranch', 'eBranch', val('fBranch') ? '' : (method() === 'np_locker' ? 'Вкажіть поштомат' : 'Вкажіть відділення')) && ok;
  }
  return ok;
}
function orderNumber(){
  var d = new Date(), p = function(n){ return String(n).padStart(2, '0'); };
  return 'NY-' + String(d.getFullYear()).slice(2) + p(d.getMonth() + 1) + p(d.getDate()) + '-' + Math.floor(1000 + Math.random() * 9000);
}

var started = false;
document.getElementById('form').addEventListener('focusin', function(){
  if(started || !cart.length) return; started = true;
  var t = totals();
  if(window.fbq) fbq('track', 'InitiateCheckout', {content_ids: cart.map(function(i){ return i.id; }), content_type: 'product', contents: cart.map(function(i){ return {id: i.id, quantity: i.qty}; }), num_items: t.qty, value: t.goods, currency: 'UAH'});
  if(window.ttq) ttq.track('InitiateCheckout', {contents: cart.map(function(i){ return {content_id: i.id, content_type: 'product', content_name: i.name}; }), value: t.goods, currency: 'UAH'});
});

$('#submitBtn').addEventListener('click', function(){
  var fe = $('#formErr'); fe.classList.remove('show');
  if(!cart.length) return;
  var valid = validate(), agree = $('#fAgree').checked;
  if(!valid || !agree){
    fe.textContent = !valid && !agree ? 'Перевірте виділені поля та погодьтесь з умовами оферти.' : (!valid ? 'Перевірте виділені поля.' : 'Потрібна згода з умовами оферти.');
    fe.classList.add('show');
    var first = document.querySelector('.field input.invalid'); if(first) first.focus();
    return;
  }

  var t = totals(), m = method(), isCod = pay() === 'cod';
  var ship = shipCost(m, t.kg), cod = isCod ? codFee(m, t.goods) : 0, w = deliveryWindow(m);
  var courier = m === 'np_courier';
  var pickup = m === 'pickup';
  var address = pickup ? 'Самовивіз, м. Ковель' : courier ? val('fStreet') + ', буд. ' + val('fHouse') + (val('fApt') ? ', кв. ' + val('fApt') : '') : val('fBranch');
  var order = {
    number: orderNumber(), createdAt: new Date().toISOString(),
    name: val('fName') + ' ' + val('fLast'), phone: val('fPhone'), email: val('fEmail'),
    method: m, methodLabel: SHIPPING[m].label, city: pickup ? 'Ковель' : val('fCity'), address: address,
    pay: isCod ? (pickup ? 'Оплата при самовивозі' : 'Накладений платіж') : 'Оплата за реквізитами (IBAN)', payIban: !isCod,
    items: cart.map(function(i){ return {id: i.id, name: i.name, qty: i.qty, unit: unitPrice(i.price, t.qty), img: i.img}; }),
    goods: t.goods, discount: t.full - t.goods, ship: ship, cod: cod,
    total: t.goods + (ship || 0) + cod,
    ship_date: w.ship.toISOString(), eta_from: w.from.toISOString(), eta_to: w.to.toISOString(),
    comment: val('fComment'), military: $('#fMil').checked, tracked: false
  };
  var lines = order.items.map(function(i){ return '• ' + i.name + ' — ' + i.qty + ' шт × ' + i.unit + ' грн = ' + (i.qty * i.unit) + ' грн'; }).join('\\n');
  var text = 'Нове замовлення NYTKA №' + order.number +
    '\\n\\nІм\\'я: ' + order.name + '\\nТелефон: ' + order.phone + (order.email ? '\\nEmail: ' + order.email : '') +
    '\\n\\nДоставка: ' + order.methodLabel + (pickup ? '' : '\\nМісто: ' + order.city + '\\n' + (courier ? 'Адреса: ' : (m === 'np_locker' ? 'Поштомат: ' : 'Відділення: ')) + order.address) +
    '\\nОплата: ' + order.pay +
    (order.comment ? '\\nКоментар: ' + order.comment : '') +
    (order.military ? '\\n🎖 Військовий / волонтер — запросити підтвердження статусу та запропонувати спецціну' : '') +
    '\\n\\n' + lines +
    (order.discount ? '\\nЗнижка за обсяг: −' + order.discount + ' грн' : '') +
    '\\n\\nТовари: ' + order.goods + ' грн' +
    '\\nДоставка (орієнт.): ' + (ship === null ? 'розрахувати' : ship + ' грн') + (cod > 0 ? '\\nКомісія за переказ (орієнт.): ' + cod + ' грн' : '');

  var btn = $('#submitBtn'); btn.disabled = true; btn.textContent = 'Надсилаємо…';
  fetch('/api/order', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({text: text.slice(0, 3500)})})
    .then(function(r){ if(!r.ok) throw new Error('send failed'); })
    .then(function(){
      try{ sessionStorage.setItem('nytka_last_order', JSON.stringify(order)); }catch(e){}
      try{ localStorage.setItem('nytka_last_order', JSON.stringify(order)); }catch(e){}
      cart = []; save();
      location.href = '../zamovlennya/';
    })
    .catch(function(){
      fe.innerHTML = 'Не вдалося надіслати замовлення. Спробуйте ще раз або напишіть нам у <a href="https://t.me/nytkastore" target="_blank" rel="noopener">Telegram</a> / зателефонуйте <a href="tel:+380666914733">+38 (066) 691-47-33</a>.';
      fe.classList.add('show');
      btn.disabled = false; btn.textContent = 'Підтвердити замовлення';
    });
});

renderAll();
})();
</script>
"""

OK_BODY = """
<main class="container" style="max-width:760px;padding-top:32px">
  <div id="ok"></div>
</main>
"""

OK_JS = """
<script>
(function(){
%(common)s
var o = null;
try{ o = JSON.parse(sessionStorage.getItem('nytka_last_order') || localStorage.getItem('nytka_last_order')); }catch(e){}
var box = $('#ok');
if(!o){
  box.innerHTML = '<div class="ok-head"><h1>Замовлення не знайдено</h1><p class="lead" style="margin:10px auto">Можливо, сторінку відкрито з іншого пристрою. Якщо ви оформили замовлення — менеджер уже отримав його й зв\\'яжеться з вами.</p><a class="btn" href="../#catalog">До каталогу</a></div>';
  return;
}
var rows = o.items.map(function(i){
  return '<div class="item"><img src="../' + esc(i.img.replace('.jpg', '-clean.jpg')) + '" alt="" onerror="this.src=\\'../' + esc(i.img) + '\\'"><div><h3>' + esc(i.name) + '</h3><div class="meta">' + i.qty + ' шт × ' + i.unit + ' грн</div></div><div class="ctl"><div class="sum">' + money(i.qty * i.unit) + '</div></div></div>';
}).join('');
function copyRow(label, value, big, copyValue){
  return '<div class="req"><div><div class="req-l">' + label + '</div><div class="req-v' + (big ? ' big' : '') + '">' + esc(value) + '</div></div><button type="button" class="copy" data-copy="' + esc(copyValue || value) + '">Копіювати</button></div>';
}
function ibanBlock(){
  if(!o.payIban) return '';
  var purpose = 'Оплата за замовлення № ' + o.number + ', ' + PAYEE.vat;
  return '<section class="panel pay-panel"><h2>Реквізити для оплати</h2>' +
    copyRow('Сума до оплати', o.goods.toFixed(2).replace('.', ',') + ' грн', true, o.goods.toFixed(2)) +
    copyRow('Отримувач', PAYEE.name) +
    copyRow('IBAN', PAYEE.iban) +
    copyRow('Код отримувача (РНОКПП)', PAYEE.code) +
    copyRow('Банк отримувача', PAYEE.bank) +
    copyRow('Призначення платежу', purpose) +
    '<p class="note">Сума включає лише товари; доставку сплачуєте перевізнику при отриманні. Оплатити можна в застосунку будь-якого банку: скопіюйте IBAN і вкажіть призначення платежу з номером замовлення. Відправимо замовлення після зарахування оплати (зазвичай до 1 робочого дня).' +
    (o.military ? '<br><b>Ви обрали спецціну для військових / волонтерів — дочекайтеся перерахунку від менеджера, перш ніж оплачувати.</b>' : '') + '</p></section>';
}
var from = new Date(o.eta_from), to = new Date(o.eta_to), ship = new Date(o.ship_date);
box.innerHTML =
  '<div class="ok-head"><div class="ok-ic">✓</div><h1>Дякуємо, замовлення прийнято!</h1>' +
  '<div>Номер замовлення</div><div class="ok-num">' + esc(o.number) + '</div>' +
  '<p class="lead" style="margin:10px auto 0">' + (o.payIban ? 'Оплатіть замовлення за реквізитами нижче — відправимо одразу після зарахування оплати.' : 'Менеджер зв’яжеться з вами найближчим часом, щоб підтвердити замовлення.') + '</p></div>' + ibanBlock() +
  '<section class="panel"><h2>Склад замовлення</h2>' + rows +
  '<div class="line" style="margin-top:8px"><span>Товари</span><span>' + money(o.goods) + '</span></div>' +
  (o.discount ? '<div class="line"><span>У т.ч. знижка за обсяг</span><span>−' + money(o.discount) + '</span></div>' : '') +
  '<div class="line"><span>Доставка (' + esc(o.methodLabel) + ')</span><span>' + (o.ship === null ? 'розрахує менеджер' : (o.ship === 0 ? 'безкоштовно' : '≈ ' + money(o.ship))) + '</span></div>' +
  (o.cod ? '<div class="line"><span>Комісія за накладений платіж</span><span>≈ ' + money(o.cod) + '</span></div>' : '') +
  '<div class="line total"><span>Разом орієнтовно</span><span>' + money(o.total) + '</span></div>' +
  '<p class="note">До сплати за товари — ' + money(o.goods) + '.' + (o.method === 'pickup' ? '' : ' Доставку' + (o.cod ? ' і комісію' : '') + ' сплачуєте перевізнику за його тарифами.') + '</p></section>' +
  '<section class="panel"><h2>Доставка та оплата</h2>' +
  '<div class="line"><span>Отримувач</span><span>' + esc(o.name) + ', ' + esc(o.phone) + '</span></div>' +
  '<div class="line"><span>' + (o.method === 'pickup' ? 'Отримання' : 'Куди') + '</span><span style="text-align:right">' + (o.method === 'pickup' ? 'Самовивіз, м. Ковель — адресу й час видачі узгодить менеджер' : esc(o.city) + ', ' + esc(o.address)) + '</span></div>' +
  '<div class="line"><span>Оплата</span><span>' + esc(o.pay) + '</span></div>' +
  (o.method === 'pickup' ? '<div class="line"><span>Готове до видачі</span><span>' + fmtDate(ship) + '</span></div></section>' :
  '<div class="line"><span>Відправка</span><span>' + fmtDate(ship) + '</span></div>' +
  '<div class="line"><span>Орієнтовна доставка</span><span>' + fmtShort(from) + ' – ' + fmtShort(to) + '</span></div></section>') +
  '<section class="panel"><h2>Що далі</h2><ol class="steps">' + (o.payIban ? '<li>Оплатіть замовлення за реквізитами вище.</li>' : '') + '<li>Менеджер підтвердить наявність і деталі замовлення в Telegram або телефоном.</li>' + (o.method === 'pickup' ? '<li>Заберіть замовлення в м. Ковель у погоджений час.</li' : '<li>Ми відправимо посилку й надішлемо номер ТТН для відстеження.</li><li>Отримайте замовлення у ' + (o.method === 'np_courier' ? 'кур\\'єра' : 'відділенні / поштоматі') + '.</li') + '></ol>' +
  '<p style="margin-top:14px">Питання щодо замовлення: <a href="https://t.me/nytkastore" target="_blank" rel="noopener">Telegram @nytkastore</a> · <a href="tel:+380666914733">+38 (066) 691-47-33</a></p></section>' +
  '<p style="text-align:center"><a class="btn" href="../#catalog">Продовжити покупки</a></p>';

box.addEventListener('click', function(e){
  var b = e.target.closest('.copy'); if(!b) return;
  var v = b.dataset.copy;
  var done = function(){ b.textContent = 'Скопійовано ✓'; setTimeout(function(){ b.textContent = 'Копіювати'; }, 1600); };
  if(navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(v).then(done, function(){});
  else { var t = document.createElement('textarea'); t.value = v; document.body.appendChild(t); t.select(); try{ document.execCommand('copy'); done(); }catch(er){} t.remove(); }
});
if(!o.tracked){
  var ids = o.items.map(function(i){ return i.id; });
  if(window.fbq) fbq('track', 'Purchase', {content_ids: ids, content_type: 'product', contents: o.items.map(function(i){ return {id: i.id, quantity: i.qty}; }), num_items: o.items.reduce(function(s,i){ return s + i.qty; }, 0), value: o.goods, currency: 'UAH'}, {eventID: o.number});
  if(window.ttq){
    var c = o.items.map(function(i){ return {content_id: i.id, content_type: 'product', content_name: i.name}; });
    ttq.track('PlaceAnOrder', {contents: c, value: o.goods, currency: 'UAH'});
    ttq.track('Purchase', {contents: c, value: o.goods, currency: 'UAH'}, {event_id: o.number});
  }
  o.tracked = true;
  try{ sessionStorage.setItem('nytka_last_order', JSON.stringify(o)); }catch(e){}
  try{ localStorage.setItem('nytka_last_order', JSON.stringify(o)); }catch(e){}
}
})();
</script>
"""


def page(title, desc, canonical, body, js, parts, robots):
    pixels, style, header, footer, noscript = parts
    header = header.replace('href="../../', 'href="../').replace('src="../../', 'src="../')
    header = header.replace('<a href="../#catalog" class="btn">Каталог</a>', '<a href="../#catalog" class="btn">Каталог</a>')
    footer = footer_html("../")
    return f"""<!DOCTYPE html>
<html lang="uk">
<head>
{pixels}
<link rel="icon" type="image/svg+xml" href="../images/favicon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="../images/favicon-32.png">
<link rel="apple-touch-icon" href="../images/favicon-192.png">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canonical}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet">
<style>{style}{CSS}</style>
</head>
<body>
{noscript}

{header}
{body}
{footer}
{js}
</body>
</html>
"""


def main():
    parts = bpp.template_parts()
    common = COMMON_JS % {
        "shipping": json.dumps(SHIPPING, ensure_ascii=False),
        "products": json.dumps(products_snapshot(), ensure_ascii=False),
        "tiers": json.dumps(VOLUME_TIERS),
        "pack": PACKAGING_KG, "cutoff": CUTOFF_HOUR,
        "payee": json.dumps(PAYEE, ensure_ascii=False),
    }
    out = {
        "cart/index.html": page("Кошик і оформлення замовлення | NYTKA",
                                "Кошик NYTKA: зміна кількості, вибір доставки та оплати, оформлення без реєстрації.",
                                "https://www.nytka.store/cart/", CART_BODY, CART_JS % {"common": common}, parts,
                                "noindex, follow"),
        "zamovlennya/index.html": page("Замовлення прийнято | NYTKA", "Підтвердження замовлення NYTKA.",
                                       "https://www.nytka.store/zamovlennya/", OK_BODY, OK_JS % {"common": common},
                                       parts, "noindex, nofollow"),
    }
    for rel, html in out.items():
        f = ROOT / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(html, encoding="utf-8")
        print("Записано", rel)


if __name__ == "__main__":
    main()
