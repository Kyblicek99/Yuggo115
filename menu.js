// Podmenu ikon, malá okna bez posouvání a stránkování dlouhých seznamů.
// Ikona v hlavní nabídce rozbalí další ikony: na počítači najetím myší (kliknutím zůstanou), na dotykové obrazovce klepnutím.
const S=(p,w=1.8)=>`<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round">${p}</svg>`;
export const IK={
  ulice:S('<path d="M3.5 11.5 12 4.500l8.500 7"/><path d="M6 10v9.500h12V10"/><path d="M10 19.500v-5h4v5"/>'),
  uliceS:S('<path d="M8 12.500 15 6.800l6 5"/><path d="M10 11.500v8h9v-8"/><path d="M6.500 6.500h-4M4.500 4.500l-2 2 2 2"/>'),
  ptak:S('<path d="M2.500 11c3.500-3 6.500-2.500 9.500 1.500 3-4 6-4.500 9.500-1.500"/><path d="M12 12.500v3.500"/><path d="M7 20h10" stroke-dasharray="2 2.500"/>'),
  zahrada:S('<path d="M12 21v-7"/><path d="M12 14a4.800 4.800 0 1 1 0-9.600 4.800 4.800 0 0 1 0 9.600z"/><path d="M4 21h16"/>'),
  shora:S('<rect x="5" y="5" width="14" height="14" rx="2"/><path d="M5 5l14 14M19 5 5 19"/>'),
  sousedi:S('<path d="M2.500 20v-8l4-3 4 3v8"/><path d="M10.500 20V8.500l5-4 6 4.500v11"/><path d="M2 20h20"/><path d="M15 12.500h2M15 16h2"/>'),
  rano:S('<path d="M3 18.500h18"/><path d="M7 18.500a5 5 0 0 1 10 0"/><path d="M12 9.500V4M9.500 6.200 12 3.800l2.500 2.400"/><path d="M4.500 12.500 6 13.700M19.500 12.500 18 13.700"/>'),
  den:S('<circle cx="12" cy="12" r="4.200"/><path d="M12 2.800v2M12 19.200v2M2.800 12h2M19.200 12h2M5.500 5.500l1.400 1.400M17.100 17.100l1.400 1.400M18.500 5.500l-1.400 1.400M6.900 17.100l-1.400 1.400"/>'),
  zapad:S('<path d="M3 18.500h18"/><path d="M7 18.500a5 5 0 0 1 10 0"/><path d="M12 3.800v5.500M9.500 7 12 9.400 14.500 7"/><path d="M4.500 12.500 6 13.700M19.500 12.500 18 13.700"/>'),
  vecer:S('<path d="M9 17.500h6M10 20.500h4"/><path d="M8.800 14.500a5.800 5.800 0 1 1 6.400 0c-.5.500-.7 1.200-.7 3h-5c0-1.800-.2-2.500-.7-3z"/>'),
  noc:S('<path d="M19.500 14.200A8 8 0 0 1 9.800 4.500a8 8 0 1 0 9.700 9.700z"/>'),
  posuv:S('<path d="M4 7.500h9M18.500 7.500H20M4 16.500h1.500M11 16.500h9"/><circle cx="15.700" cy="7.500" r="2.600"/><circle cx="8.300" cy="16.500" r="2.600"/>'),
  hodiny:S('<circle cx="12" cy="12" r="8.500"/><path d="M12 7.200V12l3.200 2"/>'),
  stinCas:S('<path d="M4 18.500h16"/><path d="M6 18.500V9l4-3 4 3v9.500"/><path d="m14 18.500 6-4.500" stroke-dasharray="1.600 2.200"/>'),
  stinDen:S('<path d="M4 18.500h16"/><path d="M9 18.500v-7l3-2.300 3 2.300v7"/><path d="M4 11a8.500 8.500 0 0 1 16 0"/>'),
  list:S('<path d="M5 19c0-9 5-14 14.500-14 0 9.500-5 14.500-12 12.500"/><path d="M5 19c2-4 5-7 9-9"/>'),
  info:S('<circle cx="12" cy="12" r="8.800"/><path d="M12 11v5.200"/><circle cx="12" cy="7.900" r=".6" fill="currentColor"/>'),
  slunceZ:S('<circle cx="8" cy="8" r="3"/><path d="M8 2.500V3.500M2.500 8h1M4.100 4.100l.7.7M11.900 4.100l-.7.7M4.100 11.900l.7-.7"/><path d="M16 21v-7M16 16c0-3 1.800-4.500 5-4.500 0 3-1.800 4.700-5 4.500zM16 18.500c0-2.300-1.500-3.500-4.300-3.500 0 2.300 1.500 3.700 4.300 3.500z"/>'),
  kvet:S('<circle cx="12" cy="8.200" r="2.100"/><path d="M12 6.100a2.500 2.500 0 1 1 2 1.400 2.500 2.500 0 1 1-.8 2.400 2.500 2.500 0 1 1-2.400 0A2.500 2.500 0 1 1 10 7.500a2.500 2.500 0 1 1 2-1.400z"/><path d="M12 12.800V21M12 18.500c-2.600 0-4-1.300-4.400-3.200 2.500 0 4 1.100 4.400 3.200z"/>'),
  nadrz:S('<path d="M12 2.500c1.700 2 2.600 3.500 2.600 4.900a2.600 2.600 0 0 1-5.200 0c0-1.400.9-2.900 2.600-4.900z"/><path d="M3 13h18M5 16h14v5H5zM5 18.500h14"/>'),
  voda:S('<path d="M12 3.500c3.300 4 5 6.700 5 9.300a5 5 0 0 1-10 0c0-2.600 1.700-5.300 5-9.300z"/><path d="M4 21h16"/>'),
  seznam:S('<path d="M9 6.500h11M9 12h11M9 17.500h11"/><circle cx="4.800" cy="6.500" r=".9" fill="currentColor"/><circle cx="4.800" cy="12" r=".9" fill="currentColor"/><circle cx="4.800" cy="17.500" r=".9" fill="currentColor"/>'),
  srovnani:S('<path d="M12 3v18"/><path d="M3.500 18.500v-7l5-4v11z"/><path d="M15.500 18.500V6h5v12.500z"/>'),
  dohled:S('<path d="M4 6.500h7a5 5 0 0 1 5 5v0a5 5 0 0 1-5 5H8a4 4 0 0 1-4-4z"/><circle cx="11" cy="11.500" r="1.900"/><path d="M19 9.200a4.500 4.500 0 0 1 0 4.600M8 16.500v3.500M5.500 20h5"/>'),
  film2:S('<rect x="3" y="6.500" width="12.500" height="11" rx="2.500"/><path d="m15.500 11 5.500-3v8l-5.500-3"/>'),
  odkaz:S('<path d="M10 14a4 4 0 0 0 5.700 0l3-3A4 4 0 0 0 13 5.300l-1.200 1.200"/><path d="M14 10a4 4 0 0 0-5.700 0l-3 3a4 4 0 0 0 5.700 5.700l1.200-1.200"/>'),
  prehrat:S('<circle cx="12" cy="12" r="8.800"/><path d="M10 8.500v7l5.500-3.500z"/>'),
  klima:S('<path d="M12 3v18M4.200 7.500l15.600 9M19.800 7.500l-15.600 9"/><path d="M9.500 4.500L12 7l2.500-2.500M9.500 19.500L12 17l2.500 2.500M4.300 11.200l3.300-.9-.9-3.300M19.700 12.800l-3.300.9.9 3.300M19.700 11.200l-3.300-.9.9-3.300M4.300 12.800l3.300.9-.9 3.300"/>'),
  klStena:S('<rect x="3" y="4.500" width="18" height="7" rx="2"/><path d="M6 9h12"/><path d="M7.500 14.500c0 2-1.500 2.500-1.500 4.500M12 14.500v5M16.500 14.500c0 2 1.500 2.500 1.500 4.500"/>'),
  klVyust:S('<rect x="8" y="4" width="8" height="6" rx="1.500"/><path d="M8 7H3v6M16 7h5v6M12 10v4"/><path d="M1.500 15.500L3 17l1.500-1.500M19.500 15.500L21 17l1.500-1.500M10.500 16.500L12 18l1.500-1.500"/>'),
  klVetev:S('<rect x="3" y="4" width="8" height="6" rx="1.500"/><path d="M11 7h7v11"/><path d="M16 16l2 2 2-2M5 21h16"/>'),
  klNic:S('<rect x="3" y="4.500" width="18" height="7" rx="2"/><path d="M5 20L19 14.500"/>'),
  klVitr:S('<path d="M3 9h11a2.500 2.500 0 1 0-2.500-2.500M3 13h15a2.500 2.500 0 1 1-2.500 2.500M3 17h7a2 2 0 1 1-2 2"/>'),
  klTeplo:S('<path d="M10 13.500V5a2 2 0 1 1 4 0v8.500a4 4 0 1 1-4 0z"/><path d="M12 9v7"/>'),
  topeni:S('<path d="M4.500 8v11M9.500 8v11M14.500 8v11M19.500 8v11M3 10.500h18M3 16.500h18"/><path d="M8 5.500c0-1.200 1.200-1.200 1.200-2.500M12 5.500c0-1.200 1.200-1.200 1.200-2.500M16 5.500c0-1.200 1.200-1.200 1.200-2.500"/>'),
  cerpadlo:S('<rect x="2.500" y="5" width="19" height="13" rx="2"/><circle cx="9.500" cy="11.500" r="4"/><path d="M9.500 11.500V8.200M9.500 11.500l2.900 1.600M9.500 11.500l-2.900 1.600M17 8.500h1.500M5.500 18v2M18.500 18v2"/>'),
  kotel:S('<rect x="5" y="3" width="14" height="15" rx="2"/><path d="M5 13.500h14M10.500 16h3M9 18v3M12 18v3M15 18v3"/>'),
  smycka:S('<path d="M4 4h13a3 3 0 0 1 0 6H7a3 3 0 0 0 0 6h13M20 20H7"/>'),
  nosnik:S('<path d="M4 5h16M4 9h16M8 5v4M12 5v4M16 5v4M6 9v11M18 9v11M3.500 20h5M15.500 20h5"/>'),
  dum:S('<path d="M5 20V10l7-5 7 5v10z"/><path d="M8.500 10h7M8.500 14h2.500M13.500 14H16"/>'),
  domy:S('<path d="M3 20v-9l4-3 4 3v9M11 20v-7l5-3.500 5 3.500v7M2 20h20"/>'),
  domyDal:S('<path d="M2.500 18v-4l2.500-2 2.500 2v4M9.500 18v-6l2.500-2 2.500 2v6M16.500 18v-4l2.500-2 2.500 2v4M2 18h20"/>'),
  dnes:S('<path d="M5 20v-8l7-5 7 5v8z"/><path d="M8.500 4.500h7M12 2v5" /><path d="M10 20v-4h4v4"/>'),
  strom:S('<path d="M12 21v-8M12 16l3-2.500"/><path d="M7.500 14.500A4.500 4.500 0 0 1 6 6.300 6 6 0 0 1 17.600 5.200a4.500 4.500 0 0 1-1.100 9.300z"/>'),
  teren:S('<path d="M2.500 18c4-6 7-6 9.500-2.500 2-3 5.500-4 9.500 1"/><path d="M2.500 13c3-3.500 5.500-4 8-1.500M13 10.500c2.500-2 5.500-2 8.500 1"/>'),
  stiny:S('<circle cx="12" cy="9" r="5"/><path d="M12 4a5 5 0 0 1 0 10z" fill="currentColor"/><path d="M5 19c4-1.500 10-1.500 14 0"/>'),
  oko:S('<path d="M2.500 12S6 5.500 12 5.500 21.500 12 21.500 12 18 18.500 12 18.500 2.500 12 2.500 12Z"/><circle cx="12" cy="12" r="3"/>'),zare:S('<circle cx="12" cy="12" r="3.500"/><path d="M12 3v2.500M12 18.500V21M3 12h2.500M18.500 12H21M5.600 5.600l1.800 1.800M16.600 16.600l1.800 1.800M5.600 18.400l1.800-1.800M16.600 7.400l1.800-1.800"/>'),rozmaz:S('<circle cx="15.500" cy="12" r="5"/><path d="M3 8.500h6M2 12h6.500M3 15.500h6"/>'),
  film:S('<rect x="3.5" y="5" width="17" height="14" rx="2.5"/><path d="M7.500 5v14M16.500 5v14M3.500 9.700h4M3.500 14.300h4M16.500 9.700h4M16.500 14.300h4"/>'),
  mlha:S('<path d="M4 8h11M18.500 8H20M4 12h3M10.500 12H20M4 16h9M16.500 16H20"/>'),mrak:S('<path d="M7 18.500a4 4 0 0 1-.6-7.950 5.500 5.500 0 0 1 10.600-1.250A4.600 4.600 0 0 1 16.800 18.500Z"/>'),
  mekke:S('<circle cx="9.500" cy="9.500" r="5"/><path d="M12 19.500h7.500M14.500 16.500h6M16.500 13.500h4" stroke-dasharray="2 2"/>'),
  odraz:S('<path d="M12 3.500v17" stroke-dasharray="2 2"/><path d="M9 7 3.500 17H9Z"/><path d="M15 7l5.500 10H15Z" fill="currentColor" fill-opacity=".3"/>'),
  povrch:S('<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M7 9.500c2-1.500 3 1.500 5 0s3-1.500 5 0M7 14.500c2-1.500 3 1.500 5 0s3-1.500 5 0"/>'),
  pravitko:S('<path d="M3.500 16 16 3.500l4.500 4.500L8 20.500z"/><path d="m7 12.500 2 2M10 9.500l2.500 2.500M13 6.500l2 2"/>'),
  krabice:S('<path d="M4 8l8-4 8 4v8.500l-8 4-8-4z"/><path d="M4 8l8 4 8-4M12 12v8.500M8 6l8 4"/>'),
  baterie:S('<rect x="3" y="7" width="16" height="10" rx="2"/><path d="M21 10.500v3M12 9l-2.500 3.300h3L10 15.500"/>'),
  panel:S('<path d="M6 5h12l3 12H3z"/><path d="M4.500 11h15M9.800 5 8.500 17M14.200 5l1.300 12M12 17v3.500M8.500 20.500h7"/>'),
  kout:S('<path d="M12 3.500v9M12 12.500 4 18M12 12.500 20 18"/><path d="M9.500 14.200 12 9.500l2.500 4.700" fill="currentColor" fill-opacity=".35"/>'),
  vitr:S('<path d="M3 9h11a2.700 2.700 0 1 0-2.600-3.500"/><path d="M3 13h15.500a2.600 2.600 0 1 1-2.500 3.400"/><path d="M3 17h7.500a2 2 0 1 1-1.900 2.600"/>'),
  paprsky:S('<circle cx="6" cy="6" r="2.600"/><path d="M10 7.500 20.500 11M9.300 9.300 18 18M7.500 10 11 20.500"/>'),
  chodci:S('<circle cx="7.500" cy="5" r="1.700"/><path d="M7.500 8.500v5.500M7.500 14l-2.200 6M7.500 14l2.200 6M4.500 12l3-2.500 3 2.500"/><path d="M13 18.500v-3.200l1.500-3.300h4.500l1.500 3.300v3.200zM13 15.300h7.500"/>'),
  castice:S('<circle cx="6" cy="7" r="1.200" fill="currentColor"/><circle cx="16.500" cy="5.500" r="1.500" fill="currentColor"/><circle cx="12" cy="12.500" r="1.100" fill="currentColor"/><circle cx="6.500" cy="17.500" r="1.500" fill="currentColor"/><circle cx="18" cy="16.500" r="1.200" fill="currentColor"/>'),
  dest:S('<path d="M7 14.500a4 4 0 0 1 .3-8 5.500 5.500 0 0 1 10.500 1.300A3.500 3.500 0 0 1 17 14.500z"/><path d="M8.500 17.500l-1 3M12.500 17.500l-1 3M16.500 17.500l-1 3"/>'),
  bourka:S('<path d="M7 13.500a4 4 0 0 1 .3-8 5.500 5.500 0 0 1 10.500 1.300A3.500 3.500 0 0 1 17 13.500"/><path d="M13 11.500l-3 4.500h4l-3 4.500"/>'),
  zvuk:S('<path d="M4 9.500v5h3.500L12 18.500v-13L7.500 9.500z"/><path d="M15.500 9a4 4 0 0 1 0 6M18 6.500a8 8 0 0 1 0 11"/>'),
  bezZvuku:S('<path d="M4 9.500v5h3.500L12 18.500v-13L7.500 9.500z"/><path d="m15.500 9.500 5 5M20.500 9.500l-5 5"/>'),
auto:'<path d="M3 16.500v-3.200c0-.8.500-1.400 1.300-1.600L6.500 11l2.300-3.400c.4-.6 1-.9 1.700-.9h4.100c.6 0 1.200.3 1.600.8L18.800 11l1.300.3c.8.200 1.400.9 1.400 1.700v3.500h-2M9 16.500h6M3 16.500h1.500"/><circle cx="6.800" cy="16.700" r="2.100"/><circle cx="17.200" cy="16.700" r="2.100"/>',
  uloz:S('<path d="M5 4h11l3 3v13H5z"/><path d="M8.500 4v5h6V4M8 20v-6.500h8V20"/>'),vratit:S('<path d="M5 9.500h9a5 5 0 0 1 0 10H8"/><path d="M8.500 6 5 9.500 8.500 13"/>'),schody:S('<path d="M3 20h4.500v-4.500H12V11h4.500V6.500H21"/><path d="M3 20h18V6.500"/>'),stulR:S('<path d="M2 9h20M4.500 9v10M19.500 9v10M9 9V6.500h6V9M7 13.500h-1.500M17 13.500h1.500"/>'),stolek:S('<ellipse cx="12" cy="8" rx="9" ry="3"/><path d="M5 10v9M19 10v9M12 11v9"/>'),  jasno:S('<circle cx="9" cy="8.500" r="3"/><path d="M9 2.500V3.500M3 8.500h1M4.800 4.300l.7.7M13.200 4.300l-.7.7M4.800 12.700l.7-.7"/><path d="M10.500 19.500a3.300 3.300 0 0 1-.4-6.550 4.500 4.500 0 0 1 8.600-1A3.800 3.800 0 0 1 18.500 19.500Z"/>'),
  snih:S('<path d="M12 3v18M4.200 7.500l15.600 9M19.800 7.500l-15.600 9M9.500 4.500 12 7l2.500-2.500M9.500 19.500 12 17l2.500 2.500"/>'),
  zarovka:S('<path d="M9 17h6M10 20h4M8.500 14a5.500 5.500 0 1 1 7 0c-.7.6-1 1.500-1 3h-5c0-1.500-.3-2.400-1-3z"/>'),
  tma:S('<path d="M19.500 14.500A8 8 0 0 1 9.500 4.500a8 8 0 1 0 10 10z"/>'),
  rez:S('<path d="M4 20V9.500h16V20M4 14.500h7v5.500M14.500 9.500v4M3 20h18"/><path d="M7 5.500h10" stroke-dasharray="2 2.500"/>'),
  valecek:S('<rect x="4" y="4" width="13" height="5.500" rx="1.500"/><path d="M17 6.700h3v5.300h-8.500V15"/><rect x="10" y="15" width="3" height="5.500" rx="1"/>'),
  svetla:S('<path d="M12 3.500v3M7 12a5 5 0 0 1 10 0z"/><path d="M8.500 15.500 7 19.500M12 15.500v4.500M15.500 15.500l1.500 4"/>'),
  dvere:S('<path d="M7 20V4.500h10V20M4 20h16"/><circle cx="14" cy="12.500" r=".7" fill="currentColor"/>'),
  luzko:S('<path d="M3.500 18.500V6.500M3.500 15.500h17v3M20.500 15.500v-2.500a2.500 2.500 0 0 0-2.500-2.500h-7.500v5"/><circle cx="7" cy="12" r="1.600"/>'),
  vrata:S('<path d="M3.500 20V8.500L12 4l8.500 4.500V20"/><path d="M7 20v-8.500h10V20M7 14.500h10"/>'),
  ohen:S('<path d="M12 3.500c.5 3.500 4.500 5.200 4.500 9.300a4.500 4.500 0 0 1-9 0c0-2 1-3.200 2-4.300.3 1.300.9 2 1.600 2.300C10.700 8.300 10.800 6 12 3.500z"/><path d="M5 20.500h14"/>'),
  pergola:S('<path d="M3 7h18M4.500 4.500h15M6 7v13M18 7v13M2.500 20h19"/><path d="M6 11.500 10 7M18 11.500 14 7"/>'),
  soubor:S('<path d="M3.500 18.500V6h6l2 2.500h9v10z"/><path d="M12 16v-4.500M10 13.300l2-2 2 2"/>'),
  prvky:S('<path d="M4 20.500h16"/><path d="M4 13.500h16v4H4z"/><path d="M7 13.500v-7M17 13.500v-7" stroke-dasharray="1.600 2.200"/>')
};
const T=t=>`<span class="num${t.length>3?' d':''}">${t}</span>`;

// rozdělí děti prvku na stránky, které se vejdou do výšky H; přidá listování
export function strankuj(el,H,strana=0){
  let nav=el.nextElementSibling;if(!nav||!nav.classList.contains('pgn')){nav=document.createElement('div');nav.className='pgn';el.after(nav);
    nav.innerHTML='<button type="button" aria-label="Předchozí">‹</button><span></span><button type="button" aria-label="Další">›</button>';
    nav.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;nav._u(+el.dataset.pg+(b===nav.firstChild?-1:1));});}
  const D=[...el.children];const skryj=(d,h)=>{d.toggleAttribute('hidden',h);if(d.namespaceURI.endsWith('svg'))d.style.display=h?'none':'';};D.forEach(d=>skryj(d,false));nav.hidden=true;const o=el.getBoundingClientRect().top;let top=0,p=0,poc=true;const P=[];
  if(el.scrollHeight>H+2)H-=40;
  for(const d of D){const r=d.getBoundingClientRect(),a=r.top-o,b=r.bottom-o;if(!poc&&b-top>H&&a>top){p++;top=a;}poc=false;P.push(p);}
  const ukaz=k=>{k=Math.max(0,Math.min(p,k));el.dataset.pg=k;D.forEach((d,i)=>skryj(d,P[i]!==k));nav.children[1].textContent=`${k+1} / ${p+1}`;nav.firstChild.disabled=!k;nav.lastChild.disabled=k===p;};
  nav._u=ukaz;nav.hidden=!p;ukaz(strana);return p+1;}

// Obsah nabídky: SUB[k] je seznam skupin (pole s vlastností n = nadpis). Položka: t název, s krátký název pro telefon, i ikona, n text místo ikony,
// on() stav, f() akce, card okno, vol výběr jedné možnosti (fajfka místo přepínače), dis() nedostupné, vid() vidět jen někdy, zavri na telefonu nabídku zavře,
// seg přepínač několika možností vedle sebe. Studie a návrhy mají jeden hlavní vypínač a po zapnutí dvě ikonky:
// uprav (název okna, pole skupin nebo funkce) a info (název okna nebo pole oken). dal = funkce se skupinami, které se otevřou místo seznamu.
export function vytvorMenu({menuEl,panelBtn,cards,SUB,AKT={},priOtevreni,rusit,dole=[],predDole}){
  const PCM=matchMedia('(hover:hover) and (pointer:fine)'),RADA=matchMedia('(max-width:760px),(max-height:460px)');
  const sub=document.createElement('div');sub.id='sub';sub.setAttribute('role','toolbar');menuEl.after(sub);
  let kde=null,karta=null,drzi=false,zavri=0,vnor=null,cur=[],posl='';const hl=[...menuEl.querySelectorAll('button')],najdi=k=>hl.find(b=>b.dataset.m===k)||dole.find(b=>b.dataset.m===k);
  hl.forEach((b,i)=>b.style.transitionDelay=i*18+'ms');
  const nazev=k=>najdi(k).querySelector('em').textContent,jeDole=k=>dole.some(b=>b.dataset.m===k),seznam=v=>typeof v==='function'?v():v;
  // jeden řádek nabídky; ikonky úprav a podrobností jsou vidět jen u zapnuté studie
  const radek=(x,j,i,kr)=>{if(x.vid&&!x.vid())return '';const a=`data-r="${j}" data-i="${i}"`,t=kr&&x.s||x.t;
    if(x.seg)return `<div class="seg" role="radiogroup" aria-label="${x.t}">${x.seg.map((y,q)=>`<button type="button" role="radio" ${a} data-q="${q}" aria-label="${y.t}" title="${y.t}">${y.s||y.t}</button>`).join('')}</div>`;
    const z=!!x.on&&!!x.on(),m=z?(x.uprav?1:0)+(x.info?1:0):0;
    return `<div class="rad" style="--m:${m}"><button type="button" ${a} aria-label="${x.t}">${x.i||T(x.n)}<em>${t}</em>${x.vol?'<u></u>':x.on?'<i></i>':x.card||x.dal?'<s></s>':''}</button>${m?`<span>${x.uprav?`<button type="button" ${a} data-a="uprav" aria-label="Upravit: ${x.t}" title="Upravit">${IK.posuv}</button>`:''}${x.info?`<button type="button" ${a} data-a="info" aria-label="Podrobně: ${x.t}" title="Podrobně">${IK.info}</button>`:''}</span>`:''}</div>`;};
  function kresli(){let zpet='';
    if(vnor){const x=SUB[kde][vnor.r]?.[vnor.i];if(!x||x.on&&!x.on()){vnor=null;return kresli();}
      zpet=nazev(kde);const L=seznam(x[vnor.a]);cur=vnor.a==='info'?[Object.assign([...L],{n:'Podrobně'})]:L;}
    else{cur=SUB[kde];if(RADA.matches&&!jeDole(kde))zpet='Nabídka';}
    const kr=RADA.matches&&cur.length>2,h=(zpet?`<button type="button" class="zpet glass" data-z aria-label="Zpět: ${zpet}"><b>‹</b>${zpet}</button>`:'')+cur.map((r,j)=>{const o=r.map((x,i)=>radek(x,j,i,kr)).join('');return o&&`<div class="sk glass${r.length>8?' dva':''}">${r.n?`<b>${r.n}</b>`:''}${o}</div>`;}).join('');
    if(h===posl)return false;const f=sub.contains(document.activeElement)&&document.activeElement.outerHTML.match(/data-[riqa]="[^"]*"/g);posl=h;sub.innerHTML=h;
    if(f)sub.querySelector('button'+f.map(q=>`[${q}]`).join('')+(f.some(q=>q.startsWith('data-a'))?'':':not([data-a])'))?.focus({preventScroll:true});return true;}
  const pol=b=>{const x=cur[+b.dataset.r]?.[+b.dataset.i];return x&&b.dataset.q?x.seg[+b.dataset.q]:x;};
  const tecky=()=>hl.forEach(b=>b.classList.toggle('act',!!AKT[b.dataset.m]?.()));
  const sync=()=>{if(kresli())usad();sub.querySelectorAll('button[data-r]').forEach(b=>{const x=pol(b);if(!x)return;
    if(b.dataset.a){b.setAttribute('aria-expanded',String(typeof x[b.dataset.a]==='string'&&karta===x[b.dataset.a]));return;}
    if(x.on)b.setAttribute(b.dataset.q?'aria-checked':'aria-pressed',String(!!x.on()));if(x.dis)b.disabled=!!x.dis();if(x.card)b.setAttribute('aria-expanded',String(karta===x.card));});};
  const stav=()=>{document.body.classList.toggle('subdole',!!kde&&jeDole(kde));[...hl,...dole].forEach(b=>b.setAttribute('aria-expanded',String(b.dataset.m===kde)));document.body.classList.toggle('mopen',RADA.matches&&(!!karta||!!kde)||!!karta);tecky();};
  // místo a počet sloupců: přibírají se, dokud se nabídka nevejde na výšku
  // bublinky Exteriér a Interiér uhnou nabídce, která se otevře u pravého okraje (#395)
  const wk=document.getElementById('wkMenu'),uhni=px=>wk?.style.setProperty('--pos',px+'px');let otev=0;
  function usad(){if(!kde||!SUB[kde])return;const D=jeDole(kde),R=RADA.matches,b=najdi(kde).getBoundingClientRect();sub.classList.toggle('dole',D);sub.style.cssText='';
    const max=innerHeight-(R?D?142:74:D?88:24),mc=R?(innerHeight<=460?4:2):5;let c=Math.min(mc,cur.length,D?R?2:3:cur.length>2?2:1);sub.style.setProperty('--c',c);
    while(sub.offsetHeight>max&&c<Math.min(mc,cur.length))sub.style.setProperty('--c',++c);
    if(sub.offsetHeight>max){sub.style.maxHeight=max+'px';sub.style.overflowY='auto';}
    if(R)return;
    if(D){sub.style.bottom='74px';sub.style.right='14px';uhni(sub.offsetWidth+10);}
    else{sub.style.right=innerWidth-menuEl.getBoundingClientRect().left+'px';sub.style.top=Math.max(12,Math.min(b.top-6,innerHeight-sub.offsetHeight-12))+'px';}}
  function podmenu(k){if(k===kde&&!vnor)return;kde=k;vnor=null;posl='';uhni(0);otev=performance.now();
    if(!k||!SUB[k]){sub.classList.remove('on');sub.innerHTML='';stav();return;}
    kresli();stav();usad();sub.classList.remove('on');sub.offsetWidth;sub.classList.add('on');sync();}
  // okno: vždy celé na obrazovce, bez posuvníku
  function misto(){if(!karta)return;cards.style.cssText='';const c=cards.querySelector(`[data-c="${karta}"]`),L=c.querySelector('.pg');
    if(L){strankuj(L,1e6);const max=innerHeight-(RADA.matches?(innerHeight<=460?66:80):28),h=cards.getBoundingClientRect().height,l=L.getBoundingClientRect().height;strankuj(L,Math.max(90,max-(h-l)));}
    poloha();}
  function poloha(){if(RADA.matches)return;const r=cards.getBoundingClientRect(),m=menuEl.getBoundingClientRect(),z=kde&&SUB[kde];sub.classList.remove('skryt');
    const s=sub.getBoundingClientRect(),vedle=z&&s.left-r.width>8;sub.classList.toggle('skryt',!!z&&!vedle);cards.style.right=innerWidth-(vedle?s.left-2:m.left-10)+'px';   // vedle seznamu, na úzkém okně místo něj
    cards.style.top=Math.max(14,Math.min(z?s.top:najdi(kde)?.getBoundingClientRect().top??14,innerHeight-14-r.height))+'px';}
  function menuCard(k){karta=k||null;cards.hidden=!k;cards.querySelectorAll('[data-c]').forEach(c=>c.hidden=c.dataset.c!==k);
    if(k){priOtevreni(kde);sub.classList.toggle('skryt',RADA.matches);cards.dataset.k=k;misto();cards.dispatchEvent(new CustomEvent('okno',{detail:k}));misto();}else{sub.classList.remove('skryt');if(!drzi)podmenu(null);}
    if(kde&&SUB[kde])sync();stav();}
  function menuOpen(on){if(PCM.matches&&!RADA.matches){if(!on){drzi=false;menuCard(null);podmenu(null);}on=true;}menuEl.classList.toggle('on',on);panelBtn.setAttribute('aria-expanded',String(on));if(!on){drzi=false;menuCard(null);podmenu(null);}}
  for(const q of [PCM,RADA])q.addEventListener('change',()=>menuOpen(PCM.matches&&!RADA.matches));if(PCM.matches&&!RADA.matches)menuOpen(true);
  panelBtn.addEventListener('click',()=>menuOpen(!menuEl.classList.contains('on')));
  const klik=k=>{clearTimeout(zavri);if(!SUB[k]){const on=karta===k;drzi=false;podmenu(null);if(on)menuCard(null);else{kde=k;menuCard(k);}return;}
    if(kde===k&&drzi){drzi=false;if(karta)menuCard(null);podmenu(null);return;}drzi=true;if(karta)menuCard(null);priOtevreni(k);podmenu(k);};
  menuEl.addEventListener('click',e=>{const b=e.target.closest('button');if(b)klik(b.dataset.m);});
  dole.forEach(b=>b.addEventListener('click',()=>{predDole?.(b.dataset.m);klik(b.dataset.m);}));
  sub.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(kde&&jeDole(kde)&&kde!=='pohled'&&!RADA.matches&&performance.now()-otev<450){drzi=true;return;}      // nabídka vyjela pod kurzorem, klik patřil ještě bublince
    if('z' in b.dataset){if(karta)menuCard(null);if(vnor){drzi=true;vnor=null;sync();}else{drzi=false;podmenu(null);}return;}
    const x=pol(b);if(!x)return;const a=b.dataset.a;
    if(a){drzi=true;const v=x[a];if(typeof v==='string')menuCard(karta===v?null:v);else{if(karta)menuCard(null);vnor={r:+b.dataset.r,i:+b.dataset.i,a};sync();}return;}
    if(x.dal){drzi=true;if(karta)menuCard(null);vnor={r:+b.dataset.r,i:+b.dataset.i,a:'dal'};sync();return;}
    if(x.card){drzi=true;menuCard(karta===x.card?null:x.card);return;}
    x.f();sync();tecky();setTimeout(()=>{if(kde&&SUB[kde])sync();tecky();},350);if(RADA.matches&&x.zavri)menuOpen(false);});
  // najetí myší: přechod z ikony na podmenu má malou rezervu, aby se nezavřelo pod rukou
  const mys=e=>e.pointerType==='mouse';
  for(const b of [...hl,...dole])b.addEventListener('pointerenter',e=>{if(!mys(e)||RADA.matches||karta||e.buttons||(b.dataset.m==='pohled'&&document.body.classList.contains('walking')))return;clearTimeout(zavri);if(!SUB[b.dataset.m]){if(!drzi)podmenu(null);return;}if(kde!==b.dataset.m){const jdi=()=>{drzi=false;podmenu(b.dataset.m);};if(kde)zavri=setTimeout(jdi,110);else jdi();}});
  for(const el of [menuEl,sub,...dole]){el.addEventListener('pointerleave',e=>{if(!mys(e)||karta||drzi)return;clearTimeout(zavri);zavri=setTimeout(()=>{if(!karta&&!drzi)podmenu(null);},320);});}
  sub.addEventListener('pointerenter',()=>clearTimeout(zavri));
  cards.addEventListener('click',e=>{if(karta&&e.target.closest('.pgn'))poloha();if(e.target.closest('.mx'))menuCard(null);const g=e.target.closest('[data-okno]');if(g)menuCard(g.dataset.okno);});
  document.getElementById('view').addEventListener('pointerdown',e=>{if(e.target.tagName!=='CANVAS')return;if(RADA.matches&&!karta&&menuEl.classList.contains('on'))menuOpen(false);else if(kde&&!karta){drzi=false;podmenu(null);}});
  addEventListener('keydown',e=>{if(e.key==='Escape'&&(karta||kde)&&!rusit()){if(!karta&&vnor){vnor=null;sync();}else{drzi=false;menuCard(null);podmenu(null);}e.stopImmediatePropagation();}},true);
  let rt=0;addEventListener('resize',()=>{clearTimeout(rt);rt=setTimeout(()=>{const k=kde,c=karta;if(!k)return;if(SUB[k]){posl='';sync();}if(c)menuCard(c);},120);});
  return {menuCard,menuOpen,otevri:k=>{if(kde!==k||!drzi)klik(k);},sync:()=>{if(kde&&SUB[kde])sync();tecky();},misto,podmenu,zavriSub:k=>{if(kde===k){drzi=false;menuCard(null);podmenu(null);}},get drzi(){return drzi||!!karta;}};}
