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
 c.h.states.timer.attributes.battery={phone:'off',critical:12.2,warning:12.5,recovery:12.6};
 c.h.services.notify={mobile_app_demo:{},group:{}};
 await c.act('tab:3');assert(c.prev.includes('Batteriewarnung · Aus'));
 await c.act('battery');assert(c.prev.includes('mobile_app_demo'));assert(!c.prev.includes('value="group"'));
 c.bat.warning="12,1";await c.act('saveBattery');assert(!calls.length);
 c.bat.warning="12,45";c.bat.phone="mobile_app_demo";await c.act('saveBattery');
 assert.equal(calls[0][1],'save_battery');assert.equal(calls[0][2].warning,12.45);
 assert.equal(calls[0][2].phone,'mobile_app_demo')
})()
