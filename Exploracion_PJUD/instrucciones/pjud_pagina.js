// Script de página para la Consulta de causas de la Oficina Judicial Virtual (OJV) del PJUD.
// Versión 6 (23 de Diciembre de 2026). Un bloqueo se informa como bloqueo aunque no haya formulario, un detalle a medio cargar da
// DETALLE_NO_CARGO y una Corte vacía da CORTE_NO_ENCONTRADA. Probado con node, falta en el PJUD (auditoría del 22 de Diciembre).
// Versión 5 (5 de Diciembre de 2026). Espera a que la tabla de folios tenga filas y no cambie antes de leerla (bitácora sección 29).
// Versión 4 (3 de Diciembre de 2026). Otros créditos con solo los 2 "Tenga presente" más recientes (bitácora sección 28).
// Versión 3 (2 de Diciembre de 2026). Agrega la lista de otros créditos (bitácora secciones 25 y 25b).
// Versión 2 (27 de Noviembre de 2026, corregida tras la prueba en frío, bitácora sección 18).
//
// Cómo se usa
// 1. Una sola vez, después de entrar a Consulta causas (indexN.php), se ejecuta este archivo
//    completo con javascript_tool. Deja cargadas dos funciones en la página y devuelve "cargado".
// 2. Por cada causa se ejecuta solo
//      await window.pjudCausa({CORTE: 'Santiago', TRIB: '4° Juzgado Civil de Santiago', ROL: '9050', ERA: '2023'})
//    con la Corte y el tribunal tal como vienen en el Excel. Devuelve un JSON.
// 3. Justo antes de abrir cada PDF se ejecuta
//      await window.pjudClic('4', 'Mandamiento', 1568)
//    con el folio y el comienzo de la descripción que trae el JSON, y el ancho del marco de la
//    última captura. Devuelve [x, y] para el clic.
// Si la página se recargó (volver a la portada), las funciones se pierden. Antes de cada causa
// se revisa con  typeof window.pjudCausa  y si no es "function" se vuelve a cargar este archivo.
//
// Reglas fijadas por Diego el 27 de Noviembre de 2026.
//   Ejecutivo y desposeimiento. Mandamiento más reciente del Apremio. Si una resolución
//   "Rectifica mandamiento" tiene fecha posterior a ese mandamiento, se abre esa resolución.
//   Si hubo rectificación, se devuelve también el mandamiento más antiguo en comparar.
//   Ley de Bancos. El escrito más reciente con liquidación o bases corregidas, si no hay,
//   "Propone bases de remate".
//   Otros procedimientos. No se abre documento.
//   Otros créditos (1 de Diciembre de 2026). En ejecutivo, desposeimiento y Ley de Bancos, en el mismo cuaderno
//   donde se lee el monto, devuelve en otros los 2 escritos "Tenga presente" más recientes y los folios cuyo nombre diga crédito,
//   valer, tercería o acumulación (la liquidación no entra), y en otros_cuadernos los cuadernos de tercería o
//   acumulación. El script no abre esos documentos. Los abre quien sigue las instrucciones, de a uno.
// No abre PDF, no descarga nada y no toca la pestaña Litigantes.

(() => {
  const sl = ms => new Promise(r => setTimeout(r, ms));
  const T = () => new Date().toLocaleTimeString('es-CL');
  // Limpia el texto devuelto. Sin esto la extensión a veces bloquea la salida por parecer datos de sesión.
  const S = x => String(x == null ? '' : x)
    .replace(/[^A-Za-z0-9ÁÉÍÓÚáéíóúñÑºª° /.,-]/g, ' ').replace(/\s+/g, ' ').trim();
  // Normaliza nombres ("4° Juzgado" del Excel contra "4º Juzgado" o "4 ° Juzgado" del PJUD).
  const N = x => String(x || '').normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/[°ºª]/g, ' ').replace(/\s+/g, ' ').trim().toLowerCase();
  const cap = () => [...document.querySelectorAll('iframe[src*="bframe"]')]
    .some(f => f.getBoundingClientRect().height > 100);
  const bloqueo = () => /requested URL was rejected|URL solicitada ha sido rechazada/i.test(document.body.innerText);
  const fecha = s => { const m = String(s).match(/(\d{2})\/(\d{2})\/(\d{4})/); return m ? +(m[3] + m[2] + m[1]) : 0; };
  const ch = (id, v) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('change', {bubbles: true})); };
  const dato = r => ({folio: S(r.cells[0].innerText), desc: S(r.cells[5].innerText).slice(0, 40), fecha: S(r.cells[6].innerText).slice(0, 10)});

  // Espera a que la tabla de folios del detalle tenga filas y que su cantidad no cambie durante 1 segundo, con un
  // tope de 20 segundos (versión 5, 5 de Diciembre de 2026). La página no muestra la palabra "Cargando" al cambiar
  // de cuaderno, y en C-7072-2024 la tabla quedó en 0 filas hasta los 4,77 s (bitácora sección 29).
  const filasDe = m => [...m.querySelectorAll('table tbody tr')].filter(r => r.cells.length >= 8);
  const esperarFilas = async m => {
    let n = -1, igual = 0;
    for (let i = 0; i < 80; i++) {
      await sl(250);
      if (cap() || bloqueo()) return -1;
      const k = filasDe(m).length;
      if (k > 0 && k === n) { igual++; if (igual >= 4) return k; } else { igual = 0; n = k; }
    }
    return filasDe(m).length;
  };

  // INICIO elegirOtros. Folios para Otros créditos (decisión de Diego del 3 de Diciembre de 2026). Todos los que digan
  // crédito, valer, tercería o acumulación (sin liquidación) y solo los 2 escritos "Tenga presente" más recientes.
  // La tabla viene de folio alto a folio bajo, así que los primeros son los más recientes.
  const elegirOtros = filas => {
    const OTROS = /cr[eé]dito|valer|tercer[ií]a|acumula/i;
    let tenga = 0;
    return filas.filter(r => {
      if (!/^\d+$/.test(r.cells[0].innerText.trim())) return false;
      const d = r.cells[5].innerText;
      if (/liquida/i.test(d)) return false;
      if (OTROS.test(d)) return true;
      if (/Escrito/i.test(r.cells[4].innerText) && /tenga presente/i.test(d) && tenga < 2) { tenga++; return true; }
      return false;
    });
  };
  // FIN elegirOtros

  // Busca el tribunal. Primero por nombre exacto (normalizado). Si no hay, por número del juzgado
  // más la ciudad, y solo si queda un único candidato. En ese caso marca aproximado.
  const buscarTribunal = (opciones, trib) => {
    const exacto = opciones.find(o => N(o.text) === N(trib));
    if (exacto) return {op: exacto, aproximado: false};
    const num = (N(trib).match(/^(\d+)\s/) || [])[1];
    const ciudad = (N(trib).match(/.* de ([a-z ]+)$/) || [])[1];
    if (!num || !ciudad) return {op: null, aproximado: false};
    const cand = opciones.filter(o => {
      const t = N(o.text);
      return t.startsWith(num + ' ') && t.endsWith(' de ' + ciudad) && t.includes('juzgado');
    });
    return cand.length === 1 ? {op: cand[0], aproximado: true} : {op: null, aproximado: false, candidatos: cand.map(o => S(o.text))};
  };

  window.pjudCausa = async P => {
    const RIT = 'C-' + P.ROL + '-' + P.ERA;
    // El orden importa. Lo esencial va primero porque la salida larga puede llegar cortada.
    const R = {estado: 'ok', rit: RIT, tipo: null, proc: null, objetivo: null, comparar: null, otros: null, otros_cuadernos: null, captcha: false, bloqueo: false};
    const fin = estado => { R.estado = estado; R.captcha = cap(); R.bloqueo = bloqueo(); return JSON.stringify(R); };
    R.pasos = [];

    for (let i = 0; i < 30 && !document.getElementById('competencia'); i++) await sl(500);
    if (cap() || bloqueo()) return fin('CAPTCHA_O_BLOQUEO_ANTES_DE_EMPEZAR');
    if (!document.getElementById('competencia')) return fin('SIN_FORMULARIO');
    if (!N(P.CORTE)) return fin('CORTE_NO_ENCONTRADA');

    // 1. Cerrar el detalle de la causa anterior, si quedó abierto.
    const mo = document.querySelector('#modalDetalleCivil');
    if (mo && getComputedStyle(mo).display !== 'none') {
      const b = [...mo.querySelectorAll('button')].find(b => /Cerrar/.test(b.innerText)) || mo.querySelector('.close');
      if (b) { b.click(); await sl(800); R.pasos.push('cerrar ' + T()); }
    }

    // 2. Formulario. Competencia Civil (3), Corte y tribunal por su nombre, libro C.
    R.pasos.push('form ' + T());
    if (document.getElementById('competencia').value !== '3') { ch('competencia', '3'); await sl(2500); }
    const co = document.getElementById('conCorte');
    const oc = [...co.options].find(o => o.value !== '0' && N(o.text).includes(N(P.CORTE)));
    if (!oc) { R.opciones = [...co.options].map(o => S(o.text)); return fin('CORTE_NO_ENCONTRADA'); }
    if (co.value !== oc.value) { ch('conCorte', oc.value); await sl(3000); R.pasos.push('corte ' + oc.value); }
    const tr = document.getElementById('conTribunal');
    const bt = buscarTribunal([...tr.options], P.TRIB);
    if (!bt.op) { R.opciones = bt.candidatos && bt.candidatos.length ? bt.candidatos : [...tr.options].map(o => S(o.text)); return fin('TRIBUNAL_NO_ENCONTRADO'); }
    R.tribunal_pjud = S(bt.op.text);
    R.tribunal_aproximado = bt.aproximado;
    ch('conTribunal', bt.op.value); await sl(1500);
    if (document.getElementById('conTipoCausa').value !== 'C') { ch('conTipoCausa', 'C'); await sl(1000); }
    document.getElementById('conRolCausa').value = P.ROL;
    document.getElementById('conEraCausa').value = P.ERA;
    await sl(1000);

    // 3. Buscar.
    let t = Date.now(); R.pasos.push('buscar ' + T());
    document.getElementById('btnConConsulta').click();
    let row;
    for (let i = 0; i < 40; i++) {
      await sl(500);
      if (cap() || bloqueo()) return fin('CAPTCHA_O_BLOQUEO_EN_BUSQUEDA');
      row = [...document.querySelectorAll('table tbody tr')].find(r => r.innerText.includes(RIT));
      if (row) break;
    }
    R.pasos.push('resultado ' + T() + ' ' + (Date.now() - t) / 1000 + 's');
    if (!row) return fin('SIN_RESULTADO');

    // 4. Abrir el detalle y leer el procedimiento.
    t = Date.now();
    row.querySelector('a').click();
    let m;
    for (let i = 0; i < 60; i++) {
      await sl(500);
      if (cap() || bloqueo()) return fin('CAPTCHA_O_BLOQUEO_EN_DETALLE');
      m = document.querySelector('#modalDetalleCivil');
      if (m && m.innerText.includes(RIT) && /Proc\./.test(m.innerText) && !/Cargando/.test(m.innerText)) break;
    }
    if (!m || !m.innerText.includes(RIT) || !/Proc\./.test(m.innerText)) return fin('DETALLE_NO_CARGO');
    const tx = m.innerText;
    R.proc = S((tx.match(/Proc\.:\s*([^\t\n]+)/) || [])[1]);
    R.etapa = S((tx.match(/Etapa:\s*([^\t\n]+)/) || [])[1]);
    const sel = m.querySelector('#selCuaderno');
    R.cuadernos = sel ? [...sel.options].map(o => S(o.text)) : [];
    R.pasos.push('detalle ' + T() + ' ' + (Date.now() - t) / 1000 + 's');

    const ejecutivo = /Ejecutivo|Desposeimiento/i.test(R.proc);
    const bancos = /Ley de Bancos/i.test(R.proc);
    R.tipo = ejecutivo ? 'EJECUTIVO' : (bancos ? 'LEY_DE_BANCOS' : 'OTRO');

    // 5. Cuaderno de Apremio para ejecutivo y desposeimiento.
    if (ejecutivo && sel) {
      const o = [...sel.options].find(o => /Apremio/i.test(o.text));
      if (!o) return fin('SIN_CUADERNO_APREMIO');
      t = Date.now();
      sel.value = o.value; sel.dispatchEvent(new Event('change', {bubbles: true}));
      await sl(1500);
      for (let i = 0; i < 30; i++) { await sl(500); if (!/Cargando/.test(m.innerText)) break; }
      R.pasos.push('apremio ' + T() + ' ' + (Date.now() - t) / 1000 + 's');
    }

    // Versión 5. La tabla se lee solo cuando ya tiene filas y no cambia. Si sigue vacía, no se concluye que falta el documento.
    if (R.tipo !== 'OTRO') {
      t = Date.now();
      const k = await esperarFilas(m);
      if (k < 0) return fin('CAPTCHA_O_BLOQUEO_EN_DETALLE');
      R.pasos.push('tabla ' + T() + ' ' + (Date.now() - t) / 1000 + 's ' + k + ' filas');
      if (k === 0) return fin('TABLA_NO_CARGO');
    }
    const filas = filasDe(m);
    R.filas = filas.length;

    if (R.tipo !== 'OTRO') {
      // Otros créditos. Solo filas con folio en número (así no entra nada de otras tablas del detalle).
      R.otros = elegirOtros(filas).map(dato);
      R.otros_cuadernos = R.cuadernos.filter(c => /tercer|acumul/i.test(c));
    }

    if (R.tipo === 'EJECUTIVO') {
      // La tabla viene de folio alto a folio bajo, así que el primero que aparece es el más reciente.
      const man = filas.filter(r => /^\s*Mandamiento\s*$/i.test(r.cells[5].innerText));
      const rect = filas.filter(r => /Rectifica mandamiento/i.test(r.cells[5].innerText));
      R.n_mandamientos = man.length; R.n_rectificaciones = rect.length;
      if (!man.length && !rect.length) return fin('SIN_MANDAMIENTO');
      let obj = man[0] || rect[0];
      if (man[0] && rect[0] && fecha(rect[0].cells[6].innerText) > fecha(man[0].cells[6].innerText)) obj = rect[0];
      R.objetivo = dato(obj);
      const antiguo = man.length ? man[man.length - 1] : null;
      if ((rect.length || man.length > 1) && antiguo && antiguo !== obj) R.comparar = dato(antiguo);
    } else if (R.tipo === 'LEY_DE_BANCOS') {
      const rel = filas.filter(r => /liquida|bases/i.test(r.cells[5].innerText));
      R.relevantes = rel.map(dato);
      const liq = rel.find(r => /liquida|corregid/i.test(r.cells[5].innerText) && !/Ordena liquidar/i.test(r.cells[5].innerText));
      const bases = rel.find(r => /Propone bases/i.test(r.cells[5].innerText));
      const obj = liq || bases;
      if (!obj) return fin('SIN_LIQUIDACION_NI_BASES');
      R.objetivo = dato(obj);
    } else {
      m.scrollTop = 0;
    }
    return fin('ok');
  };

  // Coordenadas de clic del ícono del documento de un folio, calculadas justo antes de abrirlo.
  window.pjudClic = async (folio, desc, ancho) => {
    const m = document.querySelector('#modalDetalleCivil');
    if (!m) return 'SIN_DETALLE';
    const filas = filasDe(m);
    const r = filas.find(r => S(r.cells[0].innerText) === String(folio) && S(r.cells[5].innerText).startsWith(String(desc || '')));
    if (!r) return 'FOLIO_NO_ENCONTRADO';
    r.scrollIntoView({block: 'center'});
    await sl(500);
    const ic = r.cells[1].querySelector('a,img,i,span,button') || r.cells[1];
    const b = ic.getBoundingClientRect();
    const F = innerWidth / (ancho || innerWidth);
    return JSON.stringify([Math.round((b.x + b.width / 2) / F), Math.round((b.y + b.height / 2) / F)]);
  };

  return 'cargado';
})()
