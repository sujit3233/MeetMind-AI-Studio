const KEY='meetmind.profiles.v2', ACTIVE='meetmind.active.v2';
export function profiles(){try{const a=JSON.parse(localStorage.getItem(KEY)||'[]');return Array.isArray(a)?a:[];}catch{return [];}}
export function normalizeName(name){return String(name).trim().replace(/\s+/g,' ').slice(0,60);}
export function initials(name){return normalizeName(name).split(' ').slice(0,2).map(s=>s[0]?.toUpperCase()).join('')||'M';}
export async function pinHash(pin,salt){const key=await crypto.subtle.importKey('raw',new TextEncoder().encode(pin),'PBKDF2',false,['deriveBits']);const bits=await crypto.subtle.deriveBits({name:'PBKDF2',salt:new TextEncoder().encode(salt),iterations:120000,hash:'SHA-256'},key,256);return Array.from(new Uint8Array(bits),v=>v.toString(16).padStart(2,'0')).join('');}
export async function createProfile(name,pin){name=normalizeName(name);if(!name||!/^\d{4,8}$/.test(pin))throw Error('Enter a name and a 4–8 digit passcode.');const p={id:crypto.randomUUID(),name,salt:crypto.randomUUID()};p.hash=await pinHash(pin,p.salt);localStorage.setItem(KEY,JSON.stringify([...profiles(),p]));return p;}
export async function unlockProfile(id,pin){const p=profiles().find(x=>x.id===id);if(!p||p.hash!==await pinHash(pin,p.salt))throw Error('Incorrect passcode.');return p;}
export function activate(p){sessionStorage.setItem(ACTIVE,p.id);}
export function activeProfile(){return profiles().find(p=>p.id===sessionStorage.getItem(ACTIVE))||null;}
export function signOut(){sessionStorage.removeItem(ACTIVE);}

const AI_PREF='meetmind.auto-ai.v1.';
export function readAIPreference(id,storage=localStorage){if(!id)return null;try{const value=storage.getItem(AI_PREF+id);return value==='on'?true:value==='off'?false:null;}catch{return null;}}
export function writeAIPreference(id,enabled,storage=localStorage){if(!id||typeof enabled!=='boolean')return false;try{storage.setItem(AI_PREF+id,enabled?'on':'off');return true;}catch{return false;}}
