let els;
function root(){els={};const el=()=>({style:{setProperty(){}},innerHTML:'',insertAdjacentHTML(){},setAttribute(){},children:[]});els.levels=el();els.levels.children=Array.from({length:4},el);return {getElementById:id=>els[id]??=el()}}
global.HTMLElement=class{get prefix(){return null} get id(){return ""} set id(v){} attachShadow(){this.shadowRoot=Object.assign(new EventTarget(),{querySelector:()=>({attachShadow:root}),querySelectorAll:()=>[]})}}
global.customElements={get:()=>null,define:(n,c)=>global.Card=c}
global.localStorage={getItem:()=>null,setItem:()=>{}}
global.window={confirm:()=>false}
require('../custom_components/u5_climate/www/card.js')
const assert=require('assert'), c=new Card(), calls=[];
c.setConfig({prefix:"test"});assert.equal(c._entityId("hv_soc"),"sensor.test_hv_soc");assert.equal(c.prefix,null);assert.equal(c.id,"");
c.setConfig({prefix:"demo"});c.hass={entities:{'sensor.demo_vehicle_status':{config_entry_id:'abc'},'sensor.demo_precon_status':{config_entry_id:'abc'}},states:{[c._entityId('vehicle_status')]:{state:'Parken'},[c._entityId('hv_soc')]:{state:'66'}},services:{adc:{status:{},precon_start:{},precon_stop:{},body_command:{},seat_off:{}}},callWS:async x=>{calls.push([x.domain,x.service,x.service_data]);return {response:{id:"ours"}}},callService:async(...a)=>calls.push(a)};
(async()=>{c.setConfig({prefix:"demo",controls:true});const k='sensor.demo_timer';c.h.states[k]={state:'Aus',attributes:{u5_prefix:'demo',plan:[0,22,5,0,0,...Array(7).fill('007:00')]}};await c.act('tab:2');els.weekBtn.onclick();assert(c.prev.includes('Montag')&&c.prev.includes('Sonntag'));assert.equal(c.plan[0],0);window.confirm=()=>true;c.plan[0]=1;await c.savePlan();assert(!calls.length);c.plan[5]='107:35';await c.savePlan();assert(!calls.length);c.plan[3]=2;c.plan[4]=3;await c.savePlan();assert.equal(calls[0][0],'u5_climate');assert.equal(calls[0][2].plan[5],'107:35');c.disconnectedCallback()})()
