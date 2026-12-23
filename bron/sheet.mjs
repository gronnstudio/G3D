import sharp from 'sharp';import fs from 'fs'
const fs_=fs.readdirSync('fotos').sort();const W=230,H=200,C=7;const comp=[]
for(const[i,f]of fs_.entries()){const m=await sharp('fotos/'+f).metadata();const b=await sharp('fotos/'+f).rotate().resize(W,H-20,{fit:'inside'}).toBuffer();comp.push({input:b,left:(i%C)*W,top:Math.floor(i/C)*H+18});comp.push({input:Buffer.from(`<svg width="${W}" height="18"><text x="2" y="13" font-size="13" fill="red">${f} ${m.width}x${m.height}</text></svg>`),left:(i%C)*W,top:Math.floor(i/C)*H})}
await sharp({create:{width:W*C,height:H*Math.ceil(fs_.length/C),channels:3,background:'#fff'}}).composite(comp).jpeg().toFile(process.argv[2])
