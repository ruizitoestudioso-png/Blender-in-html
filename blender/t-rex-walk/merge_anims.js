// Une todas las animaciones de un .glb en un solo clip.  node merge_anims.js <glb> [nombre]
const fs=require('fs');const f=process.argv[2],name=process.argv[3]||'caminar';
const b=fs.readFileSync(f);const jl=b.readUInt32LE(12);const j=JSON.parse(b.slice(20,20+jl).toString());
const rest=b.slice(20+jl);const out={name,channels:[],samplers:[]};
for(const a of j.animations||[]){const o=out.samplers.length;out.samplers.push(...a.samplers);
  for(const c of a.channels)out.channels.push({...c,sampler:c.sampler+o});}
j.animations=[out];let js=Buffer.from(JSON.stringify(j));const pad=(4-js.length%4)%4;js=Buffer.concat([js,Buffer.alloc(pad,0x20)]);
const h=Buffer.alloc(20);h.writeUInt32LE(0x46546C67,0);h.writeUInt32LE(2,4);h.writeUInt32LE(20+js.length+rest.length,8);h.writeUInt32LE(js.length,12);h.writeUInt32LE(0x4E4F534A,16);
fs.writeFileSync(f,Buffer.concat([h,js,rest]));console.log('1 animación,',out.channels.length,'canales');
