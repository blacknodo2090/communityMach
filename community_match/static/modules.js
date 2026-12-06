(() => {
  'use strict';
  const cl = new Intl.NumberFormat('es-CL');
  const money = v => new Intl.NumberFormat('es-CL',{style:'currency',currency:'CLP',maximumFractionDigits:0}).format(v);
  const esc = value => String(value).replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
  const fold = s => String(s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
  const root = () => document.querySelector('#view');
  const demo = 'Datos sintéticos de demostración';
  const layers = ['Población','Envejecimiento demográfico','Empleo y desempleo','Ingresos','Vulnerabilidad social','Actividad económica','Proveedores locales','Transporte y conectividad','Infraestructura','Servicios disponibles','Necesidades comunitarias','Oportunidades de inversión'];
  const sectors = [
    ['Cuidados','Residencia y atención diurna','Personas mayores','Servicios','Salud','Evaluar cupos y permisos sanitarios','Ampliar la oferta de cuidados','Ingresos potenciales por plazas de atención','centro de atención diurna',/mayor|residencia|envejec|geriatr|cuidado/],
    ['Abastecimiento','Red de proveedores locales','Pymes','Proveedores','Minería','Validar homologación y capacidad de suministro','Acceso de pymes a contratos locales','Ahorros potenciales en flete y aprovisionamiento','taller de mantenimiento',/miner|proveedor|compra|suministro|abastec/],
    ['Movilidad','Transporte de acercamiento','Trabajadores','Transporte','Logística','Confirmar horarios, demanda y permisos de transporte','Acceso de trabajadores a sus turnos','Ahorros potenciales por viajes compartidos','ruta de acercamiento',/transport|movilidad|logist|conectiv|bus|ruta/],
    ['Talento','Formación y bolsa de trabajo','Trabajadores','Capacitación','Educación','Verificar demanda laboral y requisitos de los cargos','Acceso a capacitación pertinente','Menor costo potencial de reclutamiento','programa de capacitación',/empleo|talento|trabaj|contrata|capacit|formacion/],
    ['Infraestructura','Equipamiento comunitario','Organizaciones vecinales','Infraestructura','Construcción','Verificar uso de suelo, titularidad y permisos','Mayor disponibilidad de espacios locales','Menor costo potencial por uso compartido','espacio comunitario',/infraestruct|espacio|construcc|equipamiento/],
    ['Emprendimiento','Circuito de emprendimientos','Pymes','Inversión','Comercio','Confirmar flujo de clientes y capital de trabajo','Acceso a nuevos canales de comercialización','Ventas potenciales en nuevos canales','feria de productores',/emprend|comerc|mercado|inver|ventas/]
  ];
  // Indicators and assessments are fictional. Coordinates identify settlements approximately.
  const rows = [
    ['Antofagasta','Antofagasta','Antofagasta',-23.65,-70.40,371000,12,9,790,20,72,82,80,12,7,1,[57,91,83,76,65,69],[78,36,42,55,60,68]],
    ['Calama','Antofagasta','El Loa',-22.45,-68.93,164000,11,8,820,19,63,78,72,11,6,1,[46,94,88,82,65,61],[74,29,34,43,56,68]],
    ['La Serena','Coquimbo','Elqui',-29.90,-71.25,226000,20,10,655,24,46,84,74,9,6,0,[91,61,75,78,68,84],[39,52,55,61,50,48]],
    ['Coquimbo','Coquimbo','Elqui',-29.95,-71.34,240000,17,10,620,31,51,75,68,14,8,2,[84,70,92,80,72,87],[44,48,32,51,51,49]],
    ['Valparaíso','Valparaíso','Valparaíso',-33.05,-71.62,282000,22,11,610,33,58,73,63,17,8,0,[97,75,85,87,88,83],[32,55,45,46,30,47]],
    ['Quillota','Valparaíso','Quillota',-32.88,-71.25,91000,21,8,605,29,34,78,70,8,5,0,[92,78,71,68,70,89],[38,51,42,58,51,37]],
    ['Santiago','Metropolitana de Santiago','Santiago',-33.45,-70.67,457000,14,8,765,21,110,94,91,20,10,5,[81,89,88,93,84,92],[83,75,80,74,78,82]],
    ['San Bernardo','Metropolitana de Santiago','Maipo',-33.59,-70.70,310000,13,10,625,34,67,80,76,15,9,2,[76,88,96,90,80,81],[48,40,28,44,46,47]],
    ['Rancagua',"Libertador B. O’Higgins",'Cachapoal',-34.17,-70.74,235000,16,9,680,27,55,82,79,10,6,3,[79,88,81,91,73,78],[50,36,47,39,51,53]],
    ['Talca','Maule','Talca',-35.43,-71.67,215000,19,9,595,30,43,79,75,12,7,0,[89,77,81,84,75,90],[36,49,48,52,45,43]],
    ['Concepción','Biobío','Concepción',-36.83,-73.05,228000,17,10,655,26,65,85,83,13,8,3,[83,86,82,93,75,88],[46,46,47,35,47,44]],
    ['Talcahuano','Biobío','Concepción',-36.72,-73.12,150000,18,11,620,31,49,76,74,11,6,4,[85,87,89,83,95,80],[43,34,38,49,29,48]],
    ['Temuco','La Araucanía','Cautín',-38.74,-72.59,280000,17,9,610,34,52,80,77,13,7,5,[85,80,82,87,78,95],[47,46,47,43,50,38]],
    ['Puerto Montt','Los Lagos','Llanquihue',-41.47,-72.94,252000,13,8,650,28,57,76,73,12,7,2,[74,89,93,84,80,86],[48,39,33,48,46,42]]
  ];
  const places = rows.map(([name,region,province,lat,lon,pop,older,unemp,income,vuln,vendors,access,infra,needs,invest,focus,demand,supply],i)=>({name,region,province,lat,lon,pop,older,unemp,income,vuln,vendors,access,infra,needs,invest,focus,demand,supply,services:Math.round(infra*.82),economy:Math.round((vendors/110*100+infra)/2),available:i%4!==2,blocked:i===11?4:i===1?0:-1,missing:i===12?0:i===5?1:-1}));
  const amounts=p=>[p.pop,p.older,p.unemp,p.income*1000,p.vuln,p.economy,p.vendors,p.access,p.infra,p.services,p.needs,p.invest];
  const unit=(v,i)=>i===3?money(v):cl.format(v)+([1,2,4].includes(i)?' %':[5,7,8,9].includes(i)?' / 100':'');
  const opt=(values,selected,all='Todas')=>(all==null?'':'<option value="">'+esc(all)+'</option>')+values.map(v=>'<option '+(v===selected?'selected':'')+'>'+esc(v)+'</option>').join('');
  const styles = document.createElement('style');
  styles.textContent = `
  .cm-mod{color:#102b3f;font-family:Inter,system-ui,sans-serif;max-width:1500px;margin:auto}.cm-mod *{box-sizing:border-box}.cm-mod h1{font-size:clamp(28px,4vw,43px);letter-spacing:-.055em;line-height:1.12;margin:6px 0 12px;color:#102b3f}.cm-mod h2{font-size:21px;line-height:1.2;letter-spacing:-.03em;margin:0 0 12px}.cm-mod h3{font-size:17px;margin:0 0 8px}.cm-mod p{line-height:1.55;margin:0 0 12px}.cm-mod small,.cm-caption{font-size:13px;color:#506673}.cm-head{margin-bottom:22px}.cm-kicker{font-size:12px;font-weight:750;letter-spacing:.13em;text-transform:uppercase;color:#087578}.cm-demo{display:inline-block;border:1px solid #c7ddd7;border-radius:20px;background:#f0faf5;color:#24634e;font-size:12px;font-weight:650;padding:5px 10px}.cm-card{border:1px solid #d9e2e5;background:white;border-radius:16px;padding:20px;box-shadow:0 4px 16px #102b3f07}.cm-split{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(255px,.8fr);gap:16px;align-items:start}.cm-grid,.cm-kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(170px,100%),1fr));gap:12px}.cm-mod label{display:grid;gap:5px;align-content:start;font-size:14px;font-weight:650;line-height:1.35;color:#244450}.cm-mod input:not([type=range]),.cm-mod select,.cm-mod textarea{width:100%;padding:10px;border:1px solid #b6c8cd;border-radius:8px;background:white;color:#102b3f;font:inherit;min-height:40px}.cm-mod textarea{resize:vertical}.cm-mod input[type=range]{width:100%;accent-color:#087f8c}.cm-btn,.cm-mod button.cm-pin{cursor:pointer}.cm-btn{border:0;color:white;background:#087b80;padding:10px 15px;border-radius:8px;font:600 14px/1.35 inherit;font-family:inherit;font-weight:650}.cm-btn.secondary{background:#e8f3f1;color:#095959}.cm-mod :focus-visible{outline:3px solid #e0903a;outline-offset:3px}.cm-mod details{margin:12px 0}.cm-mod summary{cursor:pointer;font-weight:650}.cm-gap{margin:16px 0}.cm-kpis>div{padding:13px;background:#eff6f5;border-radius:10px}.cm-kpis b{display:block;font-size:21px;letter-spacing:-.04em}.cm-map{background:#102b3f;color:white;position:relative;border-radius:13px;overflow:hidden}.cm-map svg{display:block;width:100%;height:390px}.cm-map svg [role=button]{cursor:pointer}.cm-maptools{display:flex;flex-wrap:wrap;gap:6px;padding:0 12px 12px}.cm-maptools button{background:#24495b;color:white;border:1px solid #477080;border-radius:7px;padding:6px 11px;cursor:pointer}.cm-list{display:grid;gap:12px}.cm-flex{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px}.cm-score{font-size:26px;color:#087676;font-weight:750}.cm-tag{display:inline-flex;border-radius:25px;background:#e9f4f0;color:#166346;padding:4px 9px;font-size:13px}.cm-mod ul{padding-left:20px}.cm-mod li{margin:5px 0}.cm-note{border-left:3px solid #29b378;padding:8px 12px;background:#edf7f2}.cm-full{grid-column:1/-1}.cm-chart{display:grid;gap:9px}.cm-bar{height:11px;background:#dce7e8;border-radius:5px}.cm-bar i{display:block;height:100%;border-radius:inherit;background:#087f8c}.cm-table{overflow:auto}.cm-mod table{border-collapse:collapse;width:100%;font-size:14px}.cm-mod th,.cm-mod td{padding:8px;text-align:left;border-bottom:1px solid #d8e5e4}.cm-mod svg text{font-family:inherit}.cm-mod .cm-shade{color:#516c77}.cm-mod .cm-warn{color:#853b21}.cm-mod .cm-pill{font-size:13px;font-weight:640;color:#275e68}.cm-mod button:hover{filter:brightness(.94)}@media(max-width:850px){.cm-split{grid-template-columns:1fr}.cm-map svg{height:330px}}@media(max-width:540px){.cm-card{padding:14px}.cm-grid,.cm-kpis{grid-template-columns:repeat(auto-fit,minmax(min(138px,100%),1fr))}}.cm-region{border-top:1px solid #d8e5e4;margin:0;padding:10px 0}.cm-region summary{display:flex;justify-content:space-between;gap:8px}.cm-mod ul.cm-cols{columns:4 170px;column-gap:24px;margin:10px 0 0}.cm-cols li{margin:0 0 6px;break-inside:avoid}@media(prefers-reduced-motion:reduce){.cm-mod *{scroll-behavior:auto}} `;
  document.head.append(styles);
  function head(label,title,desc){return '<section class="cm-mod"><header class="cm-head"><div class="cm-kicker">'+label+'</div><h1>'+title+'</h1><p>'+desc+'</p><span class="cm-demo">'+demo+'</span></header>';}
  const field = (title,id,inner) => '<label for="'+id+'">'+title+'<select id="'+id+'">'+inner+'</select></label>';
  const uniq = v => [...new Set(v)].sort((a,b)=>a.localeCompare(b,'es'));
  const $=id=>document.getElementById(id);
  let explorer={};
  function explore(settings={}){
    explorer={region:'',province:'',layer:0,industry:'',target:'',need:'',resource:'',socio:'',selected:settings.comuna||'Valparaíso',zoom:settings.comuna?3:1};
    const e=explorer;
    root().innerHTML=head('Inteligencia geográfica','Explorador territorial','Selecciona una comuna para conocer sus indicadores, necesidades y posibilidades de colaboración.')+
      '<div class="cm-card"><div class="cm-grid" id="cm-loc"></div><details><summary>Filtros territoriales avanzados</summary><div class="cm-grid cm-gap">'+
      field('Industria','cm-ind',opt(sectors.map(s=>s[4]),'', 'Todas las industrias'))+field('Población objetivo','cm-target',opt(uniq(sectors.map(s=>s[2])),''))+field('Tipo de necesidad','cm-need',opt(sectors.map(s=>s[3]),''))+field('Disponibilidad de recursos','cm-resource',opt(['Disponibles','Por confirmar'],''))+field('Vulnerabilidad social','cm-socio',opt(['Menos de 30 %','30 % o más'],''))+'</div></details></div><div class="cm-split cm-gap"><section class="cm-card"><div class="cm-flex"><h2>Mapa de Chile</h2><span class="cm-pill" id="cm-count"></span></div><div class="cm-map"><div id="cm-canvas"></div><div class="cm-maptools"><button id="cm-plus" aria-label="Acercar mapa">+</button><button id="cm-minus" aria-label="Alejar mapa">−</button><button id="cm-resetzoom">Vista nacional</button></div></div><p class="cm-caption">Cartografía esquemática · Chile continental · Coordenadas aproximadas. El radio del punto representa la intensidad de la capa seleccionada.</p></section><aside id="cm-place" class="cm-card" aria-live="polite"></aside></div></section>';
    for(const [id,key] of [['cm-ind','industry'],['cm-target','target'],['cm-need','need'],['cm-resource','resource'],['cm-socio','socio']]) $(id).onchange=ev=>{e[key]=ev.target.value;draw();};
    $('cm-plus').onclick=()=>{e.zoom=Math.min(20,e.zoom*1.8);draw();};$('cm-minus').onclick=()=>{e.zoom=Math.max(1,e.zoom/1.8);draw();};$('cm-resetzoom').onclick=()=>{e.zoom=1;draw();};
    function filters(){
      const region=places.filter(p=>!e.region||p.region===e.region),province=region.filter(p=>!e.province||p.province===e.province);
      $('cm-loc').innerHTML=field('Región','cm-region',opt(uniq(places.map(p=>p.region)),e.region))+field('Provincia','cm-prov',opt(uniq(region.map(p=>p.province)),e.province))+field('Comuna','cm-commune',opt(province.map(p=>p.name),e.selected,'Seleccionar comuna'))+field('Capa de información','cm-layer',opt(layers,layers[e.layer],null));
      $('cm-region').onchange=ev=>{e.region=ev.target.value;e.province='';e.zoom=e.region?3:1;draw();};
      $('cm-prov').onchange=ev=>{e.province=ev.target.value;e.zoom=e.province?5:1;draw();};
      $('cm-commune').onchange=ev=>{e.selected=ev.target.value;e.zoom=4;draw();};
      $('cm-layer').onchange=ev=>{e.layer=layers.indexOf(ev.target.value);draw();};
    }
    function draw(){
      const show=places.filter(p=>(!e.region||p.region===e.region)&&(!e.province||p.province===e.province)&&(!e.industry||sectors[p.focus][4]===e.industry)&&(!e.target||sectors[p.focus][2]===e.target)&&(!e.need||sectors[p.focus][3]===e.need)&&(!e.resource||(e.resource==='Disponibles')===p.available)&&(!e.socio||(e.socio==='30 % o más')===(p.vuln>=30)));
      const p=show.find(p=>p.name===e.selected)||show[0];e.selected=p?.name||'';filters();$('cm-count').textContent=show.length+' comunas visibles';
      // West coast and Andean border, generalized to a scale appropriate to the demonstration.
      const coast=[[-70.3,-18.3],[-70.2,-19.6],[-70.2,-20.3],[-70.1,-21.3],[-70.3,-22.2],[-70.5,-23.1],[-70.4,-24.2],[-70.5,-25.5],[-70.7,-26.3],[-71,-27.2],[-71.2,-28.4],[-71.4,-29.1],[-71.3,-30.0],[-71.7,-30.6],[-71.6,-32.1],[-71.4,-32.7],[-71.7,-33.1],[-71.6,-33.8],[-72,-34.7],[-72.6,-35.8],[-73.1,-36.7],[-73.7,-37.2],[-73.4,-38.2],[-73.5,-39.5],[-73.8,-40.4],[-73.9,-41.5],[-72.9,-41.6],[-72.7,-42.4],[-72.9,-43.6],[-73.3,-44.6],[-73.4,-45.4],[-74.2,-46.8],[-74.8,-48.3],[-75,-50.1],[-74.7,-51.5],[-73.2,-53.2],[-72,-53.8],[-70.8,-53.9]];
      const border=[[-68.6,-52.7],[-70,-52.2],[-71.9,-52],[-72.3,-50.7],[-73.4,-49.4],[-72.6,-48],[-71.7,-46.8],[-71.8,-45.7],[-71.2,-44.6],[-71.8,-43.4],[-71.8,-42.5],[-71.7,-41.2],[-71.7,-40.1],[-71.4,-39.5],[-70.9,-38.4],[-71.1,-37.6],[-70.7,-36.7],[-70.4,-35.8],[-70.1,-34.8],[-69.8,-34],[-70,-33],[-70.2,-32.3],[-69.9,-31.6],[-69.8,-30.6],[-69.8,-29.5],[-69.1,-28.5],[-68.4,-27.4],[-68.6,-26.2],[-68.4,-25.1],[-67.3,-24.1],[-67.1,-23],[-67.9,-22],[-68.2,-21],[-68.7,-20.4],[-68.5,-19.4],[-69.1,-18.1],[-69.6,-17.6]];
      const zoom=e.zoom,lat0=zoom===1?-35.8:(p?.lat??-33.5),lon0=zoom===1?-70.2:(p?.lon??-71.6),xy=(lon,lat)=>[300+(lon-lon0)*8.2*zoom,192-(lat-lat0)*10*zoom],points=arr=>arr.map(a=>xy(...a).join(',')).join(' ');
      const vals=show.map(p=>amounts(p)[e.layer]),max=Math.max(1,...vals);const markers=[...show.filter(x=>x!==p),...(p?[p]:[])].map(v=>{const [x,y]=xy(v.lon,v.lat);const sel=v===p,r=4+4*amounts(v)[e.layer]/max;return '<g data-place="'+esc(v.name)+'" aria-label="'+esc(v.name)+'" tabindex="0" role="button"><title>'+esc(v.name)+' · '+unit(amounts(v)[e.layer],e.layer)+'</title><circle cx="'+x+'" cy="'+y+'" r="'+(r+5)+'" fill="'+(sel?'#ffd881':'#59edce')+'" opacity=".17"/><circle cx="'+x+'" cy="'+y+'" r="'+r+'" stroke="#102b3f" stroke-width="1.5" fill="'+(sel?'#ffd881':'#53daba')+'"/>'+(sel?'<text x="'+(x+15)+'" y="'+(y-8)+'" style="paint-order:stroke;stroke:#102b3f;stroke-width:4px;fill:white;font-weight:bold">'+esc(v.name)+'</text>':'')+'</g>';}).join('');
      $('cm-canvas').innerHTML='<svg viewBox="0 0 600 390" role="group" aria-label="Mapa interactivo de comunas"><defs><pattern id="cm-graticule" width="50" height="40" patternUnits="userSpaceOnUse"><path d="M 50 0 H0 V40" fill="none" stroke="#335364" stroke-width=".7"/></pattern></defs><rect width="600" height="390" fill="url(#cm-graticule)"/><polygon points="'+points([...coast,...border])+'" fill="#23565e" stroke="#6eaca2" stroke-width="1.2"/><text x="30" y="215" fill="#85b2ba" font-size="14" letter-spacing="3">PACÍFICO</text><text x="475" y="310" fill="#85a2ad" font-size="12" letter-spacing="2">ARGENTINA</text><text x="545" y="32" fill="white" font-size="12">↑ N</text>'+markers+'</svg>';
      $('cm-canvas').querySelectorAll('[data-place]').forEach(g=>{const select=()=>{e.selected=g.dataset.place;draw();};g.onclick=select;g.onkeydown=ev=>{if(['Enter',' '].includes(ev.key)){ev.preventDefault();select();}};});
      if(!p){$('cm-place').innerHTML='<h2>Sin comunas coincidentes</h2><p>Prueba con menos filtros para ampliar la búsqueda.</p><button class="cm-btn" id="cm-clear">Limpiar filtros</button>';$('cm-clear').onclick=()=>explore();return;}
      const s=sectors[p.focus];
      $('cm-place').innerHTML='<div class="cm-kicker">'+esc(p.region)+'</div><h2>'+esc(p.name)+'</h2><p class="cm-caption">Provincia de '+esc(p.province)+' · '+p.lat+'°, '+p.lon+'°</p><div class="cm-kpis"><div><small>'+layers[e.layer]+'</small><b>'+unit(amounts(p)[e.layer],e.layer)+'</b></div><div><small>Proveedores locales</small><b>'+p.vendors+'</b></div></div><h3 class="cm-gap">Necesidades registradas</h3><p>'+p.needs+' registros en la muestra. La principal necesidad ilustrada es '+s[8]+'.</p><h3>Oportunidad identificada</h3><p>'+s[1]+'</p><button class="cm-btn" id="cm-analyze">Evaluar compatibilidad</button>';
      $('cm-analyze').onclick=()=>match();
    }draw();
  }
  function resultadoMatch(resultado){
    const r=resultado.comparacion;
    const n=v=>esc(cl.format(v));
    const principales=[...resultado.recomendaciones].sort((a,b)=>b.peso-a.peso||a.puesto-b.puesto).slice(0,5);
    const pesoTotal=resultado.recomendaciones.reduce((s,f)=>s+f.peso,0);
    const porcentaje=new Intl.NumberFormat('es-CL',{maximumFractionDigits:1});
    const etiquetaPeso=resultado.ajuste_manual?'Peso ajustado':'Peso IA';
    const guia='<section class="cm-card sm-prioridades"><h2>Los cinco vectores más importantes</h2>'+
      '<p class="cm-caption">Ponderación sobre los '+n(resultado.recomendaciones.length)+' vectores del proyecto.</p><ol>'+
      principales.map((v,i)=>'<li><div class="sm-linea"><strong>Vector '+n(i+1)+' · '+esc(v.indicador || v.nombre)+'</strong><b>'+
        porcentaje.format(100*v.peso/pesoTotal)+' %</b></div><p>'+esc(v.por_que)+'</p></li>').join('')+'</ol></section>';
    function ficha(c){
      const porNumero=new Map(c.vectores.map(v=>[v.numero,v]));
      const resumen=principales.map((v,i)=>{
        const puntos=porNumero.get(v.numero)?.puntaje;
        return '<div><dt title="'+esc(v.indicador || v.nombre)+'">Vector '+n(i+1)+'</dt><dd>'+
          (puntos==null?'Sin dato':porcentaje.format(puntos)+'/100')+'</dd></div>';
      }).join('');
      const filas=c.evidencia.map(e=>{
        const url=typeof e.url==='string' && /^https?:\/\//i.test(e.url) ? e.url : '';
        const fuente=url?'<a href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">'+esc(e.nombre)+'</a>':esc(e.nombre);
        return '<tr><td>'+fuente+'</td><td>'+esc(e.origen??'—')+'</td><td>'+esc(e.descripcion)+'<br><small>'+esc(e.clave)+'</small></td>'+
          '<td>'+esc(e.periodo??'Sin año')+'</td><td>'+(e.valor==null?'Sin dato':esc(String(e.valor))+' '+esc(e.unidad))+'</td>'+
          '<td>'+esc(e.sentido)+'</td><td>'+(e.valor==null?'—':n(e.puesto)+' de '+n(e.comparadas))+'</td>'+
          '<td>'+(e.valor==null?'—':n(e.puntos))+'</td></tr>';
      }).join('');
      return '<article class="sm-comuna"><div class="sm-linea"><h3>'+n(c.puesto)+'. '+esc(c.nombre)+'</h3><strong>'+
        porcentaje.format(c.puntaje)+' % de ajuste</strong></div><dl class="sm-puntos">'+resumen+'</dl>'+
        '<details><summary>Explicación y datos</summary><p>'+esc(c.region)+' · '+n(c.cobertura)+' % de cobertura</p>'+
        (c.explicacion?'<p>'+esc(c.explicacion)+'</p>':'')+
        '<details><summary>Aporte de cada vector a '+esc(c.nombre)+'</summary><div class="cm-table"><table><thead><tr><th>Prioridad</th><th>Vector</th><th>'+etiquetaPeso+' (%)</th><th>Peso aplicado</th><th>Puntaje (0–100)</th><th>Aporte al total (puntos)</th></tr></thead><tbody>'+
        c.vectores.map(v=>'<tr><td>'+n(v.puesto)+'</td><td>'+esc(v.nombre)+'</td><td>'+n(v.peso)+'</td><td>'+n(v.peso_efectivo)+' %</td><td>'+(v.puntaje==null?'Sin datos comparables':n(v.puntaje))+'</td><td>'+(v.aporte==null?'—':n(v.aporte))+'</td></tr>').join('')+
        '</tbody></table></div></details>'+
        '<details><summary>Ver datos de '+esc(c.nombre)+'</summary><div class="cm-table" style="overflow-x:auto"><table><thead><tr>'+
        ['Fuente','Origen del dato','Indicador','Año o período','Valor observado','Favorece','Puesto en el indicador','Puntos'].map(t=>'<th scope="col">'+t+'</th>').join('')+
        '</tr></thead><tbody>'+filas+'</tbody></table></div></details></details></article>';
    }
    const resultados=r.comunas.length?'<h2>Comunas recomendadas</h2>'+
      (r.aviso?'<p>'+esc(r.aviso)+'</p>':'')+r.comunas.map(ficha).join('')+
      '<details><summary>Cómo se calculó el orden</summary><p>Se compararon '+n(r.comparadas)+' comunas con '+n(r.indicadores_utilizados)+' indicadores de '+n(r.fuentes_utilizadas.length)+' fuentes.</p><p>Cada indicador recibe de 0 a 100 puntos según la posición de la comuna en el sentido favorable. El puntaje de un vector es el promedio de sus indicadores comparables. Para calcular el porcentaje final, se multiplica cada puntaje por el peso de la IA y se divide la suma por el total de pesos con datos en esa comuna. La cobertura indica qué proporción ponderada de los indicadores cuenta con evidencia. A igual puntaje se prioriza la cobertura y luego el nombre.</p></details>':
      '<h2>Sin comunas comparables</h2><p>Los vectores elegidos no aportan valores comunales cargados con una dirección definida y variación suficiente para calcular un ranking.</p>';
    const lideres=r.lideres.length?'<details class="cm-card cm-gap"><summary>Primer lugar de cada indicador</summary><div class="cm-table" style="overflow-x:auto"><table><thead><tr><th>Fuente e indicador</th><th>Sentido favorable</th><th>Mejor valor</th><th>Comunas en primer lugar</th></tr></thead><tbody>'+
      r.lideres.map(e=>'<tr><td>N° '+n(e.fuente)+' · '+esc(e.clave)+'</td><td>'+esc(e.sentido)+'</td><td>'+esc(String(e.valor))+' '+esc(e.unidad)+'</td><td>'+esc(e.comunas.join(', '))+'</td></tr>').join('')+'</tbody></table></div></details>':'';
    const motivos=resultado.recomendaciones.map(f=>'<li><strong>'+esc(f.indicador || f.nombre)+'</strong> · '+etiquetaPeso+' '+n(f.peso)+' %<p>'+esc(f.por_que)+'</p>'+
      '<small>'+(r.fuentes_utilizadas.includes(f.numero)?'Usada en el cálculo':f.estado==='pendiente_de_carga'?'Pendiente de carga':'Sin indicador puntuable')+'</small>'+
      (f.indicadores.length?'<ul>'+f.indicadores.map(i=>'<li>'+esc(i.clave)+' ('+esc(i.sentido)+') — '+esc(i.por_que)+'</li>').join('')+'</ul>':'')+'</li>').join('');
    return (resultado.perfil_resumen?'<p class="cm-card">'+esc(resultado.perfil_resumen)+'</p>':'')+guia+'<section class="cm-card sm-ranking">'+resultados+'</section>'+lideres+'<details class="cm-card cm-gap"><summary>Por qué se eligieron los '+n(resultado.recomendaciones.length)+' vectores</summary><ol>'+motivos+'</ol></details>';
  }
  const iaState={incluirSantiago:false,regiones:[],prioridad:'',pregunta:'',descripcion:'',resultado:null,error:'',cargando:false};
  function match(){
    const st=iaState;
    root().innerHTML='<section class="cm-mod"><header class="cm-head"><div class="cm-kicker">Inteligencia artificial</div><h1>Smart Match</h1><p>Describe tu proyecto y su público. Inkling 2 Mini consulta ejemplos de proyectos, elige 15 vectores y asigna sus pesos. Verás las cinco comunas con mayor porcentaje de ajuste y los datos que explican su puntaje.</p></header>'+
      '<form class="cm-card" id="cm-ia-form"><label for="cm-ia-desc">Descripción de tu empresa<textarea rows="7" id="cm-ia-desc" required minlength="30" maxlength="4000" placeholder="Por ejemplo: somos un jardín infantil privado para familias con niños de 0 a 5 años, de ingreso medio, y queremos abrir una sede en una comuna del sur de Chile."></textarea></label>'+
      '<label><input type="checkbox" id="cm-incluir-santiago"> Incluir comunas de la Región Metropolitana de Santiago</label>'+
      '<div class="cm-flex cm-gap"><button class="cm-btn" type="submit" id="cm-ia-go">Comparar comunas</button><span class="cm-caption" id="cm-ia-status" aria-live="polite"></span></div></form><div id="cm-ia-out" class="cm-gap" aria-live="polite"></div><section class="cm-card cm-gap" id="cm-comunas" aria-live="polite"></section></section>';
    $('cm-incluir-santiago').checked=st.incluirSantiago;
    $('cm-incluir-santiago').onchange=ev=>{st.incluirSantiago=ev.target.checked;st.resultado=null;st.error='';show();comunasAdheridas();};
    $('cm-ia-desc').value=st.descripcion;
    const show=()=>{
      const out=$('cm-ia-out');if(!out)return; // la persona ya salió de esta pantalla
      $('cm-ia-go').disabled=st.cargando;
      $('cm-incluir-santiago').disabled=st.cargando;
      $('cm-ia-status').textContent=st.cargando?'Analizando el proyecto…':'';
      out.innerHTML=st.error?'<p class="cm-card cm-warn">'+esc(st.error)+'</p>':
        st.resultado?.aclaracion?'<p class="cm-card">'+esc(st.resultado.aclaracion)+'</p>':st.resultado?resultadoMatch(st.resultado):'';
      const r=st.resultado;
      if(!r?.analisis)return;
      out.insertAdjacentHTML('beforeend','<form id="cm-ajustar" class="cm-card"><h2>Revisar esta comparación</h2>'+
        '<label>Regiones (selección múltiple)<select id="cm-regiones" multiple>'+r.regiones_disponibles.map(x=>'<option '+(st.regiones.includes(x)?'selected':'')+'>'+esc(x)+'</option>').join('')+'</select></label>'+
        '<label>Dar más importancia a un vector<select id="cm-prioridad"><option value="">Pesos originales</option>'+r.recomendaciones.map(f=>'<option value="'+f.numero+'" '+(String(f.numero)===st.prioridad?'selected':'')+'>'+esc(f.indicador||f.nombre)+'</option>').join('')+'</select></label>'+
        (r.selector_local?'':'<label>Pregunta sobre el resultado<input id="cm-pregunta" maxlength="1000" value="'+esc(st.pregunta)+'"></label>')+
        '<button class="cm-btn" type="submit">Recalcular con los mismos datos</button><p aria-live="polite" id="cm-ajuste-estado"></p></form>');
      $('cm-ajustar').onsubmit=async ev=>{
        ev.preventDefault();if(st.cargando)return;
        st.regiones=Array.from($('cm-regiones').selectedOptions,o=>o.value);
        st.prioridad=$('cm-prioridad').value;st.pregunta=($('cm-pregunta')?.value||'').trim();
        st.cargando=true;$('cm-incluir-santiago').disabled=true;$('cm-ajuste-estado').textContent='Recalculando…';
        try{
          st.resultado=await window.cm.api('/ia/ajustar',{method:'POST',body:{analisis:r.analisis,
            regiones:st.regiones,prioridad:st.prioridad?Number(st.prioridad):null,pregunta:st.pregunta}});
          st.error='';show();
        }catch(e){if($('cm-ajuste-estado'))$('cm-ajuste-estado').textContent=e.message;}
        finally{st.cargando=false;if($('cm-ia-go'))$('cm-ia-go').disabled=false;if($('cm-incluir-santiago'))$('cm-incluir-santiago').disabled=false;}
      };
    };
    $('cm-ia-desc').oninput=ev=>{st.descripcion=ev.target.value;};
    $('cm-ia-form').onsubmit=async ev=>{
      ev.preventDefault();if(st.cargando)return;
      st.descripcion=$('cm-ia-desc').value.trim();st.prioridad='';st.regiones=[];st.pregunta='';st.cargando=true;st.error='';st.resultado=null;show();
      try{st.resultado=await window.cm.api('/ia/fuentes',{method:'POST',body:{descripcion:st.descripcion,incluir_santiago:st.incluirSantiago}});st.regiones=st.resultado.regiones||[];}
      catch(e){st.error=e.message||'No se pudo completar el análisis.';}
      finally{st.cargando=false;show();}
    };
    show();comunasAdheridas();
  }
  // Comunas adheridas (perfiles de la base local). La lista se pide una vez y se guarda en memoria.
  const comunasCache=new Map();
  async function comunasAdheridas(){
    const titulo='<h2>Comunas adheridas</h2>';
    if(!$('cm-comunas'))return;
    const ambito=iaState.incluirSantiago?'todas':'match';
    if(!comunasCache.has(ambito)){
      $('cm-comunas').innerHTML=titulo+'<p class="cm-caption">Cargando la lista…</p>';
      try{comunasCache.set(ambito,await window.cm.api('/comunas?ambito='+ambito));}
      catch(e){if($('cm-comunas'))$('cm-comunas').innerHTML=titulo+'<p class="cm-warn">'+esc(e.message)+'</p>';return;}
    }
    if(ambito!==(iaState.incluirSantiago?'todas':'match'))return;
    const datos=comunasCache.get(ambito),box=$('cm-comunas');if(!box)return; // la persona ya salió de esta pantalla
    if(!datos.total){box.innerHTML=titulo+'<p class="cm-caption">Todavía no hay comunas adheridas.</p>';return;}
    box.innerHTML='<div class="cm-flex">'+titulo+'<span class="cm-tag">'+cl.format(datos.total)+' comunas · '+datos.regiones.length+' regiones</span></div>'+
      '<label for="cm-com-q">Buscar comuna<input type="search" id="cm-com-q" placeholder="Por ejemplo, Valdivia" autocomplete="off"></label><div id="cm-com-list" class="cm-gap"></div>';
    const pintar=()=>{
      const texto=$('cm-com-q').value.trim(),q=fold(texto);
      const grupos=datos.regiones.map(r=>({...r,visibles:q?r.comunas.filter(c=>fold(c).includes(q)):r.comunas})).filter(r=>r.visibles.length);
      $('cm-com-list').innerHTML=grupos.length?grupos.map(r=>'<details class="cm-region"'+(q?' open':'')+'><summary><strong>'+esc(r.nombre)+'</strong><span class="cm-pill">'+(q?r.visibles.length+' de ':'')+r.comunas.length+' comunas</span></summary><ul class="cm-cols">'+r.visibles.map(c=>'<li>'+esc(c)+'</li>').join('')+'</ul></details>').join(''):
        '<p class="cm-caption">Ninguna comuna coincide con «'+esc(texto)+'».</p>';
    };
    $('cm-com-q').oninput=pintar;pintar();
  }
  const economic=[['actual','Costo mensual actual',15000000],['local','Costo mensual de la alternativa local',10500000],['transport','Transporte mensual de la alternativa',850000],['implementation','Implementación inicial',2500000],['transition','Transición inicial',1500000],['capital','Inversión en activos',10000000]];
  const socials=[['people','Beneficiarios potenciales',120],['jobs','Puestos previstos por la organización',0],['vendors','Proveedores locales previstos',3],['access','Personas con acceso potencial al servicio',85],['retained','Gasto mensual previsto con proveedores locales (CLP)',6000000]];
  const scenarioState={...Object.fromEntries([...economic,...socials].map(([k,l,n])=>[k,n])),scenario:1};
  function simulate(){
    const st=scenarioState;
    function inputs(items){return items.map(([k,l])=>'<label for="cm-n-'+k+'">'+l+'<input type="number" min="0" max="999999999999" step="1" required value="'+st[k]+'" id="cm-n-'+k+'"></label>').join('');}
    root().innerHTML=head('Evaluación de oportunidades','Simulador de impacto','Compara una operación actual con una alternativa local en un horizonte de doce meses.')+
      '<div class="cm-split"><form class="cm-card" id="cm-sim"><h2>Supuestos del proyecto</h2><p class="cm-caption">Montos en pesos chilenos (CLP), sin impuestos ni descuento financiero. Reemplaza los valores de muestra con tus propias estimaciones.</p><div class="cm-grid">'+inputs(economic)+'</div><details><summary>Supuestos sociales</summary><div class="cm-grid cm-gap">'+inputs(socials)+'</div></details><button type="submit" class="cm-btn">Calcular escenarios</button></form><section class="cm-card" id="cm-sim-result" aria-live="polite"></section></div><div class="cm-card cm-gap" id="cm-sim-table"></div></section>';
    function render(){
      const investment=st.implementation+st.transition+st.capital;
      const scenarios=[['Conservador',1.1],['Base',1],['Optimista',.9]].map(([name,m])=>{
        const cost=(st.local+st.transport)*m,savings=st.actual-cost,net=savings*12-investment;
        return {name,cost,savings,net,roi:investment?100*net/investment:null,payback:investment&&savings>0?investment/savings:null};
      });
      const s=scenarios[st.scenario],year=st.actual*12,alternative=s.cost*12+investment,max=Math.max(1,year,alternative);
      const rate=n=>n==null?'Sin base de cálculo':cl.format(Math.round(n*10)/10)+' %';
      $('cm-sim-result').innerHTML='<div class="cm-flex"><h2>Resultado estimado</h2><span class="cm-tag">12 meses</span></div>'+field('Escenario','cm-scenario',opt(scenarios.map(x=>x.name),s.name,null))+'<div class="cm-kpis cm-gap"><div><small>Ahorro mensual operativo</small><b>'+money(s.savings)+'</b></div><div><small>Retorno a 12 meses</small><b>'+rate(s.roi)+'</b></div></div><div class="cm-chart">'+[['Costo anual actual',year],['Alternativa con inversión inicial',alternative]].map(([label,v])=>'<div><div class="cm-flex"><small>'+label+'</small><strong>'+money(v)+'</strong></div><div class="cm-bar"><i style="width:'+100*v/max+'%"></i></div></div>').join('')+'</div><p class="cm-gap cm-caption">Desembolso inicial: '+money(investment)+'. Recuperación: '+(s.payback==null?(investment===0?'sin inversión inicial':'sin recuperación con este ahorro'):cl.format(Math.round(s.payback*10)/10)+' meses')+'.</p>';
      $('cm-scenario').onchange=ev=>{st.scenario=scenarios.findIndex(x=>x.name===ev.target.value);render();};
      $('cm-sim-table').innerHTML='<h2>Comparación de escenarios</h2><p class="cm-caption">El escenario conservador aumenta 10 % el costo operativo local y el optimista lo reduce 10 %. Los tres mantienen iguales la inversión inicial y la demanda.</p><div class="cm-table"><table><thead><tr><th>Escenario</th><th>Operación mensual local</th><th>Ahorro anual neto de inversión</th><th>Retorno</th></tr></thead><tbody>'+scenarios.map(x=>'<tr><th>'+x.name+'</th><td>'+money(x.cost)+'</td><td>'+money(x.net)+'</td><td>'+rate(x.roi)+'</td></tr>').join('')+'</tbody></table></div><h3 class="cm-gap">Alcance social declarado</h3><div class="cm-kpis">'+socials.map(([k,l])=>'<div><small>'+l+'</small><b>'+(k==='retained'?money(st[k]):cl.format(st[k]))+'</b></div>').join('')+'</div><p class="cm-caption cm-gap">Todos los valores son estimaciones sin verificar. Las personas con acceso pueden formar parte del grupo de beneficiarios. Para atribuir empleos o mejoras de bienestar se requiere evidencia posterior.</p>';
    }
    $('cm-sim').onsubmit=ev=>{ev.preventDefault();for(const [k] of [...economic,...socials])st[k]=Number($('cm-n-'+k).value);render();};render();
  }
  window.modules={explore,match,simulate};
})();

