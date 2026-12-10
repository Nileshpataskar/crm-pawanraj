/* Interactive demo of the product. All names, numbers and files below are invented sample data. */
(function () {
  'use strict';

  /* ---------- sample data ---------- */
  var FIRMS = [
    { id: 'N', name: 'NORTHLINE ENTERPRISES', ini: 'NE', mob: 'NE ·' },
    { id: 'A', name: 'ASTER COOLING SYSTEMS & ENT', ini: 'AC', mob: 'AC ·' }
  ];
  var ORD = [
    { id: 1, f: 'N', d: '2026-12-09', c: 'ARCLINE FORGE', v: 'NA', po: 'NA', t: 'Pune pick up & drop- Dec 2026', cat: 'OTHER', loc: 'PUNE', ind: 'MR. R. KULKARNI', inv: '126', idt: '2026-12-09', amt: 10080, paid: false, work: true, dc: null },
    { id: 2, f: 'N', d: '2026-12-04', c: 'BLUEPEAK LABS', v: '67791', po: '4601605227', t: 'Lab table drawer repair.', cat: 'SERVICE', loc: 'BARAMATI', ind: 'MR. S. DESHPANDE', inv: '124', idt: '2026-12-07', amt: 14101, paid: false, work: true, dc: 'DC-311' },
    { id: 3, f: 'N', d: '2026-12-04', c: 'KESTREL CORP', v: '10675', po: '4200025758', t: 'REFRIGERANT GAS R-407 - 30 KG', cat: 'GAS', loc: 'INDAPUR', ind: 'MR. K. JADHAV', inv: null, idt: null, amt: null, paid: false, work: false, dc: null },
    { id: 4, f: 'N', d: '2026-12-03', c: 'ARCLINE FORGE', v: 'NA', po: 'NA', t: 'Pune pick up 30 Nov & drop 02 Dec 2026', cat: 'OTHER', loc: 'PUNE', ind: 'MR. R. KULKARNI', inv: '125', idt: '2026-12-07', amt: 10080, paid: false, work: true, dc: null },
    { id: 5, f: 'N', d: '2026-11-26', c: 'ORION PACKS', v: '55120', po: '4600998811', t: 'Chiller compressor overhaul', cat: 'SERVICE', loc: 'CHAKAN', ind: 'MR. P. SHINDE', inv: '119', idt: '2026-11-30', amt: 62500, paid: true, work: true, dc: 'DC-301' },
    { id: 6, f: 'N', d: '2026-11-18', c: 'BLUEPEAK LABS', v: '67791', po: '4601604100', t: 'AHU filter replacement', cat: 'SERVICE', loc: 'BARAMATI', ind: 'MR. S. DESHPANDE', inv: '114', idt: '2026-11-22', amt: 18400, paid: true, work: true, dc: 'DC-296' },
    { id: 7, f: 'A', d: '2026-12-08', c: 'ORION PACKS', v: '11660', po: '7700123456', t: 'Cooling tower motor rewind', cat: 'SERVICE', loc: 'CHAKAN', ind: 'MR. P. SHINDE', inv: '52', idt: '2026-12-09', amt: 74281, paid: false, work: true, dc: 'DC-88' },
    { id: 8, f: 'A', d: '2026-12-02', c: 'KESTREL CORP', v: '11660', po: '7700123111', t: 'Cold room panel repair', cat: 'FURNITURE', loc: 'INDAPUR', ind: 'MR. K. JADHAV', inv: '51', idt: '2026-12-04', amt: 74281, paid: false, work: true, dc: 'DC-86' },
    { id: 9, f: 'A', d: '2026-11-24', c: 'ARCLINE FORGE', v: '90210', po: '7700122000', t: 'Condenser coil cleaning', cat: 'SERVICE', loc: 'PUNE', ind: 'MR. R. KULKARNI', inv: '49', idt: '2026-11-27', amt: 31900, paid: true, work: true, dc: 'DC-82' }
  ];
  var QUO = [
    { id: 1, f: 'N', no: 62, t: 'UNIT 2 - COLD STORAGE PARTITION WORK', type: 'FURNITURE', ind: 'MR. P. SHINDE', loc: 'UNIT 2', dc: null, amt: 130500, po: null, poAmt: null, inv: null, done: false, paid: false },
    { id: 2, f: 'N', no: 61, t: 'UNIT 1 - CHILLER 2 COMPRESSOR OVERHAUL', type: 'SERVICE', ind: 'MR. R. KULKARNI', loc: 'UNIT 1', dc: null, amt: 185000, po: '4600998811', poAmt: 185000, inv: null, done: false, paid: false },
    { id: 3, f: 'N', no: 58, t: 'UNIT 1 - LAB TABLE DRAWER REPAIR', type: 'FURNITURE', ind: 'MR. S. DESHPANDE', loc: 'UNIT 1', dc: 'DC-311', amt: 14101, po: '4601605227', poAmt: 14101, inv: '124', done: true, paid: false },
    { id: 4, f: 'N', no: 55, t: 'PLANT - REFRIGERANT GAS R-407 30 KG', type: 'GAS', ind: 'MR. K. JADHAV', loc: 'PLANT', dc: null, amt: 42000, po: '4200025758', poAmt: 42000, inv: null, done: false, paid: false },
    { id: 5, f: 'N', no: 52, t: 'UNIT 3 - AHU FILTER REPLACEMENT', type: 'SERVICE', ind: 'MR. S. DESHPANDE', loc: 'UNIT 3', dc: 'DC-296', amt: 18400, po: '4601604100', poAmt: 18400, inv: '114', done: true, paid: true },
    { id: 6, f: 'A', no: 66, t: 'BLOCK B - COOLING TOWER MOTOR REWIND', type: 'SERVICE', ind: 'MR. P. SHINDE', loc: 'BLOCK B', dc: 'DC-88', amt: 74281, po: '7700123456', poAmt: 74281, inv: '52', done: true, paid: false },
    { id: 7, f: 'A', no: 64, t: 'BLOCK A - COLD ROOM PANEL REPAIR', type: 'FURNITURE', ind: 'MR. K. JADHAV', loc: 'BLOCK A', dc: 'DC-86', amt: 74281, po: '7700123111', poAmt: 74281, inv: '51', done: true, paid: false },
    { id: 8, f: 'A', no: 63, t: 'BLOCK A - DUCT FABRICATION', type: 'OTHER', ind: 'MR. R. KULKARNI', loc: 'BLOCK A', dc: null, amt: 96400, po: null, poAmt: null, inv: null, done: false, paid: false },
    { id: 9, f: 'A', no: 60, t: 'BLOCK C - CONDENSER COIL CLEANING', type: 'SERVICE', ind: 'MR. R. KULKARNI', loc: 'BLOCK C', dc: 'DC-82', amt: 31900, po: '7700122000', poAmt: 31900, inv: '49', done: true, paid: true },
    { id: 10, f: 'A', no: 59, t: 'BLOCK C - EMERGENCY CHILLER SERVICE', type: 'SERVICE', ind: 'MR. P. SHINDE', loc: 'BLOCK C', dc: null, amt: 48000, po: null, poAmt: null, inv: null, done: false, paid: false }
  ];
  var CUSTOMERS = ['ARCLINE FORGE', 'BLUEPEAK LABS', 'KESTREL CORP', 'ORION PACKS'];
  var LOCS = ['BLOCK A', 'BLOCK B', 'BLOCK C', 'PLANT', 'UNIT 1', 'UNIT 2', 'UNIT 3'];
  var USERS = [
    { n: 'Rohan Joshi', e: 'rohan@example.com', r: 'Admin', s: 'Today, 9:42 AM' },
    { n: 'Meera Nair', e: 'meera@example.com', r: 'Viewer', s: 'Yesterday, 5:10 PM' },
    { n: 'Sameer Khan', e: 'sameer@example.com', r: 'Viewer', s: '8 Dec, 11:25 AM' }
  ];

  /* ---------- helpers ---------- */
  var sum = function (a, fn) { return a.reduce(function (s, x) { return s + (fn(x) || 0); }, 0); };
  var inr = function (n) { return n == null ? '—' : '₹' + Math.round(n).toLocaleString('en-IN'); };
  var inr2 = function (n) { return n == null ? '—' : '₹' + n.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); };
  var short = function (n) { return n >= 100000 ? '₹' + (n / 100000).toFixed(1).replace(/\.0$/, '') + 'L' : n >= 1000 ? '₹' + (n / 1000).toFixed(1).replace(/\.0$/, '') + 'K' : '₹' + n; };
  var fdate = function (s) { return new Date(s + 'T00:00:00').toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' }); };
  var firm = function (id) { return FIRMS.filter(function (f) { return f.id === id; })[0]; };
  var chip = function (t, c) { return '<span class="chip ' + (c || '') + '">' + t + '</span>'; };
  var P = {
    dash: '<path d="M4 4h7v9H4zM13 4h7v5h-7zM13 11h7v9h-7zM4 15h7v5H4z"/>',
    ord: '<path d="M4 4h16v4H4zM5 8h14v12H5zM10 12h4"/>',
    quo: '<path d="M6 3h9l4 4v14H6zM14 3v5h5M9 13h7M9 17h5"/>',
    firm: '<path d="M3 21V8l7-4v17M10 21V11l11-3v13M6 11v.01M6 15v.01M14 14v.01M14 18v.01"/>',
    files: '<path d="M3 7h6l2 2h10v10H3z"/>',
    users: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.6-3.4 3.2-5.5 6.5-5.5s5.9 2.1 6.5 5.5M16 5a3.5 3.5 0 0 1 0 6.5M18 14.8c1.8.7 3 2.4 3.5 5.2"/>',
    up: '<path d="M6 3h9l4 4v14H6zM14 3v5h5M12 17v-5m0 0-2 2m2-2 2 2"/>',
    bank: '<path d="M3 10 12 4l9 6M5 10v8M9 10v8M15 10v8M19 10v8M3 20h18"/>',
    clock: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    hour: '<path d="M7 3h10M7 21h10M8 3c0 5 8 5 8 9s-8 4-8 9M16 3c0 5-8 5-8 9"/>',
    check: '<circle cx="12" cy="12" r="8.5"/><path d="m8 12 3 3 5-6"/>',
    cog: '<circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1"/>',
    out: '<path d="M9 4H5v16h4M16 8l4 4-4 4M20 12H9"/>',
    chev: '<path d="m9 6 6 6-6 6"/>',
    dl: '<path d="M12 4v11m0 0-4-4m4 4 4-4M5 20h14"/>',
    eye: '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8v.01"/>',
    close: '<path d="M6 6l12 12M18 6 6 18"/>',
    gear: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>'
  };
  var ic = function (k, s) { return '<svg width="' + (s || 18) + '" height="' + (s || 18) + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + P[k] + '</svg>'; };
  var oStat = function (o) { return !o.inv ? [chip('Not invoiced')] : [chip(o.paid ? 'Paid' : 'Unpaid', o.paid ? 'c-ok' : 'c-bad')].concat(o.work ? [chip('Work done', 'c-ok')] : []); };
  var qStat = function (q) { var a = [chip(q.po ? 'PO received' : 'Awaiting PO', q.po ? 'c-ok' : 'c-warn'), chip(q.done ? 'Completed' : 'Not completed', q.done ? 'c-ok' : '')]; if (q.po && q.inv) a.push(chip(q.paid ? 'Paid' : 'Unpaid', q.paid ? 'c-ok' : 'c-bad')); return a; };
  var greet = function () { var h = new Date().getHours(); return h < 12 ? 'Good morning' : h < 17 ? 'Good afternoon' : 'Good evening'; };
  var today = function () { return new Date().toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' }).replace(/,?\s(\d)/, ', $1'); };

  /* ---------- state ---------- */
  function fresh() { return { screen: 'dash', firm: 'N', dash: 'all', of: 'all', os: '', oc: '', ov: '', osort: -1, qf: 'all', qs: '', ql: '', qsort: -1 }; }
  var S = fresh();

  /* ---------- pieces ---------- */
  function tile(cls, icon, value, label, sub, extra, attrs) {
    var tag = attrs ? 'button' : 'div';
    return '<' + tag + ' class="tile' + (attrs && attrs.on ? ' on' : '') + '"' + (attrs ? ' ' + attrs.attr : '') + '><div class="ic ' + cls + '">' + ic(icon, 22) + '</div><div style="min-width:0"><b>' + value + '</b><span>' + label + '</span>' + (extra || '') + '<u>' + (sub || '&nbsp;') + '</u></div></' + tag + '>';
  }
  function head(crumb, title, sub, acts) {
    return (crumb ? '<div class="crumb">' + ic('firm', 13) + crumb + '</div>' : '') + '<div class="hd"><div><h3>' + title + '</h3><p>' + sub + '</p></div><div class="acts">' + (acts || '') + '</div></div>';
  }
  var ro = function (icon, label, g) { return '<button class="bt' + (g ? ' g' : '') + '" data-ro="1">' + (icon ? ic(icon, 16) : '') + label + '</button>'; };

  function sidebar() {
    var h = '<div class="br"><i>DV</i><div><b>Demo Ventures</b><small>Chiller Repair &amp; Payments</small></div></div>';
    h += '<h6>Overview</h6>' + nv('dash', 'Dashboard', 'dash');
    FIRMS.forEach(function (f) {
      h += '<h6>' + f.name + '</h6>' + nv('ord', 'Orders', 'ord', f) + nv('quo', 'Quotations', 'quo', f);
    });
    h += '<h6>Records</h6>' + nv('firms', 'Firms', 'firm') + nv('files', 'Data files', 'files') + '<h6>Admin</h6>' + nv('users', 'Users', 'users');
    h += '<div class="us"><i>RJ</i><div><b>Rohan Joshi</b><small>Admin</small></div>' + ic('out', 18) + '</div>';
    return h;
  }
  function nv(screen, label, icon, f) {
    var on = S.screen === screen && (!f || S.firm === f.id);
    return '<button class="nv' + (on ? ' on' : '') + '" data-go="' + screen + '"' + (f ? ' data-firm="' + f.id + '" data-m="' + f.mob + '"' : '') + '>' + ic(icon) + label + '</button>';
  }
  function topbar() {
    return '<div class="tb"><div class="t"><i>' + ic('dash', 18) + '</i><span>Chiller Repair &amp; Payment System</span></div><div class="r"><button class="gear" data-ro="1" aria-label="Settings">' + ic('gear', 16) + '</button><span class="dt">' + today() + '</span><button class="bt g" data-ro="1">' + ic('up', 16) + 'Upload Excel</button></div></div>';
  }

  /* ---------- dashboard ---------- */
  function dash() {
    var fs = S.dash === 'all' ? FIRMS : [firm(S.dash)];
    var O = ORD.filter(function (o) { return S.dash === 'all' || o.f === S.dash; });
    var Q = QUO.filter(function (q) { return S.dash === 'all' || q.f === S.dash; });
    var inv = O.filter(function (o) { return o.inv; }), rec = inv.filter(function (o) { return o.paid; });
    var tot = sum(inv, function (o) { return o.amt; }), got = sum(rec, function (o) { return o.amt; }), out = tot - got;
    var open = Q.filter(function (q) { return !q.done; }).length, aw = Q.filter(function (q) { return !q.po; }).length, dn = Q.length - open;
    var pct = tot ? Math.round(got / tot * 100) : 0;
    var seg = '<div class="seg" role="group" aria-label="Firm">' + [{ id: 'all', n: 'All firms' }].concat(FIRMS.map(function (f) { return { id: f.id, n: f.name.replace(' COOLING SYSTEMS & ENT', ' COOLING').replace('ENTERPRISES', 'ENT.') }; })).map(function (f) { return '<button data-dash="' + f.id + '"' + (S.dash === f.id ? ' class="on"' : '') + '>' + f.n + '</button>'; }).join('') + '</div>';
    var h = '<div class="hd"><div><h3>' + greet() + ', Rohan</h3><p>Here\'s where your billing stands today. <em>Data from Quotation Summary.xlsx, uploaded 1 Dec, 4:15 PM.</em></p></div>' + seg + '</div>';
    h += '<div class="tiles">' +
      tile('bg-b', 'ord', inr(tot), 'Total invoiced', inv.length + ' invoices · ' + O.length + ' orders') +
      tile('bg-g', 'bank', inr(got), 'Received in bank', '', '<div class="pbar"><i><s style="width:' + pct + '%"></s></i><em>' + pct + '%</em></div>') +
      tile('bg-o', 'clock', inr(out), 'Outstanding', (inv.length - rec.length) + ' invoices not yet paid') +
      tile('bg-v', 'quo', String(open), 'Open quotations', dn + ' completed · ' + aw + ' awaiting PO') + '</div>';
    h += '<h4 class="sh">Payments by firm</h4><div class="two">' + fs.map(function (f) {
      var fo = inv.filter(function (o) { return o.f === f.id; }), ft = sum(fo, function (o) { return o.amt; }), fr = sum(fo.filter(function (o) { return o.paid; }), function (o) { return o.amt; });
      var by = {}; fo.forEach(function (o) { var b = by[o.v] || (by[o.v] = { v: o.v, c: o.c, n: 0, t: 0, r: 0 }); b.n++; b.t += o.amt; if (o.paid) b.r += o.amt; });
      return '<div class="card"><div class="ch"><i>' + ic('firm', 16) + '</i>' + f.name + '</div><div class="kv"><div><small>Invoiced</small><b>' + inr(ft) + '</b></div><div><small>Received</small><b>' + inr(fr) + '</b></div><div><small>Outstanding</small><b class="o">' + inr(ft - fr) + '</b></div></div>' +
        '<div class="pay h"><span>Vendor code</span><span>Invoiced</span><span>Received</span><span>Outstanding</span></div>' +
        Object.keys(by).map(function (k) { var b = by[k]; return '<div class="pay"><span><b>' + b.v + '</b><small>' + b.c + ' · ' + b.n + ' invoice' + (b.n > 1 ? 's' : '') + '</small></span><span>' + inr2(b.t) + '</span><span>' + inr2(b.r) + '</span><span class="o">' + inr2(b.t - b.r) + '</span></div>'; }).join('') + '</div>';
    }).join('') + '</div>';
    var byc = {}; inv.forEach(function (o) { var b = byc[o.c] || (byc[o.c] = { c: o.c, r: 0, o: 0 }); if (o.paid) b.r += o.amt; else b.o += o.amt; });
    var rows = Object.keys(byc).map(function (k) { return byc[k]; }).sort(function (a, b) { return (b.r + b.o) - (a.r + a.o); });
    var top = Math.max(50000, Math.ceil((rows.length ? rows[0].r + rows[0].o : 1) / 50000) * 50000);
    h += '<div class="split"><div><h4 class="sh">Payments by customer</h4><div class="card chart"><div class="lg"><span><i style="background:var(--blue)"></i>Received</span><span><i style="background:var(--org)"></i>Outstanding</span></div>' +
      rows.map(function (r, i) { return '<div class="cr"><span>' + r.c + '</span><div class="tr"><i class="r" style="width:' + (r.r / top * 100) + '%;animation-delay:' + i * .07 + 's"></i><i class="o" style="width:' + (r.o / top * 100) + '%;animation-delay:' + i * .07 + 's"></i></div></div>'; }).join('') +
      '<div class="ax"><span></span><div>' + [0, 1, 2, 3, 4].map(function (i) { return '<span>' + (i ? short(top / 4 * i) : '₹0') + '</span>'; }).join('') + '</div></div></div></div>' +
      '<div><h4 class="sh">Quick links</h4><div class="card"><button class="ql" data-ro="1"><i style="background:var(--gs);color:var(--g)">' + ic('up', 17) + '</i><span>Upload Excel sheet<small>PO summary or quotations</small></span>' + ic('chev', 16).replace('<svg', '<svg class="c"') + '</button>' +
      fs.map(function (f) {
        return '<button class="ql" data-go="ord" data-firm="' + f.id + '" data-of="unpaid"><i style="background:#FCE7E1;color:var(--org)">' + ic('bank', 17) + '</i><span>' + f.name + ': unpaid<small>Invoices to chase</small></span>' + ic('chev', 16).replace('<svg', '<svg class="c"') + '</button>' +
          '<button class="ql" data-go="quo" data-firm="' + f.id + '" data-qf="open"><i style="background:#E8E5FA;color:var(--vio)">' + ic('quo', 17) + '</i><span>' + f.name + ': quotes awaiting PO<small>Follow up with indentors</small></span>' + ic('chev', 16).replace('<svg', '<svg class="c"') + '</button>';
      }).join('') + '</div></div></div>';
    return h;
  }

  /* ---------- orders ---------- */
  function orders() {
    var f = firm(S.firm), all = ORD.filter(function (o) { return o.f === S.firm; });
    var T = function (k) { return k === 'all' ? all : k === 'bill' ? all.filter(function (o) { return !o.inv; }) : k === 'unpaid' ? all.filter(function (o) { return o.inv && !o.paid; }) : all.filter(function (o) { return o.paid; }); };
    var q = S.os.toLowerCase();
    var rows = T(S.of).filter(function (o) { return !S.oc || o.c === S.oc; }).filter(function (o) { return !S.ov || o.v === S.ov; })
      .filter(function (o) { return !q || [o.t, o.po, o.v, o.c, o.inv || '', o.loc, o.ind, o.cat].join(' ').toLowerCase().indexOf(q) > -1; })
      .sort(function (a, b) { return (a.d < b.d ? -1 : a.d > b.d ? 1 : 0) * S.osort; });
    var vendors = []; all.forEach(function (o) { if (vendors.indexOf(o.v) < 0) vendors.push(o.v); });
    var tiles = [['all', 'All orders', 'bg-g', 'ord'], ['bill', 'To bill', 'bg-b', 'quo'], ['unpaid', 'Unpaid', 'bg-o', 'bank'], ['paid', 'Paid', 'bg-t', 'bank']];
    return head(f.name, 'Orders', 'Every PO line of ' + f.name + ', from the Excel sheets and typed in here. Click a row to see its full status.', ro('dl', 'Export Excel') + ro('', 'Columns') + ro('', '+ New order', 1)) +
      '<div class="tiles">' + tiles.map(function (t) { var rs = T(t[0]); return tile(t[2], t[3], String(rs.length), t[1], t[0] === 'unpaid' || t[0] === 'paid' ? inr(sum(rs, function (o) { return o.amt; })) : '', '', { on: S.of === t[0], attr: 'data-of="' + t[0] + '"' }); }).join('') + '</div>' +
      '<div class="card" style="margin-top:18px"><div class="fb"><input class="in" data-f="os" value="' + S.os.replace(/"/g, '&quot;') + '" placeholder="Search description, PO, vendor code…" aria-label="Search orders">' +
      '<select class="sl" data-f="oc" aria-label="Customer"><option value="">All customers</option>' + CUSTOMERS.map(function (c) { return '<option' + (S.oc === c ? ' selected' : '') + '>' + c + '</option>'; }).join('') + '</select>' +
      '<select class="sl" data-f="ov" aria-label="Vendor code"><option value="">All vendor codes</option>' + vendors.map(function (c) { return '<option' + (S.ov === c ? ' selected' : '') + '>' + c + '</option>'; }).join('') + '</select>' +
      '<select class="sl" data-f="of" aria-label="Status">' + [['all', 'Any status'], ['bill', 'Not invoiced'], ['unpaid', 'Unpaid'], ['paid', 'Paid']].map(function (s) { return '<option value="' + s[0] + '"' + (S.of === s[0] ? ' selected' : '') + '>' + s[1] + '</option>'; }).join('') + '</select></div>' +
      '<div class="tw"><table><thead><tr><th class="so" data-so="o">Order date ' + (S.osort < 0 ? '↓' : '↑') + '</th><th>Customer</th><th>Vendor code</th><th>PO number</th><th>Description</th><th>DPM</th><th>Invoice</th><th class="rt">Amount</th><th>Status</th></tr></thead><tbody>' +
      (rows.length ? rows.map(function (o) { return '<tr data-o="' + o.id + '" tabindex="0"><td style="white-space:nowrap">' + fdate(o.d) + '</td><td>' + o.c + '</td><td class="mono">' + o.v + '</td><td class="mono">' + o.po + '</td><td style="min-width:240px">' + o.t + '<small>' + o.cat + ' · ' + o.loc + ' · ' + o.ind + '</small></td><td>—</td><td>' + (o.inv ? '#' + o.inv + '<small>' + fdate(o.idt) + '</small>' : '—') + '</td><td class="rt">' + inr2(o.amt) + '</td><td><div class="stk">' + oStat(o).join('') + '</div></td></tr>'; }).join('') : '<tr><td colspan="9" class="empty">No orders match these filters.</td></tr>') +
      '</tbody></table></div><div class="ft"><span>' + rows.length + ' of ' + all.length + ' orders</span><span>Total: <b>' + inr2(sum(rows, function (o) { return o.amt; })) + '</b></span></div></div>';
  }

  /* ---------- quotations ---------- */
  function quotes() {
    var f = firm(S.firm), all = QUO.filter(function (x) { return x.f === S.firm; });
    var T = function (k) { return k === 'all' ? all : k === 'open' ? all.filter(function (x) { return !x.po; }) : k === 'won' ? all.filter(function (x) { return x.po; }) : k === 'done' ? all.filter(function (x) { return x.done; }) : k === 'notdone' ? all.filter(function (x) { return !x.done; }) : all.filter(function (x) { return x.paid; }); };
    var q = S.qs.toLowerCase();
    var rows = T(S.qf).filter(function (x) { return !S.ql || x.loc === S.ql; })
      .filter(function (x) { return !q || [x.t, x.no, x.ind, x.po || '', x.type, x.loc].join(' ').toLowerCase().indexOf(q) > -1; })
      .sort(function (a, b) { return (a.no - b.no) * S.qsort; });
    var tiles = [['all', 'All quotations', 'bg-v', 'quo'], ['open', 'Awaiting PO', 'bg-a', 'hour'], ['won', 'PO received', 'bg-g', 'check'], ['done', 'Work completed', 'bg-b', 'users']];
    return head(f.name, 'Quotations', 'Quotes ' + f.name + ' sent to customers, and whether each one turned into a PO. Click a row to see its status.', ro('dl', 'Export Excel') + ro('', 'Locations') + ro('', 'Columns') + ro('', '+ New quotation', 1)) +
      '<div class="tiles">' + tiles.map(function (t) { var rs = T(t[0]); return tile(t[2], t[3], String(rs.length), t[1], inr(sum(rs, function (x) { return t[0] === 'won' || t[0] === 'done' ? (x.poAmt || x.amt) : x.amt; })), '', { on: S.qf === t[0], attr: 'data-qf="' + t[0] + '"' }); }).join('') + '</div>' +
      '<div class="card" style="margin-top:18px"><div class="fb"><input class="in" data-f="qs" value="' + S.qs.replace(/"/g, '&quot;') + '" placeholder="Search work, quote no., indentor…" aria-label="Search quotations">' +
      '<select class="sl" data-f="ql" aria-label="Location"><option value="">All locations</option>' + LOCS.map(function (c) { return '<option' + (S.ql === c ? ' selected' : '') + '>' + c + '</option>'; }).join('') + '</select>' +
      '<select class="sl" data-f="qf" aria-label="Status">' + [['all', 'Any status'], ['open', 'Awaiting PO'], ['won', 'PO received'], ['done', 'Work completed'], ['notdone', 'Work not completed'], ['paid', 'Payment received']].map(function (s) { return '<option value="' + s[0] + '"' + (S.qf === s[0] ? ' selected' : '') + '>' + s[1] + '</option>'; }).join('') + '</select></div>' +
      '<div class="tw"><table><thead><tr><th class="so" data-so="q">Quote ' + (S.qsort < 0 ? '↓' : '↑') + '</th><th>PO</th><th>Work</th><th>Location</th><th>DC</th><th class="rt">Quoted</th><th>Invoice</th><th>Status</th></tr></thead><tbody>' +
      (rows.length ? rows.map(function (x) { return '<tr data-q="' + x.id + '" tabindex="0"><td style="font-weight:600">#' + x.no + '</td><td class="mono">' + (x.po ? x.po + '<small style="font-family:Geist,sans-serif">' + inr2(x.poAmt) + '</small>' : '—') + '</td><td style="min-width:260px"><b style="font-weight:600">' + x.t + '</b><small>' + x.type + ' · ' + x.ind + '</small></td><td>' + x.loc + '</td><td>' + (x.dc || '—') + '</td><td class="rt">' + inr2(x.amt) + '</td><td>' + (x.inv || '—') + '</td><td><div class="stk">' + qStat(x).join('') + '</div></td></tr>'; }).join('') : '<tr><td colspan="8" class="empty">No quotations match these filters.</td></tr>') +
      '</tbody></table></div><div class="ft"><span>' + rows.length + ' of ' + all.length + ' quotations</span><span>Quoted: <b>' + inr2(sum(rows, function (x) { return x.amt; })) + '</b> · PO value: <b>' + inr2(sum(rows, function (x) { return x.poAmt; })) + '</b></span></div></div>';
  }

  /* ---------- firms / files / users ---------- */
  function firms() {
    return head('', 'Firms', 'The businesses you run. Each firm\'s orders, quotations and uploaded files are kept separately.', ro('firm', 'Add firm', 1)) +
      '<div class="fcs">' + FIRMS.map(function (f) {
        var O = ORD.filter(function (o) { return o.f === f.id; }), Q = QUO.filter(function (q) { return q.f === f.id; }), inv = O.filter(function (o) { return o.inv; });
        var t = sum(inv, function (o) { return o.amt; }), out = sum(inv.filter(function (o) { return !o.paid; }), function (o) { return o.amt; });
        return '<div class="card"><div class="fch"><i>' + f.ini + '</i><div><b>' + f.name + '</b><small>Last upload ' + (f.id === 'N' ? '21 Nov' : '1 Dec') + ' 2026</small></div></div>' +
          '<div class="st4"><div><b>' + O.length + '</b><small>Orders</small></div><div><b>' + Q.length + '</b><small>Quotations</small></div><div><b>' + short(t) + '</b><small>Invoiced</small></div><div class="o"><b>' + short(out) + '</b><small>Outstanding</small></div></div>' +
          '<div class="meta"><div><span>GSTIN</span>—</div><div><span>Contact</span>—</div><div><span>Phone</span>—</div><div><span>Email</span>—</div><div><span>Address</span>—</div></div>' +
          '<div class="fa"><button class="bt sm" data-go="ord" data-firm="' + f.id + '">Orders</button><button class="bt sm" data-go="quo" data-firm="' + f.id + '">Quotations</button><button class="bt sm" data-go="dash" data-dash="' + f.id + '">Dashboard</button><span style="flex:1"></span><button class="bt sm" data-ro="1">Edit</button><button class="bt sm" data-ro="1">Archive</button></div></div>';
      }).join('') + '</div>';
  }
  function files() {
    return head('', 'Data files', 'Which months are loaded for each firm, and which Excel files they came from.', '') +
      '<div class="info">' + ic('info', 18) + '<span>Each firm\'s backup is one Excel file with all its orders and quotations (one sheet per month, in your usual columns). To restore it, upload it for the same firm like any other Excel file.</span></div>' +
      FIRMS.map(function (f) {
        var O = ORD.filter(function (o) { return o.f === f.id; }).length, Q = QUO.filter(function (q) { return q.f === f.id; }).length;
        return '<div class="fh"><h4>' + ic('firm', 18) + f.name + '</h4>' + ro('dl', 'Download backup') + '</div><div class="mo">' +
          '<div class="card moc"><i class="bg-g">' + ic('ord', 20) + '</i><div><b>December 2026</b><small>' + O + ' orders</small><p>No Excel file, only rows entered in the app</p></div></div>' +
          '<div class="card moc"><i class="bg-v">' + ic('quo', 20) + '</i><div><b>Quotations FY 2026-27</b><small>' + Q + ' quotations</small><p>Quotation Summary new format.xlsx</p></div></div></div>';
      }).join('') +
      '<h4 class="sh">Uploaded files</h4><div class="card"><div class="tw"><table><thead><tr><th>File</th><th>Firm</th><th>Data it provides</th><th class="rt">Actions</th></tr></thead><tbody>' +
      [['Quotation Summary new format.xlsx', '1 Dec 2026, 4:15 PM', FIRMS[1].name, chip('Quotes FY 2026-27 · 10', 'c-info')], ['Orders Nov 2026.xlsx', '21 Nov 2026, 11:02 AM', FIRMS[0].name, chip('Orders Nov 2026 · 6', 'c-ok')]].map(function (r) {
        return '<tr style="cursor:default"><td><b style="font-weight:600">' + r[0] + '</b><small>' + r[1] + '</small></td><td>' + r[2] + '</td><td>' + r[3] + '</td><td class="rt"><div class="acts" style="justify-content:flex-end"><button class="bt sm" data-ro="1">' + ic('eye', 15) + 'View</button><button class="bt sm" data-ro="1" aria-label="Download">' + ic('dl', 15) + '</button></div></td></tr>';
      }).join('') + '</tbody></table></div></div>';
  }
  function users() {
    return head('', 'Users', 'People who can sign in. Admins can edit and upload; viewers can only look.', ro('users', 'Add user', 1)) +
      '<div class="card" style="margin-top:20px"><div class="tw"><table><thead><tr><th>Name</th><th>Email</th><th>Role</th><th>Last sign-in</th></tr></thead><tbody>' +
      USERS.map(function (u) { return '<tr style="cursor:default"><td style="font-weight:600">' + u.n + '</td><td>' + u.e + '</td><td>' + chip(u.r, u.r === 'Admin' ? 'c-info' : '') + '</td><td>' + u.s + '</td></tr>'; }).join('') + '</tbody></table></div></div>';
  }
  function page() { return S.screen === 'dash' ? dash() : S.screen === 'ord' ? orders() : S.screen === 'quo' ? quotes() : S.screen === 'firms' ? firms() : S.screen === 'files' ? files() : users(); }

  /* ---------- drawer ---------- */
  function step(l, d, done) { return '<li class="' + (done ? 'done' : '') + '"><span class="d">' + (done ? '✓' : '') + '</span><div><b>' + l + '</b><small>' + d + '</small></div></li>'; }
  function orderDrawer(o) {
    return oStat(o).join(' ') + '<h4>' + o.t + '</h4><div style="color:var(--tx2)">' + o.c + ' · ' + o.loc + '</div><ul class="tl">' +
      step('PO received', o.po === 'NA' ? 'No PO number yet' : 'PO ' + o.po + ' · ' + fdate(o.d), o.po !== 'NA') +
      step('Delivery challan', o.dc ? o.dc + ', received back' : 'No DC', !!o.dc) +
      step('Work completed', o.work ? 'Done' : 'Not done yet', o.work) +
      step('Invoiced', o.inv ? 'Invoice #' + o.inv + ' · ' + inr2(o.amt) : 'Not invoiced yet', !!o.inv) +
      step('Payment received', o.paid ? 'Received in bank' : 'Not received', o.paid) + '</ul>';
  }
  function quoteDrawer(q) {
    return qStat(q).join(' ') + '<h4>Quote #' + q.no + '</h4><div style="color:var(--tx2)">' + q.t + '<br>' + q.type + ' · ' + q.ind + '</div><ul class="tl">' +
      step('Quotation sent', inr2(q.amt) + ' · ' + q.loc, true) +
      step('PO received', q.po ? 'PO ' + q.po + ' · ' + inr2(q.poAmt) : 'Waiting for the customer', !!q.po) +
      step('Work completed', q.done ? 'Done' : 'Not done yet', q.done) +
      step('Invoiced', q.inv ? 'Invoice #' + q.inv : 'Not invoiced yet', !!q.inv) +
      step('Payment received', q.paid ? 'Received in bank' : 'Not received', q.paid) + '</ul>';
  }

  /* ---------- mounting ---------- */
  function shell() {
    return '<div class="shell"><aside class="sd">' + sidebar() + '</aside><div class="mn">' + topbar() + '<div class="pg"><div class="pgi">' + page() + '</div></div><aside class="dr" aria-label="Details"></aside><div class="ts" role="status"></div></div></div>';
  }
  var heroRoot = document.getElementById('heroDash');
  if (heroRoot) { heroRoot.innerHTML = shell(); }

  var demo = document.getElementById('demo'), root = document.getElementById('demoApp'), lastFocus = null, tt;
  function $(s) { return root.querySelector(s); }
  function update(reset) {
    $('.sd').innerHTML = sidebar();
    $('.pgi').innerHTML = page();
    if (reset) { $('.pg').scrollTop = 0; closeDr(); }
  }
  function toast(m) { var t = $('.ts'); t.textContent = m; t.classList.add('on'); clearTimeout(tt); tt = setTimeout(function () { t.classList.remove('on'); }, 2600); }
  function openDr(html) { var d = $('.dr'); d.innerHTML = '<button class="xb x" aria-label="Close details">' + ic('close', 15) + '</button>' + html; d.classList.add('on'); d.querySelector('.x').focus(); }
  function closeDr() { var d = $('.dr'); if (d) d.classList.remove('on'); }
  function nav(el) {
    var d = el.dataset;
    if (d.go) { S.screen = d.go; if (d.firm) S.firm = d.firm; S.of = d.of || 'all'; S.qf = d.qf || 'all'; S.os = S.oc = S.ov = S.qs = S.ql = ''; }
    if (d.dash) S.dash = d.dash;
    update(true);
  }
  root.addEventListener('click', function (e) {
    var el = e.target.closest('[data-ro],[data-go],[data-dash],[data-of],[data-qf],[data-so],[data-o],[data-q],.x');
    if (!el || el.tagName === 'SELECT') return;
    if (el.classList.contains('x')) return closeDr();
    if (el.dataset.ro) return toast('The demo is read-only. Connect with me for full access.');
    if (el.dataset.go || el.dataset.dash) return nav(el);
    if (el.dataset.of) { S.of = el.dataset.of; return update(); }
    if (el.dataset.qf) { S.qf = el.dataset.qf; return update(); }
    if (el.dataset.so) { if (el.dataset.so === 'o') S.osort *= -1; else S.qsort *= -1; return update(); }
    if (el.dataset.o) return openDr(orderDrawer(ORD.filter(function (o) { return o.id == el.dataset.o; })[0]));
    if (el.dataset.q) return openDr(quoteDrawer(QUO.filter(function (q) { return q.id == el.dataset.q; })[0]));
  });
  root.addEventListener('keydown', function (e) { if (e.key === 'Enter' && e.target.matches('tr[tabindex]')) e.target.click(); });
  function onField(e) {
    var el = e.target.closest('[data-f]'); if (!el) return;
    S[el.dataset.f] = el.value;
    var pos = el.selectionStart, key = el.dataset.f, isText = el.tagName === 'INPUT';
    update();
    var n = root.querySelector('[data-f="' + key + '"]');
    if (n && isText) { n.focus(); try { n.setSelectionRange(pos, pos); } catch (x) { /* ignore */ } }
  }
  root.addEventListener('input', function (e) { if (e.target.tagName === 'INPUT') onField(e); });
  root.addEventListener('change', function (e) { if (e.target.tagName === 'SELECT') onField(e); });

  function openDemo() {
    lastFocus = document.activeElement; S = fresh(); root.innerHTML = shell();
    demo.classList.add('on'); demo.setAttribute('aria-hidden', 'false'); document.body.classList.add('lock');
    document.getElementById('demoClose').focus();
  }
  function closeDemo() {
    demo.classList.remove('on'); demo.setAttribute('aria-hidden', 'true'); document.body.classList.remove('lock');
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  document.querySelectorAll('[data-open-demo]').forEach(function (b) { b.addEventListener('click', openDemo); });
  document.getElementById('demoClose').addEventListener('click', closeDemo);
  document.getElementById('demoConnect').addEventListener('click', function () { closeDemo(); document.getElementById('connect').scrollIntoView({ behavior: 'smooth' }); });
  demo.addEventListener('click', function (e) { if (e.target === demo) closeDemo(); });
  document.addEventListener('keydown', function (e) {
    if (!demo.classList.contains('on')) return;
    if (e.key === 'Escape') { var d = $('.dr'); if (d && d.classList.contains('on')) closeDr(); else closeDemo(); }
    if (e.key === 'Tab') {
      var f = [].slice.call(demo.querySelectorAll('button,input,select,[tabindex="0"]')).filter(function (x) { return x.offsetParent !== null; });
      if (!f.length) return; var a = f[0], z = f[f.length - 1];
      if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); }
      else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
    }
  });
})();
