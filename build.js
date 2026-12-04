import {cpSync,rmSync,existsSync} from 'node:fs';
if(!existsSync('functions/api/ai.js'))throw Error('Missing Pages API');
rmSync('dist',{recursive:true,force:true});cpSync('public','dist',{recursive:true});console.log('Built dist/ (Cloudflare Pages)');
