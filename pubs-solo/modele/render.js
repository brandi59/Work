const {chromium}=require('playwright');const fs=require('fs');
(async()=>{
 const dir=__dirname, fps=30, v=process.argv[2], only=process.argv[3];
 const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1920}});
 pg.on('console',m=>console.log('PAGE',m.text()));pg.on('pageerror',e=>console.log('ERR',e.message));
 await pg.goto('file://'+dir+'/ad.html?v='+v);await pg.evaluate(()=>document.fonts.ready);
 await pg.waitForTimeout(400);
 const END=await pg.evaluate(w=>init(w),JSON.parse(fs.readFileSync(`${dir}/words${v}.json`)));
 fs.writeFileSync(`${dir}/sfx${v}.json`,JSON.stringify(await pg.evaluate(()=>window.SFX)));
 console.log('END',END);
 if(only){fs.mkdirSync(dir+'/prev',{recursive:true});for(const t of only.split(',')){await pg.evaluate(t=>render(t),+t);await pg.screenshot({path:`${dir}/prev/v${v}_${t}.jpg`,type:'jpeg',quality:80});}await b.close();return;}
 const fd=`${dir}/frames${v}`;fs.rmSync(fd,{recursive:true,force:true});fs.mkdirSync(fd,{recursive:true});
 const N=Math.round(END*fps);
 for(let i=0;i<N;i++){await pg.evaluate(t=>render(t),i/fps);await pg.screenshot({path:`${fd}/f${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:93});}
 await b.close();console.log('frames',N);
})();
