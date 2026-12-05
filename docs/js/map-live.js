'use strict';
// Progressive enhancement: keep the SVG map active until real tiles load.
window.attachLiveMap = function({outline,boundaries,curve,routeColor,details,onReady}){
 const host=document.getElementById('map'), svg=document.getElementById('brazilMap'), tools=host.querySelector('.map-tools'), credit=host.querySelector('.map-credit');
 const live=document.createElement('div');live.id='liveMap';live.setAttribute('aria-label','Interactive geographical map of Brazil');live.style.visibility='hidden';host.append(live);
 const switcher=document.createElement('button');switcher.id='mapMode';switcher.type='button';switcher.className='map-mode';switcher.textContent='Loading detailed map…';switcher.disabled=true;host.append(switcher);
 let map,group,animated=[],lines=[],ready=false,online=false,failed=false;
 function useOnline(value){online=value;live.style.visibility=value?'visible':'hidden';svg.style.visibility=value?'hidden':'visible';tools.hidden=value;credit.hidden=value;switcher.textContent=value?'Use offline map':'Use detailed map';if(value){map.invalidateSize();}}
 function fail(){if(ready)return;failed=true;switcher.textContent='Offline map · tiles unavailable';switcher.disabled=true;if(map){map.remove();map=null;}live.remove()}
 function init(){if(failed)return;try{
  if(!window.L){fail();return}
  map=L.map(live,{scrollWheelZoom:false,maxZoom:12}).setView([-14,-53],4);
  map.fitBounds([[-34,-74],[5,-34]],{padding:[15,15]});
  if(outline)L.geoJSON(outline,{style:{color:'#73977d',weight:1,fillOpacity:0},interactive:false}).addTo(map);
  if(boundaries)L.geoJSON(boundaries,{style:{color:'#73977d',weight:1,fillOpacity:0},interactive:false}).addTo(map);
  group=L.layerGroup().addTo(map);
  const tiles=L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'});
  tiles.on('tileload',()=>{if(ready||failed)return;ready=true;switcher.disabled=false;switcher.onclick=()=>useOnline(!online);useOnline(true);onReady({render,select,tick})});
  tiles.addTo(map);setTimeout(fail,12000);
 }catch(e){fail()}}
 function select(r){lines.forEach(x=>{x.line.setStyle({opacity:x.r===r?1:.68,weight:x.r===r?Math.max(5,x.weight):x.weight});if(x.r===r)x.line.bringToFront()})}
 function render(rows,coords,selected){if(!map||!group)return;group.clearLayers();animated=[];lines=[];rows.forEach((r,i)=>{let a=coords[r.Origin_Region],b=coords[r.Destination_Region];if(!a||!b)return;let points=curve(a,b),weight=1.3+Math.log10(r.Total_Orders)*.9,line=L.polyline(points,{color:routeColor(r.Late_Rate),weight,opacity:.7}).addTo(group);line.on('click',()=>details(r));lines.push({line,r,weight});if(i<20){let turtle=r.Late_Rate>=10,type=turtle?'turtle':'truck',marker=L.marker(points[0],{icon:L.divIcon({className:'live-vehicle',html:`<img src="assets/${type}.svg" alt="${type}">`,iconSize:[35,29],iconAnchor:[17,20]}),title:`${type}: ${r.Origin_Region} → ${r.Destination_Region}`,keyboard:true}).addTo(group);marker.on('click',()=>details(r));animated.push({marker,points,t:i/20,duration:turtle?(r.Late_Rate>=12?18000:12000):6000})}});select(selected);tick(0,1)}
 function tick(dt,speed){if(!online)return;animated.forEach(x=>{x.t=(x.t+dt/x.duration*speed)%1;let n=x.t*(x.points.length-1),i=Math.floor(n),f=n-i,a=x.points[i],b=x.points[Math.min(i+1,x.points.length-1)];x.marker.setLatLng(a.map((v,j)=>v+(b[j]-v)*f));let img=x.marker.getElement()?.querySelector('img');if(img)img.style.transform=`scaleX(${b[1]>=a[1]?1:-1}) translateY(${Math.sin(n*4)*.8}px)`})}
 if(window.L){init();return}let script=document.createElement('script');script.src='https://unpkg.com/leaflet@1.9.4/dist/leaflet.js';script.integrity='sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=';script.crossOrigin='anonymous';script.onload=init;script.onerror=fail;document.head.append(script);setTimeout(fail,15000);
};
