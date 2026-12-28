let els;
function root(){els={};const el=()=>({style:{setProperty(){}},innerHTML:'',insertAdjacentHTML(){},setAttribute(){},children:[]});els.levels=el();els.levels.children=Array.from({length:4},el);return {getElementById:id=>els[id]??=el()}}
global.HTMLElement=class{get prefix(){return null} get id(){return ""} set id(v){} attachShadow(){this.shadowRoot=Object.assign(new EventTarget(),{querySelector:()=>({attachShadow:root}),querySelectorAll:()=>[]})}}
global.customElements={get:()=>null,define:(n,c)=>global.Card=c}
global.localStorage={getItem:()=>null,setItem:()=>{}}
global.window={confirm:()=>false}
require('../custom_components/u5_climate/www/card.js')
const assert=require('assert'), c=new Card(), calls=[];
c.setConfig({prefix:"test"});assert.equal(c._entityId("hv_soc"),"sensor.test_hv_soc");assert.equal(c.prefix,null);assert.equal(c.id,"");
c.setConfig({prefix:"demo"});c.hass={entities:{'sensor.demo_vehicle_status':{config_entry_id:'abc'},'sensor.demo_precon_status':{config_entry_id:'abc'}},states:{timer:{state:'Aus',attributes:{u5_prefix:'demo',plan:[],adc_entry:'abc'}},[c._entityId('vehicle_status')]:{state:'Parken'},[c._entityId('hv_soc')]:{state:'66'}},services:{adc:{status:{},precon_start:{},precon_stop:{},body_command:{},seat_off:{}}},callWS:async x=>{calls.push([x.domain,x.service,x.service_data]);return {response:{id:"ours"}}},callService:async(...a)=>calls.push(a)};
(async()=>{
c.setConfig({prefix:"demo",controls:true});window.confirm=()=>true;
const key="sensor.demo_precon_status";await c.act("tab:2");
for(const state of [null,"unknown","unavailable","laeuft","faehrt","motorhaube_offen","nicht_in_p","bms_fehler","soc_niedrig","fahrzeug_an"]){
 if(state)c.h.states[key]={state};c.draw();assert(els.start.disabled);await c.act("start");assert(!calls.length)}
c.h.states[key]={state:"bereit"};window.confirm=()=>{c.h.states[key].state="laeuft";return true};await c.act("start");assert(!calls.length);window.confirm=()=>true;
for(const state of ["bereit","Bereit"]){
 c.h.states[key]={state};c.draw();els.levels.children[0].onclick();assert(els.start.disabled);let before=calls.length;await c.act("start");assert.equal(calls.length,before);
 for(const level of [1,2,3])for(const mask of [1,2,3]){
 els.levels.children[0].onclick();if(mask&1)els.driver.onclick();if(mask&2)els.passenger.onclick();els.levels.children[level].onclick();await c.act("start");assert.deepEqual(calls.at(-1)[2],{config_entry_id:'abc',temperature:22,minutes:10,seat_level:level,seat_driver:!!(mask&1),seat_passenger:!!(mask&2)})}}
await c.act("off");assert.equal(calls.length,18);await c.act("stop");assert.equal(calls.at(-1)[1],"precon_stop");c.disconnectedCallback()})()
