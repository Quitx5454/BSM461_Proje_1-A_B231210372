// Ayrı başsız Edge oturumundan gerçek Kibana ekranı; mevcut kanıtı ezmez.
const fs = require('node:fs');
const out = process.argv[2] || 'kanit/adim11-kibana-pano.png';
if (fs.existsSync(out)) throw Error('Kanıt mevcut; üzerine yazılmaz');
(async () => {
  const tabs = await (await fetch('http://127.0.0.1:9227/json')).json();
  const tab = tabs.find(t => t.type === 'page' && t.url.includes('/app/dashboards'));
  if (!tab) throw Error('Pano sekmesi bulunamadı');
  const ws = new WebSocket(tab.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });
  let id = 0;
  const pending = new Map();
  ws.onmessage = event => { const m = JSON.parse(event.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } };
  const send = (method, params={}) => new Promise(resolve => { const n=++id; pending.set(n, resolve); ws.send(JSON.stringify({id:n, method, params})); });
  await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', {width:1600,height:1200,deviceScaleFactor:1,mobile:false});
  await send('Page.reload');
  await new Promise(resolve => setTimeout(resolve, 20000));
  const text = await send('Runtime.evaluate', {expression:'document.body.innerText', returnByValue:true});
  const body = text.result.result.value;
  console.log('PANO_METNI:', body.slice(0, 5000));
  const shot = await send('Page.captureScreenshot', {format:'png', captureBeyondViewport:false});
  fs.writeFileSync(out, Buffer.from(shot.result.data, 'base64'), {flag:'wx'});
  ws.close();
})().catch(e => { console.error(e); process.exitCode = 1; });
